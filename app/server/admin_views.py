from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Count, Q
from django.utils.timezone import now
from django.http import JsonResponse
from django.utils import timezone
from server.models import SocietyProfile, ServiceRequest, Notification, ErrorLog, Visitor, ContactEnquiry, RoomListing, PropertyBuyRequest
from server.forms import AdminNotificationForm, ServiceStatusForm
from server.decorators import admin_only
from django.core.paginator import Paginator


# ─────────────────────────────────────────────
#  ADMIN VISITOR MANAGEMENT
# ─────────────────────────────────────────────

@admin_only
def admin_visitors(request):
    """List all visitors + handle Add Visitor POST."""
    search      = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all')
    name_filter = request.GET.get('visitor_name', '').strip()

    visitor_qs = Visitor.objects.select_related('visitor_name', 'visitor_name__UserLink').order_by('-entry_time')

    if status_filter != 'all':
        visitor_qs = visitor_qs.filter(status=status_filter)

    if search:
        visitor_qs = visitor_qs.filter(
            Q(visiting__icontains=search) |
            Q(visitor_name__Room_no__icontains=search) |
            Q(visitor_name__UserLink__mobile__icontains=search) |
            Q(visitor_name__UserLink__fullname__icontains=search)
        )

    if name_filter:
        visitor_qs = visitor_qs.filter(visiting__icontains=name_filter)

    paginator = Paginator(visitor_qs, 15)
    page_number = request.GET.get('page')
    visitors_page = paginator.get_page(page_number)

    # Stats
    today = timezone.now().date()
    visitors_today   = Visitor.objects.filter(entry_time__date=today).count()
    visitors_inside  = Visitor.objects.filter(status='inside').count()
    visitors_exited  = Visitor.objects.filter(status='exited', entry_time__date=today).count()

    # All unique visitor names for the filter dropdown
    visitor_names = Visitor.objects.values_list('visiting', flat=True).distinct().order_by('visiting')

    # ── Handle POST: Add Visitor ──
    if request.method == 'POST':
        action     = request.POST.get('action', 'add')

        if action == 'add':
            room_no    = request.POST.get('room_no', '').strip()
            visiting   = request.POST.get('visiting', '').strip()
            purpose    = request.POST.get('purpose', '').strip()
            society_id = request.POST.get('society_id', '').strip()
            entry_time_str = request.POST.get('entry_time', '').strip()

            # Validate: room must exist
            try:
                profile = SocietyProfile.objects.get(id=society_id)
            except (SocietyProfile.DoesNotExist, ValueError):
                messages.error(request, f"❌ Room '{room_no}' mein koi registered resident nahi mila. Visitor entry nahi ho sakti.")
                return redirect('server:admin_visitors')

            if not visiting:
                messages.error(request, "❌ Visitor ka naam dena zaroori hai.")
                return redirect('server:admin_visitors')

            # Parse entry time
            entry_time = timezone.now()
            if entry_time_str:
                from django.utils.dateparse import parse_datetime
                parsed = parse_datetime(entry_time_str)
                if parsed:
                    entry_time = timezone.make_aware(parsed) if timezone.is_naive(parsed) else parsed

            v = Visitor(
                visitor_name=profile,
                visiting=visiting,
                purpose=purpose or 'No purpose specified',
                adding_user=getattr(request.user, 'fullname', 'Admin'),
                status='inside',
            )
            v.save()
            # Override auto entry_time after save
            Visitor.objects.filter(pk=v.pk).update(entry_time=entry_time)
            messages.success(request, f"✅ Visitor entry added for Room {profile.Room_no} ({profile.UserLink.fullname})!")

        return redirect('server:admin_visitors')

    context = {
        'visitors': visitors_page,
        'search': search,
        'status_filter': status_filter,
        'name_filter': name_filter,
        'visitors_today': visitors_today,
        'visitors_inside': visitors_inside,
        'visitors_exited': visitors_exited,
        'visitor_names': visitor_names,
    }
    return render(request, 'admin/visitors.html', context)


@admin_only
def admin_visitor_room_search(request):
    """AJAX: search SocietyProfiles by room_no OR name OR mobile."""
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'results': []})

    profiles = SocietyProfile.objects.filter(
        Q(Room_no__icontains=q) |
        Q(UserLink__fullname__icontains=q) |
        Q(UserLink__mobile__icontains=q)
    ).select_related('UserLink').distinct()[:10]

    results = [
        {
            'id': p.id,
            'room_no': p.Room_no,
            'name': p.UserLink.fullname,
            'mobile': p.UserLink.mobile,
            'category': p.User_Category,
        }
        for p in profiles
    ]
    return JsonResponse({'results': results})


@admin_only
def admin_visitor_update(request, visitor_id):
    """Update visitor status — with optional manual exit_time (defaults to now)."""
    visitor = get_object_or_404(Visitor, id=visitor_id)
    if request.method == 'POST':
        new_status = request.POST.get('status', 'exited')
        exit_time_str = request.POST.get('exit_time', '').strip()

        visitor.status = new_status

        if new_status == 'exited':
            if exit_time_str:
                from django.utils.dateparse import parse_datetime
                parsed = parse_datetime(exit_time_str)
                if parsed:
                    visitor.exit_time = timezone.make_aware(parsed) if timezone.is_naive(parsed) else parsed
                else:
                    visitor.exit_time = timezone.now()
            else:
                if not visitor.exit_time:
                    visitor.exit_time = timezone.now()

        visitor.save()
        messages.success(request, f"✅ Visitor '{visitor.visiting}' status updated to '{new_status}'.")
    return redirect('server:admin_visitors')


@admin_only
def admin_visitor_delete(request, visitor_id):
    visitor = get_object_or_404(Visitor, id=visitor_id)
    visitor.delete()
    messages.success(request, "✅ Visitor record deleted.")
    return redirect('server:admin_visitors')



@admin_only
def admin_contacts(request):
    query = request.GET.get('search', '')
    contact_list = ContactEnquiry.objects.all().order_by('-created_at')

    if query:
        contact_list = contact_list.filter(
            Q(full_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query) |
            Q(subject__icontains=query)
        )

    paginator = Paginator(contact_list, 10)
    page_number = request.GET.get('page')
    contacts = paginator.get_page(page_number)

    return render(request, 'admin/contact_enquiries.html', {'contacts': contacts, 'search': query})

@admin_only
def admin_contact_delete(request, contact_id):
    contact = get_object_or_404(ContactEnquiry, id=contact_id)
    contact.delete()
    messages.success(request, "✅ Contact Enquiry Deleted!")
    return redirect('server:admin_contacts')

@admin_only
def admin_contact_clear_all(request):
    ContactEnquiry.objects.all().delete()
    messages.warning(request, "⚠️ All Contact Enquiries Cleared!")
    return redirect('server:admin_contacts')

User = get_user_model()

@admin_only
def admin_dashboard(request):
    from django.db.models import Count, Sum
    from django.db.models.functions import TruncMonth, TruncDate
    from datetime import timedelta
    from django.utils import timezone

    # 1️⃣ TOP STAT CARDS
    total_users = User.objects.count()
    pending_approvals = SocietyProfile.objects.filter(Approval='pending').count()
    total_services = ServiceRequest.objects.count()
    pending_services = ServiceRequest.objects.filter(status='pending').count()
    visitors_today = Visitor.today().count()
    total_notifications = Notification.objects.count()
    total_errors = ErrorLog.objects.count()

    # 2️⃣ CHARTS DATA

    # A) User Growth (Last 6 Months) - Fixed with Zero Filling
    import calendar
    from datetime import datetime, timedelta

    # 1. Generate last 6 months list (Year, Month)
    today = timezone.now().date()
    last_6_months = []
    for i in range(5, -1, -1):
        date = today.replace(day=1) - timedelta(days=i*30) # Approx
        # Better way to get exact months
        month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        # Adjust for edge cases if needed or use dateutil.relativedelta if available, 
        # but let's stick to standard lib for simplicity and approximations or precise logic
        # Standard robust way without dateutil:
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        last_6_months.append(datetime(year, month, 1).date())

    # 2. Query Data
    six_months_ago = last_6_months[0]
    user_growth_qs = User.objects.filter(created_at__gte=six_months_ago)\
        .annotate(month=TruncMonth('created_at'))\
        .values('month')\
        .annotate(count=Count('id'))\
        .order_by('month')

    # 3. Merge Data with Month List
    growth_dict = {entry['month'].date(): entry['count'] for entry in user_growth_qs if entry['month']}
    
    user_growth_labels = []
    user_growth_data = []

    for month_date in last_6_months:
        user_growth_labels.append(month_date.strftime('%b %Y'))
        user_growth_data.append(growth_dict.get(month_date, 0))

    # B) Service Status Distribution
    service_status_qs = ServiceRequest.objects.values('status').annotate(count=Count('id'))
    service_status_labels = [entry['status'].title() for entry in service_status_qs]
    service_status_data = [entry['count'] for entry in service_status_qs]

    # C) Visitor Trend (Last 7 Days)
    seven_days_ago = now() - timedelta(days=7)
    visitor_trend_qs = Visitor.objects.filter(created_datetime__gte=seven_days_ago)\
        .annotate(day=TruncDate('created_datetime'))\
        .values('day')\
        .annotate(count=Count('id'))\
        .order_by('day')
    
    visitor_trend_labels = [entry['day'].strftime('%d %b') for entry in visitor_trend_qs]
    visitor_trend_data = [entry['count'] for entry in visitor_trend_qs]

    # D) Category Wise Service Requests
    category_qs = ServiceRequest.objects.values('category').annotate(count=Count('id'))
    category_labels = [entry['category'].title() for entry in category_qs if entry['category']]
    category_data = [entry['count'] for entry in category_qs]

    context = {
        # Stats
        'total_users': total_users,
        'pending_approvals': pending_approvals,
        'total_services': total_services,
        'pending_services': pending_services,
        'visitors_today': visitors_today,
        'total_notifications': total_notifications,
        'total_errors': total_errors,

        # Charts Data (Raw Lists)
        'user_growth_labels': user_growth_labels,
        'user_growth_data': user_growth_data,
        
        'service_status_labels': service_status_labels,
        'service_status_data': service_status_data,

        'visitor_trend_labels': visitor_trend_labels,
        'visitor_trend_data': visitor_trend_data,

        'category_labels': category_labels,
        'category_data': category_data,
    }
    return render(request, 'admin/dashboard.html', context)

@admin_only
def admin_users(request):
    """List all users with filters"""
    status_filter = request.GET.get('status', 'all')
    query = request.GET.get('search', '')
    
    users_list = SocietyProfile.objects.all().select_related('UserLink').order_by('-created_datetime')
    
    if status_filter != 'all':
        users_list = users_list.filter(Approval=status_filter)
        
    if query:
        users_list = users_list.filter(
            Q(UserLink__fullname__icontains=query) | 
            Q(UserLink__mobile__icontains=query) |
            Q(UserLink__email__icontains=query)
        )

    paginator = Paginator(users_list, 10)
    page_number = request.GET.get('page')
    users = paginator.get_page(page_number)
    
    return render(request, 'admin/users.html', {'users': users, 'status_filter': status_filter, 'search': query})

@admin_only
def admin_approvals(request):
    """Special view for just pending approvals"""
    pending_users = SocietyProfile.objects.filter(Approval='pending').order_by('-created_datetime')
    return render(request, 'admin/approvals.html', {'users': pending_users})

@admin_only
def approve_user(request, user_id):
    profile = get_object_or_404(SocietyProfile, id=user_id)
    if request.method == "POST":
        action = request.POST.get('action')
        if action == 'approve':
            profile.Approval = 'accepted'
            profile.status = 'allowed'
            profile.approved_by = request.user
            profile.approved_at = now()
            profile.save()
            messages.success(request, f"✅ User {profile.UserLink.fullname} Approved!")
        elif action == 'reject':
            profile.Approval = 'rejected'
            profile.status = 'not_allowed'
            profile.save()
            messages.warning(request, f"❌ User {profile.UserLink.fullname} Rejected!")
            
    return redirect('server:admin_users')

@admin_only
def admin_requests(request):
    status_filter = request.GET.get('status', 'all')
    requests_list = ServiceRequest.objects.all().order_by('-created_at')
    
    if status_filter != 'all':
        requests_list = requests_list.filter(status=status_filter)
        
    if request.method == "POST":
        req_id = request.POST.get('req_id')
        new_status = request.POST.get('status')
        service_req = get_object_or_404(ServiceRequest, id=req_id)
        service_req.status = new_status
        service_req.save()
        messages.success(request, "✅ Status Updated!")
        return redirect('server:admin_requests')

    return render(request, 'admin/requests.html', {'requests': requests_list, 'status_filter': status_filter})

@admin_only
def admin_notifications(request):
    if request.method == 'POST':
        form = AdminNotificationForm(request.POST)
        if form.is_valid():
            notify = form.save(commit=False)
            try:
                posted_by = notify.posted_by
            except:
                posted_by = None

            if not posted_by:
                # Fallback if admin doesn't have a specific SocietyProfile
                notify.posted_by = SocietyProfile.objects.first() 
            notify.save()
            messages.success(request, "📢 Notification Sent!")
            return redirect('server:admin_notifications')
    else:
        form = AdminNotificationForm()
        
    history = Notification.objects.all().order_by('-created_datetime')
    return render(request, 'admin/notifications.html', {'form': form, 'history': history})

@admin_only
def admin_notification_delete(request, notify_id):
    notify = get_object_or_404(Notification, id=notify_id)
    notify.delete()
    messages.success(request, "✅ Notification Deleted!")
    return redirect('server:admin_notifications')

@admin_only
def admin_notification_clear_all(request):
    Notification.objects.all().delete()
    messages.warning(request, "⚠️ All Notifications Cleared!")
    return redirect('server:admin_notifications')

@admin_only
def admin_error_logs(request):
    error_list = ErrorLog.objects.all().order_by('-created_at')
    
    paginator = Paginator(error_list, 10)
    page_number = request.GET.get('page')
    error_logs = paginator.get_page(page_number)
    
    return render(request, 'admin/error_logs.html', {'error_logs': error_logs})

@admin_only
def admin_error_delete(request, log_id):
    log = get_object_or_404(ErrorLog, id=log_id)
    log.delete()
    messages.success(request, "✅ Error Log Deleted!")
    return redirect('server:admin_error_logs')

@admin_only
def admin_error_clear_all(request):
    ErrorLog.objects.all().delete()
    messages.warning(request, "⚠️ All Error Logs Cleared!")
    return redirect('server:admin_error_logs')

@admin_only
def admin_rooms(request):
    query = request.GET.get('search', '')
    status_filter = request.GET.get('status', 'all')
    
    rooms_list = RoomListing.objects.all().select_related('society', 'society__UserLink').order_by('-created_at')
    
    if status_filter != 'all':
        rooms_list = rooms_list.filter(status=status_filter)
        
    if query:
        rooms_list = rooms_list.filter(
            Q(room_no__icontains=query) |
            Q(building__icontains=query) |
            Q(society__UserLink__fullname__icontains=query)
        )
        
    paginator = Paginator(rooms_list, 10)
    page_number = request.GET.get('page')
    rooms = paginator.get_page(page_number)
    
    society_profiles = SocietyProfile.objects.all().select_related('UserLink')

    if request.method == "POST":
        room_id = request.POST.get('room_id')
        building = request.POST.get('building', 'Building A').strip()
        room_no = request.POST.get('room_no', '').strip()
        status = request.POST.get('status', 'other')
        rent_price = request.POST.get('rent_price') or None
        sale_price = request.POST.get('sale_price') or None
        area_sqft = request.POST.get('area_sqft', 0)
        bedrooms = request.POST.get('bedrooms', '1 BHK').strip()
        facing = request.POST.get('facing', '')
        description = request.POST.get('description', '')
        available_from = request.POST.get('available_from') or None
        society_id = request.POST.get('society_id')
        owner_mobile = request.POST.get('owner_mobile', '').strip()
        owner_email = request.POST.get('owner_email', '').strip()

        # Building string auto-formatting
        if building and building.lower().startswith('building'):
            b_letter = building.split(' ')[-1].upper()
            building = f"Building {b_letter}"
        elif building and len(building) == 1:
            building = f"Building {building.upper()}"

        # Bedrooms string auto-formatting
        if bedrooms:
            bd_lower = bedrooms.lower()
            if bd_lower.endswith('bhk'):
                b_num = bd_lower.replace('bhk', '').strip()
                bedrooms = f"{b_num} BHK"
            elif bd_lower.isdigit():
                bedrooms = f"{bd_lower} BHK"

        society_profile = None
        if society_id:
            try:
                society_profile = SocietyProfile.objects.get(id=society_id)
            except SocietyProfile.DoesNotExist:
                messages.error(request, "❌ Invalid Owner selected!")
                return redirect('server:admin_rooms')

        if room_id:
            room = get_object_or_404(RoomListing, id=room_id)
            room.building = building
            room.room_no = room_no
            room.status = status
            room.rent_price = rent_price
            room.sale_price = sale_price
            room.area_sqft = area_sqft
            room.bedrooms = bedrooms
            room.facing = facing
            room.description = description
            room.available_from = available_from
            room.society = society_profile
            room.owner_mobile = owner_mobile
            room.owner_email = owner_email
            room.save()
            messages.success(request, f"✅ Room {room_no} Updated!")
        else:
            RoomListing.objects.create(
                building=building,
                room_no=room_no,
                status=status,
                rent_price=rent_price,
                sale_price=sale_price,
                area_sqft=area_sqft,
                bedrooms=bedrooms,
                facing=facing,
                description=description,
                available_from=available_from,
                society=society_profile,
                owner_mobile=owner_mobile,
                owner_email=owner_email
            )
            messages.success(request, f"✅ Room {room_no} Created!")
            
        return redirect('server:admin_rooms')

    today_date = timezone.now().date().strftime('%Y-%m-%d')
    context = {
        'rooms': rooms,
        'search': query,
        'status_filter': status_filter,
        'society_profiles': society_profiles,
        'today_date': today_date
    }
    return render(request, 'admin/rooms.html', context)

@admin_only
def admin_delete_room(request, room_id):
    room = get_object_or_404(RoomListing, id=room_id)
    room.delete()
    messages.success(request, "✅ Room Deleted!")
    return redirect('server:admin_rooms')

@admin_only
def admin_property_requests(request):
    status_filter = request.GET.get('status', 'all')
    search_query = request.GET.get('search', '').strip()
    
    requests_list = PropertyBuyRequest.objects.all().select_related('listing').order_by('-created_at')
    
    if status_filter != 'all':
        requests_list = requests_list.filter(status=status_filter)
        
    if search_query:
        requests_list = requests_list.filter(
            Q(buyer_name__icontains=search_query) |
            Q(mobile_number__icontains=search_query) |
            Q(listing__room_no__icontains=search_query) |
            Q(listing__building__icontains=search_query)
        )
        
    if request.method == "POST":
        req_id = request.POST.get('req_id')
        new_status = request.POST.get('status')
        prop_req = get_object_or_404(PropertyBuyRequest, id=req_id)
        prop_req.status = new_status
        prop_req.save()
        messages.success(request, "✅ Request Status Updated!")
        return redirect('server:admin_property_requests')

    paginator = Paginator(requests_list, 8) # 8 items per page as requested
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'admin/property_requests.html', {
        'requests': page_obj,
        'status_filter': status_filter,
        'search_query': search_query
    })

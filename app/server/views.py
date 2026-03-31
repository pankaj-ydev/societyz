from django.shortcuts import render, redirect, HttpResponse, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from server.models import SocietyProfile, Notification, Visitor, EventLog, ServiceRequest, AdminUserProfileRequest, AdminProfile, ContactEnquiry, PropertyBuyRequest
from server.management import signup, build
from django.contrib import messages
from server.management.fun import get_user_access
from datetime import datetime
from django.contrib.auth import logout
from django.db.models import Q
from server.models import RoomListing
from django.utils.timezone import now
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from server.decorators import society_user_only
from django.db.models import Sum, F
from datetime import date
import calendar
from django.utils import timezone
from django.utils.dateparse import parse_datetime

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')

def ContactUser_FunctionView(request):
    if request.method == "POST":
        full_name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        if full_name and email and subject and message:
            ContactEnquiry.objects.create(
                full_name=full_name,
                email=email,
                phone=phone,
                subject=subject,
                message=message
            )
            messages.success(request, "✅ Your message has been sent successfully!")
            return redirect('server:contact')
        else:
            messages.error(request, "❌ Please fill in all required fields.")
    return render(request, 'home/contact.html')

def LoginUser_FunctionView(request):
    if request.method == "POST":
        mobile_no = request.POST.get('mobile_no')
        password = request.POST.get('password')

        # Step 1: Authenticate user
        user = authenticate(request, username=mobile_no, password=password)

        if user is None:
            messages.error(request, "❌ Invalid mobile number or password.")
            return render(request, 'auth/login.html')

        # 🔑 Step 2: Check ADMIN first
        admin_profile = AdminProfile.objects.filter(UserLink=user).first()

        if admin_profile:
            if not admin_profile.is_active:
                messages.error(request, "🚫 Admin account is disabled.")
                return render(request, 'auth/login.html')

            login(request, user)
            return redirect('server:admin_dashboard')  # 👈 admin landing page

        # 👤 Step 3: Check Society User
        try:
            profile = SocietyProfile.objects.get(UserLink=user)
        except SocietyProfile.DoesNotExist:
            messages.error(request, "❌ Your profile was not found.")
            return render(request, 'auth/login.html')

        # Step 4: Approval & status check
        if profile.status != 'allowed':
            messages.error(
                request,
                "🚫 Your account is not allowed. Please contact admin."
            )
            return render(request, 'auth/login.html')

        if profile.Approval != 'accepted':
            if profile.Approval == 'pending':
                messages.warning(
                    request,
                    "⌛ Your signup request is pending approval."
                )
            else:
                messages.error(
                    request,
                    "❌ Your signup request has been rejected."
                )
            return render(request, 'auth/login.html')

        # Step 5: Normal user login
        login(request, user)
        return redirect('server:dash')

    return render(request, 'auth/login.html')

def SignupUser_FunctionView(request):
    if request.method == "POST":

        # Saveing Data In User Model, and returing instance of that user
        user = signup.UserSignup(request=request)

        if user == 'exist':
            messages.error(request, "Already Register the account with this detail")
            return redirect('server:signup')

        if user == 'password':
            # Password mismatch or error
            messages.error(request, "Passwords do not match!")
            return redirect('server:signup')

        # Verify Signup User Details, To Login in Our System
        user_category = request.POST.get('User_Category')
        if user_category == 'society_member':
            return signup.SocietyUser(request=request, user=user) # Society User
        else:
            messages.error(request, "Only Society Members can register at this time.")
            return redirect('server:signup')

    return render(request, 'auth/signup.html')

def SignupManagement_Function(request): # Add is Staff Status True For Management After Accepet Request
    if request.method == "POST":
        # Saveing Data In User Model, and returing instance of that user
        user = signup.UserSignup(request=request)

        if user == 'exist':
            messages.error(request, "Already Register the account with this detail")
            return redirect('server:signup')

        if user == 'password':
            # Password mismatch or error
            messages.error(request, "Passwords do not match!")
            return redirect('server:signup')
        
        return signup.ManagementSignup(request=request, user=user)

    return render(request, 'auth/signup_mang.html')


def AdminSignup_FunctionView(request):
    if request.method == "POST":

        if request.POST.get("secret_key") != "SOCIETYZ_ADMIN_2026":
            messages.error(request, "Invalid Admin Secret Key")
            return redirect('server:admin_signup')

        try:
            result = signup.AdminSignup(request)
        except Exception as e:
            print(f"================ADMIN SIGNUP ERROR================\n{e}\n==================================================")
            import traceback
            traceback.print_exc()
            messages.error(request, f"System Error: {e}")
            return redirect('server:admin_signup')

        if result == 'exist':
            messages.error(request, "Admin already exists")
            return redirect('server:admin_signup')

        if result == 'password':
            messages.error(request, "Password mismatch")
            return redirect('server:admin_signup')

        messages.success(request, "Admin account created successfully")
        return redirect('server:login')

    return render(request, 'auth/admin_signup.html')


def logout_confirm(request):
    if request.method == "POST":
        logout(request)
        return redirect("server:home")
    return render(request, "auth/logout_confirm.html")

@login_required
def UserProfileView(request):
    userData = get_user_access(UData=request.user)
    
    # Check if current user is the room head for their room
    is_room_head = False
    if getattr(userData, 'Room_no', None):
        head = SocietyProfile.objects.filter(Room_no=userData.Room_no, User_Category='resident').order_by('created_datetime').first()
        if head and head.Code == userData.Code:
            is_room_head = True

    profile = None
    admin_profile = None
    is_admin = False

    try:
        profile = SocietyProfile.objects.get(UserLink=request.user)
    except SocietyProfile.DoesNotExist:
        admin_profile = AdminProfile.objects.filter(UserLink=request.user).first()
        if not admin_profile:
            # If not a society profile and not an admin profile, let them see profile with empty data
            # or redirect to login. For now, let's keep it safe.
            is_admin = False
        else:
            is_admin = True

    if request.method == "POST":
        # 1) Password change form (separate submit)
        if 'change_password' in request.POST:
            new_password = request.POST.get('new_password', '').strip()
            confirm_password = request.POST.get('confirm_password', '').strip()

            if new_password and new_password == confirm_password:
                if is_admin:
                    # Admin password update
                    request.user.set_password(new_password)
                    request.user.save()
                else:
                    profile.Password = new_password
                    profile.save()
                    request.user.set_password(new_password)
                    request.user.save()

                from django.contrib.auth import update_session_auth_hash
                update_session_auth_hash(request, request.user)

                messages.success(request, "✅ Password updated successfully!")
            else:
                messages.error(request, "❌ Passwords do not match or are empty!")

            return redirect('server:user_profile')  # adjust name if your url name differs

        if not is_admin:
            posted_address = request.POST.get('User_Address', '').strip()
            posted_total_member = request.POST.get('Total_Member', '').strip()

            if posted_address != '':
                main = (profile.Main_Address or '').strip()
                if posted_address == main:
                    profile.User_Address = "Same_as"
                else:
                    profile.User_Address = posted_address

            # Total members: safe cast - only if room head
            if is_room_head:
                try:
                    if posted_total_member != '':
                        profile.Total_Member = int(posted_total_member)
                except ValueError:
                    messages.warning(request, "Total Members must be a number. Value ignored.")

            # File upload
            if 'UserProfileImage' in request.FILES:
                profile.UserProfileImage = request.FILES['UserProfileImage']

            profile.save()
            messages.success(request, "✅ Profile updated successfully!")
        else:
            if admin_profile and 'UserProfileImage' in request.FILES:
                admin_profile.UserProfileImage = request.FILES['UserProfileImage']
                admin_profile.save()
                messages.success(request, "✅ Admin Profile updated successfully!")
            elif is_admin:
                messages.info(request, "Profile update not available for this account type.")
            
        return redirect('server:user_profile')

    # GET render
    context = {
        'profile': profile,
        'admin_profile': admin_profile,
        'is_admin': is_admin,
        'is_room_head': is_room_head,
    }
    return render(request, 'auth/profile.html', context)

@login_required
@society_user_only
def DashBoardUser_FunctionView(request):
    ProfileData = get_user_access(UData=request.user)
    userName = ProfileData.UserLink.fullname

    # Visitors
    Visitor_data = Visitor.objects.filter(
        visitor_name__Room_no__iexact=ProfileData.Room_no.title().strip(),
        visitor_name=ProfileData
    )
    visitor_today = Visitor_data.today().count()

    # Get pending requests for the room head
    pending_count = AdminUserProfileRequest.objects.filter(U_Status='not_check', Recived=ProfileData.Code).count()

    today = now().date()

    # Notifications (Filter for privacy)
    from django.db.models import Q
    latest_three = Notification.objects.filter(
        Q(target_user__isnull=True) | Q(target_user=request.user)
    ).order_by('-created_datetime')[:3]

    return render(request, 'log/dash.html', {
        "latest_three": latest_three,
        "Visitor_data": Visitor_data,
        "userName": userName,
        "visitor_today": visitor_today,
        "pending_count": pending_count,
        "today_event": EventLog.objects.filter(date=today).count(),
    })

@login_required
@society_user_only
def VisitorUser_FunctionView(request):
    # User profile data
    ProfileData = get_user_access(UData=request.user)

    # Base queryset - sirf current user ke visitors
    Visitor_data = Visitor.objects.filter(
        visitor_name__Room_no__iexact=ProfileData.Room_no.title().strip(),
        visitor_name=ProfileData
    )

    filter_type = None
    search_query = ""
    status_filter = None

    if request.method == "POST":
        filter_type = request.POST.get("filter")   # all, today, week, month
        search_query = request.POST.get("search", "").strip()  # text search (empty if nothing)
        status_filter = request.POST.get("status") # inside, exited, other

        # 🔹 Date Filters
        if filter_type == "today":
            Visitor_data = Visitor_data.today()
        elif filter_type == "week":
            Visitor_data = Visitor_data.last_week()
        elif filter_type == "month":
            Visitor_data = Visitor_data.last_month()
        # else all -> no filter

        # 🔹 Status Filter
        if status_filter and status_filter.lower() in ["inside", "exited", "other"]:
            Visitor_data = Visitor_data.filter(status__iexact=status_filter)

        # 🔹 Search Filter
        if search_query:  # sirf jab empty nahi ho
            Visitor_data = Visitor_data.filter(
                Q(visiting__icontains=search_query) | 
                Q(adding_user__icontains=search_query) |
                Q(status__icontains=search_query)
            )

    # 🔹 Base stats
    base_queryset = Visitor.objects.filter(
        visitor_name__Room_no__iexact=ProfileData.Room_no.title().strip(),
        visitor_name=ProfileData
    )
    visitor_today = base_queryset.today().count()
    currently_inside = base_queryset.filter(Q(status__iexact="inside") | Q(status__iexact="other")).count()
    this_week = base_queryset.last_week().count()
    this_month = base_queryset.last_month().count()

    return render(request, 'log/visitor.html', {
        "Visitor_data": Visitor_data,
        "visitor_today": visitor_today,
        "currently_inside": currently_inside,
        "this_week": this_week,
        "this_month": this_month,
        "selected_filter": filter_type or "all",   # agar None ho toh all maan lo
        "selected_status": status_filter or "",
        "search": search_query,
    })

@login_required
@society_user_only
def EventUser_FunctionView(request):
    today = now().date()
    two_weeks_later = today + timedelta(weeks=2)

    if request.method == "POST":
        filter_type = request.POST.get("filter_type", "all")
        # Session me save karo
        request.session["event_filter"] = filter_type
        return redirect(request.path)  # clean redirect (no params)

    # GET request ke liye session se filter uthao
    filter_type = request.session.get("event_filter", "all")

    # Events filter logic
    if filter_type == "past":
        events = EventLog.objects.filter(date__lt=today)
    elif filter_type == "current":
        events = EventLog.objects.filter(date__gte=today, date__lte=two_weeks_later)
    elif filter_type == "future":
        events = EventLog.objects.filter(date__gt=two_weeks_later)
    else:  # all
        events = EventLog.objects.all()

    context = {
        "events": events,
        "active_filter": filter_type,
    }
    return render(request, 'log/event.html', context)

@login_required
@society_user_only
def CreateNewEvents_FunctionView(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        date = request.POST.get('date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        location = request.POST.get('location')
        is_mandatory = True if request.POST.get('is_mandatory') == 'on' else False

        if title and date and start_time and end_time:
            EventLog.objects.create(
                title=title,
                description=description,
                date=date,
                start_time=start_time,
                end_time=end_time,
                location=location,
                is_mandatory=is_mandatory
            )
            messages.success(request, "✅ Event Created Successfully!")
            return redirect('server:create_event')
        else:
            messages.error(request, "⚠️ Title, Date, Start & End Time are required!")

    today_date = timezone.now().date().strftime('%Y-%m-%d')
    return render(request, 'auth/create_event.html', {'today_date': today_date})


@login_required
@society_user_only
def NotifyUser_FunctionView(request):
    profile = get_user_access(UData=request.user)
    
    # 1) System/Society Notifications
    # Show general notifications (target_user is null) or those specifically for this user
    from django.db.models import Q
    notifications = Notification.objects.filter(
        Q(target_user__isnull=True) | Q(target_user=request.user)
    ).order_by('-id')
    
    # 2) Approval Requests (for room heads)
    # Fetch all requests for this room head
    raw_requests = AdminUserProfileRequest.objects.filter(Recived=profile.Code).order_by('-id')
    requests_data = []
    
    for req in raw_requests:
        reg_profile = SocietyProfile.objects.filter(Code=req.UserCode).first()
        if reg_profile and reg_profile.Approval in ['pending', 'rejected']:
            req.profile = reg_profile
            requests_data.append(req)
    
    return render(request, 'log/notify.html', {
        "notifications": notifications,
        "requests_data": requests_data,
        "profile": profile,
    })

@login_required
@society_user_only
def resident_approve_request(request, req_id):
    """
    Resident (Room Head) approves a new member for their room.
    """
    req = get_object_or_404(AdminUserProfileRequest, id=req_id)
    profile = get_user_access(UData=request.user)
    
    # Security check: only the intended recipient can approve
    if req.Recived != profile.Code:
        messages.error(request, "🚫 You are not authorized to approve this request.")
        return redirect('server:notify')
        
    # Check max capacity
    current_members = SocietyProfile.objects.filter(Room_no=profile.Room_no, Approval='accepted').count() + 1 # +1 for the Head if they are already 'accepted' or maybe not, but let's count all accepted. Wait, Head is accepted.
    # To be safe, just count all non-rejected residents from that room
    current_active = SocietyProfile.objects.filter(Room_no=profile.Room_no, Approval__in=['accepted', 'pending']).count()
    target_profile = get_object_or_404(SocietyProfile, Code=req.UserCode)
    
    if target_profile.Approval == 'rejected':
        # If we are approving a rejected user, we are increasing active count
        if current_active >= profile.Total_Member:
            messages.error(request, f"🚫 Cannot approve. Room {profile.Room_no} is already at its max limit of {profile.Total_Member} members.")
            return redirect('server:notify')
    else:
        # If they are already pending, they are already counted in current_active? Wait, if we want to limit exactly:
        current_accepted = SocietyProfile.objects.filter(Room_no=profile.Room_no, Approval='accepted').count()
        if current_accepted >= profile.Total_Member:
             messages.error(request, f"🚫 Cannot approve. Room {profile.Room_no} is already at its max limit of {profile.Total_Member} members.")
             return redirect('server:notify')
    target_profile.Approval = 'accepted'
    target_profile.status = 'allowed'
    target_profile.Who_Accepted = f"Resident: {profile.UserLink.fullname} ({profile.Code})"
    target_profile.save()
    
    req.U_Status = 'check'
    req.save()
    
    messages.success(request, f"✅ {target_profile.UserLink.fullname} has been approved as a member of your room.")
    return redirect('server:notify')

@login_required
@society_user_only
def resident_reject_request(request, req_id):
    """
    Resident (Room Head) rejects a new member for their room.
    """
    req = get_object_or_404(AdminUserProfileRequest, id=req_id)
    profile = get_user_access(UData=request.user)
    
    if req.Recived != profile.Code:
        messages.error(request, "🚫 You are not authorized to reject this request.")
        return redirect('server:notify')
    
    target_profile = get_object_or_404(SocietyProfile, Code=req.UserCode)
    target_profile.Approval = 'rejected'
    target_profile.save()
    
    req.U_Status = 'check'
    req.save()
    
    messages.warning(request, f"❌ Request for {target_profile.UserLink.fullname} has been rejected.")
    return redirect('server:notify')

@login_required
@society_user_only
def ServiceRequestUser_FunctionView(request):
    if request.method == "POST":
        service_type = request.POST.get("service_type")
        if service_type:
            # session me save kar dete hain
            request.session["selected_service"] = service_type
            return redirect("server:request_service") 
        
    service_requests = ServiceRequest.objects.all().order_by("-created_at")

    stats = {
        "pending": ServiceRequest.objects.filter(status="pending").count(),
        "progress": ServiceRequest.objects.filter(status="progress").count(),
        "completed": ServiceRequest.objects.filter(status="completed").count(),
    }

    services = [
        {"key": "electrician", "label": "Electrician", "icon": "⚡️"},
        {"key": "plumber", "label": "Plumber", "icon": "🔧"},
        {"key": "ac", "label": "AC Repair", "icon": "❄️"},
        {"key": "painter", "label": "Painter", "icon": "🎨"},
        {"key": "cleaning", "label": "Cleaning", "icon": "🧹"},
        {"key": "carpenter", "label": "Carpenter", "icon": "🔨"},
    ]

    context = {
        "service_requests": service_requests,
        "stats": stats,
        "services": services,
    }
    return render(request, "log/service.html", context)

@login_required
@society_user_only
def request_service(request):
    category = request.session.get("selected_service", None)

    if request.method == "POST" and category:
        try:
            user_profile = SocietyProfile.objects.get(UserLink=request.user)
        except SocietyProfile.DoesNotExist:
            messages.error(request, "User profile not found.")
            return redirect("server:service")

        # date nikalna
        date_str = request.POST.get("on_date")
        if date_str:
            on_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        else:
            on_date = timezone.now().date()  # current date

        service_request = ServiceRequest.objects.create(
            users=user_profile,
            category=request.POST.get("category"),
            on_date=on_date,
            description=request.POST.get("description"),
            status="pending",
        )
        return redirect("server:service")

    today_date = timezone.now().date().strftime('%Y-%m-%d')
    return render(request, "pages/book_service.html", {"category": category, "today_date": today_date})

@login_required
@society_user_only
def BuildingManage_FunctionView(request):
    context = {
        "rooms_a": build._build_grid("A", 101, 150),
        "rooms_b": build._build_grid("B", 201, 250),
        "rooms_c": build._build_grid("C", 301, 350),
    }
    return render(request, "home/build.html", context)

@login_required
@society_user_only
def submit_buy_request(request):
    if request.method == "POST":
        room_id = request.POST.get('room_id')
        buyer_name = request.POST.get('buyer_name')
        mobile_number = request.POST.get('mobile_number')
        email = request.POST.get('email')
        visit_date_time = request.POST.get('visit_date_time')

        if not (room_id and buyer_name and mobile_number and visit_date_time):
            messages.error(request, "❌ Please fill in all required fields.")
            return redirect('server:room_status', room_no=get_object_or_404(RoomListing, id=room_id).room_no)

        room = get_object_or_404(RoomListing, id=room_id)
        
        # Parse and validate date
        v_dt = parse_datetime(visit_date_time)
        if not v_dt:
            # Fallback for common formats (like the one seen in screenshot)
            for fmt in ["%m/%d/%Y %I:%M %p", "%d/%m/%Y %I:%M %p", "%Y-%m-%dT%H:%M"]:
                try:
                    v_dt = datetime.strptime(visit_date_time, fmt)
                    break
                except (ValueError, TypeError):
                    continue

        if v_dt:
            # If naive, make aware (assuming local time)
            if timezone.is_naive(v_dt):
                v_dt = timezone.make_aware(v_dt)
            
            if v_dt < timezone.now():
                messages.error(request, "❌ You cannot select a past date or time.")
                return redirect('server:room_status', room_no=room.room_no)

        PropertyBuyRequest.objects.create(
            listing=room,
            buyer_name=buyer_name,
            mobile_number=mobile_number,
            email=email,
            visit_date_time=v_dt if v_dt else visit_date_time
        )

        messages.success(request, f"✅ Request submitted for Room {room.room_no}! Admin will contact you soon.")
        return redirect('server:room_status', room_no=room.room_no)

    return redirect('server:society_check')

@login_required
@society_user_only
def BuildingDetail_FunctionView(request, room_no):
    # ab room_no ke basis pe fetch hoga
    room = get_object_or_404(RoomListing, room_no=room_no)

    context = {
        "room": room,
        "last_updated": now().strftime("%b %d, %Y"),
    }
    return render(request, "home/details.html", context)

def ErrorMessage(request):
    error = request.session.get('error', None)
    
    if error:
        req = 'Request could not be completed'
        return render(request, 'auth/error.html', {
            "req" : req,
            "error" : error
        })
    
    req = 'Invalid request'
    return render(request, 'auth/error.html', {
        "req" : req,
        "error" : "We're here to assist you, but direct access to this page is not allowed. Please use the proper navigation."
    })


# Email Verify Test
# ------------------------------------------------------------------------------------------
from django.core.mail import send_mail
from django.conf import settings

def test_email(request):
    send_mail(
        subject="Congrulation!!",
        message="This is a test message from your Django project.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=["sureshpolai63@gmail.com"],  # yaha apna email daalo
    )

    return HttpResponse('✅ Test email sent!')

def verify_room_signup(request):
    room_no = request.GET.get('room', '').strip()
    if not room_no:
        return JsonResponse({'exists': False, 'error': 'No room provided'})
        
    room_head = SocietyProfile.objects.filter(Room_no=room_no, User_Category='resident').order_by('created_datetime').first()
    
    if room_head:
        current_members = SocietyProfile.objects.filter(Room_no=room_no).count()
        return JsonResponse({
            'exists': True,
            'head_name': room_head.UserLink.fullname,
            'total': room_head.Total_Member,
            'joined': current_members
        })
    return JsonResponse({'exists': False})
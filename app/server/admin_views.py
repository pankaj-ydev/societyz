from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Count, Q
from django.utils.timezone import now
from server.models import SocietyProfile, ServiceRequest, Notification, ReferralHistory, ErrorLog
from server.forms import AdminNotificationForm, ServiceStatusForm
from server.decorators import admin_only
from django.core.paginator import Paginator

User = get_user_model()

@admin_only
def admin_dashboard(request):
    total_users = SocietyProfile.objects.count()
    pending_approvals = SocietyProfile.objects.filter(Approval='pending').count()
    total_services = ServiceRequest.objects.count()
    pending_services = ServiceRequest.objects.filter(status='pending').count()
    
    context = {
        'total_users': total_users,
        'pending_approvals': pending_approvals,
        'total_services': total_services,
        'pending_services': pending_services,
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
def admin_referrals(request):
    query = request.GET.get('search', '')
    referrals = ReferralHistory.objects.all().select_related('referrer', 'referred_user').order_by('-created_at')
    
    if query:
        referrals = referrals.filter(
            Q(referrer__UserLink__fullname__icontains=query) |
            Q(referred_user__UserLink__fullname__icontains=query)
        )
        
    # Aggregate stats
    top_referrers = SocietyProfile.objects.annotate(total_refs=Count('referrals_made')).order_by('-total_refs')[:5]
    
    return render(request, 'admin/referrals.html', {'referrals': referrals, 'top_referrers': top_referrers, 'search': query})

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
            notify.posted_by = SocietyProfile.objects.filter(UserLink=request.user).first()
            if not notify.posted_by:
                 # Fallback if admin doesn't have a specific SocietyProfile, 
                 # currently models demand posted_by. 
                 # Ideally AdminProfile should be linked or allowed nullable. 
                 # For now assuming Admin has a society profile or we pick the first one as 'System'
                 notify.posted_by = SocietyProfile.objects.first() 
            notify.save()
            messages.success(request, "📢 Notification Sent!")
            return redirect('server:admin_notifications')
    else:
        form = AdminNotificationForm()
        
    history = Notification.objects.all().order_by('-created_datetime')
    return render(request, 'admin/notifications.html', {'form': form, 'history': history})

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

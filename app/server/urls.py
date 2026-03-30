from django.urls import path
from server import views, admin_views

app_name = 'server'

urlpatterns = [
    path('', views.SocietyZ_FunctionView, name='home'),
    path('login/', views.LoginUser_FunctionView, name='login'),
    path('signup/', views.SignupUser_FunctionView, name='signup'),
    path('verify-room-signup/', views.verify_room_signup, name='verify_room_signup'),
    path('management-signup/', views.SignupManagement_Function, name='management_signup'),
    path('admin/signup/', views.AdminSignup_FunctionView, name='admin_signup'),
    path("logout/", views.logout_confirm, name="logout"),
    path('contact/', views.ContactUser_FunctionView, name='contact'),
    path("request-service/", views.request_service, name="request_service"),
    path('submit-buy-request/', views.submit_buy_request, name='submit_buy_request'),

    path('dash/', views.DashBoardUser_FunctionView, name='dash'),
    path('visitor/', views.VisitorUser_FunctionView, name='visitor'),
    path('event/', views.EventUser_FunctionView, name='event'),
    path('create-event/', views.CreateNewEvents_FunctionView, name='create_event'),
    path('notification/', views.NotifyUser_FunctionView, name='notify'),
    path('notification/approve/<int:req_id>/', views.resident_approve_request, name='resident_approve'),
    path('notification/reject/<int:req_id>/', views.resident_reject_request, name='resident_reject'),
    path('service-page/', views.ServiceRequestUser_FunctionView, name='service'),
    path('society/', views.BuildingManage_FunctionView, name='society_check'),
    path('society/status/<str:room_no>/', views.BuildingDetail_FunctionView, name='room_status'),

    path('profile/', views.UserProfileView, name='user_profile'),

    path('message/', views.ErrorMessage, name='error'),
    path('email/', views.test_email),

    # 🔹 ADMIN SYSTEM PORTS
    path('admin-dashboard/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', admin_views.admin_users, name='admin_users'),
    path('admin/rooms/', admin_views.admin_rooms, name='admin_rooms'),
    path('admin/delete-room/<int:room_id>/', admin_views.admin_delete_room, name='admin_delete_room'),
    path('admin/approvals/', admin_views.admin_approvals, name='admin_approvals'),
    path('admin/approve/<int:user_id>/', admin_views.approve_user, name='approve_user'),
    path('admin/requests/', admin_views.admin_requests, name='admin_requests'),
    path('admin/property-requests/', admin_views.admin_property_requests, name='admin_property_requests'),
    path('admin/notifications/', admin_views.admin_notifications, name='admin_notifications'),
    path('admin/delete-notification/<int:notify_id>/', admin_views.admin_notification_delete, name='admin_notification_delete'),
    path('admin/clear-notifications/', admin_views.admin_notification_clear_all, name='admin_notification_clear_all'),
    path('admin/error-logs/', admin_views.admin_error_logs, name='admin_error_logs'),
    path('admin/delete-error/<int:log_id>/', admin_views.admin_error_delete, name='admin_error_delete'),
    path('admin/clear-errors/', admin_views.admin_error_clear_all, name='admin_error_clear_all'),
    
    path('admin/contacts/', admin_views.admin_contacts, name='admin_contacts'),
    path('admin/delete-contact/<int:contact_id>/', admin_views.admin_contact_delete, name='admin_contact_delete'),
    path('admin/clear-contacts/', admin_views.admin_contact_clear_all, name='admin_contact_clear_all'),

    # 🔹 VISITORS MANAGEMENT
    path('admin/visitors/', admin_views.admin_visitors, name='admin_visitors'),
    path('admin/visitors/room-search/', admin_views.admin_visitor_room_search, name='admin_visitor_room_search'),
    path('admin/visitors/update/<int:visitor_id>/', admin_views.admin_visitor_update, name='admin_visitor_update'),
    path('admin/visitors/delete/<int:visitor_id>/', admin_views.admin_visitor_delete, name='admin_visitor_delete'),
]

from django.urls import path
from server import views

app_name = 'server'

urlpatterns = [
    path('', views.SocietyZ_FunctionView, name='home'),
    path('login/', views.LoginUser_FunctionView, name='login'),
    path('signup/', views.SignupUser_FunctionView, name='signup'),
    path('management-signup/', views.SignupManagement_Function),
    path('admin/signup/', views.AdminSignup_FunctionView, name='admin_signup'),
    path("logout/", views.logout_confirm, name="logout"),
    path('contact/', views.ContactUser_FunctionView, name='contact'),
    path("request-service/", views.request_service, name="request_service"),

    path('dash/', views.DashBoardUser_FunctionView, name='dash'),
    path('visitor/', views.VisitorUser_FunctionView, name='visitor'),
    path('event/', views.EventUser_FunctionView, name='event'),
    path('create-event/', views.CreateNewEvents_FunctionView, name='create_event'),
    path('notification/', views.NotifyUser_FunctionView, name='notify'),
    path('service-page/', views.ServiceRequestUser_FunctionView, name='service'),
    path('society/', views.BuildingManage_FunctionView, name='society_check'),
    path('society/status/<str:room_no>/', views.BuildingDetail_FunctionView, name='room_status'),

    path('profile/', views.UserProfileView, name='user_profile'),

    path('message/', views.ErrorMessage, name='error'),
    path('email/', views.test_email),
]

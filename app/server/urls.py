from django.urls import path
from server import views

app_name = 'server'

urlpatterns = [
    path('', views.SocietyZ_FunctionView, name='home'),
    path('login/', views.LoginUser_FunctionView, name='login'),
    path('signup/', views.SignupUser_FunctionView, name='signup'),
    path('contact/', views.ContactUser_FunctionView, name='contact'),
<<<<<<< HEAD
=======

    path('dash/', views.DashBoardUser_FunctionView, name='dash'),
    path('visitor/', views.VisitorUser_FunctionView, name='visitor'),
    path('event/', views.EventUser_FunctionView, name='event'),
    path('notification/', views.NotifyUser_FunctionView, name='notify'),
>>>>>>> 7458227 (second commit)
]
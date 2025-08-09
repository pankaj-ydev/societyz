from django.urls import path
from server import views

app_name = 'server'

urlpatterns = [
    path('', views.SocietyZ_FunctionView, name='home'),
    path('login/', views.LoginUser_FunctionView, name='login'),
    path('signup/', views.SignupUser_FunctionView, name='signup'),
    path('contact/', views.ContactUser_FunctionView, name='contact'),
]
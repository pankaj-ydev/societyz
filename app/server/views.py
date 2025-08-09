from django.shortcuts import render

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')

def LoginUser_FunctionView(request):
    return render(request, 'auth/login.html')

def SignupUser_FunctionView(request):
    return render(request, 'auth/signup.html')

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')
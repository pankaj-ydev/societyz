from django.shortcuts import render

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')

<<<<<<< HEAD
=======
def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

>>>>>>> 7458227 (second commit)
def LoginUser_FunctionView(request):
    return render(request, 'auth/login.html')

def SignupUser_FunctionView(request):
    return render(request, 'auth/signup.html')

<<<<<<< HEAD
def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')
=======

def DashBoardUser_FunctionView(request):
    return render(request, 'log/dash.html')

def VisitorUser_FunctionView(request):
    return render(request, 'log/visitor.html')

def EventUser_FunctionView(request):
    return render(request, 'log/event.html')

def NotifyUser_FunctionView(request):
    return render(request, 'log/notify.html')
>>>>>>> 7458227 (second commit)

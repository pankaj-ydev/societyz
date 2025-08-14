from django.shortcuts import render, redirect, HttpResponse
from server.models import SocietyProile
from server.management import signup

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def LoginUser_FunctionView(request):
    return render(request, 'auth/login.html')

def SignupUser_FunctionView(request):
    if request.method == "POST":

        # Verify Signup User Detils, To Login in Our System
        user_category = request.POST.get('User_Category')
        if user_category == 'society_member':
            signup.SocietyUser(request=request) # Society User

        elif user_category == 'non_society_member':
            signup.NonSocietyUser(request=request, detail=user_category) # Non Society User
        
        else:
            signup.NonSocietyUser(request=request, detail='other')  # Other Login If SomeCase
        
        request.session['error'] = "Oops! We couldn't complete your signup. Please try again in a while."  # Session me save
        return redirect('server:error') # Not Match In Some Case

    return render(request, 'auth/signup.html')

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def DashBoardUser_FunctionView(request):
    return render(request, 'log/dash.html')

def VisitorUser_FunctionView(request):
    return render(request, 'log/visitor.html')

def EventUser_FunctionView(request):
    return render(request, 'log/event.html')

def NotifyUser_FunctionView(request):
    return render(request, 'log/notify.html')

def MonthlyBillUser_FunctionView(request):
    return render(request, 'log/monthly_bill.html')

def ServiceRequestUser_FunctionView(request):
    return render(request, 'log/service.html')

def BuildingManage_FunctionView(request):
    return render(request, 'home/build.html')

def BuildingDetail_FunctionView(request):
    return render(request, 'home/details.html')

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
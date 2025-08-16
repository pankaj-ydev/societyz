from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from server.models import SocietyProile, Notification, Visitor
from server.management import signup
from django.contrib import messages
from server.management.fun import get_user_access

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def LoginUser_FunctionView(request):
    if request.method == "POST":
        mobile_no = request.POST.get('mobile_no')
        password = request.POST.get('password')

        # Step 1: User authenticate
        user = authenticate(request, username=mobile_no, password=password)
        if user is None:
            messages.error(request, "❌ Invalid mobile number or password.")
            return render(request, 'auth/login.html')

        try:
            # Step 2: SocietyProile data fetch
            profile = SocietyProile.objects.get(UserLink=user)
        except SocietyProile.DoesNotExist:
            messages.error(request, "❌ Your profile was not found in our records.")
            return render(request, 'auth/login.html')

        # Step 3: Approval & Status check
        if profile.status != 'allowed':
            messages.error(request, "🚫 Your account status is not 'allowed'. Please contact the society admin for assistance.")
            return render(request, 'auth/login.html')

        if profile.Approval != 'accepted':
            if profile.Approval == 'pending':
                messages.warning(request, "⌛ Your signup request is still pending. You will receive an email once it gets approved.")
            else:
                messages.error(request, "❌ Your signup request has been rejected.")
            return render(request, 'auth/login.html')

        # Step 4: Login allow
        login(request, user)
        return redirect('server:dash')  # Replace with your home/dashboard page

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

        # Verify Signup User Detils, To Login in Our System
        user_category = request.POST.get('User_Category')
        if user_category == 'society_member':
            return signup.SocietyUser(request=request, user=user) # Society User

        elif user_category == 'non_society_member':
            return signup.NonSocietyUser(request=request, detail=user_category, user=user) # Non Society User
        
        else:
            return signup.NonSocietyUser(request=request, detail='other', user=user)  # Other Login If SomeCase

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

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def DashBoardUser_FunctionView(request):
    latest_three = Notification.get_last_three()

    ProfileData = get_user_access(UData=request.user)
    Visitor_data = Visitor.objects.filter(visitor_name__Room_no=ProfileData.Room_no)[:3]
    
    return render(request, 'log/dash.html', {
        "latest_three" : latest_three,
        "Visitor_data" : Visitor_data
    })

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
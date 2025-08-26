from django.shortcuts import render, redirect, HttpResponse, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from server.models import SocietyProfile, Notification, Visitor, MaintenanceBill
from server.management import signup
from django.contrib import messages
from server.management.fun import get_user_access
from datetime import datetime
from django.contrib.auth import logout
from django.db.models import Q
from server.models import RoomListing
from django.utils.timezone import now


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
            # Step 2: SocietyProfile data fetch
            profile = SocietyProfile.objects.get(UserLink=user)
        except SocietyProfile.DoesNotExist:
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

def logout_confirm(request):
    if request.method == "POST":
        logout(request)
        return redirect("server:home")
    return render(request, "auth/logout_confirm.html")

def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def DashBoardUser_FunctionView(request):
    # List 3 Notifcation
    latest_three = Notification.get_last_three()

    # get user and filter in visitor
    ProfileData = get_user_access(UData=request.user)
    userName = ProfileData.UserLink.get_full_name
    Visitor_data = Visitor.objects.filter(visitor_name__Room_no__iexact=ProfileData.Room_no.title().strip(), visitor_name=ProfileData)

    # count total visitor today
    visitor_today = sum(Visitor_data.today())
    total_price = 0

    # Get the bill price
    bill_details = MaintenanceBill.objects.all()
    if bill_details:
        total_price = sum([int(i.price) for i in bill_details])

    # next month finding
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    current_month_index = datetime.now().month - 1  # 0-based index
    next_month = months[(current_month_index + 1) % 12]
    
    return render(request, 'log/dash.html', {
        "latest_three" : latest_three,
        "Visitor_data" : Visitor_data,
        "userName" : userName,
        "visitor_today" : visitor_today,
        "total_price" : total_price,
        "next_month" : next_month
    })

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

def EventUser_FunctionView(request):
    return render(request, 'log/event.html')

def NotifyUser_FunctionView(request):

    # get all the records for notifications
    Notify = Notification.objects.all()
    
    return render(request, 'log/notify.html', {
        "Notify" : Notify
    })

def MonthlyBillUser_FunctionView(request):
    
    return render(request, 'log/monthly_bill.html')

def ServiceRequestUser_FunctionView(request):
    return render(request, 'log/service.html')

def _build_grid(prefix: str, start: int, end: int):
    """
    Create a full grid for a building prefix (A/B/C).
    If a room exists in DB -> use its status.
    If missing -> treat as 'off' (inactive).
    """
    qs = RoomListing.objects.filter(room_no__startswith=f"{prefix}-").values("room_no", "status")
    status_map = {row["room_no"]: row["status"] for row in qs}

    grid = []
    for num in range(start, end + 1):
        room_code = f"{prefix}-{num}"
        status = status_map.get(room_code, "off")  # default OFF if not present
        grid.append({"code": room_code, "status": status})
    return grid

def BuildingManage_FunctionView(request):
    context = {
        "rooms_a": _build_grid("A", 101, 150),
        "rooms_b": _build_grid("B", 201, 250),
        "rooms_c": _build_grid("C", 301, 350),
    }
    return render(request, "home/build.html", context)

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
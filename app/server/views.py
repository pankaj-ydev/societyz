from django.shortcuts import render, redirect, HttpResponse, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from server.models import SocietyProfile, Notification, Visitor, MaintenanceBill, EventLog, UserBill, UserBillPayment, BillPayment, ServiceRequest
from server.management import signup, build, dash
from django.contrib import messages
from server.management.fun import get_user_access
from datetime import datetime
from django.contrib.auth import logout
from django.db.models import Q
from server.models import RoomListing
from django.utils.timezone import now
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F
from datetime import date
import calendar
from django.utils import timezone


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


@login_required
def DashBoardUser_FunctionView(request):
    ProfileData = get_user_access(UData=request.user)
    userName = ProfileData.UserLink.get_full_name()

    # Visitors
    Visitor_data = Visitor.objects.filter(
        visitor_name__Room_no__iexact=ProfileData.Room_no.title().strip(),
        visitor_name=ProfileData
    )
    visitor_today = sum(Visitor_data.today())

    # # Get pending totals
    # pending_totals = dash.get_pending_total_for_user(request.user)

    # # Next month
    # today = now().date()
    # months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
    #           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    # next_month = months[today.month % 12]

    user = request.user
    total_due = (BillPayment.objects.filter(bill__user=user, status="pending").aggregate(total=Sum("amount_paid"))["total"] or 0)
    not_paid = (UserBillPayment.objects.filter(bill__user=user, is_paid=False).aggregate(total=Sum("amount_paid"))["total"] or 0)

    return render(request, 'log/dash.html', {
        "latest_three": Notification.get_last_three(),
        "Visitor_data": Visitor_data,
        "userName": userName,
        "visitor_today": visitor_today,
        "total_pending": total_due + not_paid,
    })

@login_required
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

@login_required
def EventUser_FunctionView(request):
    today = now().date()
    two_weeks_later = today + timedelta(weeks=2)

    if request.method == "POST":
        filter_type = request.POST.get("filter_type", "all")
        # Session me save karo
        request.session["event_filter"] = filter_type
        return redirect(request.path)  # clean redirect (no params)

    # GET request ke liye session se filter uthao
    filter_type = request.session.get("event_filter", "all")

    # Events filter logic
    if filter_type == "past":
        events = EventLog.objects.filter(date__lt=today)
    elif filter_type == "current":
        events = EventLog.objects.filter(date__gte=today, date__lte=two_weeks_later)
    elif filter_type == "future":
        events = EventLog.objects.filter(date__gt=two_weeks_later)
    else:  # all
        events = EventLog.objects.all()

    context = {
        "events": events,
        "active_filter": filter_type,
    }
    return render(request, 'log/event.html', context)

@login_required
def NotifyUser_FunctionView(request):
    Notify = reversed(Notification.objects.all())
    return render(request, 'log/notify.html', {
        "Notify" : Notify
    })

@login_required
def MonthlyBillUser_FunctionView(request):
    user = request.user

    # Maintenance Bills
    maintenance_bills = MaintenanceBill.objects.all().order_by("created_at")

    # ✅ Group by month/year from UserBill (base bill table)
    raw_bills = (
        UserBill.objects.filter(user=user)
        .values("start_date__year", "start_date__month")
        .annotate(total_amount=Sum("amount"))
        .order_by("-start_date__year", "-start_date__month")
    )

    user_bills = []

    for bill_group in raw_bills:
        year = bill_group["start_date__year"]
        month_num = bill_group["start_date__month"]
        month_name = calendar.month_name[month_num]

        # ✅ Get UserBillPayment for this month/year
        detailed_bills = (
            UserBillPayment.objects.filter(bill__user=user, year=year, month=month_num)
            .select_related("bill")
        )

        # Default month status
        month_status = "paid"

        for dbill in detailed_bills:
            latest_payment = (
                UserBillPayment.objects.filter(bill=dbill.bill, year=year, month=month_num)
                .order_by("-updated_at")
                .first()
            )
            dbill.latest_payment_date = latest_payment.updated_at if latest_payment else None

            if not dbill.is_paid:
                if dbill.bill.status.lower() == "overdue":
                    month_status = "overdue"
                else:
                    month_status = "pending"

        user_bills.append({
            "month": month_name,
            "year": year,
            "total_amount": bill_group["total_amount"] or 0,
            "status": month_status,
            "details": detailed_bills,
            "id": f"{year}{month_num}"
        })

    # Totals
    total_due = (
        UserBillPayment.objects.filter(bill__user=user, is_paid=False)
        .aggregate(total=Sum("amount_paid"))["total"] or 0
    )
    not_paid = (
        BillPayment.objects.filter(bill__user=user, status="pending")
        .aggregate(total=Sum("amount_paid"))["total"] or 0
    )
    paid_this_year = (
        UserBillPayment.objects.filter(bill__user=user, is_paid=True, year=date.today().year)
        .aggregate(total=Sum("amount_paid"))["total"] or 0
    )

    context = {
        "maintenance_bills": maintenance_bills,
        "user_bills": user_bills,
        "total_due": total_due + not_paid,
        "paid_this_year": paid_this_year,
    }

    return render(request, "log/monthly_bill.html", context)

@login_required
def ServiceRequestUser_FunctionView(request):
    # --- Agar POST request aayi hai (user ne koi service select kiya hai) ---
    if request.method == "POST":
        service_type = request.POST.get("service_type")
        if service_type:
            # session me save kar dete hain
            request.session["selected_service"] = service_type
            return redirect("server:request_service") 

    # --- Service Requests (latest first) ---
    service_requests = ServiceRequest.objects.all().order_by("-created_at")

    # --- Stats count ---
    stats = {
        "pending": ServiceRequest.objects.filter(status="pending").count(),
        "progress": ServiceRequest.objects.filter(status="progress").count(),
        "completed": ServiceRequest.objects.filter(status="completed").count(),
    }

    # --- Available services list (template loop ke liye) ---
    services = [
        {"key": "electrician", "label": "Electrician", "icon": "⚡️"},
        {"key": "plumber", "label": "Plumber", "icon": "🔧"},
        {"key": "ac", "label": "AC Repair", "icon": "❄️"},
        {"key": "painter", "label": "Painter", "icon": "🎨"},
        {"key": "cleaning", "label": "Cleaning", "icon": "🧹"},
        {"key": "carpenter", "label": "Carpenter", "icon": "🔨"},
    ]

    context = {
        "service_requests": service_requests,
        "stats": stats,
        "services": services,
    }
    return render(request, "log/service.html", context)

@login_required
def request_service(request):
    category = request.session.get("selected_service", None)

    if request.method == "POST" and category:
        try:
            user_profile = SocietyProfile.objects.get(UserLink=request.user)
        except SocietyProfile.DoesNotExist:
            messages.error(request, "User profile not found.")
            return redirect("server:service")

        # date nikalna
        date_str = request.POST.get("on_date")
        if date_str:
            on_date = datetime.strptime(date_str, "%Y-%m-%d").date()  # form se aa rahi YYYY-MM-DD
        else:
            on_date = timezone.now().date()  # current date

        service_request = ServiceRequest.objects.create(
            users=user_profile,
            category=request.POST.get("category"),
            on_date=on_date,
            description=request.POST.get("description"),
            status="pending",
        )
        return redirect("server:service")

    return render(request, "pages/book_service.html", {"category": category})

@login_required
def BuildingManage_FunctionView(request):
    context = {
        "rooms_a": build._build_grid("A", 101, 150),
        "rooms_b": build._build_grid("B", 201, 250),
        "rooms_c": build._build_grid("C", 301, 350),
    }
    return render(request, "home/build.html", context)

@login_required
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


# Email Verify Test
# ------------------------------------------------------------------------------------------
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
from django.shortcuts import render

# Create your views here.
def SocietyZ_FunctionView(request):
    return render(request, 'home/main.html')


def ContactUser_FunctionView(request):
    return render(request, 'home/contact.html')

def LoginUser_FunctionView(request):
    return render(request, 'auth/login.html')

def SignupUser_FunctionView(request):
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
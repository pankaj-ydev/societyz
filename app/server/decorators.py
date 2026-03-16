from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_only(view_func):
    @wraps(view_func)
    def wrapper_func(request, *args, **kwargs):
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, "🚫 Access Denied: Admins only.")
            return redirect('server:home')
    return wrapper_func

def society_user_only(view_func):
    @wraps(view_func)
    def wrapper_func(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_staff or request.user.is_superuser:
                messages.error(request, "🚫 Access Denied: You are logged in as an Admin.")
                return redirect('server:admin_dashboard')
            return view_func(request, *args, **kwargs)
        else:
            return redirect('server:login')
    return wrapper_func

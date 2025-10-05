from django.shortcuts import render, get_object_or_404, redirect, HttpResponse
from server.models import SocietyProfile, RoomListing
from django.contrib import messages
from dev.Script.manage import room_create
from django.http import JsonResponse
from datetime import date
from django.utils import timezone

# Create your views here.
def room_create_management_only(request):
    """Management form for room create."""
    societies = SocietyProfile.objects.all()   # dropdown ke liye

    if request.method == "POST":
        raw_room_no = request.POST.get("room_no")
        normalized_room_no, error_msg = room_create.normalize_room_no(raw_room_no)

        if error_msg:
            messages.warning(request, error_msg)
            return redirect("management:listing_create")

        # ✅ Ab normalized room no ko pass karo
        return room_create.room_create_fun(request=request, room=normalized_room_no)

    return render(request, "management/forms/room.html", {"societies": societies})

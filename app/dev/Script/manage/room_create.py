from django.shortcuts import get_object_or_404, redirect
from server.models import SocietyProfile, RoomListing, MaintenanceBill
from django.contrib import messages

def normalize_room_no(raw_room_no: str):
    """Room number ko validate & normalize karo (A-101 to C-350 tak)."""
    if not raw_room_no:
        return None, "⚠️ Room Number is required!"

    room_no = raw_room_no.strip().upper()   # Uppercase aur trim spaces

    try:
        prefix, num_str = room_no.split("-")
    except ValueError:
        return None, "❌ Invalid format! Use A-101 to A-150, B-201 to B-250, C-301 to C-350"

    if prefix not in ["A", "B", "C"]:
        return None, f"❌ Invalid block '{prefix}'. Only A, B, or C allowed."

    if not num_str.isdigit():
        return None, f"❌ Invalid number '{num_str}'. Must be digits only."

    num = int(num_str)

    # Validation according to block
    if prefix == "A" and not (101 <= num <= 150):
        return None, f"❌ Block A rooms must be between 101–150. You entered {num}."
    if prefix == "B" and not (201 <= num <= 250):
        return None, f"❌ Block B rooms must be between 201–250. You entered {num}."
    if prefix == "C" and not (301 <= num <= 350):
        return None, f"❌ Block C rooms must be between 301–350. You entered {num}."

    # ✅ If everything valid, return normalized room no
    return f"{prefix}-{num}", None

def BedRoom_Check(request):
    bedrooms = request.POST.get("bedrooms")
    if bedrooms[0].isdigit():
        print('Yes')
        return f'{bedrooms[0]} BHK'
    else:
        return '1 BHK'

def room_create_fun(request, room):
    """Room listing create karne ka logic (management only)."""
    try:
        if not room:
            messages.warning(request, "⚠️ Enter Proper Room Number to proceed.")
            return redirect("management:listing_create")
            
        room_no = room
        # 🔍 Check duplicate
        if RoomListing.objects.filter(room_no=room_no).exists():
            messages.warning(request, f"❌ Room {room_no} already exists in database!")
            return redirect("management:listing_create")
        
        building = request.POST.get("building")
        status = request.POST.get("status")
        rent_price = request.POST.get("rent_price") or None
        sale_price = request.POST.get("sale_price") or None
        area_sqft = request.POST.get("area_sqft") or 0
        bedrooms = BedRoom_Check(request=request)
        description = request.POST.get("description")
        preferred_tenant = request.POST.get("preferred_tenant")
        available_from = request.POST.get("available_from") or None
        facing = request.POST.get("facing")
        floor = request.POST.get("floor") or None
        society_id = request.POST.get("society")

        # ✅ Society check
        if not society_id:
            messages.warning(request, "⚠️ Society must be selected.")
            return redirect("management:listing_create")

        society = get_object_or_404(SocietyProfile, id=society_id)

        # ✅ Save
        listing = RoomListing.objects.create(
            building=building,
            room_no=room_no,
            status=status,
            rent_price=rent_price,
            sale_price=sale_price,
            area_sqft=area_sqft,
            bedrooms=bedrooms,
            description=description,
            preferred_tenant=preferred_tenant,
            available_from=available_from,
            facing=facing,
            floor=floor if floor else None,
            society=society
        )

        messages.success(request, f"🎉 Room {listing.room_no} ({listing.status}) created successfully!")
        return redirect("management:listing_create")

    except Exception as e:
        messages.error(request, f"⚠️ Error while creating listing: {str(e)}")
        return redirect("management:listing_create")

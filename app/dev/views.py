from django.shortcuts import render, get_object_or_404, redirect, HttpResponse
from server.models import SocietyProfile, RoomListing, MaintenanceBill, UserBill, UserBillPayment, BillPayment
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

def generate_monthly_bills_page(request):
    today = date.today()
    context = {
        "date": today.strftime("%Y-%m-%d"),
        "userbill_payments_created": 0,
        "maintenance_payments_created": 0,
        "skipped_userbill": 0,
        "skipped_maintenance": 0,
        "expired_userbill": 0,
        "expired_maintenance": 0,
    }

    # ✅ Sirf 5th ko chale
    if today.day != 5:
        context["error"] = "Aaj 5 tareek nahi hai, bills generate nahi hue."
        return render(request, "management/other/bills_status.html", context)

    # 🔹 1) UserBill → UserBillPayment
    for ubill in UserBill.objects.all():
        # Agar end_date set hai aur expire ho gaya
        if ubill.end_date and today > ubill.end_date:
            context["expired_userbill"] += 1
            continue

        # Check agar is month ka payment already bana hai
        already_exists = UserBillPayment.objects.filter(
            bill=ubill,
            month=today.month,
            year=today.year
        ).exists()

        if not already_exists:
            UserBillPayment.objects.create(
                bill=ubill,
                amount_paid=ubill.amount,   # ✅ UserBill ka amount use karo
                payment_method="UPI",
                is_paid=False,
                payment_date=None
            )
            context["userbill_payments_created"] += 1
        else:
            context["skipped_userbill"] += 1

    # 🔹 2) MaintenanceBill → BillPayment
    for mbill in MaintenanceBill.objects.all():
        if mbill.duration_type == "some_days" and mbill.last_date and today > mbill.last_date:
            context["expired_maintenance"] += 1
            continue

        already_exists = BillPayment.objects.filter(
            bill=mbill,
            payment_date__year=today.year,
            payment_date__month=today.month
        ).exists()

        if not already_exists:
            BillPayment.objects.create(
                bill=mbill,
                amount_paid=mbill.price,   # ✅ MaintenanceBill ka price
                payment_date=timezone.now().date(),
                payment_method="UPI",
                status="pending"
            )
            context["maintenance_payments_created"] += 1
        else:
            context["skipped_maintenance"] += 1

    return render(request, "management/other/bills_status.html", context)

def fix_wrong_prices(request):
    updated_userbill = 0
    updated_maintenance = 0

    # 🔹 1) Fix UserBillPayment
    for payment in UserBillPayment.objects.all():
        correct_amount = payment.bill.amount  # UserBill ka amount
        if payment.amount_paid != correct_amount:
            payment.amount_paid = correct_amount
            payment.save(update_fields=["amount_paid"])
            updated_userbill += 1

    # 🔹 2) Fix BillPayment
    for payment in BillPayment.objects.all():
        correct_amount = payment.bill.price  # MaintenanceBill ka price
        if payment.amount_paid != correct_amount:
            payment.amount_paid = correct_amount
            payment.save(update_fields=["amount_paid"])
            updated_maintenance += 1

    context = {
        "updated_userbill": updated_userbill,
        "updated_maintenance": updated_maintenance,
    }
    return render(request, "management/other/fix_price_status.html", context)
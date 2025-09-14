from server.models import BillPayment, UserBillPayment
from django.utils.timezone import now
from django.db.models import Sum, F

def get_pending_total_for_user(user):
    """
    Returns the total pending amount for the given user for the current month.
    Includes:
      1) Maintenance bills (BillPayment)
      2) User bills (UserBillPayment)
    """
    # Current month/year
    today = now().date()
    current_month = today.month
    current_year = today.year

    # ------------------ Maintenance pending (BillPayment) ------------------
    # Filter by user, current month/year, and status pending
    maintenance_pending = BillPayment.objects.filter(
        user_info__UserLink=user,      # SocietyProfile → User
        payment_date__month=current_month,
        payment_date__year=current_year,
        status="pending"               # Only pending
    ).aggregate(
        total=Sum(F('bill__price') - F('amount_paid'))
    )['total'] or 0

    # ------------------ UserBill pending (UserBillPayment) ------------------
    userbill_pending = UserBillPayment.objects.filter(
        bill__user=user,
        month=current_month,
        year=current_year,
        is_paid=False                  # Only pending
    ).aggregate(
        total=Sum('bill__amount')
    )['total'] or 0

    # Total pending
    total_pending = maintenance_pending + userbill_pending

    return {
        "maintenance_pending": maintenance_pending,
        "userbill_pending": userbill_pending,
        "total_pending": total_pending
    }
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date
from bills.models import UserBill, UserBillPayment  # apne app name ke hisab se import karein

class Command(BaseCommand):
    help = "Auto-generate monthly UserBillPayment records"

    def handle(self, *args, **kwargs):
        today = date.today()
        current_month = today.month
        current_year = today.year

        bills = UserBill.objects.all()

        for bill in bills:
            # Agar end_date set hai aur current date uske baad hai, skip
            if bill.end_date and bill.end_date < today:
                continue

            # Check existing payment record for current month
            exists = UserBillPayment.objects.filter(
                bill=bill,
                month=current_month,
                year=current_year
            ).exists()

            if not exists:
                UserBillPayment.objects.create(
                    bill=bill,
                    month=current_month,
                    year=current_year,
                    amount_paid=0,
                    is_paid=False
                )
                self.stdout.write(self.style.SUCCESS(
                    f"Created bill for {bill.user.username} - {current_month}/{current_year}"
                ))

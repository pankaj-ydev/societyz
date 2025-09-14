from django.contrib import admin
from .models import (
    SocietyProfile, ReferralHistory, AdminUserProfileRequest, Visitor,
    Notification, MaintenanceBill, BillPayment, UserBill, UserBillPayment, RoomListing, EventLog
)


# ---------- Admin Classes ----------
@admin.register(SocietyProfile)
class SocietyProileAdmin(admin.ModelAdmin):
    list_display = ('UserLink', 'Room_no', 'status', 'User_Category', 'User_Society_Category', 'Approval', 'year')
    list_filter = ('status', 'User_Category', 'User_Society_Category', 'Approval', 'year')
    search_fields = ('UserLink__username', 'Room_no', 'Code')
    readonly_fields = ('created_datetime', 'updated_datetime', 'year')


@admin.register(ReferralHistory)
class ReferralHistoryAdmin(admin.ModelAdmin):
    list_display = ('referrer', 'referred_user', 'created_at')
    search_fields = ('referrer__UserLink__username', 'referred_user__UserLink__username')
    list_filter = ('created_at',)


@admin.register(AdminUserProfileRequest)
class AdminUserProfileRequestAdmin(admin.ModelAdmin):
    list_display = ('UserCode', 'U_Status', 'Recived', 'year', 'created_datetime')
    list_filter = ('U_Status', 'Recived', 'year')
    search_fields = ('UserCode',)
    readonly_fields = ('created_datetime', 'updated_datetime', 'year')


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ('visiting', 'visitor_name', 'purpose', 'status', 'entry_time', 'exit_time', 'year')
    list_filter = ('status', 'year', 'entry_time')
    search_fields = ('visiting', 'visitor_name__UserLink__username', 'visitor_name__Room_no')
    readonly_fields = ('created_datetime', 'updated_datetime', 'year')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'category_option', 'posted_by', 'icon_name', 'icon_color', 'year', 'time_ago_display')
    list_filter = ('category_option', 'year')
    search_fields = ('title', 'message', 'posted_by__UserLink__username')
    readonly_fields = ('created_datetime', 'updated_datetime', 'year')

    def time_ago_display(self, obj):
        return obj.time_ago()
    time_ago_display.short_description = "Time Ago"


# --------- Maintenance Bill Admin ---------
@admin.register(MaintenanceBill)
class MaintenanceBillAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'price', 'duration_type', 'last_date', 'year_created')
    list_filter = ('duration_type', 'created_at')
    search_fields = ('title', 'user__username')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(BillPayment)
class BillPaymentAdmin(admin.ModelAdmin):
    list_display = ('bill', 'amount_paid', 'payment_date', 'payment_method', 'created_at')
    list_filter = ('payment_method', 'payment_date')
    search_fields = ('bill__user__username',)
    readonly_fields = ('created_at', 'updated_at')


# --------- User Bill Admin ---------
@admin.register(UserBill)
class UserBillAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'start_date', 'end_date', 'status', 'year')
    list_filter = ('status', 'year', 'start_date')
    search_fields = ('user__username',)
    readonly_fields = ('created_datetime', 'updated_datetime', 'year')

@admin.register(UserBillPayment)
class UserBillPaymentAdmin(admin.ModelAdmin):
    # Agar bill_title UserBillPayment me directly nahi hai, method bana ke call karte hain
    list_display = ('bill_title', 'month', 'amount_paid', 'is_paid', 'payment_method')
    list_filter = ('is_paid', 'payment_method', 'month', 'amount_paid')  # Filter sidebar
    search_fields = ('bill__user__username', 'bill__title')  # Search by user & bill title
    readonly_fields = ('month', 'created_at', 'updated_at')
    # list_per_page = 20  # Pagination: 20 records per page

    # Method to show bill title
    def bill_title(self, obj):
        return obj.bill.title  # assuming ForeignKey 'bill' has 'title' field
    bill_title.short_description = 'Bill Title'

    # Optional: Add ordering by amount_paid or month
    ordering = ('-month',)  # latest month first

@admin.register(RoomListing)
class RoomListingAdmin(admin.ModelAdmin):
    list_display = ("room_no", "status", "rent_price", "sale_price", "area_sqft", "bedrooms", "facing", "society", "updated_at",)
    list_filter = ("status", "building", "bedrooms", "facing", "society", "available_from", "created_at",)
    search_fields = ("room_no", "building", "bedrooms", "society__UserLink__username", "society__Code", "description",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
    list_per_page = 25

@admin.register(EventLog)
class EventLogAdmin(admin.ModelAdmin):
    list_display = ("title", "date", "start_time", "end_time", "location", "is_mandatory")
    list_filter = ("is_mandatory", "date", "location")
    search_fields = ("title", "description", "location")
    ordering = ("-date", "start_time")
    list_editable = ("is_mandatory",)

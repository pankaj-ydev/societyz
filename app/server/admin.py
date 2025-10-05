from django.contrib import admin
from .models import (
    SocietyProfile, ReferralHistory, AdminUserProfileRequest, Visitor,
    Notification, RoomListing, EventLog, ServiceRequest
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

@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ('users', 'service', 'category', 'status', 'on_date',)
    
    list_filter = ('category', 'status',)
    
    search_fields = ('users__name','service__name',)
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta
from django.utils.timesince import timesince
from datetime import date


class SocietyProfile(models.Model):

    # User Basic Details
    UserLink = models.ForeignKey(User, on_delete=models.CASCADE)

    Code = models.CharField(max_length=500, default='SOCIETYZ-6364')
    Password = models.CharField(max_length=200, default='Password_default')
    Main_Address = models.CharField(max_length=3000, default='Holiday Inn Mumbai International Airport by IHG, Sakinaka, Junction, Andheri - Kurla Rd, Safed Pul, Andheri East, Mumbai, Maharashtra 400072')
    User_Address = models.CharField(max_length=3000, default='Same_as')
    Room_no = models.CharField(max_length=6, default='A-000')
    Total_Member = models.IntegerField(default=1)
    member_count = models.IntegerField(default=1)
    
    # Add User Profile
    UserProfileImage = models.ImageField(upload_to='UserProfile/main/', default='UserProfile/def/demo.png')

    # get user account status
    setStatus = [('allowed', 'allowed'), ('not_allowed', 'not_allowed'), ('other', 'other')]
    status = models.CharField(max_length=14, choices=setStatus, default='not_allowed')

    # get user details of login management
    setUserCategory = [
        ('resident', 'resident'),
        ('non_resident', 'non_resident'),
        ('other', 'other'),
        ('management', 'management'),
        ('electrician', 'electrician'),
        ('plumber', 'plumber'),
        ('ac', 'ac'),
        ('painter', 'painter'),
        ('cleaning', 'cleaning'),
        ('carpenter', 'carpenter'),
        ('security', 'security'),
    ]

    User_Category = models.CharField(max_length=20, choices=setUserCategory, default='other')

    # get user status role in society
    setUserSocietyCategory = [('admin', 'admin'), ('head', 'head'), ('society_user', 'society_user'), ('non_society_user', 'non_society_user')]
    User_Society_Category = models.CharField(max_length=30, choices=setUserSocietyCategory, default='non_society_user')

    # get user approval reject or not, while signup
    setApproval = [('accepted', 'accepted'), ('rejected', 'rejected'), ('pending', 'pending')]
    Approval = models.CharField(max_length=15, choices=setApproval, default='pending')

    # add user Code
    Who_Accepted = models.CharField(max_length=500, default='No_User')

    created_datetime = models.DateTimeField(auto_now_add=True)  # Banane ka date & time
    updated_datetime = models.DateTimeField(auto_now=True)      # Last update ka date & time
    year = models.PositiveIntegerField(default=datetime.now().year)  # ✅ Fixed

    def save(self, *args, **kwargs):
        self.year = datetime.now().year  # ✅ Fixed
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Mobile No : {self.UserLink.username}"


class ReferralHistory(models.Model):
    referrer = models.ForeignKey(
        SocietyProfile,
        on_delete=models.SET_NULL,
        null=True,
        related_name='referrals_made'
    )
    referred_user = models.ForeignKey(
        SocietyProfile,
        on_delete=models.CASCADE,
        related_name='referred_entry'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.referrer} referred {self.referred_user}"


class AdminUserProfileRequest(models.Model):

    # check user request status by admin
    setU_Status = [('check', 'check'), ('not_check', 'not_check'), ('other', 'other')]
    U_Status = models.CharField(max_length=15, default='not_check', choices=setU_Status)

    # recived by whom
    setRecived = [('admin', 'admin'), ('non_admin', 'non_admin')]
    Recived = models.CharField(max_length=12, default='admin', choices=setRecived)

    UserCode = models.CharField(max_length=100, default='no_code')
    created_datetime = models.DateTimeField(auto_now_add=True)  # Banane ka date & time
    updated_datetime = models.DateTimeField(auto_now=True)      # Last update ka date & time
    year = models.PositiveIntegerField(default=datetime.now().year)  # ✅ Fixed

    def save(self, *args, **kwargs):
        self.year = datetime.now().year  # ✅ Fixed
        super().save(*args, **kwargs)


# Visitor More Inherit For Filter, after filter
class VisitorQuerySet(models.QuerySet):
    def today(self):
        today = timezone.now().date()
        return self.filter(created_datetime__date=today)

    def last_week(self):
        seven_days_ago = timezone.now() - timedelta(days=7)
        return self.filter(created_datetime__gte=seven_days_ago)

    def last_month(self):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        return self.filter(created_datetime__gte=thirty_days_ago)

class Visitor(models.Model):
    # Link to Society Profile (visitor is visiting this user)
    visitor_name = models.ForeignKey(SocietyProfile, on_delete=models.CASCADE, related_name='visitors')
    adding_user = models.CharField(max_length=500, default='SOCIETYZ-None-101')

    visiting = models.CharField(max_length=255, default='None')  # Name of person being visited
    purpose = models.TextField(max_length=500, default='No purpose specified')

    entry_time = models.DateTimeField(auto_now_add=True)  # Entry time of visitor
    exit_time = models.DateTimeField(null=True, blank=True)  # Exit time (can be empty initially)

    # Status choices
    STATUS_CHOICES = [('inside', 'inside'), ('exited', 'exited'), ('other', 'other')]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='inside')

    # Date fields
    created_datetime = models.DateTimeField(auto_now_add=True)  # Record creation
    updated_datetime = models.DateTimeField(auto_now=True)      # Last update
    year = models.PositiveIntegerField(default=datetime.now().year)  # ✅ Fixed

    objects = VisitorQuerySet.as_manager()

    def save(self, *args, **kwargs):
        self.year = datetime.now().year  # ✅ Fixed
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Visitor {self.visiting} ({self.status})"
    
    # Sirf Entry time format
    def get_entry_time(self):
        if self.entry_time:
            return self.entry_time.strftime("%I:%M %p")  # e.g. 03:42 PM
        return ""

    # Sirf Exit time format
    def get_exit_time(self):
        if self.exit_time:
            return self.exit_time.strftime("%I:%M %p")  # e.g. 07:15 AM
        return ""

    # 🔹 Method to get room number from SocietyProfile
    def get_room_no(self):
        return self.visitor_name.Room_no.title()
        

    @classmethod
    def today(cls):
        today = timezone.now().date()
        return cls.objects.filter(created_datetime__date=today)

    @classmethod
    def last_week(cls):
        seven_days_ago = timezone.now() - timedelta(days=7)
        return cls.objects.filter(created_datetime__gte=seven_days_ago)

    @classmethod
    def last_month(cls):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        return cls.objects.filter(created_datetime__gte=thirty_days_ago)



class Notification(models.Model):
    # Option types
    OPTION_CHOICES = [
        ("event", "Event"), ("maintenance", "Maintenance"), ("security", "Security"), ("parking", "Parking"), ("gallery", "Gallery"), ("water", "Water Supply"),
    ]

    # Icon options
    ICON_CHOICES = [
        ("calendar", "Calendar"), ("wrench", "Wrench"), ("shield", "Shield"), ("car", "Car"), ("image", "Image"), ("droplet", "Droplet"),
    ]

    # Color options
    COLOR_CHOICES = [
        ("#3b82f6", "Blue"), ("#f59e0b", "Orange"), ("#ef4444", "Red"), ("#10b981", "Green"), ("#6b7280", "Gray"),
    ]


    # Posted by (linked to SocietyProfile)
    posted_by = models.ForeignKey(SocietyProfile, on_delete=models.CASCADE, related_name="notifications")

    # Fields
    title = models.CharField(max_length=255, default="No Title")
    message = models.TextField(default="No message provided")

    created_datetime = models.DateTimeField(auto_now_add=True)
    updated_datetime = models.DateTimeField(auto_now=True)
    year = models.PositiveIntegerField(default=datetime.now().year)

    # Selected option
    category_option = models.CharField(max_length=50, choices=OPTION_CHOICES, default="event")

    # Auto UI fields
    icon_name = models.CharField(max_length=50, choices=ICON_CHOICES, default="calendar", blank=True)
    icon_color = models.CharField(max_length=20, choices=COLOR_CHOICES, default="#3b82f6", blank=True)

    # Valid until
    valid_until = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        self.year = datetime.now().year

        # Map option -> (icon, color)
        option_map = {
            "event": ("calendar", "#3b82f6"),
            "maintenance": ("wrench", "#f59e0b"),
            "security": ("shield", "#ef4444"),
            "parking": ("car", "#10b981"),
            "gallery": ("image", "#6b7280"),
            "water": ("droplet", "#f59e0b"),
        }

        if self.category_option in option_map:
            self.icon_name, self.icon_color = option_map[self.category_option]

        super().save(*args, **kwargs)

    @classmethod
    def get_last_three(cls):
        return cls.objects.order_by('-created_datetime')[:3]

    def time_ago(self):
        """Returns '2 hours ago', '3 days ago' etc."""
        return timesince(self.created_datetime) + " ago"
    
    def posted_by_role(self):
        """Return display name of User_Society_Category with custom labels"""
        role = self.posted_by.User_Society_Category

        if role == "society_user":
            return "Society Member"
        elif role == "non_society_user":
            return "Non-Society User"
        elif role == "admin":
            return "Admin"
        elif role == "head":
            return "Head"
        return role  # fallback agar koi aur value ho

    
    def formatted_date(self):
        """Returns date in YYYY-MM-DD format"""
        return self.created_datetime.strftime("%Y-%m-%d")

    def __str__(self):
        return f"{self.title} - {self.category_option}"
    


class MaintenanceBill(models.Model):
    DURATION_CHOICES = [
        ('lifetime', 'Lifetime'),
        ('some_days', 'Some Days'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="maintenance_bills")
    title = models.CharField(max_length=255, default="🏠 Maintenance")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=5500.00)
    description = models.TextField(default="Monthly Society Maintenance Charge")

    duration_type = models.CharField(max_length=20, choices=DURATION_CHOICES, default='lifetime')
    last_date = models.DateField(null=True, blank=True, help_text="Required if duration type is 'Some Days'")

    created_at = models.DateTimeField(auto_now_add=True)  # auto set on creation
    updated_at = models.DateTimeField(auto_now=True)      # auto set on update

    def save(self, *args, **kwargs):
        # Agar 'some_days' hai toh last_date required
        if self.duration_type == 'some_days' and not self.last_date:
            raise ValueError("Last date is required when duration type is 'Some Days'.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.user.username} ({self.price} ₹)"

    @property
    def year_created(self):
        return self.created_at.strftime("%Y")


class BillPayment(models.Model):
    bill = models.ForeignKey(MaintenanceBill, on_delete=models.CASCADE, related_name="payments_maintenance")
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_date = models.DateField(default=timezone.now)
    payment_method = models.CharField(max_length=50, default="Cash")  # or UPI, Bank Transfer etc.

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment of ₹{self.amount_paid} for {self.bill} on {self.payment_date}"


class UserBill(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bills_userBill")
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)  
    start_date = models.DateField(default=date.today)  # ✅ Default current date, manual override allowed
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    created_datetime = models.DateTimeField(auto_now_add=True)
    updated_datetime = models.DateTimeField(auto_now=True)
    year = models.PositiveIntegerField(default=datetime.now().year)

    def save(self, *args, **kwargs):
        self.year = datetime.now().year
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.amount} ({self.status})"


class UserBillPayment(models.Model):
    bill = models.ForeignKey(UserBill, on_delete=models.CASCADE, related_name="payments_userBill")
    month = models.PositiveSmallIntegerField(editable=False, default=date.today().month)  # 1=Jan, 2=Feb...
    year = models.PositiveIntegerField(editable=False, default=date.today().year)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_date = models.DateField(null=True, blank=True)
    payment_method = models.CharField(max_length=50, default="Cash")
    is_paid = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('bill', 'month', 'year')

    def save(self, *args, **kwargs):
        # Record banate waqt ka month/year set karein
        if not self.pk:  # Only on create
            today = date.today()
            self.month = today.month
            self.year = today.year
        super().save(*args, **kwargs)

    def __str__(self):
        status = "Paid" if self.is_paid else "Pending"
        return f"{self.bill.user.username} - {self.month}/{self.year} - {status}"

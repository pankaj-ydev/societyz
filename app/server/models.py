from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta
from django.utils.timesince import timesince


class SocietyProile(models.Model):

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
    setUserCategory = [('resident', 'resident'), ('non_resident', 'non_resident'), ('other', 'other')]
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
        SocietyProile,
        on_delete=models.SET_NULL,
        null=True,
        related_name='referrals_made'
    )
    referred_user = models.ForeignKey(
        SocietyProile,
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


class Visitor(models.Model):
    # Link to Society Profile (visitor is visiting this user)
    visitor_name = models.ForeignKey(SocietyProile, on_delete=models.CASCADE, related_name='visitors')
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

    def save(self, *args, **kwargs):
        self.year = datetime.now().year  # ✅ Fixed
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Visitor {self.visiting} ({self.status})"
    
    # 🔹 Method to get room number from SocietyProfile
    def get_room_no(self):
        return self.visitor_name.Room_no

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
    posted_by = models.ForeignKey(SocietyProile, on_delete=models.CASCADE, related_name="notifications")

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

    def time_ago(self):
        """Returns '2 hours ago', '3 days ago' etc."""
        return timesince(self.created_datetime) + " ago"
    
    def posted_by_role(self):
        """Returns the User_Society_Category of the poster"""
        return self.posted_by.User_Society_Category
    
    def formatted_date(self):
        """Returns date in YYYY-MM-DD format"""
        return self.created_datetime.strftime("%Y-%m-%d")

    def __str__(self):
        return f"{self.title} - {self.category_option}"
    


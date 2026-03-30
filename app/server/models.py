from django.utils.timezone import now
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta
from django.utils.timesince import timesince
from datetime import date
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class CustomUserManager(BaseUserManager):
    def create_user(self, mobile, fullname, email=None, password=None):
        if not mobile:
            raise ValueError("Mobile number is required")

        user = self.model(
            mobile=mobile,
            fullname=fullname,
            email=self.normalize_email(email) if email else None
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, mobile, fullname, email=None, password=None):
        user = self.create_user(
            mobile=mobile,
            fullname=fullname,
            email=email,
            password=password
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

# --------------- Custom User Model ----------------
class User(AbstractBaseUser, PermissionsMixin):
    mobile = models.CharField(max_length=15, unique=True)
    fullname = models.CharField(max_length=200)
    email = models.EmailField(unique=True, null=True, blank=True)

    # Django permissions flags
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    # Mobile will be used to login
    USERNAME_FIELD = 'mobile'
    REQUIRED_FIELDS = ['fullname', 'email']  # required when creating superuser

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.fullname} ({self.mobile})"

class AdminProfile(models.Model):

    UserLink = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='admin_profile'
    )

    AdminCode = models.CharField(max_length=100, unique=True)
    FullName = models.CharField(max_length=200)

    # Optional
    Mobile = models.CharField(max_length=15)
    Email = models.EmailField()

    # Admin Roles
    setAdminRole = [
        ('super_admin', 'Super Admin'),
        ('society_admin', 'Society Admin'),
        ('staff_admin', 'Staff Admin'),
    ]
    Role = models.CharField(max_length=20, choices=setAdminRole, default='society_admin')

    UserProfileImage = models.ImageField(upload_to='AdminProfile/main/', default='UserProfile/def/demo.png')

    is_active = models.BooleanField(default=True)

    created_datetime = models.DateTimeField(auto_now_add=True)
    updated_datetime = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Admin : {self.FullName}"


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

    # 🔹 Approval System Tracking
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_users')
    approved_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        self.year = datetime.now().year  # ✅ Fixed
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Mobile No : {self.UserLink.mobile}"



class AdminUserProfileRequest(models.Model):

    # check user request status by admin
    setU_Status = [('check', 'check'), ('not_check', 'not_check'), ('other', 'other')]
    U_Status = models.CharField(max_length=15, default='not_check', choices=setU_Status)

    # recived by whom (admin or specific user code)
    Recived = models.CharField(max_length=50, default='admin')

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
        return self.filter(entry_time__date=today)

    def last_week(self):
        seven_days_ago = timezone.now() - timedelta(days=7)
        return self.filter(entry_time__gte=seven_days_ago)

    def last_month(self):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        return self.filter(entry_time__gte=thirty_days_ago)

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
    
    # Sirf Entry time format (Timezone aware)
    def get_entry_time(self):
        if self.entry_time:
            return timezone.localtime(self.entry_time).strftime("%I:%M %p")  # e.g. 03:42 PM
        return ""

    # Sirf Exit time format (Timezone aware)
    def get_exit_time(self):
        if self.exit_time:
            return timezone.localtime(self.exit_time).strftime("%I:%M %p")  # e.g. 07:15 AM
        return ""

    # 🔹 Method to get room number from SocietyProfile
    def get_room_no(self):
        return self.visitor_name.Room_no.title()
        

    @classmethod
    def today(cls):
        today = timezone.now().date()
        return cls.objects.filter(entry_time__date=today)

    @classmethod
    def last_week(cls):
        seven_days_ago = timezone.now() - timedelta(days=7)
        return cls.objects.filter(entry_time__gte=seven_days_ago)

    @classmethod
    def last_month(cls):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        return cls.objects.filter(entry_time__gte=thirty_days_ago)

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

    # 🔹 Targeted Notification
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='personal_notifications')
    is_read = models.BooleanField(default=False)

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
    
class RoomListing(models.Model):
    STATUS_CHOICES = [
        ('rent', 'For Rent'),
        ('sold', 'Sold'),
        ('buy', 'Available to Buy'),
        ('other', 'Other/Reserved'),
        ('off', 'Inactive/Off'),
    ]

    building = models.CharField(max_length=50, default="Building A", blank=True)
    room_no = models.CharField(max_length=20, default="A-0000", blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='other')  # rent

    rent_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    sale_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    area_sqft = models.PositiveIntegerField(default=0)  # Example: 650 sqft
    bedrooms = models.CharField(max_length=50, default="1 BHK")
    description = models.TextField(blank=True, null=True)

    preferred_tenant = models.CharField(max_length=200, blank=True, null=True) # Family / Working professionals
    available_from = models.DateField(null=True, blank=True) # 2025-08-01
    facing = models.CharField(max_length=50, blank=True, null=True) # North
    floor = models.PositiveIntegerField(default=1) # 1

    # ✅ Link to society
    society = models.ForeignKey(SocietyProfile, on_delete=models.CASCADE, related_name="listings", null=True, blank=True)

    # ✅ Add direct contact info (Requested)
    owner_mobile = models.CharField(max_length=20, blank=True, null=True)
    owner_email = models.EmailField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Agar user ne floor explicitly nahi diya
        if not self.floor and self.room_no:
            self.floor = self.get_floor_from_room(self.room_no)
        super().save(*args, **kwargs)

    def get_floor_from_room(self, room_no: str) -> int:
        # Sirf digits nikalna (e.g., A-102 -> 102)
        numeric_part = int(''.join(filter(str.isdigit, room_no)))

        # Last 2 digit lena (kyunki 101 -> 1, 102 -> 2, etc.)
        room_suffix = numeric_part % 100  # e.g. 102 -> 2, 115 -> 15

        if room_suffix == 0:  # edge case, jaise 200
            room_suffix = 100

        # Floor calculate karna
        floor = (room_suffix - 1) // 5 + 1
        return floor

    def __str__(self):
        # Professional fallback handling for nullable relationships
        try:
            if self.society and self.society.UserLink:
                name = self.society.UserLink.fullname or "Unknown"
                mobile = self.society.UserLink.mobile or "No Mobile"
                return f"{self.room_no} - {name} ({mobile})"
            return f"{self.room_no} - {self.owner_email or 'No Owner'}"
        except Exception:
            return f"{self.room_no} - {self.id}"

    def get_parking_price(self, price: int | None = None) -> int:
        return price if (price is not None and price > 0) else 1200

class PropertyBuyRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('contacted', 'Contacted'),
        ('sold', 'Sold'),
        ('cancelled', 'Cancelled'),
    ]

    listing = models.ForeignKey(RoomListing, on_delete=models.CASCADE, related_name="buy_requests")
    buyer_name = models.CharField(max_length=255)
    mobile_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    visit_date_time = models.DateTimeField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.buyer_name} - {self.listing.room_no} ({self.status})"

# class RoomRequest(models.Model):
#     REQUEST_TYPE_CHOICES = [
#         ('rent', 'Request to Rent'),
#         ('visit', 'Request Visit'),
#         ('buy', 'Request to Buy'),
#     ]

#     REQUEST_STATUS_CHOICES = [
#         ('pending', 'Pending'),
#         ('approved', 'Approved'),
#         ('rejected', 'Rejected'),
#     ]

#     listing = models.ForeignKey(RoomListing, on_delete=models.CASCADE, related_name="requests")

#     request_type = models.CharField(max_length=10, choices=REQUEST_TYPE_CHOICES)
#     status = models.CharField(max_length=10, choices=REQUEST_STATUS_CHOICES, default='pending')

#     # 🔹 Extra Fields for Contact
#     mobile_number = models.CharField(max_length=15)  # Compulsory
#     email = models.EmailField(blank=True, null=True)  # Optional
#     desc = models.TextField(default='No Descriptions')

#     # 🔹 Location
#     current_location = models.CharField(max_length=255, blank=True, null=True)  
#     # Example: "Mumbai, Maharashtra" ya "Lat: 19.07, Lng: 72.87"

#     # 🔹 User login status
#     is_logged_in = models.BooleanField(default=True)  

#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.user.username} -> {self.listing.room_no} ({self.request_type})"

class EventLog(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    date = models.DateField() # "29 JUL"
    start_time = models.TimeField() # "6:00 PM - 8:00 PM"
    end_time = models.TimeField()
    location = models.CharField(max_length=200, blank=True, null=True) # "Community Hall"
    is_mandatory = models.BooleanField(default=False) # Mandatory / Optional

    created_at = models.DateTimeField(auto_now_add=True)  # When added
    updated_at = models.DateTimeField(auto_now=True)      # Last updated

    class Meta:
        ordering = ['date', 'start_time']

    def __str__(self):
        return f"{self.title} ({self.date})"
    
    def get_event_status(self):
        today = now().date()
        two_weeks_later = today + timedelta(weeks=2)

        if self.date < today:
            return "Past"
        elif today <= self.date <= two_weeks_later:
            return "Current"
        else:
            return "Future"

class ServiceRequest(models.Model):

    users = models.ForeignKey(SocietyProfile, on_delete=models.CASCADE, related_name="service_user")
    service = models.ForeignKey(SocietyProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="service_provider")
    
    # get service category
    # ⚡️ E, 🔧 P, ❄️ A, 🎨 Plum, 🧹 Cl, 🔨 Car
    setUserCategory = [
        ('security', 'security'),
        ('electrician', 'electrician'),
        ('plumber', 'plumber'),
        ('ac', 'ac'),
        ('painter', 'painter'),
        ('cleaning', 'cleaning'),
        ('carpenter', 'carpenter'),
    ]

    category = models.CharField(max_length=20, choices=setUserCategory, default='security')
    on_date = models.DateField(null=True, blank=True, help_text="Optional: Choose the date when you need the service")

    setStatus = [
        ("pending", "pending"),
        ("cancel", "cancel"),
        ("completed", "completed"),
        ("progress", "progress")
    ]
    status = models.CharField(max_length=20, choices=setStatus, default="pending")
    ServiceStar = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(0), MaxValueValidator(5)])
    description = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class ErrorLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    url = models.CharField(max_length=500)
    error_message = models.TextField()
    traceback = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class ContactEnquiry(models.Model):
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, null=True, blank=True)
    subject = models.CharField(max_length=500)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.subject}"

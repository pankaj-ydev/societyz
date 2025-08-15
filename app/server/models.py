from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta  # ✅ yahi style ke hisab se fix kiya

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

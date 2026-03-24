from django.shortcuts import render, redirect
from server.models import SocietyProfile, AdminUserProfileRequest, ReferralHistory, AdminProfile
from django.contrib import messages
from server.models import User
from django.contrib.auth import get_user_model

def UserSignup(request):
    mobile = request.POST.get('mobile')
    gmail = request.POST.get('email')
    full_name = request.POST.get('full_name')
    password1 = request.POST.get('password1')
    password2 = request.POST.get('password2')

    User = get_user_model()

    # Check if user already exists by mobile or email
    if User.objects.filter(mobile=mobile).exists() or (gmail and User.objects.filter(email=gmail).exists()):
        return 'exist'

    # Check passwords match
    if password1 != password2:
        return 'password'

    # Create user
    user = User.objects.create_user(
        mobile=mobile,
        fullname=full_name,
        email=gmail,
        password=password1
    )

    return user


def GenerateNewCode(prefix: str = "SOCIETYZ"):
    """
    Generate a new barcode for user.
    Prefix defaults to 'SOCIETYZ', but can be overridden.
    Example:
        GenerateNewCode() -> SOCIETYZ-6364
        GenerateNewCode("management") -> MANAGEMENT-6364
    """
    prefix = prefix.upper().strip()  # Ensure uppercase and no spaces

    last_record = SocietyProfile.objects.last()

    if last_record and last_record.Code:
        old_code = last_record.Code.strip()
        try:
            number_part = old_code.split('-')[1]
            new_number = int(number_part) + 1
        except (IndexError, ValueError):
            new_number = 6364  # fallback
    else:
        new_number = 6364

    return f"{prefix}-{new_number}"

def GenerateAdminCode():
    last = AdminProfile.objects.last()
    if last:
        try:
            number = int(last.AdminCode.split('-')[1]) + 1
        except:
            number = 1001
    else:
        number = 1001

    return f"ADMIN-{number}"

def AdminSignup(request):

    user = UserSignup(request)

    if user in ['exist', 'password']:
        return user

    # 🔐 Django Permissions
    user.is_staff = True
    user.is_superuser = True
    user.save()

    AdminProfile.objects.create(
        UserLink=user,
        AdminCode=GenerateAdminCode(),
        FullName=request.POST.get('full_name'),
        Mobile=request.POST.get('mobile'),
        Email=request.POST.get('email'),
        Role='super_admin'
    )

    return user

def SocietyUser(request, user):
    """
    Signup For The Society User Function Work Here,
    """
    code = GenerateNewCode()
    password = request.POST.get('password2')
    room_no = request.POST.get('Room_no')
    total_member = request.POST.get('Total_Member', 1)

    # Find the room head (first resident)
    room_head = SocietyProfile.objects.filter(Room_no=room_no, User_Category='resident').order_by('created_datetime').first()
    
    if room_head:
        # Check if room is already full
        current_members = SocietyProfile.objects.filter(Room_no=room_no).count()
        if current_members >= room_head.Total_Member:
            request.session['error'] = f"🚫 Registration failed! Room {room_no} has already reached its maximum limit of {room_head.Total_Member} members."
            return redirect('server:error')
        
        # Route request to room head
        AdminUserProfileRequest.objects.create(UserCode=code, Recived=room_head.Code)
        member_count = current_members + 1
    else:
        # First person in the room - send to Admin
        AdminUserProfileRequest.objects.create(UserCode=code, Recived='admin')
        member_count = 1

    # Save in model
    society_profile = SocietyProfile(
        UserLink=user,  # Current logged-in user
        Code=code,
        Password=password,
        Room_no=room_no,
        Total_Member=total_member,
        User_Category='resident',
        member_count=member_count
    )

    society_profile.save()

    if room_head:
        request.session['error'] = f"✅ Registration successful! Your request has been sent to the primary resident of room {room_no} ({room_head.UserLink.fullname}) for approval."
    else:
        request.session['error'] = f"✅ Registration successful! As the first member of room {room_no}, your request will be approved by the admin within 24 hours. Contact admin if delayed."

    return redirect('server:error')

def NonSocietyUser(request, detail, user):
    """
    Signup For The Non - Society User Function Work Here,
    """
    code = GenerateNewCode()
    catUser = 'other'
    main_address = request.POST.get('original_address')
    user_address = request.POST.get('edited_address')
    password = request.POST.get('password2')
    ref = request.POST.get('ref') 

    RefUser = SocietyProfile.objects.filter(Code=ref).first()

    if not RefUser:
        request.session['error'] = "Oops! You cannot access the system because you do not have a valid referral."
        return redirect('server:error')

    # Save in model
    if detail == 'non_society_member':
        catUser = 'non_resident'

    society_profile = SocietyProfile(
        UserLink=user,  # Current logged-in user
        Code=code,
        Password=password,
        Main_Address=main_address,
        User_Address=user_address,
        Room_no='A-900',
        User_Category=catUser,
    )
    
    society_profile.save()

    ReferralHistory.objects.create(
        referrer = RefUser,
        referred_user = society_profile
    )

    request.session['error'] = "Your signup is successful With Referral! Please wait for approval before logging in. You will receive an email once your account is activated."
    return redirect('server:error')

def ManagementSignup(request, user):
    """
    Management / Service User Signup Page
    """

    user_Category = request.POST.get('User_Category')
    User_Req_Cat = request.POST.get('service_type', None)
    catInData = ''

    if user_Category == 'management':
        catInData = user_Category
        code = GenerateNewCode(user_Category)
    elif user_Category == 'service' and User_Req_Cat:
        catInData = User_Req_Cat
        if User_Req_Cat == 'ac': 
            User_Req_Cat = 'acrepair'
        code = GenerateNewCode(User_Req_Cat)
    else:
        request.session['error'] = 'Oops! Something went wrong during signup. Please contact the management with these details.'
        return redirect('server:error')

    password = request.POST.get('password2')
    main_address = request.POST.get('original_address')
    user_address = request.POST.get('edited_address')

    AdminUserProfileRequest.objects.create(UserCode=code, Recived='admin')

    # Save in model
    society_profile = SocietyProfile(
        UserLink=user,  # Current logged-in user
        Code=code,
        Password=password,
        Main_Address=main_address,
        User_Address=user_address,
        User_Category=catInData,
    )
    society_profile.save()

    request.session['error'] = f"Your {user_Category.title()} signup is successful!. Please wait for approval before logging in. You will receive an email once your account is activated."
    return redirect('server:error')

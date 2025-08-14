from django.shortcuts import render, redirect
from server.models import SocietyProile

def GenerateNewCode():
    """
    Generate a new barcode for user here,
    """
    last_record = SocietyProile.objects.last()

    if last_record and last_record.Code:
        old_code = last_record.Code.strip()
        number_part = old_code.split('-')[1]  
        new_number = int(number_part) + 1
    else:
        new_number = 6364

    return f"SOCIETYZ-{new_number}"


def SocietyUser(request):
    """
    Signup For The Society User Function Work Here,
    """
    code = GenerateNewCode()
    password = request.POST.get('Password2')
    room_no = request.POST.get('Room_no')
    total_member = request.POST.get('Total_Member', 1)

    # Save in model
    society_profile = SocietyProile(
        UserLink=request.user,  # Current logged-in user
        Code=code,
        Password=password,
        Room_no=room_no,
        Total_Member=total_member,
        User_Category='resident',
    )

    society_profile.save()

    request.session['error'] = "Your signup is successful! Please wait for approval before logging in. You will receive an email once your account is activated."
    return redirect('server:error')


def NonSocietyUser(request, detail):
    """
    Signup For The Non - Society User Function Work Here,
    """
    code = GenerateNewCode()
    catUser = 'other'
    main_address = request.POST.get('Main_Address')
    user_address = request.POST.get('User_Address')
    password = request.POST.get('Password2')

    # Save in model
    if detail == 'non_society_member':
        catUser = 'non_resident'

    society_profile = SocietyProile(
        UserLink=request.user,  # Current logged-in user
        Code=code,
        Password=password,
        Main_Address=main_address,
        User_Address=user_address,
        Room_no='A-900',
        User_Category=catUser,
    )

    society_profile.save()

    request.session['error'] = "Your signup is successful With Referral! Please wait for approval before logging in. You will receive an email once your account is activated."
    return redirect('server:error')

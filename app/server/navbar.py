from server.models import SocietyProfile, AdminProfile


def get_user_information(request):
    """
    Navbar Context Processor
    Handles:
    - Admin users
    - Society users
    - Anonymous users
    """

    # Default safe values
    context = {
        "Nameofuser": None,
        "UserCatInSociety": None,
        "UserRoomNo": None,
        "UserProfileImg": None,
        "is_admin": False,
        "is_society_user": False,
    }

    # Not logged in
    if not request.user.is_authenticated:
        return context

    # 🔑 Check ADMIN first
    admin_profile = AdminProfile.objects.filter(
        UserLink=request.user
    ).first()

    if admin_profile:
        context.update({
            "Nameofuser": admin_profile.FullName.title(),
            "UserCatInSociety": "Admin",
            "UserRoomNo": None,  # Admin ke liye room optional
            "UserProfileImg": None,  # Future: admin avatar
            "is_admin": True,
        })
        return context

    # 👤 Society User
    user_data = SocietyProfile.objects.filter(
        UserLink=request.user
    ).first()

    if user_data:
        context.update({
            "Nameofuser": (
                user_data.UserLink.first_name.title()
                if user_data.UserLink.first_name
                else user_data.UserLink.username
            ),
            "UserCatInSociety": user_data.User_Category.title(),
            "UserRoomNo": user_data.Room_no,
            "UserProfileImg": user_data.UserProfileImage,
            "is_society_user": True,
        })

    return context

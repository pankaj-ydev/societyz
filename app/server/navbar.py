from server.models import SocietyProfile


def get_user_information(request):
    if request.user.is_authenticated:
        Userdata = SocietyProfile.objects.filter(UserLink=request.user).first() or None
        Nameofuser = Userdata.UserLink.first_name.title()
        UserCatInSociety = Userdata.User_Category.title()
        UserRoomNo = Userdata.Room_no.title()
        UserProfileImg = Userdata.UserProfileImage

        return {
            "Nameofuser" : Nameofuser,
            "UserCatInSociety" : UserCatInSociety,
            "UserRoomNo" : UserRoomNo,
            "UserProfileImg" : UserProfileImg
        }

    else:
        return {
            "Nameofuser" : None,
            "UserCatInSociety" : None,
            "UserRoomNo" : None,
            "UserProfileImg" : None
        }

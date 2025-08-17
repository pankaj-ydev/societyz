from server.models import SocietyProfile

def get_user_access(UData):
    return SocietyProfile.objects.filter(UserLink=UData).first() or None
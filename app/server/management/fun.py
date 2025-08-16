from server.models import SocietyProile

def get_user_access(UData):
    return SocietyProile.objects.filter(UserLink=UData).first() or None
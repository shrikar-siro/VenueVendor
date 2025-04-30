
from venuevendor.models import Profile

def profile_pic_link(request):
    profile_link = None
    if request.user.is_authenticated:
        try:
            profile = Profile.objects.get(user=request.user)  # adjust if you use a different related name
            profile_link = profile.profile_pic.url if profile.profile_pic else None
        except:
            pass
    return {'profile_pic_link': profile_link}
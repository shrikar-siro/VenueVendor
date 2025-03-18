from django.http import HttpResponse, HttpResponseRedirect

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, reverse
from venuevendor.models import CustomUser, Item, Profile
from .forms import SetupForm, ProfilePictureForm
from django.conf import settings
import os


# Create your views here.

def login_view(request):
    return render(request, "login/login.html")

@login_required
def dashboardview(request):
    item_list = Item.objects.order_by("-pub_date")
    context = {"item_list":item_list}
    if not request.user.has_setup:
        return HttpResponseRedirect(reverse('venuevendor:setup'))
    if request.user.is_librarian:
        return render(request, "dashboard/librarian_dash.html", context)
    else:
        return render(request, "dashboard/patron_dash.html", context)

def homeview(request):
    #we can set up the items here - but only show the most recent ones.
    item_list = Item.objects.order_by("-pub_date")[:3]
    context = {"item_list":item_list}
    return render(request, "venuevendor/home.html", context)

def setupview(request):
    if request.user.has_setup:
        return HttpResponseRedirect(reverse('venuevendor:dash'))
    if request.method == 'POST':
        form = SetupForm(request.POST)
        if form.is_valid():
            user: CustomUser = request.user
            user.has_setup = True
            user.is_librarian = form.cleaned_data['is_librarian']
            user.save()
            return HttpResponseRedirect(reverse("venuevendor:dash"))
    else:
        form = SetupForm
    return render(request, "dashboard/setup_form.html", {"form": form})

@login_required
def ProfilePictureView(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        # print(request.FILES)
        # print(request.POST)
        # print(f"MEDIA_ROOT is: {settings.MEDIA_ROOT}")
        # if 'profile_pic' in request.FILES:
        #     print(request.FILES['profile_pic'].name)
        #     print(f"Uploaded file path (MEDIA_ROOT): {os.path.join(settings.MEDIA_ROOT, request.FILES['profile_pic'].name)}")
        #
        #     # Check if file is saved manually
        #     filepath = os.path.join(settings.MEDIA_ROOT, request.FILES['profile_pic'].name)
        #     with open(filepath, 'wb+') as dest:
        #         for chunk in request.FILES['profile_pic'].chunks():
        #             dest.write(chunk)
        #
        #     print(f"File should now exist at: {filepath}")

        form = ProfilePictureForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("venuevendor:dash"))
        else:
            print(request.FILES)
            print(form.errors)
    else:
        form = ProfilePictureForm(instance=profile)
    return render(request, "ProfilePicUpload/picture_upload.html", {"form":form})

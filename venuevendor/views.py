from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect, JsonResponse, HttpResponse
from django.shortcuts import render, reverse
from venuevendor.models import Collection, CustomUser, Item, Profile
from .forms import SetupForm, ProfilePictureForm, ItemForm
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from uuid import UUID

from .forms import ItemForm, ProfilePictureForm, SetupForm

# Create your views here.

def login_view(request):
    return render(request, "login/login.html")

#Item.objects.list

@login_required
def dashboardview(request):
    # item_list = Item.objects.order_by("-pub_date")
    item_list = Item.objects.all() # TODO: collection permissions should change this?

    collection_list = None
    if request.user.is_librarian:
        collection_list = Collection.objects.all()
    else:
        collection_list = Collection.objects.filter(is_public=True)

    profile_pic = None
    if Profile.objects.filter(user=request.user).exists():
        profile = Profile.objects.get(user=request.user)
        if profile and profile.profile_pic:
            profile_pic = profile.profile_pic.url
            if profile_pic.startswith("https//"):
                profile_pic = profile_pic.replace("https//", "https://")
    context = {
        "item_list":item_list,
        "collection_list":collection_list,
        "profile_pic_link":profile_pic
    }
    if not request.user.has_setup:
        return HttpResponseRedirect(reverse('venuevendor:setup'))
    if request.user.is_librarian:
        return render(request, "dashboard/librarian_dash.html", context)
    else:
        return render(request, "dashboard/patron_dash.html", context)

def homeview(request):
    #we can set up the items here - but only show the most recent ones.
    item_list = Item.objects.order_by("-pub_date")[:3]
    collection_list = Collection.objects.filter(is_public=True).order_by("-pub_date")[:3] 
    context = {"item_list":item_list,
               "collection_list":collection_list}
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

# @csrf_exempt
# def upload_item_image(request):
#     if request.method == "POST":
#         identifier = request.POST.get("identifier")
#         image = request.FILES.get("image")
#
#         if not identifier or not image:
#             return JsonResponse({"error": "Missing item identifier or image"}, status=400)
#
#         try:
#             item = Item.objects.get(identifier=identifier)
#
#             # Check if an image already exists for the item
#             item_image, created = ItemImage.objects.get_or_create(item=item)
#             item_image.image = image  # Update image
#             item_image.save()
#
#             return JsonResponse({"message": "Image uploaded successfully!", "image_url": item_image.image.url}, status=200)
#
#         except Item.DoesNotExist:
#             return JsonResponse({"error": "Item not found"}, status=404)
#
#     return JsonResponse({"error": "Invalid request"}, status=400)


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
            userProfile = form.save(commit=False)
            userProfile.save()
            print(userProfile.profile_pic.url)
            userProfileURL = userProfile.profile_pic.url
            if userProfileURL.startswith("https//"):
                userProfileURL = userProfileURL.replace("https//", "https://")

            return JsonResponse({
                "success":True,
                "message":"Profile picture updated successfully",
                "profile_pic_url":userProfileURL,
                "username": request.user.username,
            }, status=200)
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
            }, status=400)
    else:
        form = ProfilePictureForm(instance=profile)
    return JsonResponse({
        'success': False,
        'errors': 'Invalid request',
    }, status=400)

def itemFormView(request):
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.lender = request.user
            item.status = "Available"
            #save after updating the item lender and status (things user can't change).
            item.save()
            #return a JSON response instead to fit with the modal.
            item_url = item.image.url
            if item_url.startswith("https//"):
                item_url = item_url.replace("https//", "https://")
            return JsonResponse({
                'success': True,
                'title':item.title,
                'description':item.description,
                'location':item.location,
                'image_url':item_url,
                'status':item.status,
                # lender is a json object, so when we get the json response, we can do response.lender.username or data.lender.username
                'lender': {
                    'username': item.lender.username,
                },
            }, status=200)
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
            }, status=400)
    else:
        form = ItemForm()
    return JsonResponse({
        'success': False,
        'errors': 'Invalid request',
    }, status=400)

def itemView(request, id: UUID): 
    item = Item.objects.get(identifier=id)
    return render(request, 'venuevendor/item_view.html', {'item': item})
    
def collectionView(request, id): 
    collection = Collection.objects.get(id=id)
    item_list = collection.items.all()
    return render(request, 'venuevendor/collection_view.html', {'collection': collection, 'item_list': item_list})

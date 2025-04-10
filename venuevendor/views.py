from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.db.models import Q

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect, JsonResponse, HttpResponse
from django.shortcuts import render, reverse, redirect
from venuevendor.models import AccessRequest, Collection, CustomUser, Item, Profile, ReserveRequest
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from uuid import UUID
from .forms import SetupForm, ProfilePictureForm, ItemForm, CollectionForm
from django.shortcuts import get_object_or_404


from .forms import ItemForm, ProfilePictureForm, SetupForm

# Create your views here.

def login_view(request):
    return render(request, "login/login.html")

#Item.objects.list

@login_required
def dashboardview(request):
    # item_list = Item.objects.order_by("-pub_date")
    item_list = Item.objects.exclude(isInPrivateCollection=True)
#    item_list = Item.objects.exclude(collections__in=Collection.objects.filter(is_public=False))
    collection_list = Collection.objects.all()
    
    accessrequest_list = None
    if request.user.is_librarian:
        accessrequest_list = AccessRequest.objects.filter(seen=False)
    else:    
        accessrequest_list = request.user.access_requests.filter(seen=True).all()
    
    reserverequest_list = None
    if request.user.is_librarian:
        reserverequest_list = ReserveRequest.objects.filter(seen=False)
    else:
        reserverequest_list = request.user.reserve_requests.filter(seen=True).all()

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
        "accessrequest_list": accessrequest_list,
        "reserverequest_list": reserverequest_list,
        "profile_pic_link":profile_pic
    }
    if not request.user.has_setup:
        return HttpResponseRedirect(reverse('venuevendor:setup'))
    if request.user.is_librarian:
        return render(request, "dashboard/librarian_dash.html", context)
    else:
        return render(request, "dashboard/patron_dash.html", context)

def homeview(request):
    query = request.GET.get('q', '')
    items = Item.objects.filter(Q(title__icontains=query) | Q(description__icontains=query) ) if query else Item.objects.all()
    item_list = items.order_by("-pub_date")[:3]

    #we can set up the items here - but only show the most recent ones.
    # item_list = Item.objects.order_by("-pub_date")[:3]
    collection_list = Collection.objects.filter(is_public=True).order_by("-pub_date")[:3] 
    context = {"item_list":item_list,
               "collection_list":collection_list,
               "query": query}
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

def searchView(request):
    query = request.GET.get('q', '')
    items = Item.objects.filter(Q(title__icontains=query) | Q(description__icontains=query) ) if query else Item.objects.all()
    context = {
        'items': items,
        'query': query,
    }

    return render(request, "venuevendor/search.html", context)

def itemView(request, id: UUID): 
    item = Item.objects.get(identifier=id)
    return render(request, 'venuevendor/item_view.html', {'item': item})
    
def collectionView(request, id): 
    collection = Collection.objects.get(id=id)
    item_list = collection.items.all()
    return render(request, 'venuevendor/collection_view.html', {'collection': collection, 'item_list': item_list})

@login_required
def create_collection(request):
    if request.method == "POST":
        form = CollectionForm(request.POST)
        if form.is_valid():
            collection = form.save(commit=False)
            collection.creator = request.user
            if not request.user.is_librarian:
                collection.is_public = True
            else:
                collection.is_public = form.cleaned_data.get("is_public")
            items = form.cleaned_data['items']
            print(collection.is_public)
            print(items)
            # if not request.user.is_librarian:
            #     collection.is_public = True
            if not collection.is_public and request.user.is_librarian:
                for item in items:
                    item.isInPrivateCollection = True
                    item.save()
            collection.access_list.add(request.user)
            collection.save()
            form.save_m2m()
            return JsonResponse({"success": True, "message": "Collection created!", 'item_list': collection.items.all()})
        else:
            return JsonResponse({"success": False, "errors": form.errors})
    else:
        form = CollectionForm()
    return render(request, "dashboard/collection_modal.html", {"form": form})

@login_required
def edit_collection(request, id):
    collection = get_object_or_404(Collection, id=id)

    if collection.creator != request.user and not request.user.is_librarian:
        return JsonResponse({"success": False, "error": "You are not authorized to edit this collection."}, status=403)

    if request.method == "POST":
        form = CollectionForm(request.POST, instance=collection)
        if form.is_valid():
            is_public = form.cleaned_data.get("is_public")
            if is_public:
                form.cleaned_data['items'].update(isInPrivateCollection=False)
                for item in form.cleaned_data['items']:
                    item.save()
            elif request.user.is_librarian and not form.cleaned_data.get("is_public"):
                print("Reached this case!")
                for item in form.cleaned_data['items']:
                    item.isInPrivateCollection = True
                for item in form.cleaned_data['items']:
                    print(f"Item Name: {item.title}")
                    print(f"Is Item In Private Collection: {item.isInPrivateCollection}")
                    item.save()
            form.save()
            return HttpResponseRedirect(reverse("venuevendor:dash"))
        else:
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
    else:
        form = CollectionForm(instance=collection)
        return render(request, "dashboard/edit_collection_modal.html", {"form": form, "collection": collection})



@login_required
def delete_collection(request, id):
    collection = get_object_or_404(Collection, id=id)

    if collection.creator != request.user and not request.user.is_librarian:
        return JsonResponse({"success": False, "error": "You are not authorized to delete this collection."}, status=403)

    if request.method == "POST":
        if not collection.is_public:
            for items in collection.items.all():
                items.isInPrivateCollection = False
                items.save()
        collection.items.clear()
        collection.delete()
        return redirect("venuevendor:dash")

    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)

@login_required
def request_access(request, id):
    collection = get_object_or_404(Collection, id=id)
    AccessRequest.objects.create(requester=request.user, collection=collection, collection_creator=collection.creator)
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def approve_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.seen = True
    access_request.approved = True
    access_request.collection.access_list.add(access_request.requester)
    access_request.save()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def deny_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.seen = True
    access_request.approved = False
    access_request.save()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def dismiss_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.delete()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def request_reserve(request, id):
    item = get_object_or_404(Item, identifier=id)
    ReserveRequest.objects.create(requester=request.user, item=item)
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def approve_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)
    reserve_request.seen = True
    reserve_request.approved = True
    reserve_request.item.borrower = reserve_request.requester
    reserve_request.item.status = 'UNAVL'
    reserve_request.item.save()
    reserve_request.save()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def deny_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)
    reserve_request.seen = True
    reserve_request.approved = False
    reserve_request.save()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def dismiss_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)
    reserve_request.delete()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def cancel_reservation(request, id):
    item = get_object_or_404(Item, identifier=id)
    item.status = 'AVL'
    item.borrower = None
    item.save()
    return HttpResponseRedirect(reverse("venuevendor:dash"))
    
    


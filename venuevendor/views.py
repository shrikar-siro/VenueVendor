from os.path import exists

from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.db.models import Q

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, reverse, redirect
from venuevendor.models import AccessRequest, Collection, CustomUser, Item, Profile, ReserveRequest, Reservation, RatingAndComment
from django.views.decorators.csrf import csrf_exempt
from uuid import UUID
from .forms import SetupForm, ProfilePictureForm, ItemForm, CollectionForm, EditCollectionForm, RatingsAndCommentsForm, PromotePatronForm, userForm
from django.shortcuts import get_object_or_404
from datetime import datetime, timedelta



# Create your views here.

def login_view(request):
    return render(request, "login/login.html")

def profile_pic_link(request):
    profile_link = None
    if request.user.is_authenticated:
        try:
            profile = Profile.objects.get(user=request.user)  # adjust if you use a different related name
            profile_link = profile.profile_pic.url if profile.profile_pic else None
        except:
            pass
    return {'profile_pic_link': profile_link}


#Item.objects.list
def updateUserInfo(request):
    user = request.user
    if request.method == "POST":
        form = userForm(request.POST, instance=user)
        if form.is_valid():
            user.username = form.cleaned_data['username'] if form.cleaned_data['username'] else user.username
            user.f_name = form.cleaned_data['f_name']
            user.l_name = form.cleaned_data['l_name']
            user.phone_number = form.cleaned_data['phone_number']
            print(f"User username: {user.username}")
            print(f"User f_name: {user.f_name}")
            print(f"User l_name: {user.l_name}")
            print(f"User phone_number: {user.phone_number}")
            form.save()
            messages.success(request, "Your information has been updated!")
            return JsonResponse({"success":True, "username": user.username, "f_name": user.f_name, "l_name": user.l_name,"phone_number": user.phone_number}, status=200)
        else:
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
    else:
        form = userForm(instance=user)
    return JsonResponse({
        'success': False,
        'errors': 'Invalid request',
    }, status=400)


@login_required
def dashboardview(request):
    # item_list = Item.objects.order_by("-pub_date")
    item_list = Item.objects.exclude(isInPrivateCollection=True)
#    item_list = Item.objects.exclude(collections__in=Collection.objects.filter(is_public=False))
    collection_list = Collection.objects.filter(creator=request.user)
    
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

    reservation_list = None
    if not request.user.is_librarian:
        reservation_list = request.user.reservations.filter(approved=True).all()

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
        "reservation_list": reservation_list,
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
    collection_id = request.GET.get('collection', None)
    items = Item.objects.exclude(isInPrivateCollection=True)
    
    if query:
        if collection_id:
            try:
                selected_collection = Collection.objects.get(id=collection_id, is_public=True)
                collectionItems = selected_collection.items.all()
                items = collectionItems.filter(Q(title__icontains=query))
            except Collection.DoesNotExist:
                items = Item.objects.none()
        else:    
            items = Item.objects.filter(Q(title__icontains=query))
    else:        
        if collection_id:
            try:
                selected_collection = Collection.objects.get(id=collection_id, is_public=True)
                items = selected_collection.items.all()
            except Collection.DoesNotExist:
                items = Item.objects.none()
        else:
             items = Item.objects.exclude(isInPrivateCollection=True)
  
    item_list = items.order_by("-pub_date")
    collection_list = Collection.objects.filter(is_public=True).order_by("-pub_date")
    #we can set up the items here - but only show the most recent ones.
    # item_list = Item.objects.order_by("-pub_date")[:3]
    context = {"item_list":item_list,
               "collection_list":collection_list,
               "query": query,
               "selected_collection_id": collection_id}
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
                "message": "Profile picture updated successfully",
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
            item.status = Item.AVL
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
                'identifier':item.identifier,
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
    userRating = None
    ratingFound = False
    ratings = RatingAndComment.objects.filter(item=item).order_by('-updated_at')

    if request.user.is_authenticated:
        try:
            userRating = RatingAndComment.objects.get(user=request.user, item=item)
            ratingFound = True
        except RatingAndComment.DoesNotExist:
            ratingFound = False

    reservation = None
    if request.user.is_authenticated:
        reservation = Reservation.objects.filter(
            item=item,
            user=request.user,
            approved__in=[True, None]  # Only show approved or pending reservations
        ).first()

    reservation_reqs = None
    if request.user.is_authenticated:
        reservation_reqs = ReserveRequest.objects.filter(
            reservation__item=item,
            requester=request.user,
            approved__in=[None, True]  # Only show if pending or approved
        ).first()

    reservation_reqs = None
    if request.user.is_authenticated:
        reservation_reqs = ReserveRequest.objects.filter(reservation__item=item, requester=request.user).first()

    return render(request, 'venuevendor/item_view.html', {
        'item': item,
        'ratings': ratings,
        'reservation': reservation,
        'request': reservation_reqs,
        'userRating': userRating if ratingFound else None
    })
    
def collectionView(request, id):
    collection = Collection.objects.get(id=id)
    query = request.GET.get('q', '')

    if query:
        item_list = collection.items.filter(
            Q(title__icontains=query)
        )
    else:
        item_list = collection.items.all()

    access_list = None
    if not collection.is_public:
        librarians = CustomUser.objects.filter(is_librarian=True)
        approved_users = collection.access_list.all()
        access_list = list(librarians) + list(approved_users)

    return render(request, 'venuevendor/collection_view.html', {
        'collection': collection,
        'item_list': item_list,
        'query': query,
        'access_list': access_list, 
    })



def remove_private_items_from_other_collections(collection):
    # we assume that the collection passed in is private before executing this method.
    for otherCollection in Collection.objects.exclude(id=collection.id):
        for item in otherCollection.items.all():
            if item in collection.items.all() and item.isInPrivateCollection:
                otherCollection.items.remove(item)
        otherCollection.save()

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
            collection.save()
            collection.access_list.add(request.user)
            form.save_m2m()
            item_list = list(collection.items.all().values())
            # when a collection is made, we also have to check if that collection is private.
            # if that collection is private, then all items the user wants must not be present in any other collection
            # we need to go through every collection and take out the items from that collection that are in this one.
            print(collection)
            if not collection.is_public:
                remove_private_items_from_other_collections(collection)
            return JsonResponse({"success": True, "message": "Collection created!", 'item_list': item_list})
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
        form = EditCollectionForm(request.POST, instance=collection, collection=collection)
        if form.is_valid():
            if not request.user.is_librarian:
                collection.is_public = True
            else:
                collection.is_public = form.cleaned_data.get("is_public")

            # check is public , and if its not public, then make all items in the collection are public
            for item in collection.items.all():
                item.isInPrivateCollection = not collection.is_public
                item.save()

            # for all the new items make them have a private value based on the collection.
            for item in form.cleaned_data['items']:
                if item not in collection.items.all():
                    item.isInPrivateCollection = not collection.is_public
                    item.save()

            if not collection.is_public:
                for item in collection.items.all():
                    if not item.isInPrivateCollection:
                        print("This does not work.")
                remove_private_items_from_other_collections(collection)
            form.save()
            return redirect("venuevendor:view_collection", id=collection.id)
        else:
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
    else:
        form = EditCollectionForm(instance=collection, collection=collection)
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
        messages.success(request, "Collection deleted successfully!")
        return redirect("venuevendor:dash")

    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)

@login_required
def request_access(request, id):
    collection = get_object_or_404(Collection, id=id)

    existing_requests = AccessRequest.objects.filter(requester=request.user, collection=collection)

    for req in existing_requests:
        if req.approved is None:
            messages.error(request, "Your request is still pending approval.")
            return HttpResponseRedirect(reverse("venuevendor:dashboard_collections"))
        elif req.approved is True:
            messages.error(request, "You already have access to this collection.")
            return HttpResponseRedirect(reverse("venuevendor:dashboard_collections"))
        elif req.approved is False:
            req.delete() 

    AccessRequest.objects.create(
        requester=request.user,
        collection=collection,
        collection_creator=collection.creator,
        approved=None,
        seen=False
    )

    messages.success(request, "Your request was sent for approval.")
    return HttpResponseRedirect(reverse("venuevendor:dashboard_collections"))


@login_required
def approve_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.collection.access_list.add(access_request.requester)
    access_request.delete()
    messages.success(request, "The access request was approved successfully.")
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def deny_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.delete()
    messages.info(request, "The access request was denied.")
    return HttpResponseRedirect(reverse("venuevendor:dash"))
@login_required
def dismiss_access(request, id):
    access_request = get_object_or_404(AccessRequest, id=id)
    access_request.delete()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def approve_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)
    reserve_request.seen = True
    reserve_request.approved = True
    reserve_request.reservation.approved = True
    reserve_request.reservation.save()
    reserve_request.save()

    # Deletes all other requests on the item that are for the same time
    other_requests = ReserveRequest.objects.filter(reservation__item=reserve_request.reservation.item, reservation__day=reserve_request.reservation.day, reservation__time=reserve_request.reservation.time).all()
    for resreq in other_requests:
        if resreq.id != reserve_request.id:
            resreq.reservation.delete()
            resreq.delete()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def deny_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)

    reserve_request.seen = True
    reserve_request.approved = False

    if reserve_request.reservation:
        # Copy reservation details into ReserveRequest
        reserve_request.item_title = reserve_request.reservation.item.title
        reserve_request.reason_text = reserve_request.reservation.reason
        reserve_request.reserved_time = reserve_request.reservation.time
        reserve_request.time_ordered = reserve_request.reservation.time_ordered

        # Delete reservation
        reserve_request.reservation.delete()
        reserve_request.reservation = None

    reserve_request.save()

    messages.info(request, "The reservation request was denied.")
    return HttpResponseRedirect(reverse("venuevendor:dash"))




@login_required
def dismiss_reserve(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id)
    reserve_request.delete()
    return HttpResponseRedirect(reverse("venuevendor:dash"))

@login_required
def cancel_reservation(request, id):
    reservation = get_object_or_404(Reservation, id=id)
    reservation.delete()
    messages.success(request, "Your reservation was cancelled successfully.")
    return HttpResponseRedirect(reverse("venuevendor:dash"))
    
@login_required
def reserve(request, id):
    item = get_object_or_404(Item, identifier=id)
    weekdays = validWeekday(22)

    validateWeekdays = isWeekdayValid(weekdays, item)
    
    if request.method == 'POST':
        reason = request.POST.get('reason')
        day = request.POST.get('day')
        if reason is None:
            return redirect('venuevendor:reserve', id=id)
        def promotionView(request):
            users = CustomUser.objects.filter(is_librarian=False, is_superuser=False).filter().all()
            context = {'users': users}
            return render(request, 'venuevendor/promotion.html')

        request.session['day'] = day
        request.session['reason'] = reason

        return redirect('venuevendor:submit_reserve', id=id)

    return render(request, 'venuevendor/reserve.html', {
            'weekdays':weekdays,
            'validateWeekdays':validateWeekdays,
            'id':id,
        })

@login_required
def reserveSubmit(request, id):
    user = request.user
    times = [
        "2 PM", "2:30 PM", "3 PM", "3:30 PM", "4 PM", "4:30 PM", "5 PM", "5:30 PM", "6 PM", "6:30 PM", "7 PM", "7:30 PM", "8 PM", "8:30 PM", "9 PM"
    ]
    today = datetime.now()
    minDate = today.strftime('%Y-%m-%d')
    deltatime = today + timedelta(days=21)
    strdeltatime = deltatime.strftime('%Y-%m-%d')
    maxDate = strdeltatime

    day = request.session.get('day')
    reason = request.session.get('reason')
    item = get_object_or_404(Item, identifier=id)

    hour = checkTime(times, day, item)

    if request.method == 'POST':
        time = request.POST.get("time")

        if reason != None:
            if day <= maxDate and day >= minDate:
                if item.reservations.filter(day=day, approved=True).count() < 15:
                    if item.reservations.filter(day=day, time=time, approved=True).count() < 1:
                        reservation = Reservation.objects.create(
                            user=user,
                            reason=reason,
                            item=item,
                            day=day,
                            time=time,
                            approved=False
                        )
                        ReserveRequest.objects.create(
                            requester = user,
                            reservation = reservation,
                        )
                        return redirect('venuevendor:dash')

    return render(request, 'venuevendor/reserve_submit.html', {
        'times':hour,
        'id':id,
    })
    
def dayToWeekday(x):
    z = datetime.strptime(x, "%Y-%m-%d")
    y = z.strftime('%A')
    return y


def validWeekday(days):
    today = datetime.now()
    weekdays = []
    for i in range (0, days):
        x = today + timedelta(days=i)
        weekdays.append(x.strftime('%Y-%m-%d'))
    return weekdays
    
def isWeekdayValid(x, item):
    validateWeekdays = []
    for j in x:
        if item.reservations.filter(day=j, approved=True).count() < 15:
            validateWeekdays.append(j)
    return validateWeekdays

def checkTime(times, day, item):
    x = []
    for k in times:
        if item.reservations.filter(day=day, time=k, approved=True).count() < 1:
            x.append(k)
    return x

def RatingFormView(request, item_id:UUID):

    if request.method == 'POST':
        item = get_object_or_404(Item, identifier=item_id)

        rating, created = RatingAndComment.objects.get_or_create(
            user=request.user,
            item=item,
            defaults={'comment': ''}  # already default value for rating, so only specify comment text field.
        )

        form = RatingsAndCommentsForm(request.POST, instance=rating)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.item = Item.objects.get(identifier=item_id)
            rating.comment = form.cleaned_data['comment']
            rating.rating = form.cleaned_data['rating']
            print(rating.comment)
            rating.save()
            return JsonResponse({
                'success': True,
                'message': 'Rating edited successfully.' if created else 'Rating created successfully.',
                'user':rating.user.username,
                'rating':rating.rating,
                'comment':rating.comment
            }, status=200)
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
            }, status=400)
    else:
        form = RatingsAndCommentsForm()
    return JsonResponse({
        'success': False,
        'errors': 'Invalid request',
    }, status=400)

# def editRating(request, item_id: UUID, id):
#     rating = get_object_or_404(RatingAndComment, id=id)
#     if request.method == 'POST':
#         form = RatingsAndCommentsForm(request.POST, instance=rating)
#         if form.is_valid():
#             rating = form.save(commit=False)
#             rating.user = request.user
#             rating.rating = form.cleaned_data['rating']
#             rating.comment = form.cleaned_data['comment']
#             rating.save()
#             messages.success(request, 'Rating edited successfully.')
#             return redirect('venuevendor:view_item', id=item_id)
#     else:
#         form = RatingsAndCommentsForm(instance=rating)
#     return render(request, 'venuevendor/item_view.html', {'form': form})

def deleteRating(request, item_id:UUID, id):
    rating = get_object_or_404(RatingAndComment, id=id)
    if request.method == 'POST':
        rating.delete()
        messages.success(request, 'Rating deleted successfully.')
        return redirect('venuevendor:view_item', id=item_id)
    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)

@login_required
def dashboard_items(request):
    query = request.GET.get('q', '')

    if request.user.is_librarian:
        item_list = Item.objects.all()
        if query:
            item_list = item_list.filter(Q(title__icontains=query) | Q(description__icontains=query))
    else:
        accessible_collections = request.user.accessible_collections.all()
        
        public_items = Item.objects.filter(isInPrivateCollection=False)
        private_items = Item.objects.filter(isInPrivateCollection=True, collections__in=accessible_collections)

        if query:
            public_items = public_items.filter(Q(title__icontains=query) | Q(description__icontains=query))
            private_items = private_items.filter(Q(title__icontains=query) | Q(description__icontains=query))

        item_list = public_items.union(private_items)

    item_list = item_list.order_by('-pub_date')

    user_reserved_items = Item.objects.filter(reservations__user=request.user).distinct()

    return render(request, 'dashboard/items_page.html', {
        'item_list': item_list,
        'user_reserved_items': user_reserved_items
    })


@login_required
def dashboard_collections(request):
    collection_list = Collection.objects.all().order_by('-pub_date')
    query = request.GET.get('q', '')
    if query:
        collection_list = Collection.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))

    access_requests = {}
    access_lists = {}

    for collection in collection_list:
        access_request = AccessRequest.objects.filter(requester=request.user, collection=collection).first()
        access_requests[collection.id] = access_request

        librarians = CustomUser.objects.filter(is_librarian=True)
        users_with_access = list(collection.access_list.all()) + list(librarians)
        access_lists[collection.id] = users_with_access

    return render(request, 'dashboard/collections_page.html', {
        'collection_list': collection_list,
        'access_requests': access_requests,
        'access_lists': access_lists,
    })

@login_required
def dashboard_requests(request):
    query = request.GET.get('q', '')

    if query:
        accessrequest_list = AccessRequest.objects.filter(
            Q(requester__username__icontains=query) | Q(collection__title__icontains=query)
        )
        reserverequest_list = ReserveRequest.objects.filter(
            Q(requester__username__icontains=query) | Q(reservation__item__title__icontains=query)
        )
        reservation_list = request.user.reservations.filter(
            Q(item__title__icontains=query),
            approved=True
        ) if not request.user.is_librarian else None
    else:
        if request.user.is_librarian:
            accessrequest_list = AccessRequest.objects.filter(
                collection_creator=request.user,
                seen=False
            )
            reserverequest_list = ReserveRequest.objects.filter(seen=False)
            reservation_list = None
        else:
            accessrequest_list = request.user.access_requests.filter(seen=True)
            reserverequest_list = request.user.reserve_requests.all()
            reservation_list = request.user.reservations.filter(approved=True)

    return render(request, 'dashboard/requests_page.html', {
        'accessrequest_list': accessrequest_list,
        'reserverequest_list': reserverequest_list,
        'reservation_list': reservation_list
    })

def deleteItem(request, item_id:UUID):
    item = get_object_or_404(Item, identifier=item_id)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item deleted successfully.')
        return redirect('venuevendor:dashboard_items')
    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)

def editItem(request, item_id:UUID):
    item = get_object_or_404(Item, identifier=item_id)
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item.title = form.cleaned_data['title'] if item.title else 'NO TITLE ADDED'
            item.description = form.cleaned_data['description'] if item.description else 'None'
            item.location = form.cleaned_data['location'] if item.location else 'None'
            # we make sure to either use the new image the user adds or keep the old image.
            if form.cleaned_data['image']:
                item.image = form.cleaned_data['image']
            item.save()
            messages.success(request, 'Item edited successfully.')
            return redirect('venuevendor:view_item', id=item_id)
        else:
            return JsonResponse({"success": False, "errors": form.errors}, status=400)
    else:
        form = ItemForm(instance=item)
    return render(request, 'dashboard/edit_item.html', {'form':form, 'item':item})

@login_required
def promotionView(request):
    if request.method == 'POST':
        form = PromotePatronForm(request.POST)
        if form.is_valid():
            user = get_object_or_404(CustomUser, id=form.cleaned_data['user_id'])
            user.is_librarian = True
            user.save()
    q = request.GET.get('q', '')
    users = CustomUser.objects.filter(is_librarian=False, is_superuser=False).filter(
        Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
    ).all()
    context = {'users': users}
    return render(request, 'venuevendor/promotion.html', context)

@login_required
def withdraw_reserve_request(request, id):
    reserve_request = get_object_or_404(ReserveRequest, id=id, requester=request.user, approved=None)
    
    if request.method == 'POST':
        if reserve_request.reservation:
            reserve_request.reservation.delete()
        reserve_request.delete()
        messages.success(request, "Your reservation request has been withdrawn.")
        return redirect('venuevendor:dashboard_requests')

    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)

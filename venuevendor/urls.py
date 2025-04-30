from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
# from venuevendor.views import upload_item_image
from venuevendor.views import itemFormView

app_name = "venuevendor"
urlpatterns = [
    path("", views.homeview, name="home"),
    path("dashboard/", views.dashboardview, name="dash"),
    path("setup/", views.setupview, name="setup"),
    path("login/", views.login_view, name = "login"),
    path("addProfilePic/", views.ProfilePictureView, name="add_profile_pic"),
    path("updateUserInfo/", views.updateUserInfo, name="updateUserInfo"),
    # path("upload-image/", upload_item_image, name="upload-image"),
    path("addItem/", views.itemFormView, name="add_item"),
    path("deleteItem/<uuid:item_id>", views.deleteItem, name="delete_item"),
    path("editItem/<uuid:item_id>", views.editItem, name="edit_item"),
    path("search/", views.searchView, name="search_view"),
    path("item/<uuid:id>", views.itemView, name="view_item"),
    path("collection/<id>", views.collectionView, name="view_collection"),
    path("collections/create/", views.create_collection, name="create_collection"),
    path("collections/<int:id>/edit/", views.edit_collection, name="edit_collection"),
    path("collections/<int:id>/delete/", views.delete_collection, name="delete_collection"),
    path("collections/<int:id>/request_access", views.request_access, name="request_access"),
    path("accessrequests/<int:id>/approve", views.approve_access, name="approve_access"),
    path("accessrequests/<int:id>/deny", views.deny_access, name="deny_access"),
    path("accessrequests/<int:id>/dismiss", views.dismiss_access, name="dismiss_access"),
    path("items/<uuid:id>/reserve", views.reserve, name="reserve"),
    path("items/<uuid:id>/reserve/submit", views.reserveSubmit, name="submit_reserve"),
    path("requests/reservation/<int:id>/approve", views.approve_reserve, name="approve_reserve"),
    path("requests/reservation/<int:id>/deny", views.deny_reserve, name="deny_reserve"),
    path("requests/reservation/<int:id>/dismiss", views.dismiss_reserve, name="dismiss_reserve"),
    path("reservation/<int:id>/cancel", views.cancel_reservation, name="cancel_reservation"),
    path("item/<uuid:item_id>/addRating", views.RatingFormView, name="add_rating"),
    path("item/<uuid:item_id>/deleteRating/<int:id>", views.deleteRating, name="delete_rating"),
    path('dashboard/items/', views.dashboard_items, name='dashboard_items'),
    path('dashboard/collections/', views.dashboard_collections, name='dashboard_collections'),
    path('dashboard/requests/', views.dashboard_requests, name='dashboard_requests'),
    path('dashboard/promotion', views.promotionView, name='promotion'),
    path('withdraw-reserve/<int:id>/', views.withdraw_reserve_request, name='withdraw_reserve_request'),
]

# # Serve media files in development
# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


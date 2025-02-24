from django.urls import path
from . import views

app_name = "venuevendor"
urlpatterns = [
    path("", views.homeview, name="home"),
    path("dashboard/", views.dashboardview, name="dash"),
    path("setup/", views.setupview, name="setup")
]

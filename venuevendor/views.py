from django.http import HttpResponse, HttpResponseRedirect

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, reverse
from venuevendor.models import CustomUser
from .forms import SetupForm

# Create your views here.

def login_view(request):
    return render(request, "login/login.html")

@login_required
def dashboardview(request):
    if not request.user.has_setup:
        return HttpResponseRedirect(reverse('venuevendor:setup'))
    if request.user.is_librarian:
        return render(request, "dashboard/librarian_dash.html")
    else:
        return render(request, "dashboard/patron_dash.html")

def homeview(request):
    return render(request, "venuevendor/home.html")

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

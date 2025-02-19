from django.http import HttpResponse

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

# Create your views here.

@login_required
def dashboardview(request):
    if request.user.is_librarian:
        return render(request, "dashboard/librarian_dash.html")
    else:
        return render(request, "dashboard/patron_dash.html")

def homeview(request):
    return render(request, "venuevendor/home.html")


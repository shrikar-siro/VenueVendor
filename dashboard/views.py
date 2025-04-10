from django.shortcuts import render
from django.http import HttpResponse

from django.contrib.auth.decorators import login_required

# Create your views here.


# @login_required
# def homeview(request):
#     if request.user.is_librarian:
#         return render(request, "dashboard/librarian_dash.html")
#     else:
#         return render(request, "dashboard/patron_dash.html")
    

from django.shortcuts import render

def home(request):
    """
    Renders the landing page.
    """
    return render(request, 'home.html')

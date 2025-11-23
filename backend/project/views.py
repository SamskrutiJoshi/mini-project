from django.http import HttpResponse

def home(request):
    return HttpResponse("Fingerprint Blood Group Detection Backend is Running ✔")

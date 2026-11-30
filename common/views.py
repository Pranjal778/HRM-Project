from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse

def home(request):
    return JsonResponse({
        'message': 'HRM API is working',
        'version': 'v1'
    })
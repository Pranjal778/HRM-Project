
from django.urls import path
from . import views

urlpatterns = [
    path('', views.org_home, name='org-home'),
    path('<int:organization_id>/', views.org_detail, name='org-detail'),
]

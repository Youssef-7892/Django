from django.urls import path
from .views import *
app_name = 'vehicules'
urlpatterns = [
    path('create/', VehiculeCreateView.as_view(), name='create'),
    path('list/', ListVehiculeView.as_view(), name='list'),
]
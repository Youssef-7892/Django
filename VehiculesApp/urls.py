from django.urls import path

from . import views

app_name = "vehicules"

urlpatterns = [
    path("", views.ListVehiculeView.as_view(), name="liste"),
    path("list/", views.ListVehiculeView.as_view(), name="list"),
    path("create/", views.VehiculeCreateView.as_view(), name="create"),
    path("ajouter/", views.VehiculeCreateView.as_view(), name="ajouter"),
    path("<int:pk>/modifier/", views.VehiculeUpdateView.as_view(), name="modifier"),
    path("<int:pk>/supprimer/", views.VehiculeDeleteView.as_view(), name="supprimer"),
    path("<int:pk>/", views.VehiculeDetailView.as_view(), name="detail"),
]

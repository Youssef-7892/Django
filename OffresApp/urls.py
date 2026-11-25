from django.urls import path

from . import views

app_name = "offres"

urlpatterns = [
    path("", views.OffreListView.as_view(), name="liste"),
    path("", views.OffreListView.as_view(), name="list"),
    path("ajouter/", views.OffreCreateView.as_view(), name="ajouter"),
    path("create/", views.OffreCreateView.as_view(), name="create"),
    path("<int:pk>/accepter/", views.OffreAccepterView.as_view(), name="accepter"),
    path("<int:pk>/modifier/", views.OffreUpdateView.as_view(), name="modifier"),
    path("<int:pk>/supprimer/", views.OffreDeleteView.as_view(), name="supprimer"),
    path("<int:pk>/", views.OffreDetailView.as_view(), name="detail"),
]

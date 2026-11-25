from django.urls import path

from . import views

app_name = "expeditions"

urlpatterns = [
    path("", views.ExpeditionListView.as_view(), name="liste"),
    path("", views.ExpeditionListView.as_view(), name="list"),
    path("ajouter/", views.ExpeditionCreateView.as_view(), name="ajouter"),
    path("create/", views.ExpeditionCreateView.as_view(), name="create"),
    path(
        "<str:reference>/modifier/",
        views.ExpeditionUpdateView.as_view(),
        name="modifier",
    ),
    path(
        "<str:reference>/supprimer/",
        views.ExpeditionDeleteView.as_view(),
        name="supprimer",
    ),
    path("<str:reference>/", views.ExpeditionDetailView.as_view(), name="detail"),
]

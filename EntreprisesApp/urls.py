from django.urls import path
from django.views.generic import RedirectView

app_name = "entreprises"

urlpatterns = [
    path(
        "",
        RedirectView.as_view(pattern_name="admin:EntreprisesApp_entreprise_changelist"),
        name="list",
    ),
    path(
        "create/",
        RedirectView.as_view(pattern_name="admin:EntreprisesApp_entreprise_add"),
        name="create",
    ),
]

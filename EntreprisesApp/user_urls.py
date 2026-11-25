from django.urls import path
from django.views.generic import RedirectView

app_name = "utilisateurs"

urlpatterns = [
    path(
        "",
        RedirectView.as_view(pattern_name="admin:EntreprisesApp_utilisateur_changelist"),
        name="list",
    ),
    path(
        "create/",
        RedirectView.as_view(pattern_name="admin:EntreprisesApp_utilisateur_add"),
        name="create",
    ),
]

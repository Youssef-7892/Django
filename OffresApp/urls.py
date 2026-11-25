from django.urls import path
from django.views.generic import RedirectView

app_name = "offres"

urlpatterns = [
    path(
        "",
        RedirectView.as_view(pattern_name="admin:OffresApp_offre_changelist"),
        name="list",
    ),
    path(
        "create/",
        RedirectView.as_view(pattern_name="admin:OffresApp_offre_add"),
        name="create",
    ),
]

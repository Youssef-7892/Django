from django.urls import path
from django.views.generic import RedirectView

app_name = "expeditions"

urlpatterns = [
    path(
        "",
        RedirectView.as_view(pattern_name="admin:ExpeditionsApp_expedition_changelist"),
        name="list",
    ),
    path(
        "create/",
        RedirectView.as_view(pattern_name="admin:ExpeditionsApp_expedition_add"),
        name="create",
    ),
]

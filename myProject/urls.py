"""
URL configuration for myProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from EntreprisesApp.api_views import EntrepriseViewSet
from ExpeditionsApp.api_views import ExpeditionViewSet
from OffresApp.api_views import OffreViewSet
from VehiculesApp.api_views import VehiculeViewSet
from myProject.admin_site import transconnect_admin_site

router = DefaultRouter()
router.register("expeditions", ExpeditionViewSet)
router.register("vehicules", VehiculeViewSet)
router.register("offres", OffreViewSet)
router.register("entreprises", EntrepriseViewSet)

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="expeditions:liste"), name="home"),
    path("home/<str:name>", RedirectView.as_view(url="/expeditions/"), name="home_with_name"),
    path("comptes/", include("django.contrib.auth.urls")),
    path("users/", include(("django.contrib.auth.urls", "users"), namespace="users")),
    path("admin/", transconnect_admin_site.urls),
    path("entreprises/", include("EntreprisesApp.urls", namespace="entreprises")),
    path("utilisateurs/", include("EntreprisesApp.user_urls", namespace="utilisateurs")),
    path("expeditions/", include("ExpeditionsApp.urls", namespace="expeditions")),
    path("offres/", include("OffresApp.urls", namespace="offres")),
    path("vehicules/", include("VehiculesApp.urls", namespace="vehicules")),
    path("api/", include(router.urls)),
    path("api/auth/token/", obtain_auth_token, name="api_token_auth"),
    path("api/auth/jwt/", TokenObtainPairView.as_view(), name="api_jwt_obtain_pair"),
    path(
        "api/auth/jwt/refresh/",
        TokenRefreshView.as_view(),
        name="api_jwt_refresh",
    ),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
]

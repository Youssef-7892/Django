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
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="vehicules:list"), name="home"),
    path("home/<str:name>", RedirectView.as_view(url="/vehicules/list/"), name="home_with_name"),
    path("users/", include("django.contrib.auth.urls")),
    path("admin/", admin.site.urls),
    path("entreprises/", include("EntreprisesApp.urls", namespace="entreprises")),
    path("utilisateurs/", include("EntreprisesApp.user_urls", namespace="utilisateurs")),
    path("expeditions/", include("ExpeditionsApp.urls", namespace="expeditions")),
    path("offres/", include("OffresApp.urls", namespace="offres")),
    path("vehicules/", include("VehiculesApp.urls", namespace="vehicules")),
]

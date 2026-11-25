from datetime import timedelta

from django.contrib import admin
from django.db.models import Count
from django.template.response import TemplateResponse
from django.urls import path
from django.utils import timezone


class TransConnectAdminSite(admin.AdminSite):
    site_header = "Administration TransConnect"
    site_title = "TransConnect"
    index_title = "Pilotage de la plateforme"

    def get_urls(self):
        return [
            path(
                "health-check/",
                self.admin_view(self.health_check),
                name="health_check",
            ),
            *super().get_urls(),
        ]

    def health_check(self, request):
        from EntreprisesApp.models import Entreprise
        from ExpeditionsApp.models import Expedition
        from OffresApp.models import Offre
        from VehiculesApp.models import Vehicule

        seuil = timezone.now() - timedelta(days=7)
        checks = [
            {
                "title": "Offres incompatibles avec le statut de leur expédition",
                "description": "Une offre proposée attend une expédition publiée; une offre acceptée correspond à une expédition attribuée.",
                "items": list(
                    Offre.objects.filter(statut__in=("proposee", "acceptee"))
                    .exclude(
                        expedition__statut__in=("publiee", "attribuee")
                    )
                    .select_related("expedition", "transporteur")
                ),
            },
            {
                "title": "Expéditions publiées depuis plus de 7 jours",
                "description": "Une demande ancienne sans attribution peut nécessiter un suivi opérationnel.",
                "items": list(
                    Expedition.objects.filter(
                        statut="publiee",
                        created_at__lt=seuil,
                    ).select_related("entreprise")
                ),
            },
            {
                "title": "Transporteurs sans véhicule",
                "description": "Un transporteur sans flotte ne peut pas répondre aux demandes.",
                "items": list(
                    Entreprise.objects.filter(type_entreprise="transporteur")
                    .annotate(nombre_vehicules=Count("vehicules"))
                    .filter(nombre_vehicules=0)
                ),
            },
            {
                "title": "Véhicules disponibles déjà affectés à une offre acceptée",
                "description": "Un véhicule engagé dans une offre acceptée ne devrait plus être annoncé disponible.",
                "items": list(
                    Vehicule.objects.filter(
                        disponible=True,
                        offres__statut="acceptee",
                    )
                    .distinct()
                    .select_related("entreprise")
                ),
            },
            {
                "title": "Plusieurs offres actives du même transporteur",
                "description": "Une entreprise ne peut avoir qu'une offre proposée par expédition.",
                "items": list(
                    Offre.objects.filter(statut="proposee")
                    .values(
                        "transporteur__raison_social",
                        "expedition__reference",
                    )
                    .annotate(nombre=Count("pk"))
                    .filter(nombre__gt=1)
                    .order_by("expedition__reference", "transporteur__raison_social")
                ),
            },
        ]
        for check in checks:
            check["count"] = len(check["items"])

        context = {
            **self.each_context(request),
            "title": "Contrôle d’intégrité",
            "checks": checks,
            "total_anomalies": sum(check["count"] for check in checks),
        }
        return TemplateResponse(request, "admin/health_check.html", context)


transconnect_admin_site = TransConnectAdminSite(name="admin")

import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html

from myProject.admin_site import transconnect_admin_site

from .models import Offre


@admin.action(description="Exporter la sélection en CSV")
def exporter_offres_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="offres.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(("reference_expedition", "transporteur", "prix", "statut"))
    for offre in queryset.select_related("expedition", "transporteur"):
        writer.writerow(
            (
                offre.expedition.reference,
                offre.transporteur.raison_social,
                offre.prix,
                offre.statut,
            )
        )
    return response


@admin.register(Offre, site=transconnect_admin_site)
class OffreAdmin(admin.ModelAdmin):
    autocomplete_fields = ("expedition", "transporteur", "vehicule")
    list_display = (
        "id",
        "expedition",
        "transporteur",
        "vehicule",
        "prix",
        "delai_jours",
        "statut_colore",
        "statut",
        "date_proposition",
    )
    list_filter = ("statut", "date_proposition", "transporteur")
    search_fields = (
        "expedition__reference",
        "transporteur__raison_social",
        "vehicule__immatriculation",
    )
    list_editable = ("statut",)
    ordering = ("-date_proposition",)
    date_hierarchy = "date_proposition"
    list_per_page = 25
    readonly_fields = ("date_proposition", "created_at", "updated_at", "statut_colore")
    fieldsets = (
        ("Détails de l’offre", {"fields": ("expedition", "transporteur", "vehicule")}),
        ("Conditions", {"fields": ("prix", "delai_jours")}),
        ("Suivi", {"fields": ("statut_colore", "date_proposition", "created_at", "updated_at")}),
    )
    actions = (exporter_offres_csv,)

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj and obj.statut == "acceptee":
            readonly_fields.extend(("prix", "delai_jours", "statut"))
        return readonly_fields

    @admin.display(description="Statut")
    def statut_colore(self, obj):
        colors = {
            "proposee": "#F0AD4E",
            "acceptee": "#5CB85C",
            "refusee": "#D9534F",
            "retiree": "#777777",
        }
        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
            colors.get(obj.statut, "#999999"),
            obj.get_statut_display(),
        )

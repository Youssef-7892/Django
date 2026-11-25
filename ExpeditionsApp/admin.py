from django.contrib import admin
from django.db import transaction
from django.utils import timezone
from django.utils.html import format_html

from OffresApp.models import Offre
from myProject.admin_site import transconnect_admin_site

from .models import Expedition


class EnRetardFilter(admin.SimpleListFilter):
    title = "En retard"
    parameter_name = "en_retard"

    def lookups(self, request, model_admin):
        return (("oui", "Oui"), ("non", "Non"))

    def queryset(self, request, queryset):
        en_retard = queryset.filter(
            statut="publiee",
            date_souhaitee__lt=timezone.localdate(),
        )
        if self.value() == "oui":
            return en_retard
        if self.value() == "non":
            return queryset.exclude(
                statut="publiee",
                date_souhaitee__lt=timezone.localdate(),
            )
        return queryset


class OffreInline(admin.StackedInline):
    model = Offre
    extra = 0
    fk_name = "expedition"
    fields = ("transporteur", "vehicule", "prix", "delai_jours", "statut")
    readonly_fields = ("transporteur", "vehicule", "prix", "delai_jours", "statut")
    show_change_link = True
    can_delete = False


@admin.register(Expedition, site=transconnect_admin_site)
class ExpeditionAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "entreprise",
        "ville_depart",
        "ville_arrivee",
        "statut_colore",
        "statut",
        "date_souhaitee",
    )
    list_filter = ("statut", "ville_depart", EnRetardFilter)
    search_fields = ("reference", "entreprise__raison_social", "ville_depart", "ville_arrivee")
    list_editable = ("statut",)
    ordering = ("-created_at",)
    date_hierarchy = "date_souhaitee"
    list_per_page = 25
    autocomplete_fields = ("entreprise",)
    readonly_fields = ("reference", "created_at", "updated_at")
    fieldsets = (
        ("Trajet", {"fields": ("reference", "entreprise", "ville_depart", "ville_arrivee")}),
        ("Chargement et livraison", {"fields": ("poids_kg", "date_souhaitee", "description")}),
        ("Suivi", {"fields": ("statut", "created_at", "updated_at")}),
    )
    inlines = (OffreInline,)
    actions = ("cloturer_expeditions",)

    @admin.display(description="Statut")
    def statut_colore(self, obj):
        colors = {
            "publiee": "#5B8C5A",
            "attribuee": "#4D78A8",
            "en_cours": "#D99A36",
            "livree": "#477A63",
            "annulee": "#A84D4D",
        }
        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
            colors.get(obj.statut, "#777777"),
            obj.get_statut_display(),
        )

    @admin.action(description="Clôturer les expéditions sélectionnées")
    def cloturer_expeditions(self, request, queryset):
        count = 0
        with transaction.atomic():
            for expedition in queryset.filter(statut="en_cours").select_related("entreprise"):
                expedition.statut = "livree"
                expedition.full_clean()
                expedition.save()
                count += 1
        self.message_user(request, f"{count} expédition(s) clôturée(s).")

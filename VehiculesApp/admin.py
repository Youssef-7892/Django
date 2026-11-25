from django.contrib import admin

from myProject.admin_site import transconnect_admin_site

from .models import Vehicule


@admin.register(Vehicule, site=transconnect_admin_site)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = (
        "immatriculation",
        "type_vehicule",
        "capacite_kg",
        "disponible",
        "entreprise",
        "created_at",
    )
    list_filter = ("type_vehicule", "disponible", "entreprise")
    list_editable = ("disponible",)
    search_fields = ("immatriculation", "entreprise__raison_social")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    autocomplete_fields = ("entreprise",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Identification", {"fields": ("immatriculation", "type_vehicule")}),
        ("Capacité et disponibilité", {"fields": ("capacite_kg", "disponible", "entreprise")}),
        ("Dates", {"fields": ("created_at", "updated_at")}),
    )

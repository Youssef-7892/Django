from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from VehiculesApp.models import Vehicule
from myProject.admin_site import transconnect_admin_site

from .models import Entreprise, Utilisateur


class UtilisateurCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ("username", "email", "telephone", "role")


class UtilisateurChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Utilisateur
        fields = "__all__"


@admin.register(Utilisateur, site=transconnect_admin_site)
class UtilisateurAdmin(UserAdmin):
    add_form = UtilisateurCreationForm
    form = UtilisateurChangeForm
    list_display = ("user_id", "username", "email", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("user_id", "username", "email", "telephone")
    list_editable = ("is_active",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    readonly_fields = ("user_id", "created_at", "updated_at", "last_login", "date_joined")
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Informations personnelles", {"fields": ("first_name", "last_name", "email", "telephone", "role")}),
        ("Autorisations", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("user_id", "last_login", "date_joined", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("username", "email", "telephone", "role", "password1", "password2")}),
    )


class VehiculeInline(admin.TabularInline):
    model = Vehicule
    extra = 0
    fields = ("immatriculation", "type_vehicule", "capacite_kg", "disponible")


@admin.register(Entreprise, site=transconnect_admin_site)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ("raison_social", "type_entreprise", "matricule_fiscal", "gerant", "created_at")
    list_filter = ("type_entreprise",)
    search_fields = ("raison_social", "matricule_fiscal", "gerant__username", "gerant__email")
    list_editable = ("type_entreprise",)
    ordering = ("raison_social",)
    date_hierarchy = "created_at"
    list_per_page = 25
    autocomplete_fields = ("gerant",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Identification", {"fields": ("raison_social", "matricule_fiscal", "type_entreprise")}),
        ("Coordonnées et responsable", {"fields": ("adresse", "gerant")}),
        ("Dates", {"fields": ("created_at", "updated_at")}),
    )
    inlines = (VehiculeInline,)

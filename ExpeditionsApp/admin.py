from django.contrib import admin
from .models import Expedition
# Register your models here.
class EnretardFilter(admin.SimpleListFilter):
    title = 'En retard'
    parameter_name = 'en_retard'

    def lookups(self, request, model_admin):
        return [
            ('oui', 'Oui'),
            ('non', 'Non'),
        ]

    def queryset(self, request, queryset):
        return queryset


@admin.register(Expedition)
class ExpeditionAdmin(admin.ModelAdmin):
    search_fields = (
        'reference',
        'ville_depart',
        'ville_arrive',
    )
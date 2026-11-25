from django.contrib import admin
from .models import Offre
from django.utils.html import format_html

# Register your models here.
@admin.register(Offre)

class OffreAdmin(admin.ModelAdmin):

    autocomplete_fields = ('expedition', 'transporteur', 'vehicule')

    readonly_fields = (
        'statut_colore',
        'date_proposition',
        'created_at',
        'updated_at',
    )

    fieldsets = (
        (
            "Détails de l'offre",
            {
                'fields': (
                    'expedition',
                    'transporteur',
                    'vehicule',
                )
            },
        ),
        (
            "Conditions",
            {
                'fields': (
                    'prix',
                    'delai_jours',
                )
            },
        ),
        (
            "Suivi",
            {
                'fields': (
                    'statut_colore',
                    'date_proposition',
                    'created_at',
                    'updated_at',
                )
            },
        ),
    )

    @admin.display(description='Statut')
    def statut_colore(self, obj):

        couleurs = {
            'proposee': '#F0AD4E',
            'acceptee': '#5CB85C',
            'refusee': '#D9534F',
            'retiree': '#777777',
        }

        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
            couleurs.get(obj.statut, '#999999'),
            obj.get_statut_display(),
        )

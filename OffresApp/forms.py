from django import forms

from EntreprisesApp.models import Entreprise
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule

from .models import Offre


class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        fields = ("expedition", "vehicule", "prix", "delai_jours")

    def __init__(self, *args, transporteur: Entreprise, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.transporteur = transporteur
        self.fields["expedition"].queryset = Expedition.objects.filter(
            statut="publiee"
        ).order_by("-created_at")
        self.fields["vehicule"].queryset = Vehicule.objects.filter(
            entreprise=transporteur,
            disponible=True,
        ).order_by("immatriculation")

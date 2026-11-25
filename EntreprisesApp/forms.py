from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Entreprise, Utilisateur


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ("username", "email", "telephone")


class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        fields = ("raison_social", "matricule_fiscal", "type_entreprise", "adresse")


class EntrepriseUpdateForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        fields = ("raison_social", "matricule_fiscal", "adresse")

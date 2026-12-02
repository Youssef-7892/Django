from rest_framework import serializers

from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entreprise
        fields = "__all__"
        read_only_fields = (
            "raison_social",
            "matricule_fiscal",
            "type_entreprise",
            "adresse",
            "created_at",
            "updated_at",
            "gerant",
        )

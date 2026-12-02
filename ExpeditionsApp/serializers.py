import copy
from datetime import date

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Expedition


class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expedition
        fields = "__all__"
        read_only_fields = (
            "reference",
            "created_at",
            "updated_at",
            "entreprise",
        )

    def validate_date_souhaitee(self, value):
        if value < date.today():
            raise serializers.ValidationError(
                "La date souhaitée ne peut pas être dans le passé."
            )
        return value

    def validate(self, attrs):
        instance = copy.copy(self.instance) if self.instance else Expedition()
        for field, value in attrs.items():
            setattr(instance, field, value)

        ville_depart = attrs.get(
            "ville_depart",
            self.instance.ville_depart if self.instance else None,
        )
        ville_arrivee = attrs.get(
            "ville_arrivee",
            self.instance.ville_arrivee if self.instance else None,
        )
        if (
            ville_depart is not None
            and ville_arrivee is not None
            and "".join(ville_depart.split()).casefold()
            == "".join(ville_arrivee.split()).casefold()
        ):
            raise serializers.ValidationError(
                {
                    "ville_arrivee": (
                        "Les villes de départ et d'arrivée doivent être différentes."
                    )
                }
            )

        try:
            instance.clean()
        except DjangoValidationError as exc:
            detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
            raise serializers.ValidationError(detail) from exc
        return attrs

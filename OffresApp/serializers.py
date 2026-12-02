import copy

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from EntreprisesApp.api_permissions import get_user_company

from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = "__all__"
        read_only_fields = (
            "date_proposition",
            "created_at",
            "updated_at",
            "transporteur",
        )

    def validate(self, attrs):
        instance = copy.copy(self.instance) if self.instance else Offre()
        request = self.context.get("request")
        if self.instance is None and request is not None:
            instance.transporteur = get_user_company(request.user)
        for field, value in attrs.items():
            setattr(instance, field, value)

        try:
            instance.clean()
        except DjangoValidationError as exc:
            detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
            raise serializers.ValidationError(detail) from exc
        return attrs

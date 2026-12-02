from rest_framework import viewsets

from EntreprisesApp.api_permissions import (
    OffrePermission,
    get_user_company,
    is_api_administrator,
)
from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = Offre.objects.all()
    serializer_class = OffreSerializer
    permission_classes = (OffrePermission,)

    def get_queryset(self):
        user = self.request.user
        if is_api_administrator(user):
            return Offre.objects.all()
        company = get_user_company(user)
        if company is None:
            return Offre.objects.none()
        if user.role == "transporteur" and company.type_entreprise == "transporteur":
            return Offre.objects.filter(transporteur=company)
        if user.role == "chargeur" and company.type_entreprise == "chargeur":
            return Offre.objects.filter(expedition__entreprise=company)
        return Offre.objects.none()

    def perform_create(self, serializer):
        serializer.save(transporteur=get_user_company(self.request.user))

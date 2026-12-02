from rest_framework import viewsets

from EntreprisesApp.api_permissions import VehiculePermission, get_user_company
from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer
    permission_classes = (VehiculePermission,)

    def perform_create(self, serializer):
        serializer.save(entreprise=get_user_company(self.request.user))

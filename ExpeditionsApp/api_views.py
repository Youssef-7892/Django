from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from EntreprisesApp.api_permissions import (
    ExpeditionPermission,
    get_user_company,
    is_api_administrator,
)
from OffresApp.serializers import OffreSerializer

from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionList(APIView):
    def get(self, request):
        expeditions = Expedition.objects.all()
        serializer = ExpeditionSerializer(expeditions, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ExpeditionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ExpeditionDetail(APIView):
    def get_object(self, pk):
        return get_object_or_404(Expedition, pk=pk)

    def get(self, request, pk):
        serializer = ExpeditionSerializer(self.get_object(pk))
        return Response(serializer.data)

    def put(self, request, pk):
        serializer = ExpeditionSerializer(self.get_object(pk), data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        serializer = ExpeditionSerializer(
            self.get_object(pk), data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        self.get_object(pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all()
    serializer_class = ExpeditionSerializer
    permission_classes = (ExpeditionPermission,)

    def perform_create(self, serializer):
        serializer.save(entreprise=get_user_company(self.request.user))

    @action(detail=True, methods=["get"], url_path="offres")
    def offres(self, request, pk=None):
        expedition = self.get_object()
        company = get_user_company(request.user)
        if not is_api_administrator(request.user) and (
            company is None
            or request.user.role != "chargeur"
            or company.pk != expedition.entreprise_id
        ):
            raise PermissionDenied(
                "Seul le chargeur propriétaire ou un administrateur peut consulter ces offres."
            )
        serializer = OffreSerializer(expedition.offres.all(), many=True)
        return Response(serializer.data)
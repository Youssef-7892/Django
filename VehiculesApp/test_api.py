from rest_framework import status
from rest_framework.test import APITestCase

from EntreprisesApp.models import Entreprise, Utilisateur


class VehiculeApiTests(APITestCase):
    def setUp(self):
        user = Utilisateur.objects.create_user(
            username="api-transporteur-vehicule",
            email="api-transporteur-vehicule@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
            role="transporteur",
        )
        self.transporteur = Entreprise.objects.create(
            raison_social="Transporteur Véhicule API",
            matricule_fiscal="1234567AAM001",
            type_entreprise="transporteur",
            adresse="18 avenue des Transporteurs, Tunis",
            gerant=user,
        )
        self.url = "/api/vehicules/"
        self.payload = {
            "immatriculation": "TUN4567",
            "type_vehicule": "camionnette",
            "capacite_kg": 1000,
            "disponible": True,
            "entreprise": self.transporteur.pk,
        }
        self.client.force_authenticate(user=user)

    def test_vehicle_crud(self):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        detail_url = f"{self.url}{response.data['id']}/"
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.get(detail_url).status_code, status.HTTP_200_OK
        )

        updated_payload = {**self.payload, "capacite_kg": 1200}
        self.assertEqual(
            self.client.put(detail_url, updated_payload, format="json").status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                detail_url, {"disponible": False}, format="json"
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_vehicle_must_belong_to_a_transport_company(self):
        chargeur_user = Utilisateur.objects.create_user(
            username="api-chargeur-vehicule",
            email="api-chargeur-vehicule@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
            role="chargeur",
        )
        chargeur = Entreprise.objects.create(
            raison_social="Chargeur Véhicule API",
            matricule_fiscal="1234569AAM001",
            type_entreprise="chargeur",
            adresse="20 avenue du Commerce, Sousse",
            gerant=chargeur_user,
        )
        self.payload["entreprise"] = chargeur.pk
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["entreprise"], self.transporteur.pk)
        self.client.force_authenticate(user=chargeur_user)
        self.assertEqual(
            self.client.post(self.url, self.payload, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from EntreprisesApp.models import Entreprise, Utilisateur


class ExpeditionApiTests(APITestCase):
    def setUp(self):
        self.chargeur_user = Utilisateur.objects.create_user(
            username="api-chargeur",
            email="api-chargeur@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.chargeur = Entreprise.objects.create(
            raison_social="Chargeur API",
            matricule_fiscal="1234567AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue des Chargeurs, Tunis",
            gerant=self.chargeur_user,
        )
        self.transporteur_user = Utilisateur.objects.create_user(
            username="api-transporteur",
            email="api-transporteur@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
            role="transporteur",
        )
        self.transporteur = Entreprise.objects.create(
            raison_social="Transporteur API",
            matricule_fiscal="1234568AAM001",
            type_entreprise="transporteur",
            adresse="22 boulevard du Commerce, Sousse",
            gerant=self.transporteur_user,
        )
        self.url = "/api/expeditions/"
        self.payload = {
            "date_souhaitee": (date.today() + timedelta(days=5)).isoformat(),
            "ville_depart": "Sfax",
            "ville_arrivee": "Tunis",
            "poids_kg": "850.000",
            "description": "Palettes de céramique",
            "entreprise": self.chargeur.pk,
        }
        self.client.force_authenticate(user=self.chargeur_user)

    def test_router_exposes_expedition_crud(self):
        create_response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(create_response.data["reference"].startswith("EXP-"))
        detail_url = f"{self.url}{create_response.data['id']}/"

        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.get(detail_url).status_code, status.HTTP_200_OK
        )

        invalid_patch_response = self.client.patch(
            detail_url, {"ville_arrivee": "  sFaX "}, format="json"
        )
        self.assertEqual(
            invalid_patch_response.status_code, status.HTTP_400_BAD_REQUEST
        )
        self.assertEqual(
            self.client.get(detail_url).data["ville_arrivee"], "Tunis"
        )

        patch_response = self.client.patch(
            detail_url, {"description": "Description modifiée"}, format="json"
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_response.data["description"], "Description modifiée")

        put_response = self.client.put(
            detail_url, self.payload, format="json"
        )
        self.assertEqual(put_response.status_code, status.HTTP_200_OK)

        put_response = self.client.put(
            detail_url, {"description": "Payload incomplet"}, format="json"
        )
        self.assertEqual(put_response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code, status.HTTP_404_NOT_FOUND
        )

    def test_invalid_business_and_api_rules_return_400(self):
        invalid_payloads = (
            {**self.payload, "poids_kg": "-5"},
            {**self.payload, "poids_kg": "0"},
            {**self.payload, "ville_arrivee": "  sFaX "},
            {
                **self.payload,
                "date_souhaitee": (date.today() - timedelta(days=1)).isoformat(),
            },
        )

        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                response = self.client.post(self.url, payload, format="json")
                self.assertEqual(
                    response.status_code, status.HTTP_400_BAD_REQUEST
                )

        self.assertEqual(self.client.get(f"{self.url}999999/").status_code, 404)

    def test_authentication_and_company_ownership_are_enforced(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.client.force_authenticate(user=self.transporteur_user)
        self.assertEqual(
            self.client.post(self.url, self.payload, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.client.force_authenticate(user=self.chargeur_user)
        spoofed_payload = {**self.payload, "entreprise": self.transporteur.pk}
        response = self.client.post(self.url, spoofed_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["entreprise"], self.chargeur.pk)

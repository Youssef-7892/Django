from datetime import date, timedelta

from rest_framework import status
from rest_framework.test import APITestCase

from EntreprisesApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from .models import Offre
from VehiculesApp.models import Vehicule


class OffreApiTests(APITestCase):
    def setUp(self):
        chargeur_user = Utilisateur.objects.create_user(
            username="api-chargeur-offre",
            email="api-chargeur-offre@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.chargeur = Entreprise.objects.create(
            raison_social="Chargeur Offre API",
            matricule_fiscal="1234567AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue du Commerce, Tunis",
            gerant=chargeur_user,
        )
        transporteur_user = Utilisateur.objects.create_user(
            username="api-transporteur-offre",
            email="api-transporteur-offre@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
            role="transporteur",
        )
        self.transporteur = Entreprise.objects.create(
            raison_social="Transporteur Offre API",
            matricule_fiscal="1234568AAM001",
            type_entreprise="transporteur",
            adresse="22 boulevard du Commerce, Sousse",
            gerant=transporteur_user,
        )
        self.vehicule = Vehicule.objects.create(
            immatriculation="TUN4567",
            type_vehicule="camionnette",
            capacite_kg=1000,
            entreprise=self.transporteur,
        )
        self.expedition = Expedition.objects.create(
            date_souhaitee=date.today() + timedelta(days=5),
            ville_depart="Sfax",
            ville_arrivee="Tunis",
            poids_kg="800.000",
            description="Marchandises diverses",
            entreprise=self.chargeur,
        )
        self.url = "/api/offres/"
        self.payload = {
            "delai_jours": 4,
            "prix": "150.00",
            "expedition": self.expedition.pk,
            "vehicule": self.vehicule.pk,
            "transporteur": self.transporteur.pk,
        }
        self.client.force_authenticate(user=transporteur_user)

    def test_offer_crud_and_nested_expedition_read(self):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        offer_id = response.data["id"]
        detail_url = f"{self.url}{offer_id}/"
        nested_url = f"/api/expeditions/{self.expedition.pk}/offres/"

        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.get(detail_url).status_code, status.HTTP_200_OK
        )
        self.assertEqual(
            self.client.get(detail_url).data["transporteur"], self.transporteur.pk
        )
        self.assertEqual(
            self.client.get(nested_url).status_code, status.HTTP_403_FORBIDDEN
        )
        self.client.force_authenticate(user=self.chargeur.gerant)
        nested_response = self.client.get(nested_url)
        self.assertEqual(nested_response.status_code, status.HTTP_200_OK)
        self.assertEqual([offer["id"] for offer in nested_response.data], [offer_id])

        self.client.force_authenticate(user=self.transporteur.gerant)
        self.assertEqual(
            self.client.patch(
                detail_url, {"prix": "175.00"}, format="json"
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_offer_transporteur_cannot_be_spoofed_and_chargeur_cannot_create(self):
        self.payload["transporteur"] = self.chargeur.pk

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["transporteur"], self.transporteur.pk)
        self.client.force_authenticate(user=self.chargeur.gerant)
        self.assertEqual(
            self.client.post(self.url, self.payload, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_offer_cannot_use_another_transporters_vehicle(self):
        other_user = Utilisateur.objects.create_user(
            username="api-autre-transporteur-vehicule",
            email="api-autre-transporteur-vehicule@gmail.com",
            telephone="33333333",
            password="UnMotDePasseSolide2026!",
            role="transporteur",
        )
        other_company = Entreprise.objects.create(
            raison_social="Autre Transporteur Véhicule API",
            matricule_fiscal="1234569AAM001",
            type_entreprise="transporteur",
            adresse="30 avenue du Transport, Monastir",
            gerant=other_user,
        )
        other_vehicle = Vehicule.objects.create(
            immatriculation="TUN7890",
            type_vehicule="camionnette",
            capacite_kg=1000,
            entreprise=other_company,
        )
        self.payload["vehicule"] = other_vehicle.pk

        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("vehicule", response.data)

    def test_offers_are_scoped_to_the_authenticated_company(self):
        own_response = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(own_response.status_code, status.HTTP_201_CREATED)

        other_user = Utilisateur.objects.create_user(
            username="api-autre-transporteur",
            email="api-autre-transporteur@gmail.com",
            telephone="33333333",
            password="UnMotDePasseSolide2026!",
            role="transporteur",
        )
        other_company = Entreprise.objects.create(
            raison_social="Autre Transporteur API",
            matricule_fiscal="1234570AAM001",
            type_entreprise="transporteur",
            adresse="30 avenue du Transport, Monastir",
            gerant=other_user,
        )
        other_vehicle = Vehicule.objects.create(
            immatriculation="TUN7890",
            type_vehicule="camionnette",
            capacite_kg=1000,
            entreprise=other_company,
        )
        other_offer = Offre.objects.create(
            delai_jours=3,
            prix="140.00",
            expedition=self.expedition,
            vehicule=other_vehicle,
            transporteur=other_company,
        )

        self.client.force_authenticate(user=self.transporteur.gerant)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [offer["id"] for offer in response.data], [own_response.data["id"]]
        )
        self.assertEqual(
            self.client.get(f"{self.url}{other_offer.pk}/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.client.force_authenticate(user=self.chargeur.gerant)
        response = self.client.get(self.url)
        self.assertEqual(
            {offer["id"] for offer in response.data},
            {own_response.data["id"], other_offer.pk},
        )

        admin = Utilisateur.objects.create_user(
            username="api-administrateur-offre",
            email="api-administrateur-offre@gmail.com",
            telephone="44444444",
            password="UnMotDePasseSolide2026!",
            role="administrateur",
        )
        self.client.force_authenticate(user=admin)
        response = self.client.get(self.url)
        self.assertEqual(
            {offer["id"] for offer in response.data},
            {own_response.data["id"], other_offer.pk},
        )
        self.assertEqual(
            self.client.patch(
                f"{self.url}{other_offer.pk}/", {"prix": "145.00"}, format="json"
            ).status_code,
            status.HTTP_200_OK,
        )

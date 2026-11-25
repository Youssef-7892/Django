from django.test import TestCase
from django.urls import reverse

from EntreprisesApp.models import Entreprise, Utilisateur

from .models import Vehicule


class VehiculeAccessTests(TestCase):
    def setUp(self):
        self.transporteur = Utilisateur.objects.create_user(
            username="transporteur",
            email="transporteur@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.transporteur_company = Entreprise.objects.create(
            raison_social="Transporteur A",
            matricule_fiscal="1234567AAM001",
            type_entreprise="transporteur",
            adresse="12 rue du Transport, Tunis",
            gerant=self.transporteur,
        )
        self.autre_transporteur = Utilisateur.objects.create_user(
            username="transporteur-b",
            email="transporteur-b@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
        )
        self.autre_company = Entreprise.objects.create(
            raison_social="Transporteur B",
            matricule_fiscal="1234568AAM001",
            type_entreprise="transporteur",
            adresse="15 avenue du Transport, Tunis",
            gerant=self.autre_transporteur,
        )
        self.vehicule = Vehicule.objects.create(
            immatriculation="AA-123-BB",
            type_vehicule="camionnette",
            capacite_kg=1200,
            entreprise=self.autre_company,
        )

    def test_vehicle_create_ignores_forged_company_and_sets_current_company(self):
        self.client.force_login(self.transporteur)
        response = self.client.get(reverse("vehicules:create"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("entreprise", response.context["form"].fields)

        response = self.client.post(
            reverse("vehicules:create"),
            {
                "immatriculation": "CC-456-DD",
                "type_vehicule": "camionnette",
                "capacite_kg": 1000,
                "disponible": "on",
                "entreprise": self.autre_company.pk,
            },
        )

        self.assertEqual(response.status_code, 302)
        vehicule = Vehicule.objects.get(immatriculation="CC-456-DD")
        self.assertEqual(vehicule.entreprise, self.transporteur_company)

    def test_transporteur_cannot_edit_another_company_vehicle(self):
        self.client.force_login(self.transporteur)

        for route_name in ("vehicules:modifier", "vehicules:supprimer"):
            response = self.client.get(
                reverse(route_name, kwargs={"pk": self.vehicule.pk})
            )
            self.assertEqual(response.status_code, 404)

    def test_non_transporteur_cannot_create_a_vehicle(self):
        chargeur = Utilisateur.objects.create_user(
            username="chargeur",
            email="chargeur@gmail.com",
            telephone="33333333",
            password="UnMotDePasseSolide2026!",
        )
        Entreprise.objects.create(
            raison_social="Chargeur A",
            matricule_fiscal="1234569AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue des Chargeurs, Tunis",
            gerant=chargeur,
        )
        self.client.force_login(chargeur)

        response = self.client.get(reverse("vehicules:create"))

        self.assertEqual(response.status_code, 403)

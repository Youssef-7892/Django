from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from EntreprisesApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule

from .models import Offre


class OffreWorkflowTests(TestCase):
    def setUp(self):
        self.chargeur = Utilisateur.objects.create_user(
            username="chargeur",
            email="chargeur@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.chargeur_company = Entreprise.objects.create(
            raison_social="Chargeur A",
            matricule_fiscal="1234567AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue des Chargeurs, Tunis",
            gerant=self.chargeur,
        )
        self.transporteur = Utilisateur.objects.create_user(
            username="transporteur",
            email="transporteur@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
        )
        self.transporteur_company = Entreprise.objects.create(
            raison_social="Transporteur A",
            matricule_fiscal="1234568AAM001",
            type_entreprise="transporteur",
            adresse="12 rue du Transport, Tunis",
            gerant=self.transporteur,
        )
        self.autre_transporteur = Utilisateur.objects.create_user(
            username="transporteur-b",
            email="transporteur-b@gmail.com",
            telephone="33333333",
            password="UnMotDePasseSolide2026!",
        )
        self.autre_company = Entreprise.objects.create(
            raison_social="Transporteur B",
            matricule_fiscal="1234569AAM001",
            type_entreprise="transporteur",
            adresse="15 avenue du Transport, Tunis",
            gerant=self.autre_transporteur,
        )
        self.expedition = Expedition.objects.create(
            date_souhaitee=date.today() + timedelta(days=5),
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg=Decimal("900.000"),
            description="Livraison de test",
            entreprise=self.chargeur_company,
        )
        self.vehicule = Vehicule.objects.create(
            immatriculation="AA-111-AA",
            type_vehicule="camionnette",
            capacite_kg=1200,
            entreprise=self.transporteur_company,
        )
        self.autre_vehicule = Vehicule.objects.create(
            immatriculation="BB-222-BB",
            type_vehicule="camionnette",
            capacite_kg=1200,
            entreprise=self.autre_company,
        )

    def create_offer(self, transporteur, vehicule, expedition=None):
        return Offre.objects.create(
            expedition=expedition or self.expedition,
            transporteur=transporteur,
            vehicule=vehicule,
            prix=Decimal("125.00"),
            delai_jours=2,
        )

    def test_acceptance_assigns_expedition_rejects_competing_offers_and_uses_vehicle(self):
        selected = self.create_offer(self.transporteur_company, self.vehicule)
        competing = self.create_offer(self.autre_company, self.autre_vehicule)

        selected.statut = "acceptee"
        selected.save()

        self.expedition.refresh_from_db()
        competing.refresh_from_db()
        self.vehicule.refresh_from_db()
        self.assertEqual(self.expedition.statut, "attribuee")
        self.assertEqual(competing.statut, "refusee")
        self.assertFalse(self.vehicule.disponible)

    def test_transport_offer_form_does_not_expose_owner_or_status(self):
        self.client.force_login(self.transporteur)
        response = self.client.get(reverse("offres:ajouter"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("transporteur", response.context["form"].fields)
        self.assertNotIn("statut", response.context["form"].fields)

        response = self.client.post(
            reverse("offres:ajouter"),
            {
                "expedition": self.expedition.pk,
                "vehicule": self.vehicule.pk,
                "prix": "150.00",
                "delai_jours": 3,
                "transporteur": self.autre_company.pk,
                "statut": "acceptee",
            },
        )

        self.assertEqual(response.status_code, 302)
        offer = Offre.objects.get(prix=Decimal("150.00"))
        self.assertEqual(offer.transporteur, self.transporteur_company)
        self.assertEqual(offer.statut, "proposee")

    def test_accepted_offer_cannot_be_submitted_as_a_new_offer(self):
        offer = Offre(
            expedition=self.expedition,
            transporteur=self.transporteur_company,
            vehicule=self.vehicule,
            prix=Decimal("125.00"),
            delai_jours=2,
            statut="acceptee",
        )

        with self.assertRaises(ValidationError):
            offer.full_clean()

    def test_offer_string_uses_the_current_enterprise_field(self):
        offer = self.create_offer(self.transporteur_company, self.vehicule)

        self.assertIn("Transporteur A", str(offer))

    def test_only_the_owning_shipper_can_accept_an_offer(self):
        offer = self.create_offer(self.transporteur_company, self.vehicule)
        self.client.force_login(self.chargeur)

        response = self.client.post(
            reverse("offres:accepter", kwargs={"pk": offer.pk})
        )

        self.assertEqual(response.status_code, 302)
        offer.refresh_from_db()
        self.expedition.refresh_from_db()
        self.assertEqual(offer.statut, "acceptee")
        self.assertEqual(self.expedition.statut, "attribuee")

    def test_transporteur_cannot_edit_or_delete_another_company_offer(self):
        offer = self.create_offer(self.transporteur_company, self.vehicule)
        self.client.force_login(self.autre_transporteur)

        for route_name in ("offres:modifier", "offres:supprimer"):
            response = self.client.get(
                reverse(route_name, kwargs={"pk": offer.pk})
            )
            self.assertEqual(response.status_code, 404)

    def test_staff_can_open_admin_integrity_dashboard(self):
        staff_user = Utilisateur.objects.create_user(
            username="operations",
            email="operations@gmail.com",
            telephone="44444444",
            password="UnMotDePasseSolide2026!",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.get(reverse("admin:health_check"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Offres incompatibles avec le statut")


class FullMarketplaceWorkflowTests(TestCase):
    def register_company(self, client, username, email, phone, fiscal, company_type, name):
        response = client.post(
            reverse("utilisateurs:inscription"),
            {
                "username": username,
                "email": email,
                "telephone": phone,
                "password1": "UnMotDePasseSolide2026!",
                "password2": "UnMotDePasseSolide2026!",
            },
        )
        self.assertEqual(response.status_code, 302)

        response = client.post(
            reverse("entreprises:ajouter"),
            {
                "raison_social": name,
                "matricule_fiscal": fiscal,
                "type_entreprise": company_type,
                "adresse": "18 avenue du Transport, Tunis",
            },
        )
        self.assertEqual(response.status_code, 302)

    def test_registration_vehicle_offer_acceptance_and_logout(self):
        transporteur = Client()
        self.register_company(
            transporteur,
            "transporteur-e2e",
            "transporteur-e2e@gmail.com",
            "55555555",
            "1234567AAM011",
            "transporteur",
            "Transporteur E2E",
        )
        response = transporteur.post(
            reverse("vehicules:create"),
            {
                "immatriculation": "EE-111-EE",
                "type_vehicule": "camionnette",
                "capacite_kg": 1200,
                "disponible": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        vehicule = Vehicule.objects.get(immatriculation="EE-111-EE")

        chargeur = Client()
        self.register_company(
            chargeur,
            "chargeur-e2e",
            "chargeur-e2e@gmail.com",
            "66666666",
            "1234567AAM012",
            "chargeur",
            "Chargeur E2E",
        )
        response = chargeur.post(
            reverse("expeditions:ajouter"),
            {
                "ville_depart": "Tunis",
                "ville_arrivee": "Sfax",
                "poids_kg": "900.000",
                "date_souhaitee": (date.today() + timedelta(days=5)).isoformat(),
                "description": "Livraison de bout en bout",
            },
        )
        self.assertEqual(response.status_code, 302)
        expedition = Expedition.objects.get(ville_arrivee="Sfax")

        response = transporteur.post(
            reverse("offres:ajouter"),
            {
                "expedition": expedition.pk,
                "vehicule": vehicule.pk,
                "prix": "175.00",
                "delai_jours": 2,
            },
        )
        self.assertRedirects(
            response,
            reverse("expeditions:detail", kwargs={"reference": expedition.reference}),
            fetch_redirect_response=False,
        )
        offre = Offre.objects.get(expedition=expedition)

        response = chargeur.post(
            reverse("offres:accepter", kwargs={"pk": offre.pk})
        )
        self.assertRedirects(
            response,
            reverse("expeditions:detail", kwargs={"reference": expedition.reference}),
            fetch_redirect_response=False,
        )
        offre.refresh_from_db()
        expedition.refresh_from_db()
        vehicule.refresh_from_db()
        self.assertEqual(offre.statut, "acceptee")
        self.assertEqual(expedition.statut, "attribuee")
        self.assertFalse(vehicule.disponible)

        self.assertEqual(transporteur.get(reverse("logout")).status_code, 405)
        response = transporteur.post(reverse("logout"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("expeditions:liste"))
        response = transporteur.get(reverse("vehicules:create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

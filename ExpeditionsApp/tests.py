from datetime import date, timedelta
from unittest.mock import Mock

from django.test import RequestFactory, TestCase
from django.urls import reverse

from EntreprisesApp.models import Entreprise, Utilisateur
from myProject.admin_site import transconnect_admin_site

from .admin import ExpeditionAdmin
from .models import Expedition


class ExpeditionAccessTests(TestCase):
    def setUp(self):
        self.chargeur = Utilisateur.objects.create_user(
            username="chargeur",
            email="chargeur@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.company = Entreprise.objects.create(
            raison_social="Chargeur A",
            matricule_fiscal="1234567AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue des Chargeurs, Tunis",
            gerant=self.chargeur,
        )
        self.expedition = Expedition.objects.create(
            date_souhaitee=date.today() + timedelta(days=4),
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg="800.000",
            description="Transport de marchandises diverses",
            entreprise=self.company,
        )

    def test_sidebar_hides_workspaces_until_login(self):
        response = self.client.get(reverse("expeditions:liste"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "VOTRE COMPTE")
        self.assertNotContains(response, "ESPACE DE TRAVAIL")
        self.assertContains(response, "Se connecter")
        self.assertContains(response, "Créer un compte")
        navigation = response.content.decode().split(
            '<nav class="main-nav"', maxsplit=1
        )[1].split("</nav>", maxsplit=1)[0]
        for route_name in (
            "expeditions:liste",
            "entreprises:liste",
            "vehicules:list",
            "offres:liste",
        ):
            self.assertNotIn(f'href="{reverse(route_name)}"', navigation)

        self.client.force_login(self.chargeur)
        response = self.client.get(reverse("expeditions:liste"))

        self.assertContains(response, "ESPACE DE TRAVAIL")
        for route_name in (
            "expeditions:liste",
            "entreprises:liste",
            "vehicules:list",
            "offres:liste",
        ):
            self.assertContains(response, f'href="{reverse(route_name)}"')

    def test_create_uses_current_company_and_does_not_expose_status(self):
        self.client.force_login(self.chargeur)
        response = self.client.get(reverse("expeditions:ajouter"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("entreprise", response.context["form"].fields)
        self.assertNotIn("statut", response.context["form"].fields)
        self.assertNotIn("reference", response.context["form"].fields)

        response = self.client.post(
            reverse("expeditions:ajouter"),
            {
                "ville_depart": "Tunis",
                "ville_arrivee": "Gabès",
                "poids_kg": "500.000",
                "date_souhaitee": (date.today() + timedelta(days=8)).isoformat(),
                "description": "Un chargement de test",
                "statut": "livree",
                "entreprise": self.company.pk,
            },
        )

        self.assertEqual(response.status_code, 302)
        expedition = Expedition.objects.get(ville_arrivee="Gabès")
        self.assertEqual(expedition.entreprise, self.company)
        self.assertEqual(expedition.statut, "publiee")
        self.assertTrue(expedition.reference.startswith(f"EXP-{date.today():%y}-"))

    def test_chargeur_cannot_edit_another_company_expedition(self):
        other_user = Utilisateur.objects.create_user(
            username="autre-chargeur",
            email="autre-chargeur@gmail.com",
            telephone="22222222",
            password="UnMotDePasseSolide2026!",
        )
        Entreprise.objects.create(
            raison_social="Chargeur B",
            matricule_fiscal="1234568AAM001",
            type_entreprise="chargeur",
            adresse="22 boulevard du Commerce, Sousse",
            gerant=other_user,
        )
        self.client.force_login(other_user)

        for route_name in ("expeditions:modifier", "expeditions:supprimer"):
            response = self.client.get(
                reverse(
                    route_name,
                    kwargs={"reference": self.expedition.reference},
                )
            )
            self.assertEqual(response.status_code, 404)


class ExpeditionAdminActionTests(TestCase):
    def test_close_action_only_changes_in_progress_expeditions(self):
        company_user = Utilisateur.objects.create_user(
            username="chargeur-admin-test",
            email="admin-test@gmail.com",
            telephone="33333333",
            password="UnMotDePasseSolide2026!",
            is_staff=True,
        )
        company = Entreprise.objects.create(
            raison_social="Chargeur Admin",
            matricule_fiscal="1234569AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue des Chargeurs, Tunis",
            gerant=company_user,
        )
        in_progress = Expedition.objects.create(
            date_souhaitee=date.today(),
            ville_depart="Tunis",
            ville_arrivee="Sfax",
            poids_kg="100.000",
            entreprise=company,
            statut="en_cours",
        )
        published = Expedition.objects.create(
            date_souhaitee=date.today(),
            ville_depart="Tunis",
            ville_arrivee="Sousse",
            poids_kg="100.000",
            entreprise=company,
        )
        request = RequestFactory().post("/admin/ExpeditionsApp/expedition/")
        request.user = company_user
        request._messages = Mock()
        model_admin = ExpeditionAdmin(Expedition, transconnect_admin_site)

        model_admin.cloturer_expeditions(request, Expedition.objects.all())

        in_progress.refresh_from_db()
        published.refresh_from_db()
        self.assertEqual(in_progress.statut, "livree")
        self.assertEqual(published.statut, "publiee")

from django.test import TestCase
from django.urls import reverse

from .models import Entreprise, Utilisateur


class RegistrationWorkflowTests(TestCase):
    def test_registration_creates_user_and_company_without_exposing_privileges(self):
        registration_url = reverse("utilisateurs:inscription")
        response = self.client.get(registration_url)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("role", response.context["form"].fields)
        self.assertNotIn("is_staff", response.context["form"].fields)
        self.assertNotIn("is_superuser", response.context["form"].fields)

        response = self.client.post(
            registration_url,
            {
                "username": "transporteuse",
                "email": "transporteuse@gmail.com",
                "telephone": "12345678",
                "password1": "UnMotDePasseSolide2026!",
                "password2": "UnMotDePasseSolide2026!",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        user = Utilisateur.objects.get(username="transporteuse")
        self.assertTrue(response.context["user"].is_authenticated)
        self.assertTrue(user.user_id.endswith("00"))

        response = self.client.post(
            reverse("entreprises:ajouter"),
            {
                "raison_social": "Transport TransConnect",
                "matricule_fiscal": "1234567AAM001",
                "type_entreprise": "transporteur",
                "adresse": "12 rue du Transport, Tunis",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        entreprise = Entreprise.objects.get(gerant=user)
        self.assertEqual(entreprise.type_entreprise, "transporteur")
        user.refresh_from_db()
        self.assertEqual(user.role, "transporteur")

    def test_email_domain_is_validated_case_insensitively(self):
        user = Utilisateur(
            username="mailcase",
            email="mailcase@GMAIL.COM",
            telephone="12345678",
        )
        user.set_password("UnMotDePasseSolide2026!")
        user.save()

        self.assertTrue(user.user_id.endswith("00"))

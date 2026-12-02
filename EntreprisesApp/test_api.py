from base64 import b64encode

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Entreprise, Utilisateur


class EntrepriseApiTests(APITestCase):
    def setUp(self):
        user = Utilisateur.objects.create_user(
            username="api-entreprise",
            email="api-entreprise@gmail.com",
            telephone="11111111",
            password="UnMotDePasseSolide2026!",
        )
        self.entreprise = Entreprise.objects.create(
            raison_social="Entreprise API",
            matricule_fiscal="1234567AAM001",
            type_entreprise="chargeur",
            adresse="18 avenue du Commerce, Tunis",
            gerant=user,
        )
        self.url = "/api/entreprises/"
        self.user = user
        self.client.force_authenticate(user=user)

    def test_enterprises_are_read_only(self):
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        detail_response = self.client.get(f"{self.url}{self.entreprise.pk}/")

        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            detail_response.data["raison_social"], "Entreprise API"
        )
        self.assertNotIn("password", detail_response.data)
        self.assertEqual(
            self.client.post(self.url, {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_token_and_jwt_authentication_endpoints(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)

        credentials = {
            "username": self.user.username,
            "password": "UnMotDePasseSolide2026!",
        }
        token_response = self.client.post(
            "/api/auth/token/", credentials, format="json"
        )
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)
        self.assertTrue(token_response.data["token"])
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token_response.data['token']}"
        )
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)

        basic_credentials = b64encode(
            f"{self.user.username}:UnMotDePasseSolide2026!".encode()
        ).decode()
        self.client.credentials(HTTP_AUTHORIZATION=f"Basic {basic_credentials}")
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        self.client.credentials()
        self.assertTrue(
            self.client.login(
                username=self.user.username,
                password="UnMotDePasseSolide2026!",
            )
        )
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)
        self.client.logout()

        jwt_response = self.client.post(
            "/api/auth/jwt/", credentials, format="json"
        )
        self.assertEqual(jwt_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", jwt_response.data)
        self.assertIn("refresh", jwt_response.data)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {jwt_response.data['access']}"
        )
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_200_OK)

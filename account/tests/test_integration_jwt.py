from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from account.models import Account


class RegisterIntegrationTests(APITestCase):

    def test_full_auth_flow(self):
       
       
        register_url = reverse("register")
        register_data = {
            "email": "integration@test.com",
            "username": "integration_user",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }

        register_response = self.client.post(register_url, register_data, format="json")
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Account.objects.filter(email="integration@test.com").exists())

        

        register_url = reverse("register")
        register_data = {
            "email": "integration@test.com",
            "username": "integration_user",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }

        register_response = self.client.post(register_url, register_data, format="json")
        self.assertEqual(register_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(Account.objects.filter(email="integration@test.com").exists())

        
        login_url = reverse("token_obtain_pair")
        login_data = {
            "email": "integration@test.com",
            "password": "StrongPass123!"
        }

        login_response = self.client.post(login_url, login_data, format="json")
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
        self.assertIn("refresh", login_response.data)

        access_token = login_response.data["access"]

        
        profile_url = reverse("profile")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        profile_response = self.client.get(profile_url)
        self.assertEqual(profile_response.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_response.data["email"], "integration@test.com")
        self.assertEqual(profile_response.data["username"], "integration_user")




    def test_profile_requires_authentication(self):
        profile_url = reverse("profile")

        response = self.client.get(profile_url)



        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    def test_login_wrong_password(self):
        Account.objects.create_user(
            email="wrongpass@test.com",
            username="wronguser",
            password="CorrectPass123"
        )

        login_url = reverse("token_obtain_pair")
        data = {
            "email": "wrongpass@test.com",
            "password": "WrongPass!!"
        }

        response = self.client.post(login_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from account.models import Account


class RegisterViewTests(APITestCase):
    def test_user_can_register(self):
        url = reverse("register")  
        data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Account.objects.filter(email="test@example.com").exists())


    def test_register_password_mismatch(self):
        url = reverse("register")

        data = {
            "email": "test2@example.com",
            "username": "user2",
            "password": "Pass123!",
            "password2": "Pass1234!",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = Account.objects.create_user(
            email="login@test.com",
            username="loginuser",
            password="TestPassword123"
        )

    def test_user_can_login(self):
        url = reverse("token_obtain_pair")  

        data = {
            "email": "login@test.com",
            "password": "TestPassword123"
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

class ProfileViewTests(APITestCase):
    def setUp(self):
        self.user = Account.objects.create_user(
            email="profile@test.com",
            username="profileuser",
            password="ProfilePass123"
        )

    def authenticate(self):
        self.client.force_authenticate(user=self.user)

    def test_authenticated_user_can_see_profile(self):
        self.authenticate()
        url = reverse("profile")

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.user.email)

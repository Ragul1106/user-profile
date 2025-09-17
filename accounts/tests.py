from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token


class UserProfileTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("register-list")  
        self.login_url = reverse("login")
        self.profile_v1_url = "/api/v1/profile/me/"
        self.profile_v2_url = "/api/v2/profile/me/"
        self.user_data = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "strongpass",
        }
        self.user = User.objects.create_user(
            username="bob", email="bob@example.com", password="pass1234"
        )
        self.token, _ = Token.objects.get_or_create(user=self.user)
        self.auth_header = {"HTTP_AUTHORIZATION": f"Token {self.token.key}"}

    def test_registration_and_login_returns_token(self):
        # Register
        resp = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", resp.data)
        # Login
        resp2 = self.client.post(
            self.login_url,
            {
                "username": self.user_data["username"],
                "password": self.user_data["password"],
            },
        )
        self.assertEqual(resp2.status_code, status.HTTP_200_OK)
        self.assertIn("token", resp2.data)

    def test_unauthorized_access_to_profile(self):
        resp = self.client.get(self.profile_v1_url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_versioned_endpoints_return_different_fields(self):
        resp_v1 = self.client.get(self.profile_v1_url, **self.auth_header)
        self.assertEqual(resp_v1.status_code, status.HTTP_200_OK)
        self.assertSetEqual(set(resp_v1.data.keys()), {"username", "email"})

        resp_v2 = self.client.get(self.profile_v2_url, **self.auth_header)
        self.assertEqual(resp_v2.status_code, status.HTTP_200_OK)
        self.assertSetEqual(
            set(resp_v2.data.keys()), {"username", "email", "bio", "location"}
        )

    def test_profile_update_and_delete(self):
        payload = {
            "bio": "Hello world",
            "location": "Earth",
            "email": "bob+new@example.com",
        }
        
        resp = self.client.put(
            self.profile_v2_url, payload, format="json", **self.auth_header
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["bio"], "Hello world")
        self.assertEqual(resp.data["location"], "Earth")

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "bob+new@example.com")

        resp2 = self.client.delete(self.profile_v2_url, **self.auth_header)
        self.assertEqual(resp2.status_code, status.HTTP_204_NO_CONTENT)

    def test_throttle_user_rate_limit_exceeded(self):
        u = User.objects.create_user(username="throttle", password="x")
        token, _ = Token.objects.get_or_create(user=u)
        headers = {"HTTP_AUTHORIZATION": f"Token {token.key}"}
        success_codes = 0
        for i in range(6):  
            resp = self.client.get(self.profile_v1_url, **headers)
            if resp.status_code == status.HTTP_200_OK:
                success_codes += 1
            elif resp.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
                self.assertEqual(i, 5)  
                return
            else:
                self.fail(f"Unexpected status: {resp.status_code}")
        self.fail("Throttle did not return 429 after limit exceeded")

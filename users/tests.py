from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cliente", password="ClaveSegura123")

    def test_login_url_points_to_web_form(self):
        self.assertEqual(reverse("users:login"), "/users/login/")

    def test_login_page_renders(self):
        response = self.client.get(reverse("users:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_redirects_to_index(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "cliente", "password": "ClaveSegura123"},
        )
        self.assertRedirects(response, reverse("index"))

    def test_login_respects_next_url(self):
        next_url = reverse("booking")
        response = self.client.post(
            f"{reverse('users:login')}?next={next_url}",
            {"username": "cliente", "password": "ClaveSegura123", "next": next_url},
        )
        self.assertRedirects(response, next_url)

    def test_login_invalid_credentials(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "cliente", "password": "incorrecta"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Iniciar sesión")

    def test_register_logs_in_and_redirects(self):
        response = self.client.post(
            reverse("users:register"),
            {"username": "nuevo", "password1": "ClaveSegura123", "password2": "ClaveSegura123"},
        )
        self.assertRedirects(response, reverse("index"))
        user = User.objects.get(username="nuevo")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_logout_post_redirects(self):
        self.client.login(username="cliente", password="ClaveSegura123")
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, reverse("index"))

    def test_djoser_token_api_still_works(self):
        response = self.client.post(
            "/auth/token/login",
            data={"username": "cliente", "password": "ClaveSegura123"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("auth_token", response.json())

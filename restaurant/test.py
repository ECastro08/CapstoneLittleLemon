from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Booking, Menu

class MenuTest(TestCase):
    def test_get_item(self):
        item = Menu.objects.create(title="IceCream", price=80, inventory=100)
        self.assertEqual(str(item), "IceCream : 80")

class BookingViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="cliente", password="ClaveSegura123")
        self.booking_url = reverse("booking")
        self.menu_item = Menu.objects.create(title="Pasta", price=10, inventory=20)

    def test_booking_requires_login(self):
        response = self.client.get(self.booking_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response.url)

    def test_authenticated_user_can_open_booking_page(self):
        self.client.force_login(self.user)
        response = self.client.get(self.booking_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reservar una mesa")
        self.assertContains(response, "Mis reservas")

    def test_create_booking_with_menu(self):
        self.client.force_login(self.user)
        fecha = (timezone.localdate() + timedelta(days=1)).isoformat()
        response = self.client.post(
            self.booking_url,
            {"name": "Mesa familia", "guest": 4, "date": fecha, "menu_item": self.menu_item.id},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        booking = Booking.objects.get(name="Mesa familia")
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.menu_item, self.menu_item)
        self.assertContains(response, "Pasta")

    def test_my_bookings_page_shows_only_user_bookings(self):
        other = User.objects.create_user(username="otro", password="ClaveSegura123")
        Booking.objects.create(user=other, name="Ajena", guest=2, date=timezone.localdate())
        Booking.objects.create(user=self.user, name="Mia", guest=3, date=timezone.localdate())
        self.client.force_login(self.user)
        response = self.client.get(reverse("my_bookings"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mia")
        self.assertNotContains(response, "Ajena")

    def test_past_date_is_rejected(self):
        self.client.force_login(self.user)
        fecha = (timezone.localdate() - timedelta(days=1)).isoformat()
        response = self.client.post(self.booking_url, {"name": "Pasado", "guest": 2, "date": fecha})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Booking.objects.filter(name="Pasado").exists())

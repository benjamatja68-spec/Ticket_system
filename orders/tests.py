from django.test import Client, TestCase
from django.urls import reverse

from events.models import Category, Event
from .models import Order


class BookingTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Rock")
        self.event = Event.objects.create(title="Live", category=self.category,
                                          price=500, available_tickets=2)
        self.url = reverse("order-create", args=[self.event.pk])
        self.data = {"customer_email": "test@example.com", "quantity": 2}

    def test_catalog(self):
        Event.objects.create(title="Live 2", category=self.category, price=100)
        with self.assertNumQueries(1):
            self.assertContains(self.client.get("/"), "Rock", count=2)
        self.category.delete()
        detail = self.client.get(reverse("event-detail", args=[self.event.pk]))
        self.assertContains(detail, "ไม่ระบุหมวดหมู่")

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertContains(client.get(self.url), "csrfmiddlewaretoken")
        self.assertEqual(client.post(self.url, self.data).status_code, 403)

    def test_invalid(self):
        for change in [{"quantity": 0}, {"quantity": 3}, {"customer_email": "bad"}]:
            response = self.client.post(self.url, self.data | change)
            self.assertTrue(response.context["form"].errors)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_tickets, 2)
        self.assertFalse(Order.objects.exists())

    def test_booking_and_refresh(self):
        response = self.client.post(self.url, self.data)
        order = Order.objects.get()
        self.assertEqual(order.event, self.event)
        self.assertRedirects(response, reverse("order-success", args=[order.pk]))
        self.client.get(response.url)
        self.client.post(self.url, self.data)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_tickets, 0)
        self.assertEqual(Order.objects.count(), 1)

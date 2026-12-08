from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from merch.models import Product


class CheckoutFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='buyer@example.com', email='buyer@example.com', password='secret123'
        )
        self.product = Product.objects.create(
            title='Открытка', slug='otkrytka-test', kind=Product.Kind.POSTCARD,
            price_standard=110, price_custom=220, is_active=True,
        )

    def add_product(self):
        self.client.post(reverse('merch:detail', args=[self.product.slug]), {
            'variant': 'standard', 'text': 'Привет', 'quantity': 1,
        })

    def test_checkout_requires_login(self):
        self.add_product()
        response = self.client.get(reverse('orders:checkout'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)

    def test_checkout_creates_order_once(self):
        self.client.force_login(self.user)
        self.add_product()
        response = self.client.post(reverse('orders:checkout'), {
            'full_name': 'Покупатель', 'email': self.user.email,
            'bank': 'Т-Банк', 'address': 'Москва, улица 1',
            'phone': '+79990000000', 'nickname': '',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.user.orders.count(), 1)
        self.assertEqual(self.user.orders.first().items.count(), 1)

    def test_user_cannot_open_another_order_payment(self):
        self.client.force_login(self.user)
        self.add_product()
        self.client.post(reverse('orders:checkout'), {
            'full_name': 'Покупатель', 'email': self.user.email,
            'bank': 'Т-Банк', 'address': 'Москва, улица 1',
            'phone': '+79990000000', 'nickname': '',
        })
        order = self.user.orders.first()
        other = get_user_model().objects.create_user(
            username='other@example.com', email='other@example.com', password='secret123'
        )
        self.client.force_login(other)
        response = self.client.get(reverse('orders:pay', args=[order.token]))
        self.assertEqual(response.status_code, 404)

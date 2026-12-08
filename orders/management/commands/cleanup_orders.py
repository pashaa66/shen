from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order


class Command(BaseCommand):
    help = 'Удаляет неоплаченные заказы старше заданного срока'

    def add_arguments(self, parser):
        parser.add_argument('--hours', type=int, default=48)

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(hours=options['hours'])
        deleted, _ = Order.objects.filter(
            status=Order.Status.NEW, created_at__lt=cutoff
        ).delete()
        self.stdout.write(f'Удалено неоплаченных заказов: {deleted}')

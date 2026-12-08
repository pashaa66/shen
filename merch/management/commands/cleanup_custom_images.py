from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import OrderItem


class Command(BaseCommand):
    help = 'Удаляет старые пользовательские изображения, не связанные с заказами'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=7)

    def handle(self, *args, **options):
        try:
            _, files = default_storage.listdir('custom')
        except FileNotFoundError:
            self.stdout.write('Каталог custom отсутствует.')
            return

        cutoff = timezone.now().timestamp() - options['days'] * 86400
        referenced = set(
            OrderItem.objects.exclude(custom_image='')
            .values_list('custom_image', flat=True)
        )
        deleted = 0
        for name in files:
            path = f'custom/{name}'
            if path in referenced:
                continue
            modified = default_storage.get_modified_time(path).timestamp()
            if modified < cutoff:
                default_storage.delete(path)
                deleted += 1
        self.stdout.write(f'Удалено изображений: {deleted}')

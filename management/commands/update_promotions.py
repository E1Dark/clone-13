from django.core.management.base import BaseCommand
from django.utils import timezone
from your_app.models import Listing

class Command(BaseCommand):
    help = 'Обновляет статусы продвижения объявлений'

    def handle(self, *args, **options):
        # Снимаем премиум-статус с истекших объявлений
        expired_premium = Listing.objects.filter(
            promoted_until__lt=timezone.now(),
            is_premium=True
        )
        
        count = expired_premium.count()
        expired_premium.update(is_premium=False, promoted_until=None)
        
        self.stdout.write(
            self.style.SUCCESS(f'Снято премиум-статусов: {count}')
        )
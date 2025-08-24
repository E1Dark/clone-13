from django.core.management.base import BaseCommand
from listings.models import Property, PropertyImage, Amenity
from django.contrib.auth import get_user_model
import random
from django.core.files.base import ContentFile
import requests

User = get_user_model()

TITLES = [
    "Уютная квартира в центре",
    "Современный дом с участком",
    "Студия возле метро",
    "Коммерческое помещение",
    "Просторный офис в бизнес-центре",
    "Комната для студентов",
]

ADDRESSES = [
    "ул. Абая 10, Алматы",
    "пр. Назарбаева 55, Астана",
    "ул. Сатпаева 20, Алматы",
    "ул. Тауелсиздик 100, Астана",
]

CITIES = ["Алматы", "Астана", "Шымкент", "Караганда"]

DEAL_TYPES = [c[0] for c in Property.DEAL_TYPES]
PROP_TYPES = [c[0] for c in Property.PROP_TYPES]

IMAGES = [
    "https://picsum.photos/600/400?random=1",
    "https://picsum.photos/600/400?random=2",
    "https://picsum.photos/600/400?random=3",
    "https://picsum.photos/600/400?random=4",
]

class Command(BaseCommand):
    help = "Заполняет базу тестовыми объявлениями"

    def handle(self, *args, **kwargs):
        # создаём тестового юзера
        user, _ = User.objects.get_or_create(username="demo", defaults={"email": "demo@test.com"})
        user.set_password("demo12345")
        user.save()

        # создаём удобства (если их ещё нет)
        amenities_list = ["Wi-Fi", "Кондиционер", "Балкон", "Лифт", "Парковка", "Мебель"]
        for a in amenities_list:
            Amenity.objects.get_or_create(name=a)

        for i in range(15):
            prop = Property.objects.create(
                user=user,
                title=random.choice(TITLES),
                description="Автоматически созданное объявление для теста.",
                deal_type=random.choice(DEAL_TYPES),
                prop_type=random.choice(PROP_TYPES),
                price=random.randint(50000, 50000000),
                city=random.choice(CITIES),
                district="Центр",
                address=random.choice(ADDRESSES),
                rooms=random.randint(1, 5),
                area_total=random.randint(30, 250),
                area_kitchen=random.randint(5, 30),
                floor=random.randint(1, 20),
                floors_total=20,
                phone="+7 777 123 45 67",
                is_active=True,
            )

            # добавляем удобства
            prop.amenities.set(Amenity.objects.order_by("?")[:3])

            # скачиваем картинку-заглушку
            img_url = random.choice(IMAGES)
            response = requests.get(img_url)
            if response.status_code == 200:
                img_name = f"property_{prop.id}.jpg"
                prop_img = PropertyImage(property=prop, is_primary=True)
                prop_img.image.save(img_name, ContentFile(response.content), save=True)

        self.stdout.write(self.style.SUCCESS("✅ База успешно заполнена тестовыми объявлениями!"))


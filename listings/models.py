from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid

class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return self.name

class Listing(models.Model):
    LISTING_TYPES = [
        ('sale', 'Продажа'),
        ('rent', 'Аренда'),
    ]
    
    PROPERTY_TYPES = [
        ('apartment', 'Квартира'),
        ('house', 'Дом'),
        ('commercial', 'Коммерческая'),
        ('land', 'Земельный участок'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    price_per_sqm = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    area = models.DecimalField(max_digits=8, decimal_places=2)
    rooms = models.IntegerField(blank=True, null=True)
    floor = models.IntegerField(blank=True, null=True)
    total_floors = models.IntegerField(blank=True, null=True)
    year_built = models.IntegerField(blank=True, null=True)
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPES)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    
    # Location
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    
    # Features
    has_balcony = models.BooleanField(default=False)
    has_parking = models.BooleanField(default=False)
    has_elevator = models.BooleanField(default=False)
    has_furniture = models.BooleanField(default=False)
    mortgage_available = models.BooleanField(default=False)
    new_building = models.BooleanField(default=False)
    
    # Media
    main_photo = models.ImageField(upload_to='listings/')
    photos = models.JSONField(default=list)  # список URL фотографий
    
    # Status and dates
    is_active = models.BooleanField(default=True)
    is_vip = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    promoted_until = models.DateTimeField(null=True, blank=True)
    
    # Owner
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField(blank=True)
    
    # Statistics
    views_count = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-promoted_until', '-created_at']
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['is_active']),
            models.Index(fields=['promoted_until']),
        ]
    
    def save(self, *args, **kwargs):
        if self.area and self.price:
            self.price_per_sqm = self.price / self.area
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.title} - {self.price}"

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'listing']

class Payment(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Ожидает оплаты'),
        ('completed', 'Оплачено'),
        ('failed', 'Ошибка оплаты'),
    ]
    
    PAYMENT_TYPES = [
        ('promotion', 'Продвижение'),
        ('vip', 'VIP-статус'),
        ('premium', 'Премиум'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True, blank=True)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    
    # Для хранения данных платежной системы
    payment_id = models.CharField(max_length=100, blank=True)
    payment_data = models.JSONField(default=dict)

class Chat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    participant1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats_as_participant1')
    participant2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats_as_participant2')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['listing', 'participant1', 'participant2']

class Message(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']

class Review(models.Model):
    RATING_CHOICES = [
        (1, '1 - Ужасно'),
        (2, '2 - Плохо'),
        (3, '3 - Нормально'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    ]
    
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_written')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_received')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True, blank=True)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['author', 'recipient', 'listing']

class SearchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='search_history')
    query = models.JSONField()  # Сохраняем параметры поиска
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
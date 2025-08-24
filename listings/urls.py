from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import (
    ListingListView, ListingDetailView, ListingCreateView, ListingUpdateView
)

urlpatterns = [
    # Основные маршруты
    path('', ListingListView.as_view(), name='home'),
    path('listings/', ListingListView.as_view(), name='listing_list'),
    path('listings/<uuid:pk>/', ListingDetailView.as_view(), name='listing_detail'),
    path('listings/create/', ListingCreateView.as_view(), name='listing_create'),
    path('listings/<uuid:pk>/edit/', ListingUpdateView.as_view(), name='listing_edit'),
    
    # Карта
    path('map/', views.map_view, name='map'),
    
    # Избранное
    path('favorites/toggle/<uuid:listing_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('favorites/', views.favorite_list, name='favorite_list'),
    
    # Платежи и продвижение
    path('promote/<uuid:listing_id>/', views.promote_listing, name='promote_listing'),
    path('payments/history/', views.payment_history, name='payment_history'),
    
    # Чат
    path('chats/', views.chat_list, name='chat_list'),
    path('chats/<uuid:chat_id>/', views.chat_detail, name='chat_detail'),
    path('chat/start/<uuid:listing_id>/', views.start_chat, name='start_chat'),
    
    # Отзывы
    path('review/add/<int:user_id>/', views.add_review, name='add_review'),
    
    # Поиск и автодополнение
    path('search/suggestions/', views.search_suggestions, name='search_suggestions'),
    
    # Аутентификация
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
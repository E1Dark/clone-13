from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q, Count, Case, When, IntegerField
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.utils import timezone
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
import json

from .models import Listing, Favorite, Payment, Chat, Message, Review, SearchHistory
from .forms import ListingForm, ListingFilterForm, ReviewForm, MessageForm

class ListingListView(ListView):
    model = Listing
    template_name = 'listings/listing_list.html'
    context_object_name = 'listings'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Listing.objects.filter(is_active=True).select_related('owner', 'category')
        
        # Применяем фильтры
        form = ListingFilterForm(self.request.GET)
        if form.is_valid():
            listing_type = form.cleaned_data.get('listing_type')
            property_type = form.cleaned_data.get('property_type')
            price_range = form.cleaned_data.get('price_range')
            rooms = form.cleaned_data.get('rooms')
            area_min = form.cleaned_data.get('area_min')
            area_max = form.cleaned_data.get('area_max')
            mortgage_available = form.cleaned_data.get('mortgage_available')
            new_building = form.cleaned_data.get('new_building')
            
            if listing_type:
                queryset = queryset.filter(listing_type=listing_type)
            if property_type:
                queryset = queryset.filter(property_type=property_type)
            if price_range:
                if price_range == '0-100000':
                    queryset = queryset.filter(price__lte=100000)
                elif price_range == '100000-500000':
                    queryset = queryset.filter(price__range=(100000, 500000))
                elif price_range == '500000-1000000':
                    queryset = queryset.filter(price__range=(500000, 1000000))
                elif price_range == '1000000-':
                    queryset = queryset.filter(price__gte=1000000)
            if rooms:
                if rooms == '6':
                    queryset = queryset.filter(rooms__gte=6)
                else:
                    queryset = queryset.filter(rooms=rooms)
            if area_min:
                queryset = queryset.filter(area__gte=area_min)
            if area_max:
                queryset = queryset.filter(area__lte=area_max)
            if mortgage_available:
                queryset = queryset.filter(mortgage_available=True)
            if new_building:
                queryset = queryset.filter(new_building=True)
        
        # Сохраняем историю поиска для авторизованных пользователей
        if self.request.user.is_authenticated and self.request.GET:
            SearchHistory.objects.create(
                user=self.request.user,
                query=self.request.GET.dict()
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = ListingFilterForm(self.request.GET)
        return context

class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing'
    
    def get_object(self):
        obj = super().get_object()
        # Увеличиваем счетчик просмотров
        obj.views_count += 1
        obj.save()
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        listing = self.get_object()
        
        # Похожие объявления
        similar_listings = Listing.objects.filter(
            Q(property_type=listing.property_type) |
            Q(category=listing.category),
            is_active=True
        ).exclude(id=listing.id)[:4]
        
        context['similar_listings'] = similar_listings
        context['review_form'] = ReviewForm()
        
        # Проверяем, добавлено ли в избранное
        if self.request.user.is_authenticated:
            context['is_favorite'] = Favorite.objects.filter(
                user=self.request.user, 
                listing=listing
            ).exists()
        
        return context

class ListingCreateView(LoginRequiredMixin, CreateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listings/listing_form.html'
    
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

class ListingUpdateView(LoginRequiredMixin, UpdateView):
    model = Listing
    form_class = ListingForm
    template_name = 'listings/listing_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.owner != request.user:
            return redirect('listing_detail', pk=obj.pk)
        return super().dispatch(request, *args, **kwargs)

@login_required
def toggle_favorite(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        listing=listing
    )
    
    if not created:
        favorite.delete()
        return JsonResponse({'status': 'removed'})
    
    return JsonResponse({'status': 'added'})

@login_required
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('listing')
    return render(request, 'accounts/favorites.html', {'favorites': favorites})

@login_required
def promote_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, owner=request.user)
    
    if request.method == 'POST':
        promotion_type = request.POST.get('promotion_type')
        duration_days = int(request.POST.get('duration', 7))
        
        # Создаем запись о платеже
        payment = Payment.objects.create(
            user=request.user,
            listing=listing,
            payment_type=promotion_type,
            amount=calculate_promotion_price(promotion_type, duration_days),
            status='completed'  # Эмуляция успешной оплаты
        )
        
        # Применяем продвижение
        if promotion_type == 'vip':
            listing.is_vip = True
        elif promotion_type == 'premium':
            listing.is_premium = True
            listing.promoted_until = timezone.now() + timezone.timedelta(days=duration_days)
        
        listing.save()
        
        return redirect('listing_detail', pk=listing_id)
    
    return render(request, 'listings/promote.html', {'listing': listing})

def calculate_promotion_price(promotion_type, duration_days):
    # Базовая цена продвижения
    prices = {
        'vip': 5000,  # одноразово
        'premium': 1000 * duration_days,  # в день
    }
    return prices.get(promotion_type, 0)

@login_required
def chat_list(request):
    chats = Chat.objects.filter(
        Q(participant1=request.user) | Q(participant2=request.user)
    ).select_related('listing', 'participant1', 'participant2').prefetch_related('messages')
    
    return render(request, 'chat/chat_list.html', {'chats': chats})

@login_required
def chat_detail(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id)
    
    if request.user not in [chat.participant1, chat.participant2]:
        return redirect('chat_list')
    
    messages = chat.messages.all().select_related('sender')
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.chat = chat
            message.sender = request.user
            message.save()
            return redirect('chat_detail', chat_id=chat_id)
    else:
        form = MessageForm()
    
    return render(request, 'chat/chat_detail.html', {
        'chat': chat,
        'messages': messages,
        'form': form
    })

@login_required
def start_chat(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    other_user = listing.owner
    
    if request.user == other_user:
        return redirect('listing_detail', pk=listing_id)
    
    # Ищем существующий чат или создаем новый
    chat, created = Chat.objects.get_or_create(
        listing=listing,
        participant1=request.user,
        participant2=other_user,
        defaults={'participant1': request.user, 'participant2': other_user}
    )
    
    return redirect('chat_detail', chat_id=chat.id)

def map_view(request):
    listings = Listing.objects.filter(is_active=True)
    
    # Фильтрация по радиусу, если указаны координаты
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    radius = request.GET.get('radius', 5)  # в км
    
    if lat and lng:
        point = Point(float(lng), float(lat))
        listings = listings.filter(
            location__distance_lte=(point, D(km=radius))
        ).annotate(distance=Distance('location', point))
    
    listings_data = [
        {
            'id': str(listing.id),
            'title': listing.title,
            'price': float(listing.price),
            'lat': float(listing.latitude),
            'lng': float(listing.longitude),
            'type': listing.property_type,
            'is_vip': listing.is_vip,
            'is_premium': listing.is_premium,
            'url': reverse('listing_detail', kwargs={'pk': listing.id})
        }
        for listing in listings
    ]
    
    return render(request, 'listings/map.html', {
        'listings_data': json.dumps(listings_data)
    })

@login_required
def add_review(request, user_id):
    recipient = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.recipient = recipient
            review.save()
            return redirect('user_profile', user_id=user_id)
    
    return redirect('user_profile', user_id=user_id)

@login_required
def payment_history(request):
    payments = Payment.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/payment_history.html', {'payments': payments})

def search_suggestions(request):
    query = request.GET.get('q', '')
    
    if query:
        # Поиск по названию, описанию, адресу
        listings = Listing.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(address__icontains=query) |
            Q(city__icontains=query),
            is_active=True
        )[:10]
        
        suggestions = [{
            'title': listing.title,
            'price': str(listing.price),
            'url': reverse('listing_detail', kwargs={'pk': listing.id})
        } for listing in listings]
        
        return JsonResponse({'suggestions': suggestions})
    
    return JsonResponse({'suggestions': []})
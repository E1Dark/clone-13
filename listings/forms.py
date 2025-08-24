from django import forms
from .models import Listing, Review, Message
from django.core.validators import MinValueValidator, MaxValueValidator

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            'title', 'description', 'price', 'area', 'rooms', 'floor', 
            'total_floors', 'year_built', 'listing_type', 'property_type',
            'category', 'address', 'city', 'latitude', 'longitude',
            'has_balcony', 'has_parking', 'has_elevator', 'has_furniture',
            'mortgage_available', 'new_building', 'contact_phone', 'contact_email'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

class ListingFilterForm(forms.Form):
    PRICE_CHOICES = [
        ('', 'Любая цена'),
        ('0-100000', 'До 100 000 ₸'),
        ('100000-500000', '100 000 - 500 000 ₸'),
        ('500000-1000000', '500 000 - 1 000 000 ₸'),
        ('1000000-', 'От 1 000 000 ₸'),
    ]
    
    listing_type = forms.ChoiceField(
        choices=[('', 'Все типы')] + Listing.LISTING_TYPES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    property_type = forms.ChoiceField(
        choices=[('', 'Все объекты')] + Listing.PROPERTY_TYPES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    price_range = forms.ChoiceField(
        choices=PRICE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    rooms = forms.ChoiceField(
        choices=[('', 'Любое кол-во')] + [(i, str(i)) for i in range(1, 6)] + [('6', '6+')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    area_min = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Мин. площадь'})
    )
    
    area_max = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Макс. площадь'})
    )
    
    mortgage_available = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    new_building = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'rating': forms.Select(attrs={'class': 'form-control'})
        }

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3, 
                'class': 'form-control',
                'placeholder': 'Введите ваше сообщение...'
            })
        }
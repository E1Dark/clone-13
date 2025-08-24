import django_filters
from .models import Property

class PropertyFilter(django_filters.FilterSet):
    price_min = django_filters.NumberFilter(field_name='price', lookup_expr='gte', label='Цена от')
    price_max = django_filters.NumberFilter(field_name='price', lookup_expr='lte', label='Цена до')
    rooms = django_filters.NumberFilter(field_name='rooms', lookup_expr='exact', label='Комнат')
    deal_type = django_filters.CharFilter(field_name='deal_type', lookup_expr='exact', label='Тип сделки')
    prop_type = django_filters.CharFilter(field_name='prop_type', lookup_expr='exact', label='Тип объекта')
    has_photos = django_filters.BooleanFilter(field_name='has_photos', lookup_expr='exact', label='Только с фото')
    city = django_filters.CharFilter(field_name='city', lookup_expr='icontains', label='Город')
    district = django_filters.CharFilter(field_name='district', lookup_expr='icontains', label='Район')

    class Meta:
        model = Property
        fields = ['deal_type','prop_type','rooms','city','district','has_photos']

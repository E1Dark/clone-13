from django.contrib import admin
from .models import Property, PropertyImage, Amenity, Favorite

class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'deal_type', 'prop_type', 'price', 'city', 'is_active', 'created_at')
    list_filter = ('deal_type', 'prop_type', 'city', 'is_active', 'created_at')
    search_fields = ('title', 'description', 'address', 'district', 'phone')
    inlines = [PropertyImageInline]

admin.site.register(PropertyImage)
admin.site.register(Amenity)
admin.site.register(Favorite)

from django.contrib import admin
from .models import Product, ProductImage, Profile

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'type', 'price_buy', 'price_rent', 'owner', 'created_at')
    inlines = [ProductImageInline]

admin.site.register(Product, ProductAdmin)
admin.site.register(Profile)

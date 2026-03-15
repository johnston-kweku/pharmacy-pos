from django.contrib import admin
from .models import Drug, Sale, SaleItem, StockEntry, Customer

# Register your models here.
@admin.register(Drug)
class DrugAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'description', 'wholesale_price', 'retail_price', 'inventory'
    ]
    search_fields =[
        'name', 'wholesale_price', 'retail_price'
    ]


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = [
        'seller', 'date', 'total_amount'
    ]
    inlines = [SaleItemInline]
    


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = [
        'sale', 'drug', 'quantity', 'price_at_sale', 'subtotal'
    ]

@admin.register(StockEntry)
class StockAdmin(admin.ModelAdmin):
    list_display = [
        'drug', 'quantity', 'added_by', 'date_added'
    ]

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'number'
    ]
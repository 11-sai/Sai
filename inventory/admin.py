from django.contrib import admin
from .models import Product, Transaction, StaffOrder, OrderItem, Category, Supplier

# Category admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)

# Supplier admin
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'city')
    search_fields = ('name', 'email', 'city')

# Product admin
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'quantity', 'reorder_level', 'price')
    search_fields = ('name', 'sku')
    list_filter = ('category', 'created_at')

# Transaction admin
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'type', 'quantity', 'user', 'date')
    list_filter = ('type', 'date')
    search_fields = ('product__name', 'user__username')

# StaffOrder admin
@admin.register(StaffOrder)
class StaffOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_by', 'status', 'total_items', 'total_quantity', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('created_by__username',)
    readonly_fields = ('created_at', 'updated_at')

# OrderItem admin
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price_at_time')
    list_filter = ('order', 'product')
    search_fields = ('product__name',)

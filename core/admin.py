from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, FarmerProfile, CustomerProfile, Product, Order, OrderItem,
    Cart, Tool, ToolRental, StorageRoom, StorageBooking
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'full_name', 'email', 'role', 'phone', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'phone', 'full_name')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role', 'phone', 'full_name', 'email')}),
    )


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'farm_name', 'location']


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'address']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'farmer', 'category', 'price', 'quantity', 'unit', 'is_available', 'created_at']
    list_filter = ['category', 'is_available']
    search_fields = ['name', 'farmer__username']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'status', 'total_price', 'created_at']
    list_filter = ['status']
    inlines = [OrderItemInline]


@admin.register(Tool)
class ToolAdmin(admin.ModelAdmin):
    list_display = ['name', 'tool_type', 'rental_price_per_day', 'purchase_price', 'is_available']
    list_filter = ['tool_type', 'is_available']


@admin.register(ToolRental)
class ToolRentalAdmin(admin.ModelAdmin):
    list_display = ['tool', 'farmer', 'rental_type', 'start_date', 'end_date', 'total_cost', 'status']
    list_filter = ['rental_type', 'status']


@admin.register(StorageRoom)
class StorageRoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'storage_type', 'price_per_day', 'capacity', 'is_available']
    list_filter = ['storage_type', 'is_available']


@admin.register(StorageBooking)
class StorageBookingAdmin(admin.ModelAdmin):
    list_display = ['room', 'farmer', 'start_date', 'end_date', 'total_cost', 'status']
    list_filter = ['status']

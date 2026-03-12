from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('farmer', 'Farmer'),
        ('customer', 'Customer'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=15, blank=True)
    full_name = models.CharField(max_length=150, blank=True)

    def is_farmer(self):
        return self.role == 'farmer'

    def is_customer(self):
        return self.role == 'customer'

    def __str__(self):
        return f"{self.username} ({self.role})"


class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    farm_name = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Farmer: {self.user.full_name or self.user.username}"


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    address = models.TextField(blank=True)

    def __str__(self):
        return f"Customer: {self.user.full_name or self.user.username}"


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('grains', 'Grains'),
        ('dairy', 'Dairy'),
        ('other', 'Other'),
    ]
    UNIT_CHOICES = [
        ('kg', 'Kg'),
        ('ton', 'Ton'),
        ('piece', 'Piece'),
        ('liter', 'Liter'),
    ]

    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='kg')
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} by {self.farmer.username}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('ordered', 'Ordered'),
        ('packed', 'Packed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ordered')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    delivery_address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} by {self.customer.username}"

    def calculate_total(self):
        total = sum(item.subtotal() for item in self.items.all())
        self.total_price = total
        self.save()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.quantity * self.price

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


class Cart(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)

    def subtotal(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f"Cart: {self.customer.username} - {self.product.name}"


class Tool(models.Model):
    TOOL_CHOICES = [
        ('tractor', 'Tractor'),
        ('harvester', 'Harvester'),
        ('sprayer', 'Sprayer'),
        ('plough', 'Plough'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    tool_type = models.CharField(max_length=50, choices=TOOL_CHOICES)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='tools/', blank=True, null=True)
    rental_price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2)
    is_available = models.BooleanField(default=True)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class ToolRental(models.Model):
    STATUS_CHOICES = [
        ('rented', 'Rented'),
        ('purchased', 'Purchased'),
        ('returned', 'Returned'),
    ]

    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name='rentals')
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tool_rentals')
    rental_type = models.CharField(max_length=20, choices=[('rent', 'Rent'), ('buy', 'Buy')])
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='rented')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tool.name} - {self.farmer.username} ({self.rental_type})"

    def days(self):
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days
        return 0


class StorageRoom(models.Model):
    STORAGE_TYPE_CHOICES = [
        ('ac', 'AC Storage Room'),
        ('non_ac', 'Non-AC Storage Room'),
    ]

    room_number = models.CharField(max_length=20, unique=True)
    storage_type = models.CharField(max_length=10, choices=STORAGE_TYPE_CHOICES)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Room {self.room_number} ({self.get_storage_type_display()})"


class StorageBooking(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    room = models.ForeignKey(StorageRoom, on_delete=models.CASCADE, related_name='bookings')
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='storage_bookings')
    start_date = models.DateField()
    end_date = models.DateField()
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Room {self.room.room_number} - {self.farmer.username}"

    def days(self):
        return (self.end_date - self.start_date).days

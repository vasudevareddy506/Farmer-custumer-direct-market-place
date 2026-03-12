from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from decimal import Decimal
import datetime

from .models import (
    User, FarmerProfile, CustomerProfile, Product, Order, OrderItem,
    Cart, Tool, ToolRental, StorageRoom, StorageBooking
)
from .forms import (
    RegisterForm, ProductForm, ToolForm, ToolRentalForm, StorageBookingForm, OrderForm
)


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    products = Product.objects.filter(is_available=True).order_by('-created_at')[:8]
    return render(request, 'core/home.html', {'products': products})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'farmer':
                FarmerProfile.objects.create(user=user)
            else:
                CustomerProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome, {user.full_name or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.full_name or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'core/login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    if user.role == 'farmer':
        return redirect('farmer_dashboard')
    elif user.role == 'customer':
        return redirect('customer_dashboard')
    else:
        return redirect('/admin/')


# ─── FARMER VIEWS ────────────────────────────────────────────────────────────

@login_required
def farmer_dashboard(request):
    if not request.user.is_farmer():
        return redirect('dashboard')
    user = request.user
    products = Product.objects.filter(farmer=user)
    orders = OrderItem.objects.filter(product__farmer=user).select_related('order', 'product', 'order__customer')
    tool_rentals = ToolRental.objects.filter(farmer=user).select_related('tool')
    storage_bookings = StorageBooking.objects.filter(farmer=user).select_related('room')
    context = {
        'products': products,
        'orders': orders,
        'tool_rentals': tool_rentals,
        'storage_bookings': storage_bookings,
        'product_count': products.count(),
        'order_count': orders.count(),
        'rental_count': tool_rentals.count(),
        'storage_count': storage_bookings.count(),
    }
    return render(request, 'core/farmer_dashboard.html', context)


@login_required
def add_product(request):
    if not request.user.is_farmer():
        return redirect('dashboard')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('farmer_dashboard')
    else:
        form = ProductForm()
    return render(request, 'core/product_form.html', {'form': form, 'action': 'Add'})


@login_required
def edit_product(request, pk):
    if not request.user.is_farmer():
        return redirect('dashboard')
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('farmer_dashboard')
    else:
        form = ProductForm(instance=product)
    return render(request, 'core/product_form.html', {'form': form, 'action': 'Edit', 'product': product})


@login_required
def delete_product(request, pk):
    if not request.user.is_farmer():
        return redirect('dashboard')
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('farmer_dashboard')
    return render(request, 'core/confirm_delete.html', {'object': product, 'type': 'Product'})


@login_required
def farmer_orders(request):
    if not request.user.is_farmer():
        return redirect('dashboard')
    order_items = OrderItem.objects.filter(
        product__farmer=request.user
    ).select_related('order', 'product', 'order__customer').order_by('-order__created_at')
    return render(request, 'core/farmer_orders.html', {'order_items': order_items})


@login_required
def update_order_status(request, order_id):
    if not request.user.is_farmer():
        return redirect('dashboard')
    order = get_object_or_404(Order, pk=order_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ['ordered', 'packed', 'shipped', 'delivered', 'cancelled']:
            order.status = status
            order.save()
            messages.success(request, f'Order status updated to {status}.')
    return redirect('farmer_orders')


# ─── CUSTOMER VIEWS ──────────────────────────────────────────────────────────

@login_required
def customer_dashboard(request):
    if not request.user.is_customer():
        return redirect('dashboard')
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    cart_items = Cart.objects.filter(customer=request.user)
    cart_total = sum(item.subtotal() for item in cart_items)
    return render(request, 'core/customer_dashboard.html', {
        'orders': orders,
        'cart_items': cart_items,
        'cart_total': cart_total,
    })


def product_list(request):
    products = Product.objects.filter(is_available=True)
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
    if category:
        products = products.filter(category=category)
    products = products.order_by('-created_at')
    categories = Product.CATEGORY_CHOICES
    return render(request, 'core/product_list.html', {
        'products': products,
        'query': query,
        'selected_category': category,
        'categories': categories,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_available=True)
    return render(request, 'core/product_detail.html', {'product': product})


@login_required
def add_to_cart(request, pk):
    if not request.user.is_customer():
        messages.error(request, 'Only customers can add to cart.')
        return redirect('product_list')
    product = get_object_or_404(Product, pk=pk, is_available=True)
    quantity = Decimal(request.POST.get('quantity', 1))
    cart_item, created = Cart.objects.get_or_create(customer=request.user, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    messages.success(request, f'{product.name} added to cart!')
    return redirect('product_list')


@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(customer=request.user).select_related('product')
    cart_total = sum(item.subtotal() for item in cart_items)
    return render(request, 'core/cart.html', {'cart_items': cart_items, 'cart_total': cart_total})


@login_required
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(Cart, pk=pk, customer=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('view_cart')


@login_required
def place_order(request):
    if not request.user.is_customer():
        return redirect('dashboard')
    cart_items = Cart.objects.filter(customer=request.user).select_related('product')
    if not cart_items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('view_cart')
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user
            order.save()
            total = Decimal(0)
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
                total += item.subtotal()
            order.total_price = total
            order.save()
            cart_items.delete()
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('order_tracking', order_id=order.id)
    else:
        form = OrderForm()
    cart_total = sum(item.subtotal() for item in cart_items)
    return render(request, 'core/place_order.html', {'form': form, 'cart_items': cart_items, 'cart_total': cart_total})


@login_required
def order_tracking(request, order_id):
    order = get_object_or_404(Order, pk=order_id, customer=request.user)
    return render(request, 'core/order_tracking.html', {'order': order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'core/my_orders.html', {'orders': orders})


# ─── TOOL VIEWS ──────────────────────────────────────────────────────────────

def tool_list(request):
    tools = Tool.objects.all()
    return render(request, 'core/tool_list.html', {'tools': tools})


@login_required
def rent_or_buy_tool(request, pk):
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can rent or buy tools.')
        return redirect('tool_list')
    tool = get_object_or_404(Tool, pk=pk)
    if request.method == 'POST':
        form = ToolRentalForm(request.POST)
        if form.is_valid():
            rental = form.save(commit=False)
            rental.tool = tool
            rental.farmer = request.user
            if rental.rental_type == 'buy':
                rental.total_cost = tool.purchase_price
                rental.status = 'purchased'
            else:
                days = (rental.end_date - rental.start_date).days
                rental.total_cost = tool.rental_price_per_day * days
                rental.status = 'rented'
            rental.save()
            if rental.rental_type == 'buy':
                tool.is_available = False
                tool.save()
            messages.success(request, f'Tool {"purchased" if rental.rental_type == "buy" else "rented"} successfully!')
            return redirect('tool_rentals')
    else:
        form = ToolRentalForm()
    return render(request, 'core/rent_buy_tool.html', {'form': form, 'tool': tool})


@login_required
def tool_rentals(request):
    if not request.user.is_farmer():
        return redirect('dashboard')
    rentals = ToolRental.objects.filter(farmer=request.user).select_related('tool').order_by('-created_at')
    return render(request, 'core/tool_rentals.html', {'rentals': rentals})


@login_required
def add_tool(request):
    if request.user.role not in ['farmer', 'admin']:
        return redirect('dashboard')
    if request.method == 'POST':
        form = ToolForm(request.POST, request.FILES)
        if form.is_valid():
            tool = form.save(commit=False)
            tool.added_by = request.user
            tool.save()
            messages.success(request, 'Tool added successfully!')
            return redirect('tool_list')
    else:
        form = ToolForm()
    return render(request, 'core/tool_form.html', {'form': form})


# ─── STORAGE VIEWS ────────────────────────────────────────────────────────────

def storage_list(request):
    rooms = StorageRoom.objects.all()
    return render(request, 'core/storage_list.html', {'rooms': rooms})


@login_required
def book_storage(request, pk):
    if not request.user.is_farmer():
        messages.error(request, 'Only farmers can book storage rooms.')
        return redirect('storage_list')
    room = get_object_or_404(StorageRoom, pk=pk)
    if request.method == 'POST':
        form = StorageBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.room = room
            booking.farmer = request.user
            days = (booking.end_date - booking.start_date).days
            booking.total_cost = room.price_per_day * days
            booking.save()
            messages.success(request, f'Storage room {room.room_number} booked successfully!')
            return redirect('storage_bookings')
    else:
        form = StorageBookingForm()
    return render(request, 'core/book_storage.html', {'form': form, 'room': room})


@login_required
def storage_bookings(request):
    if not request.user.is_farmer():
        return redirect('dashboard')
    bookings = StorageBooking.objects.filter(farmer=request.user).select_related('room').order_by('-created_at')
    return render(request, 'core/storage_bookings.html', {'bookings': bookings})

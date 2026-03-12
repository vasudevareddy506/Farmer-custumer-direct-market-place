from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Farmer
    path('farmer/dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/products/add/', views.add_product, name='add_product'),
    path('farmer/products/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('farmer/products/<int:pk>/delete/', views.delete_product, name='delete_product'),
    path('farmer/orders/', views.farmer_orders, name='farmer_orders'),
    path('farmer/orders/<int:order_id>/update/', views.update_order_status, name='update_order_status'),
    path('farmer/tools/add/', views.add_tool, name='add_tool'),

    # Customer
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer/orders/', views.my_orders, name='my_orders'),
    path('customer/orders/<int:order_id>/track/', views.order_tracking, name='order_tracking'),

    # Products
    path('products/', views.product_list, name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),

    # Cart & Orders
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('order/place/', views.place_order, name='place_order'),

    # Tools
    path('tools/', views.tool_list, name='tool_list'),
    path('tools/<int:pk>/rent-or-buy/', views.rent_or_buy_tool, name='rent_or_buy_tool'),
    path('tools/rentals/', views.tool_rentals, name='tool_rentals'),

    # Storage
    path('storage/', views.storage_list, name='storage_list'),
    path('storage/<int:pk>/book/', views.book_storage, name='book_storage'),
    path('storage/bookings/', views.storage_bookings, name='storage_bookings'),
]

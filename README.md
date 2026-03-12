# 🌾 FarmConnect — Farmer-Consumer Direct Marketplace System

A full-stack Django web application connecting farmers directly with consumers, with agricultural tool rental and storage room booking.

---

## 📁 Project Structure

```
marketplace/
├── manage.py
├── requirements.txt
├── setup.sh
├── marketplace/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── core/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py          ← All database models
│   ├── views.py           ← All view logic
│   ├── urls.py            ← URL routing
│   ├── forms.py           ← Django forms
│   ├── admin.py           ← Admin panel config
│   ├── migrations/
│   └── templates/
│       └── core/
│           ├── base.html
│           ├── home.html
│           ├── login.html
│           ├── register.html
│           ├── farmer_dashboard.html
│           ├── customer_dashboard.html
│           ├── product_list.html
│           ├── product_detail.html
│           ├── product_form.html
│           ├── cart.html
│           ├── place_order.html
│           ├── order_tracking.html
│           ├── my_orders.html
│           ├── farmer_orders.html
│           ├── tool_list.html
│           ├── tool_form.html
│           ├── rent_buy_tool.html
│           ├── tool_rentals.html
│           ├── storage_list.html
│           ├── book_storage.html
│           ├── storage_bookings.html
│           └── confirm_delete.html
└── media/
    ├── products/
    └── tools/
```

---

## 🚀 Quick Setup

### Step 1 — Install Python & pip
Make sure Python 3.8+ is installed.

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Run setup (creates DB, admin, sample data)
```bash
chmod +x setup.sh
bash setup.sh
```

### Step 4 — Start the server
```bash
python manage.py runserver
```

### Step 5 — Open browser
Visit: **http://127.0.0.1:8000/**

---

## 🔐 Login Credentials

| Role     | Username  | Password   | URL                              |
|----------|-----------|------------|----------------------------------|
| Admin    | admin     | admin123   | http://127.0.0.1:8000/admin/     |
| Farmer   | farmer1   | farmer123  | http://127.0.0.1:8000/dashboard/ |
| Customer | customer1 | cust123    | http://127.0.0.1:8000/dashboard/ |

---

## ✨ Features

### 👤 Authentication
- Secure registration with role selection (Farmer / Customer)
- Login/logout system
- Role-based access control

### 👨‍🌾 Farmer Dashboard
- Add/Edit/Delete products with image upload
- Set price, quantity, unit, location, category
- View and manage customer orders
- Update order status (Ordered → Packed → Shipped → Delivered)

### 🛒 Customer Dashboard
- Browse all available products
- Search by name/description, filter by category
- Add to cart, adjust quantities
- Place orders with delivery address
- Real-time order tracking with status timeline

### 🚜 Tool Rental System
- Browse agricultural tools (Tractor, Harvester, Sprayer, Plough)
- Rent tool for specific date range (auto-calculates cost)
- Buy permanently
- View rental history

### 🏭 Storage Room Booking
- Browse AC and Non-AC storage rooms
- Select start/end dates (auto-calculates total cost)
- View booking history and status

### 🔧 Admin Panel (http://127.0.0.1:8000/admin/)
Full management of:
- Users (Farmers, Customers)
- Products
- Orders and Order Items
- Tools and Tool Rentals
- Storage Rooms and Bookings

---

## 📊 Database Models

| Model          | Description                          |
|----------------|--------------------------------------|
| User           | Extended auth user with role & phone |
| FarmerProfile  | Extra farmer info                    |
| CustomerProfile| Extra customer info                  |
| Product        | Farm products for sale               |
| Order          | Customer orders                      |
| OrderItem      | Individual items in an order         |
| Cart           | Shopping cart items                  |
| Tool           | Agricultural tools                   |
| ToolRental     | Tool rental/purchase records         |
| StorageRoom    | Available storage rooms              |
| StorageBooking | Storage room bookings                |

---

## 🌐 URL Routes

| URL                          | View                   |
|------------------------------|------------------------|
| /                            | Home page              |
| /register/                   | User registration      |
| /login/                      | Login                  |
| /dashboard/                  | Role-based redirect    |
| /farmer/dashboard/           | Farmer dashboard       |
| /farmer/products/add/        | Add product            |
| /farmer/orders/              | Manage orders          |
| /customer/dashboard/         | Customer dashboard     |
| /products/                   | Product listing        |
| /cart/                       | Shopping cart          |
| /order/place/                | Place order            |
| /tools/                      | Tool marketplace       |
| /storage/                    | Storage rooms          |
| /admin/                      | Django admin           |

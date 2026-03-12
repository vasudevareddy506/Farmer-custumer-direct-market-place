#!/bin/bash
# ============================================================
# FarmConnect Marketplace — Setup Script
# ============================================================
echo "🌾 Setting up FarmConnect Marketplace..."

# Install dependencies
pip install django pillow

# Run migrations
python manage.py makemigrations core
python manage.py migrate

# Create superuser (admin/admin123)
python manage.py shell -c "
from core.models import User
if not User.objects.filter(username='admin').exists():
    u = User.objects.create_superuser('admin', 'admin@farmconnect.com', 'admin123')
    u.role = 'admin'
    u.full_name = 'System Admin'
    u.save()
    print('✅ Admin created: admin / admin123')
else:
    print('ℹ️  Admin already exists')
"

# Load sample data
python manage.py shell -c "
from core.models import User, FarmerProfile, CustomerProfile, Product, Tool, StorageRoom
from decimal import Decimal

# Create sample farmer
if not User.objects.filter(username='farmer1').exists():
    f = User.objects.create_user('farmer1', 'farmer1@test.com', 'farmer123')
    f.role = 'farmer'; f.full_name = 'Ravi Kumar'; f.phone = '9876543210'; f.save()
    FarmerProfile.objects.create(user=f, farm_name='Green Valley Farm', location='Punjab')
    print('✅ Farmer: farmer1 / farmer123')

# Create sample customer
if not User.objects.filter(username='customer1').exists():
    c = User.objects.create_user('customer1', 'customer1@test.com', 'cust123')
    c.role = 'customer'; c.full_name = 'Priya Sharma'; c.phone = '9123456789'; c.save()
    CustomerProfile.objects.create(user=c, address='123 MG Road, Bangalore')
    print('✅ Customer: customer1 / cust123')

farmer = User.objects.get(username='farmer1')

# Sample Products
products = [
    ('Organic Tomatoes', 'vegetables', 40, 500, 'kg', 'Punjab, India', 'Fresh organic tomatoes, no pesticides'),
    ('Alphonso Mangoes', 'fruits', 150, 200, 'kg', 'Ratnagiri, Maharashtra', 'Premium Alphonso mangoes'),
    ('Basmati Rice', 'grains', 85, 1000, 'kg', 'Dehradun, Uttarakhand', 'Long grain aromatic basmati rice'),
    ('Fresh Spinach', 'vegetables', 25, 300, 'kg', 'Nasik, Maharashtra', 'Tender fresh spinach leaves'),
    ('Wheat Flour', 'grains', 35, 2000, 'kg', 'Haryana, India', 'Stone ground whole wheat flour'),
    ('Green Apples', 'fruits', 120, 400, 'kg', 'Himachal Pradesh', 'Crisp Shimla green apples'),
]
for name, cat, price, qty, unit, loc, desc in products:
    if not Product.objects.filter(name=name).exists():
        Product.objects.create(farmer=farmer, name=name, category=cat, price=Decimal(str(price)), quantity=qty, unit=unit, location=loc, description=desc)

print(f'✅ {len(products)} sample products created')

# Sample Tools
tools = [
    ('Mahindra Tractor 475', 'tractor', 1200, 850000, 'Heavy duty 47 HP tractor'),
    ('Combine Harvester', 'harvester', 3500, 2500000, 'Multi-crop combine harvester'),
    ('Power Sprayer 16L', 'sprayer', 200, 12000, 'Electric backpack power sprayer'),
    ('Disc Plough', 'plough', 400, 45000, '5 disc reversible plough'),
]
for name, ttype, rental, buy, desc in tools:
    if not Tool.objects.filter(name=name).exists():
        Tool.objects.create(name=name, tool_type=ttype, rental_price_per_day=Decimal(str(rental)), purchase_price=Decimal(str(buy)), description=desc, added_by=farmer)

print(f'✅ {len(tools)} sample tools created')

# Sample Storage Rooms
rooms = [
    ('A-101', 'ac', 500, '50 Ton Capacity', 'Temperature controlled AC cold storage'),
    ('A-102', 'ac', 600, '80 Ton Capacity', 'Large AC cold storage for perishables'),
    ('B-201', 'non_ac', 200, '100 Ton Capacity', 'Ventilated non-AC storage for grains'),
    ('B-202', 'non_ac', 250, '150 Ton Capacity', 'Large grain storage with pest control'),
    ('C-301', 'ac', 450, '30 Ton Capacity', 'Medium AC storage for fruits'),
]
for num, stype, price, cap, desc in rooms:
    if not StorageRoom.objects.filter(room_number=num).exists():
        StorageRoom.objects.create(room_number=num, storage_type=stype, price_per_day=Decimal(str(price)), capacity=cap, description=desc)

print(f'✅ {len(rooms)} storage rooms created')
print()
print('🎉 Sample data loaded successfully!')
"

echo ""
echo "============================================================"
echo "🌾 FarmConnect is ready!"
echo "============================================================"
echo ""
echo "📌 Run the server:"
echo "   python manage.py runserver"
echo ""
echo "🔐 Login credentials:"
echo "   Admin:    admin / admin123  → http://127.0.0.1:8000/admin/"
echo "   Farmer:   farmer1 / farmer123"
echo "   Customer: customer1 / cust123"
echo ""
echo "🌐 App URL: http://127.0.0.1:8000/"
echo "============================================================"

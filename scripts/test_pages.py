from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

# Create test staff user if missing
if not User.objects.filter(username='teststaff3').exists():
    u = User.objects.create_user('teststaff3', 'teststaff3@example.com', 'staffpass')
    u.is_staff = True
    u.save()

# Test pages
c = Client()
c.login(username='teststaff3', password='staffpass')

pages = [
    ('/staff-orders/', 'Staff Orders List'),
    ('/staff-orders/create/', 'Create Order'),
    ('/staff-products/', 'Staff Products'),
    ('/products/', 'Admin Products'),
]

for url, name in pages:
    resp = c.get(url, HTTP_HOST='127.0.0.1')
    status = '✓' if resp.status_code == 200 else '✗'
    print(f"{status} {name} ({url}): {resp.status_code}")

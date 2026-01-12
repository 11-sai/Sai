from django.contrib.auth import get_user_model
from django.test import Client
User = get_user_model()

# create admin if missing
if not User.objects.filter(username='autoadmin').exists():
    User.objects.create_superuser('autoadmin','autoadmin@example.com','adminpass')

# create staff if missing
if not User.objects.filter(username='autostaff').exists():
    u = User.objects.create_user('autostaff','autostaff@example.com','staffpass')
    u.is_staff = True
    u.save()

client = Client()

# admin pages
client.login(username='autoadmin', password='adminpass')
resp = client.get('/dashboard/', HTTP_HOST='127.0.0.1')
print('admin dashboard', resp.status_code)
resp = client.get('/products/', HTTP_HOST='127.0.0.1')
print('products', resp.status_code)
client.logout()

# staff pages
client.login(username='autostaff', password='staffpass')
resp = client.get('/staff-dashboard/', HTTP_HOST='127.0.0.1')
print('staff dashboard', resp.status_code)
resp = client.get('/staff-products/', HTTP_HOST='127.0.0.1')
print('staff products', resp.status_code)
resp = client.get('/staff-orders/', HTTP_HOST='127.0.0.1')
print('staff orders', resp.status_code)

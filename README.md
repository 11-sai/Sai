# Smart Inventory — MySQL & Multi-DB Setup

This project is a Django-based Smart Inventory system. Below are concise setup steps to run it using MySQL and a separate `staff` database for staff orders.

## Prerequisites
- Python 3.10+ (virtualenv recommended)
- MySQL server accessible locally or remotely
- Visual Studio Code or other editor

## Recommended packages
Install packages into your virtual environment (examples use PowerShell on Windows):

```powershell
# activate virtualenv
.\myvenv\Scripts\Activate.ps1
# install dependencies
pip install -r requirements.txt
```

If you prefer `pymysql` instead of `mysqlclient`, install `pymysql` and add in `smart_inventory/__init__.py`:

```python
import pymysql
pymysql.install_as_MySQLdb()
```

## MySQL: create databases and user
Run these SQL commands in your MySQL shell or client (adjust names and password):

```sql
CREATE DATABASE inventory_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE inventory_staff_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER 'inventory_user'@'localhost' IDENTIFIED BY 'password123';
GRANT ALL PRIVILEGES ON inventory_db.* TO 'inventory_user'@'localhost';
GRANT ALL PRIVILEGES ON inventory_staff_db.* TO 'inventory_user'@'localhost';
FLUSH PRIVILEGES;
```

## Environment variables
Set environment variables so Django reads DB credentials and hosts. Example (PowerShell):

```powershell
$env:DB_NAME = 'inventory_db'
$env:DB_USER = 'inventory_user'
$env:DB_PASSWORD = 'password123'
$env:DB_HOST = '127.0.0.1'
$env:DB_PORT = '3306'

# Optional: staff DB vars (if different)
$env:STAFF_DB_NAME = 'inventory_staff_db'
$env:STAFF_DB_USER = 'inventory_user'
$env:STAFF_DB_PASSWORD = 'password123'
```

Or set permanently with `setx` (Windows) or export in Unix shells.

## Run migrations
Apply migrations for the default and staff DBs separately:

```powershell
# default DB
python manage.py migrate --database=default
# staff DB
python manage.py migrate --database=staff
```

Note: `DATABASE_ROUTERS` is configured to place `StaffOrder` and `OrderItem` into the `staff` DB.

## Create a superuser and runserver

```powershell
python manage.py createsuperuser
python manage.py runserver
```

## Troubleshooting
- If `mysqlclient` installation fails on Windows, install the matching MySQL client dev libraries or use `pymysql` as fallback.
- If you see `OperationalError` for DB connections, verify host, port, and user privileges.

## Files updated
- `smart_inventory/settings.py` — reads DB settings from environment and defines `staff` DB and `DATABASE_ROUTERS`.
- `inventory/db_router.py` — routes `StaffOrder` and `OrderItem` to `staff` DB.
- `inventory/views.py` — staff views now show only the logged-in staff user's orders.

If you want, I can now attempt to install `mysqlclient` into your virtualenv and run migrations automatically; say "install and migrate" and I'll proceed (I will need your environment to have MySQL accessible and the env vars set).
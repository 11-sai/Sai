from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Root redirect view
    path('dashboard/', views.dashboard, name='dashboard'),
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),

    # Authentication
    path('login/', views.user_login, name='login'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('staff-login/', views.staff_login, name='staff_login'),
    path('logout/', views.user_logout, name='logout'),

    # Products
    path('products/', views.products, name='products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:id>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:id>/', views.delete_product, name='delete_product'),

    # Transactions & Orders
    path('transactions/', views.transactions, name='transactions'),
    path('orders/', views.orders, name='orders'),

    # Reports
    path('reports/', views.reports, name='reports'),

    # Staff Management (Admin only)
    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/delete/<int:user_id>/', views.delete_staff, name='delete_staff'),

    # Staff Pages
    path('staff-products/', views.staff_products, name='staff_products'),
    path('staff-orders/', views.staff_orders, name='staff_orders'),
    path('staff-orders/create/', views.staff_create_order, name='staff_create_order'),
    path('staff-orders/<int:order_id>/', views.staff_order_detail, name='staff_order_detail'),
    path('staff-reports/', views.staff_reports, name='staff_reports'),
    path('staff-alerts/', views.staff_alerts, name='staff_alerts'),
    path('staff-alerts/send/<int:product_id>/', views.staff_send_alert, name='staff_send_alert'),
]

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import LoginForm, ProductForm, AddStaffForm, StaffOrderForm, OrderItemForm, OrderRejectionForm
from .models import Product, Transaction, StaffOrder, OrderItem, Category
from django.contrib import messages
from django.db.models import Sum, Q, F
from django.utils import timezone
import json

# ==========================
# Login views (Separate for Admin and Staff)
# ==========================
def admin_login(request):
    """Admin login - only superusers can login here"""
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        # Only allow superusers to login via admin login
        if user.is_superuser:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Admin access required. Please use staff login if you are a staff member.")
    return render(request, 'admin_login.html', {'form': form})

def staff_login(request):
    """Staff login - only staff members (non-superuser) can login here"""
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        # Only allow staff members (non-superuser) to login via staff login
        if user.is_staff and not user.is_superuser:
            login(request, user)
            return redirect('staff_dashboard')
        else:
            messages.error(request, "Staff access only. Please use admin login if you are an administrator.")
    return render(request, 'staff_login.html', {'form': form})

def user_login(request):
    """Redirect to appropriate login page"""
    return redirect('home')

# ==========================
# Home/Root redirect view
# ==========================
def home(request):
    """Landing page - accessible to all"""
    return render(request, 'home.html')

# ==========================
# Logout view
# ==========================
@login_required(login_url='login')
def user_logout(request):
    logout(request)
    return redirect('login')

# ==========================
# Dashboard view
# ==========================
@login_required
def dashboard(request):
    # Basic counts
    total_products = Product.objects.count()
    total_orders = StaffOrder.objects.count()
    total_transactions = Transaction.objects.count()

    # Stock summaries
    total_stock_value = sum((getattr(p, 'stock_value', 0) or 0) for p in Product.objects.all())
    low_stock_count = Product.objects.filter(quantity__lte=F('reorder_level')).count()
    critical_low_count = Product.objects.filter(quantity__lte=F('min_stock')).count()

    # Low stock list (top 10)
    low_stock_list = Product.objects.filter(quantity__lte=F('reorder_level')).order_by('quantity')[:10]

    # Recent transactions
    recent_transactions = Transaction.objects.select_related('product', 'user').order_by('-date')[:10]

    # Top moving products by OUT transactions (last 30 days)
    from django.utils import timezone
    from datetime import timedelta
    cutoff = timezone.now() - timedelta(days=30)
    top_movers_qs = (
        Transaction.objects.filter(type='OUT', date__gte=cutoff)
        .values('product__id', 'product__name')
        .annotate(moved=Sum('quantity'))
        .order_by('-moved')[:10]
    )
    top_movers = list(top_movers_qs)

    # Reorder suggestions: products below reorder level or min_stock
    reorder_suggestions = Product.objects.filter(quantity__lte=F('reorder_level')).order_by('quantity')[:10]

    context = {
        'total_products': total_products,
        'low_stock': low_stock_count,
        'critical_low': critical_low_count,
        'total_orders': total_orders,
        'total_transactions': total_transactions,
        'total_stock_value': total_stock_value,
        'low_stock_list': low_stock_list,
        'recent_transactions': recent_transactions,
        'top_movers': top_movers,
        'reorder_suggestions': reorder_suggestions,
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='staff_login')
@user_passes_test(lambda u: u.is_staff and not u.is_superuser, login_url='staff_login')
def staff_dashboard(request):
    """Staff - Personalized dashboard with key metrics"""
    # Get staff member's own orders
    my_orders = StaffOrder.objects.filter(created_by=request.user).order_by('-created_at')
    
    # Key metrics
    total_products = Product.objects.count()
    out_of_stock = Product.objects.filter(quantity=0).count()
    low_stock = Product.objects.filter(quantity__lte=F('reorder_level')).count()
    
    # Order status breakdown
    pending_orders = my_orders.filter(status='PENDING').count()
    approved_orders = my_orders.filter(status='APPROVED').count()
    rejected_orders = my_orders.filter(status='REJECTED').count()
    
    # Recent orders
    recent_orders = my_orders[:5]
    
    # Total stock value
    total_stock_value = sum(p.stock_value for p in Product.objects.all())
    
    # Recent transactions
    recent_transactions = Transaction.objects.filter(user=request.user).order_by('-date')[:5]
    
    context = {
        'total_products': total_products,
        'out_of_stock': out_of_stock,
        'low_stock': low_stock,
        'pending_orders': pending_orders,
        'approved_orders': approved_orders,
        'rejected_orders': rejected_orders,
        'recent_orders': recent_orders,
        'total_stock_value': total_stock_value,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'staff/dashboard.html', context)

# ==========================
# Products views
# ==========================
@login_required

def products(request):
    all_products = Product.objects.all()
    return render(request, 'inventory/products.html', {'products': all_products})

@login_required
def add_product(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Product added successfully!")
        return redirect('products')
    return render(request, 'add_product.html', {'form': form})

@login_required
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Product updated successfully!")
        return redirect('products')
    return render(request, 'inventory/edit_product.html', {'form': form})

@login_required
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.success(request, "Product deleted successfully!")
    return redirect('products')

# ==========================
# Transactions view
# ==========================
@login_required
def transactions(request):
    """Admin - View all stock transactions with filtering and search"""
    from django.db.models import Q
    
    # Get all transactions
    all_transactions = Transaction.objects.all().select_related('product', 'user').order_by('-date')
    
    # Search functionality
    search_query = request.GET.get('search', '').strip()
    if search_query:
        all_transactions = all_transactions.filter(
            Q(product__name__icontains=search_query) | 
            Q(product__sku__icontains=search_query) |
            Q(user__username__icontains=search_query)
        )
    
    # Filter by transaction type
    transaction_type = request.GET.get('type', '').strip()
    if transaction_type in ['IN', 'OUT']:
        all_transactions = all_transactions.filter(type=transaction_type)
    
    # Filter by date range
    from_date = request.GET.get('from_date', '').strip()
    to_date = request.GET.get('to_date', '').strip()
    
    if from_date:
        from datetime import datetime
        try:
            from_date_obj = datetime.strptime(from_date, '%Y-%m-%d')
            all_transactions = all_transactions.filter(date__gte=from_date_obj)
        except:
            pass
    
    if to_date:
        from datetime import datetime, timedelta
        try:
            to_date_obj = datetime.strptime(to_date, '%Y-%m-%d')
            to_date_obj = to_date_obj + timedelta(days=1)  # Include entire day
            all_transactions = all_transactions.filter(date__lt=to_date_obj)
        except:
            pass
    
    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(all_transactions, 20)  # 20 transactions per page
    page_number = request.GET.get('page', 1)
    transactions_page = paginator.get_page(page_number)
    
    # Summary stats
    all_trans_for_stats = Transaction.objects.all()
    total_stock_in = all_trans_for_stats.filter(type='IN').aggregate(Sum('quantity'))['quantity__sum'] or 0
    total_stock_out = all_trans_for_stats.filter(type='OUT').aggregate(Sum('quantity'))['quantity__sum'] or 0
    
    context = {
        'transactions': transactions_page,
        'search_query': search_query,
        'selected_type': transaction_type,
        'from_date': from_date,
        'to_date': to_date,
        'total_stock_in': total_stock_in,
        'total_stock_out': total_stock_out,
        'transaction_count': paginator.count,
    }
    return render(request, 'transactions.html', context)

# ==========================
# Orders view
# ==========================
@login_required
def orders(request):
    all_orders = StaffOrder.objects.all()
    return render(request, 'orders.html', {'orders': all_orders})

# ==========================
# Reports view (with JSON for charts)
# ==========================
@login_required
def reports(request):
    product_summary = Product.objects.all()
    transactions_summary = Transaction.objects.values('type').annotate(total_qty=Sum('quantity'))
    
    # Convert queryset to JSON for JS chart
    transactions_json = json.dumps(list(transactions_summary))

    context = {
        'product_summary': product_summary,
        'transactions_json': transactions_json
    }
    return render(request, 'reports.html', context)

# ==========================
# Add Staff view (Admin only)
# ==========================
def is_admin(user):
    """Check if user is superuser (admin only)"""
    return user.is_superuser

@login_required(login_url='login')
@user_passes_test(is_admin)
def add_staff(request):
    """Add new staff member - Admin only"""
    if request.method == 'POST':
        form = AddStaffForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_staff = True  # Mark as staff
            user.save()
            messages.success(request, f'Staff member {user.username} added successfully!')
            return redirect('staff_list')
    else:
        form = AddStaffForm()
    
    return render(request, 'add_staff.html', {'form': form})

@login_required(login_url='login')
@user_passes_test(is_admin)
def staff_list(request):
    """List all staff members - Admin only"""
    from django.contrib.auth.models import User
    staff_members = User.objects.filter(is_staff=True)
    return render(request, 'staff_list.html', {'staff_members': staff_members})

@login_required(login_url='login')
@user_passes_test(is_admin)
def delete_staff(request, user_id):
    """Delete a staff member - Admin only"""
    from django.contrib.auth.models import User
    staff_member = get_object_or_404(User, id=user_id, is_staff=True)
    
    if request.method == 'POST':
        username = staff_member.username
        staff_member.delete()
        messages.success(request, f'Staff member {username} has been removed successfully!')
        return redirect('staff_list')
    
    return render(request, 'delete_staff.html', {'staff_member': staff_member})

# ==========================
# Staff Views
# ==========================
def is_staff(user):
    """Check if user is staff (but not superuser)"""
    # Allow staff users and superusers (admins) to access staff pages.
    # Previously superusers were excluded which prevented admins from
    # viewing staff order details when clicking the View button.
    return user.is_staff

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_products(request):
    """Staff - View all products with advanced filtering and insights"""
    products = Product.objects.all()
    categories = Category.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(Q(name__icontains=search_query) | Q(sku__icontains=search_query))
    
    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    # Filter by stock status
    stock_filter = request.GET.get('stock_status', '')
    if stock_filter == 'out_of_stock':
        products = products.filter(quantity=0)
    elif stock_filter == 'low_stock':
        products = products.filter(quantity__lte=F('reorder_level'), quantity__gt=0)
    elif stock_filter == 'available':
        products = products.filter(quantity__gt=F('reorder_level'))
    
    # Sorting
    sort_by = request.GET.get('sort', '-updated_at')
    if sort_by in ['name', '-name', 'quantity', '-quantity', 'price', '-price', 'updated_at', '-updated_at']:
        products = products.order_by(sort_by)
    
    # Calculate stock insights
    total_stock_value = sum(p.stock_value for p in products)
    avg_stock_value = total_stock_value / products.count() if products.count() > 0 else 0
    
    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_filter,
        'stock_filter': stock_filter,
        'sort_by': sort_by,
        'total_stock_value': total_stock_value,
        'avg_stock_value': avg_stock_value,
    }
    return render(request, 'staff/products.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_orders(request):
    """Staff - Manage orders with enhanced filtering and sorting"""
    from datetime import datetime, timedelta
    
    # Staff should only see their own orders
    orders = StaffOrder.objects.filter(created_by=request.user).order_by('-created_at')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    # (removed toggle) staff views always show only user's own orders
    
    # Quick filter presets
    quick_filter = request.GET.get('quick_filter', '')
    if quick_filter == 'today':
        today = datetime.now().date()
        orders = orders.filter(created_at__date=today)
    elif quick_filter == 'this_week':
        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())
        orders = orders.filter(created_at__date__gte=week_start)
    elif quick_filter == 'high_value':
        # Get orders with total value > average
        avg_value = sum(item.total_price for order in StaffOrder.objects.all() for item in order.items.all()) / max(StaffOrder.objects.count(), 1)
        high_value_orders = []
        for order in orders:
            order_value = sum(item.total_price for item in order.items.all())
            if order_value > avg_value:
                high_value_orders.append(order.id)
        orders = orders.filter(id__in=high_value_orders)
    
    # Sorting
    sort_by = request.GET.get('sort', '-created_at')
    if sort_by in ['created_at', '-created_at', 'status', 'id', '-id']:
        orders = orders.order_by(sort_by)
    
    # Calculate order metrics
    total_value = sum(item.total_price for order in orders for item in order.items.all())
    pending_value = sum(item.total_price for order in orders.filter(status='PENDING') for item in order.items.all())
    approved_value = sum(item.total_price for order in orders.filter(status='APPROVED') for item in order.items.all())
    
    # Additional metrics limited to this staff member
    all_orders = StaffOrder.objects.filter(created_by=request.user)
    pending_count = all_orders.filter(status='PENDING').count()
    approved_count = all_orders.filter(status='APPROVED').count()
    rejected_count = all_orders.filter(status='REJECTED').count()
    
    avg_order_value = total_value / orders.count() if orders.count() > 0 else 0
    avg_items = sum(order.total_items for order in orders) / orders.count() if orders.count() > 0 else 0

    # Compute per-order total to simplify template logic
    for order in orders:
        try:
            order.order_value = sum(item.total_price for item in order.items.all())
        except Exception:
            order.order_value = 0

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'sort_by': sort_by,
        'quick_filter': quick_filter,
        'total_value': total_value,
        'pending_value': pending_value,
        'approved_value': approved_value,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'avg_order_value': avg_order_value,
        'avg_items': avg_items,
    }
    return render(request, 'staff/orders.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_create_order(request):
    """Staff - Create new order with better UX"""
    if request.method == 'POST':
        form = StaffOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.save()
            # Optionally create an initial order item if product and quantity were provided
            initial_product_id = request.POST.get('initial_product')
            initial_quantity = request.POST.get('initial_quantity')
            if initial_product_id and initial_quantity:
                try:
                    qty = int(initial_quantity)
                    if qty > 0:
                        product = Product.objects.filter(id=initial_product_id).first()
                        if product:
                            OrderItem.objects.create(
                                order=order,
                                product=product,
                                quantity=qty,
                                price_at_time=product.price
                            )
                            messages.success(request, f"Order created and {product.name} added ({qty}).")
                        else:
                            messages.warning(request, "Order created but initial product not found.")
                    else:
                        messages.warning(request, "Initial quantity must be greater than zero. Order created without items.")
                except ValueError:
                    messages.warning(request, "Invalid initial quantity. Order created without items.")
            else:
                messages.success(request, "Order created successfully! Now add items to your order.")

            return redirect('staff_order_detail', order_id=order.id)
    else:
        form = StaffOrderForm()
    
    products = Product.objects.all()
    total_stock_value = sum(p.stock_value for p in products)
    
    context = {
        'form': form,
        'products': products,
        'total_stock_value': total_stock_value,
    }
    return render(request, 'staff/create_order.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_order_detail(request, order_id):
    """Staff - View and manage order details with validation"""
    # Ensure staff can only access their own orders
    order = get_object_or_404(StaffOrder, id=order_id, created_by=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add_item':
            product_id = request.POST.get('product')
            quantity = request.POST.get('quantity')
            
            try:
                quantity = int(quantity)
                if quantity < 1:
                    messages.error(request, "Quantity must be at least 1!")
                    return redirect('staff_order_detail', order_id=order.id)
                
                product = get_object_or_404(Product, id=product_id)
                
                # Check if item already exists in order
                existing_item = order.items.filter(product=product).first()
                if existing_item:
                    existing_item.quantity += quantity
                    existing_item.save()
                    messages.success(request, f"Updated {product.name} quantity to {existing_item.quantity}")
                else:
                    item = OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price_at_time=product.price
                    )
                    messages.success(request, f"Added {product.name} to order!")
            except ValueError:
                messages.error(request, "Invalid quantity!")
            
            return redirect('staff_order_detail', order_id=order.id)
        
        elif action == 'edit_item':
            item_id = request.POST.get('item_id')
            quantity = request.POST.get('quantity')
            
            try:
                quantity = int(quantity)
                if quantity < 1:
                    messages.error(request, "Quantity must be at least 1!")
                    return redirect('staff_order_detail', order_id=order.id)
                
                item = get_object_or_404(OrderItem, id=item_id, order=order)
                item.quantity = quantity
                item.save()
                messages.success(request, f"Updated {item.product.name} quantity!")
            except ValueError:
                messages.error(request, "Invalid quantity!")
            
            return redirect('staff_order_detail', order_id=order.id)
        
        elif action == 'remove_item':
            item_id = request.POST.get('item_id')
            item = get_object_or_404(OrderItem, id=item_id, order=order)
            product_name = item.product.name
            item.delete()
            messages.success(request, f"Removed {product_name} from order!")
            return redirect('staff_order_detail', order_id=order.id)
        
        elif action == 'submit_order':
            if order.status == 'PENDING' and order.items.exists():
                order.status = 'PENDING'
                order.save()
                messages.success(request, "Order submitted!")
                return redirect('staff_orders')
        
        elif action == 'approve_order':
            if order.status == 'PENDING':
                # Check stock availability for all items before approval
                insufficient_stock = []
                for item in order.items.all():
                    if item.product.quantity < item.quantity:
                        insufficient_stock.append(f"{item.product.name} (available: {item.product.quantity}, needed: {item.quantity})")
                
                if insufficient_stock:
                    for msg in insufficient_stock:
                        messages.error(request, f"Insufficient stock: {msg}")
                    return redirect('staff_order_detail', order_id=order.id)
                
                # Update stock for each item
                for item in order.items.all():
                    item.product.quantity -= item.quantity
                    item.product.save()
                    
                    # Create transaction record
                    Transaction.objects.create(
                        product=item.product,
                        type='OUT',
                        quantity=item.quantity,
                        user=request.user,
                        notes=f"Approved from Order #{order.id}"
                    )
                
                order.status = 'APPROVED'
                order.save()
                messages.success(request, "Order approved and stock updated successfully!")
                return redirect('staff_orders')
            else:
                messages.error(request, "Only pending orders can be approved!")
                return redirect('staff_order_detail', order_id=order.id)
        
        elif action == 'reject_order':
            form = OrderRejectionForm(request.POST, instance=order)
            if form.is_valid():
                order.status = 'REJECTED'
                form.save()
                messages.success(request, "Order rejected!")
                return redirect('staff_orders')
        
        elif action == 'duplicate_order':
            # Create a copy of the order with all items
            new_order = StaffOrder.objects.create(
                created_by=order.created_by,
                notes=f"Duplicate of Order #{order.id}"
            )
            
            # Copy all items from the original order
            for item in order.items.all():
                OrderItem.objects.create(
                    order=new_order,
                    product=item.product,
                    quantity=item.quantity,
                    price_at_time=item.price_at_time
                )
            
            messages.success(request, f"Order duplicated successfully! New Order ID: #{new_order.id}")
            return redirect('staff_order_detail', order_id=new_order.id)
        
        elif action == 'update_notes':
            notes = request.POST.get('notes', '')
            order.notes = notes
            order.save()
            messages.success(request, "Order notes updated!")
            return redirect('staff_order_detail', order_id=order.id)
    
    item_form = OrderItemForm()
    products = Product.objects.all()
    
    # Calculate order totals and check stock availability
    order_total = 0
    items_data = []
    stock_issues = []
    
    for item in order.items.all():
        item_total = item.total_price
        order_total += item_total
        available = item.product.quantity
        
        items_data.append({
            'item': item,
            'total': item_total,
            'available': available,
            'is_available': available >= item.quantity,
            'shortage': max(0, item.quantity - available),
        })
        
        if available < item.quantity and order.status == 'PENDING':
            stock_issues.append({
                'product': item.product.name,
                'needed': item.quantity,
                'available': available,
                'shortage': item.quantity - available,
            })
    
    # Build timeline
    timeline = []
    timeline.append({
        'event': 'Order Created',
        'timestamp': order.created_at,
        'user': order.created_by.username,
        'icon': '📝',
        'color': '#3498db',
    })
    
    # If updated after creation, it was modified
    if order.updated_at > order.created_at and order.status in ['APPROVED', 'REJECTED']:
        if order.status == 'APPROVED':
            timeline.append({
                'event': 'Order Approved',
                'timestamp': order.updated_at,
                'user': 'System',
                'icon': '✓',
                'color': '#27ae60',
            })
        elif order.status == 'REJECTED':
            timeline.append({
                'event': 'Order Rejected',
                'timestamp': order.updated_at,
                'user': 'System',
                'icon': '✗',
                'color': '#e74c3c',
            })
    
    context = {
        'order': order,
        'item_form': item_form,
        'products': products,
        'items_data': items_data,
        'order_total': order_total,
        'stock_issues': stock_issues,
        'timeline': timeline,
    }
    return render(request, 'staff/order_detail.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_reports(request):
    """Staff - View detailed reports with analytics and trends"""
    # Order history
    orders = StaffOrder.objects.all().order_by('-created_at')
    
    # Stock movement
    transactions = Transaction.objects.all().order_by('-date')
    
    # Date filtering
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        orders = orders.filter(created_at__gte=date_from)
        transactions = transactions.filter(date__gte=date_from)
    
    if date_to:
        orders = orders.filter(created_at__lte=date_to)
        transactions = transactions.filter(date__lte=date_to)
    
    # Calculate report metrics
    total_orders = orders.count()
    total_value = sum(item.total_price for order in orders for item in order.items.all())
    avg_order_value = total_value / total_orders if total_orders > 0 else 0
    
    approved_count = orders.filter(status='APPROVED').count()
    pending_count = orders.filter(status='PENDING').count()
    rejected_count = orders.filter(status='REJECTED').count()
    
    # Stock movement summary
    stock_in = transactions.filter(type='IN').aggregate(total=Sum('quantity'))['total'] or 0
    stock_out = transactions.filter(type='OUT').aggregate(total=Sum('quantity'))['total'] or 0
    net_movement = stock_in - stock_out
    
    context = {
        'orders': orders,
        'transactions': transactions,
        'date_from': date_from,
        'date_to': date_to,
        'total_orders': total_orders,
        'total_value': total_value,
        'avg_order_value': avg_order_value,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count,
        'stock_in': stock_in,
        'stock_out': stock_out,
        'net_movement': net_movement,
    }
    return render(request, 'staff/reports.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_alerts(request):
    """Staff - View alerts with priority levels and history"""
    # Out of stock products - Critical Priority
    out_of_stock = Product.objects.filter(quantity=0).order_by('name')
    
    # Low stock products - Warning Priority
    low_stock = Product.objects.filter(
        quantity__lte=F('reorder_level'), 
        quantity__gt=0
    ).order_by('quantity')
    
    # Critical low stock (below min_stock) - High Priority
    critical_low_stock = Product.objects.filter(
        quantity__lte=F('min_stock'),
        quantity__gt=0
    ).order_by('quantity')
    
    # Alert history (recent alert notifications)
    alert_history = Transaction.objects.filter(type='ALERT').order_by('-date')[:10]
    
    # Count metrics
    total_alerts = out_of_stock.count() + low_stock.count()
    critical_alerts = out_of_stock.count() + critical_low_stock.count()
    
    context = {
        'out_of_stock': out_of_stock,
        'low_stock': low_stock,
        'critical_low_stock': critical_low_stock,
        'alert_history': alert_history,
        'total_alerts': total_alerts,
        'critical_alerts': critical_alerts,
    }
    return render(request, 'staff/alerts.html', context)

@login_required(login_url='staff_login')
@user_passes_test(is_staff, login_url='staff_login')
def staff_send_alert(request, product_id):
    """Staff - Send alert to admin"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        # Create a transaction record as an alert notification
        Transaction.objects.create(
            product=product,
            type='ALERT',
            quantity=0,
            user=request.user,
            notes=f"Low stock alert for {product.name}. Current quantity: {product.quantity}"
        )
        messages.success(request, f"Alert sent to admin for {product.name}!")
        return redirect('staff_alerts')
    
    return render(request, 'staff/confirm_alert.html', {'product': product})


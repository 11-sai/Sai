from django.db import migrations

def add_categories(apps, schema_editor):
    Category = apps.get_model('inventory', 'Category')
    categories = [
        'Electronics',
        'Clothing & Apparel',
        'Groceries & Food',
        'Home & Kitchen',
        'Books & Media',
        'Sports & Outdoors',
        'Health & Beauty',
        'Toys & Games',
        'Furniture',
        'Garden & Outdoor',
    ]
    for name in categories:
        Category.objects.get_or_create(name=name, defaults={'description': f'{name} products'})

def remove_categories(apps, schema_editor):
    Category = apps.get_model('inventory', 'Category')
    Category.objects.filter(name__in=[
        'Electronics',
        'Clothing & Apparel',
        'Groceries & Food',
        'Home & Kitchen',
        'Books & Media',
        'Sports & Outdoors',
        'Health & Beauty',
        'Toys & Games',
        'Furniture',
        'Garden & Outdoor',
    ]).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0002_category_supplier_alter_transaction_options_and_more'),
    ]

    operations = [
        migrations.RunPython(add_categories, remove_categories),
    ]

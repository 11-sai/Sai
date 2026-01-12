from django import forms
from .models import Product, Category, Supplier, StaffOrder, OrderItem, Transaction
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Password'}))

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Category name'}),
            'description': forms.Textarea(attrs={'class':'form-control', 'rows':3, 'placeholder':'Description'}),
        }

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'contact_person', 'email', 'phone', 'address', 'city', 'country']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Supplier name'}),
            'contact_person': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Contact person'}),
            'email': forms.EmailInput(attrs={'class':'form-control', 'placeholder':'Email'}),
            'phone': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Phone number'}),
            'address': forms.Textarea(attrs={'class':'form-control', 'rows':2, 'placeholder':'Address'}),
            'city': forms.TextInput(attrs={'class':'form-control', 'placeholder':'City'}),
            'country': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Country'}),
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'category', 'supplier', 'quantity', 'min_stock', 'price', 'cost_price', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Product name'}),
            'description': forms.Textarea(attrs={'class':'form-control', 'rows':3, 'placeholder':'Description'}),
            'category': forms.Select(attrs={'class':'form-control'}),
            'supplier': forms.Select(attrs={'class':'form-control'}),
            'quantity': forms.NumberInput(attrs={'class':'form-control', 'placeholder':'Quantity'}),
            'min_stock': forms.NumberInput(attrs={'class':'form-control', 'placeholder':'Minimum stock level'}),
            'price': forms.NumberInput(attrs={'class':'form-control', 'placeholder':'Selling price'}),
            'cost_price': forms.NumberInput(attrs={'class':'form-control', 'placeholder':'Cost price'}),
            'image': forms.ClearableFileInput(attrs={'class':'form-control'}),
        }

class StockTransactionForm(forms.Form):
    TRANSACTION_TYPE = (
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out')
    )
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        widget=forms.Select(attrs={'class':'form-control'}),
        label='Product'
    )
    transaction_type = forms.ChoiceField(
        choices=TRANSACTION_TYPE,
        widget=forms.RadioSelect(attrs={'class':'form-check-input'}),
        label='Transaction Type'
    )
    quantity = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class':'form-control', 'placeholder':'Quantity', 'min':'1'}),
        label='Quantity'
    )

class AddStaffForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'}),
        help_text='Password for the staff member'
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}),
        help_text='Confirm password'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email address'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError("Passwords do not match!")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

class StaffOrderForm(forms.ModelForm):
    class Meta:
        model = StaffOrder
        fields = ['notes', 'payment_method', 'customer_identifier']
        widgets = {
            'notes': forms.Textarea(attrs={'class':'form-control', 'rows':3, 'placeholder':'Order notes (optional)'}),
            'payment_method': forms.Select(attrs={'class':'form-control'}),
            'customer_identifier': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Customer name or ID (optional)'}),
        }

class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']
        widgets = {
            'product': forms.Select(attrs={'class':'form-control'}),
            'quantity': forms.NumberInput(attrs={'class':'form-control', 'min':'1'}),
        }

class OrderApprovalForm(forms.ModelForm):
    class Meta:
        model = StaffOrder
        fields = []

class OrderRejectionForm(forms.ModelForm):
    class Meta:
        model = StaffOrder
        fields = ['rejection_reason']
        widgets = {
            'rejection_reason': forms.Textarea(attrs={'class':'form-control', 'rows':3, 'placeholder':'Reason for rejection'}),
        }

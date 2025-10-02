from django import forms
from .models import Product

# Custom widget for multiple file upload
class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class ProductForm(forms.ModelForm):
    

    class Meta:
        model = Product
        fields = ['name', 'description', 'category', 'price_buy', 'price_rent', 'type', 'contact_number']

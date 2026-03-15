from django import forms
from .models import Drug, SaleItem, Customer

class DrugUpdateForm(forms.ModelForm):
    class Meta:
        model = Drug
        fields = [
            'wholesale_price', 'retail_price', 'inventory'
        ]

class SaleForm(forms.ModelForm):
    class Meta:
        model = SaleItem
        fields = [
                'drug', 'quantity'
        ]

class DrugForm(forms.ModelForm):
    class Meta:
        model = Drug
        fields = [
            'name', 'wholesale_price', 'retail_price', 'inventory'
        ]

class CutomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'name', 'number'
        ]
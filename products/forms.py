from django import forms
from .models import Product, Category, Tag

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'category', 'tags']

        widgets = {
            'name': forms.TextInput(attrs={"placeholder": "e.g. Linen Table Runner"}),
            'price': forms.NumberInput(attrs={"placeholder": "100.00", "step": "0.01"}),
            'stock': forms.NumberInput(attrs={"placeholder": "23"}),
            'description': forms.Textarea(attrs={"placeholder": "Write a concise description covering materials, size, or care notes..."}),
            'tags': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        categories = Category.objects.order_by('name')
        tags = Tag.objects.order_by('name')
        self.fields['category'].queryset = categories
        self.fields['tags'].queryset = tags

        self.has_categories = categories.exists()
        self.has_tags = tags.exists()

    def clean_price(self):
        price = self.cleaned_data.get('price')

        if price is not None and price <= 0:
            raise forms.ValidationError("Price cannot be negative or zero.")

        return price

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']

class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name']
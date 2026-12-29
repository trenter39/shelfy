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

from django import forms
from django.utils.text import slugify
from .models import Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        labels = {
            'name': 'Category name',
            'description': 'Description',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'e.g. Lighting',
                'autocomplete': 'off',
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Short note about what belongs in this category...',
                'rows': 3,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['description'].required = False

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        qs = Category.objects.filter(name__iexact=name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('A category with this name already exists.')
        return name

    def save(self, commit=True):
        category = super().save(commit=False)
        if not category.slug:
            base_slug = slugify(category.name) or 'category'
            slug = base_slug
            counter = 1
            while Category.objects.filter(slug=slug).exclude(pk=category.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            category.slug = slug
        if commit:
            category.save()
        return category

class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name']
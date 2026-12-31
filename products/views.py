from decimal import Decimal
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from django.urls import reverse_lazy
from django.db.models import (
    Count,
    DecimalField,
    ExpressionWrapper,
    Sum,
    F,
    Min,
    Q,
    Value
)
from django.db.models.functions import Coalesce
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .mixins import OwnerRequiredMixin
from .models import Product, Category, Tag
from .forms import ProductForm, CategoryForm, TagForm

class UserProductListView(OwnerRequiredMixin, ListView):
    model = Product
    template_name = 'dashboard.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        return Product.objects.annotate(
            total_item_value=F('price') * F('stock')
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        context['total_count'] = qs.count()
        aggregated_data = qs.aggregate(
            total_inventory_value=Sum('total_item_value'),
            total_inventory_stock=Sum('stock')
        )
        context['total_value'] = aggregated_data['total_inventory_value'] or 0
        context['total_stock'] = aggregated_data['total_inventory_stock'] or 0
        return context

class ProductListView(ListView):
    model = Product
    template_name = 'products.html'
    context_object_name = 'products'
    paginate_by = 9

    SORT_OPTIONS = {
        'name_asc': 'name',
        'name_desc': '-name',
        'price_asc': 'price',
        'price_desc': '-price',
        'stock_asc': 'stock',
        'stock_desc': '-stock'
    }

    def get_template_names(self):
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return [self.partial_template_name]
        return [self.template_name]

    def get_queryset(self):
        queryset = (
            Product.objects.filter(stock__gt=0)
            .select_related('category')
            .prefetch_related('tags')
        )

        category_ids = self.request.GET.getlist('category')
        tag_ids = self.request.GET.getlist('tag')
        search_query = self.request.GET.get('search', '').strip()
        sort_option = self.request.GET.get('sort', 'name_asc')

        if category_ids:
            queryset = queryset.filter(category_id__in=category_ids)

        if tag_ids:
            queryset = queryset.filter(tags__id__in=tag_ids)
        
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(tags__name__icontains=search_query)
            )

        order_field = self.SORT_OPTIONS.get(sort_option, 'name')
        return queryset.distinct().order_by(order_field)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_categories'] = Category.objects.all().order_by('name')
        context['all_tags'] = Tag.objects.all().order_by('name')

        context['search_query'] = self.request.GET.get('search', '').strip()
        context['sort_option'] = self.request.GET.get('sort', 'name_asc')
        context['selected_categories'] = self.request.GET.getlist('category')
        context['selected_tags'] = self.request.GET.getlist('tag')

        context['results_count'] = context['paginator'].count
        return context
    
class ProductDetailView(DetailView):
    model = Product
    template_name = 'product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        return super().get_context_data(**kwargs)
        context["total_shelf_value"] = product.price * product.stock
        return context

class ProductCreateView(OwnerRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'add_product.html'
    success_url = reverse_lazy('products')

class ProductUpdateView(OwnerRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'edit_product.html'
    success_url = reverse_lazy('products')

class ProductDeleteView(OwnerRequiredMixin, DeleteView):
    model = Product
    http_method_names = ['post']
    success_url = reverse_lazy('products')

class CategoryListView(ListView):
    model = Category
    template_name = 'categories.html'
    context_object_name = 'categories'

    def is_owner(self):
        user = self.request.user
        return user.is_authenticated and user.is_staff

    def get_queryset(self):
        queryset = Category.objects.annotate(
            product_count=Count('products', distinct=True),
        )

        if self.is_owner():
            shelf_value_expr = ExpressionWrapper(
                F('products__price') * F('products__stock'),
                output_field=DecimalField(max_digits=16, decimal_places=2),
            )
            queryset = queryset.annotate(
                units_in_stock=Coalesce(
                    Sum('products__stock', filter=Q(products__stock__gt=0)),
                    Value(0),
                ),
                shelf_value=Coalesce(
                    Sum(
                        shelf_value_expr,
                        filter=Q(products__stock__gt=0),
                        output_field=DecimalField(max_digits=16, decimal_places=2),
                    ),
                    Value(Decimal('0.00')),
                    output_field=DecimalField(max_digits=16, decimal_places=2),
                ),
            )
        else:
            queryset = queryset.annotate(
                in_stock_count=Count(
                    'products',
                    filter=Q(products__stock__gt=0),
                    distinct=True,
                ),
                start_price=Min(
                    'products__price',
                    filter=Q(products__stock__gt=0),
                ),
            )

        return queryset.order_by('name')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        is_owner = self.is_owner()
        context['is_owner'] = is_owner
        if is_owner:
            context['category_form'] = CategoryForm()
        return context
        

class CategorySaveView(OwnerRequiredMixin, View):
    def post(self, request, pk=None):
        instance = get_object_or_404(Category, pk=pk) if pk else None
        form = CategoryForm(request.POST, instance=instance)

        if form.is_valid():
            category = form.save()
            return JsonResponse({
                'id': category.id,
                'name': category.name,
                'description': category.description,
                'slug': category.slug,
            })

        return JsonResponse({'errors': form.errors}, status=400)

class CategoryDeleteView(OwnerRequiredMixin, View):
    def post(self, request, pk):
        category = get_object_or_404(Category, pk=pk)

        if category.products.exists():
            return JsonResponse(
                {'error': 'Cannot delete a category that still has products. Reassign them first.'},
                status=400
            )

        category.delete()
        return JsonResponse({'deleted': True})

class CategoryDetailView(DetailView):
    model = Category
    template_name = 'category_detail.html'
    context_object_name = 'category'

class TagSaveView(OwnerRequiredMixin, View):
    def post(self, request, pk=None):
        instance = get_object_or_404(Tag, pk=pk) if pk else None
        form = TagForm(request.POST, instance=tag)

        if form.is_valid():
            tag = form.save()
            return JsonResponse({'id': tag.id, 'name': tag.name})
        return JsonResponse({'errors': form.errors}, status=400)

class TagDeleteView(OwnerRequiredMixin, View):
    def post(self, request, pk):
        tag = get_object_or_404(Tag, pk=pk)
        tag.delete()
        return JsonResponse({'deleted': True})
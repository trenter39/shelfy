from django.urls import reverse_lazy
from django.db.models import Count, Sum, F
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Product, Category, Tag
from .forms import ProductForm

class UserProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'dashboard.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user).annotate(
            total_item_value=F('price') * F('stock')
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()

        context['total_count'] = qs.count()

        aggregated_data = qs.aggregate(total_inventory_value=Sum('total_item_value'))
        context['total_value'] = aggregated_data['total_inventory_value'] or 0

        return context

class ProductListView(ListView):
    model = Product
    template_name = 'products.html'
    context_object_name = 'products'
    paginate_by = 9

    def get_queryset(self):
        queryset = Product.objects.filter(stock__gt=0).select_related('category').prefetch_related('tags')

        category_ids = self.request.GET.getlist('category')
        tag_ids = self.request.GET.getlist('tag')

        if category_ids:
            queryset = queryset.filter(category_id__in=category_ids)

        if tag_ids:
            queryset = queryset.filter(tags__id__in=tag_ids)
        
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)

        sort_option = self.request.GET.get('sort', '')
        if sort_option == 'name':
            queryset = queryset.order_by('name')
        elif sort_option == 'price':
            queryset = queryset.order_by('price')
        else:
            queryset = queryset.order_by('name')

        return queryset.distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_categories'] = Category.objects.all().order_by('name')
        context['all_tags'] = Tag.objects.all().order_by('name')

        context['search_query'] = self.request.GET.get('search', '')
        context['sort_option'] = self.request.GET.get('sort', '')
        context['selected_categories'] = self.request.GET.getlist('category')
        context['selected_tags'] = self.request.GET.getlist('tag')

        context['results_count'] = self.get_queryset().count()

        return context
    
class ProductDetailView(DetailView):
    model = Product
    template_name = 'product_detail.html'
    context_object_name = 'product'

class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'add_product.html'
    success_url = reverse_lazy('products')

    def form_valid(self, form):
        form.instance.seller = self.request.user
        return super().form_valid(form)

class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'edit_product.html'
    success_url = reverse_lazy('products')

    def test_func(self):
        product = self.get_object()
        return self.request.user == product.seller

class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    template_name = 'delete_product.html'
    success_url = reverse_lazy('products')

    def test_func(self):
        product = self.get_object()
        return self.request.user == product.seller

class CategoryListView(ListView):
    model = Category
    template_name = 'category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Category.objects.annotate(product_count=Count('products')).order_by('name')

class CategoryDetailView(DetailView):
    model = Category
    template_name = 'category_detail.html'
    context_object_name = 'category'
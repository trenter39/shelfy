from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from django.views.generic import RedirectView
from products.views import (
    UserProductListView, ProductListView, ProductDetailView, ProductCreateView,
    ProductUpdateView, ProductDeleteView,
    CategoryListView, CategoryDetailView,
    CategorySaveView, CategoryDeleteView
)
from users.views import (
    RegisterView, ProfileView, ProfileEditView
)
from orders.views import (
    AddToCartAPIView
)
from users.forms import EmailAuthenticationForm

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url=reverse_lazy('products'), permanent=False)),

    path('auth/login/', auth_views.LoginView.as_view(
        template_name='auth/login.html', authentication_form=EmailAuthenticationForm,
    ),
    name='login'
    ),
    path('auth/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', ProfileEditView.as_view(), name='profile_edit'),
    path('dashboard/', UserProductListView.as_view(), name='dashboard'),

    path('products/', ProductListView.as_view(), name='products'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/add/', ProductCreateView.as_view(), name='add_product'),
    path('products/<int:pk>/edit/', ProductUpdateView.as_view(), name='edit_product'),
    path('products/<int:pk>/delete/', ProductDeleteView.as_view(), name='delete_product'),

    path('categories/', CategoryListView.as_view(), name='category_list'),

    path('categories/save/', CategorySaveView.as_view(), name='category_create'),
    path('categories/<int:pk>/save/', CategorySaveView.as_view(), name='category_edit'),
    path('categories/<int:pk>/delete/', CategoryDeleteView.as_view(), name='category_delete'),

    path('api/cart/add/<int:product_id>', AddToCartAPIView.as_view(), name='api_cart_add')
]

handler404 = 'shop.views.page_not_found'

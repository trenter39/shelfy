import json
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from products.models import Product
from .models import Cart, CartItem

class AddToCartAPIView(LoginRequiredMixin, View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, pk=product_id, stock_gt=0)
        cart, _ = Cart.objects.get_or_create(user=request.user)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += 1
            item.save()

        return JsonResponse({
            'status': 'ok',
            'product_id': product.id,
            'quantity': item.quantity,
            'cart_total_items': sum(i.quantity for i in cart.items.all())
        })

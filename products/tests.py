from django.test import TestCase


class RoutingTests(TestCase):
    def test_root_redirects_to_products(self):
        response = self.client.get('/')

        self.assertRedirects(response, '/products/', fetch_redirect_response=False)

    def test_products_page_loads(self):
        response = self.client.get('/products/')

        self.assertEqual(response.status_code, 200)

    def test_unknown_route_renders_custom_not_found_page(self):
        response = self.client.get('/this-route-does-not-exist/')

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Page not found', status_code=404)
        self.assertContains(response, 'href="/products/"', status_code=404)

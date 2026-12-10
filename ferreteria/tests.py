from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Categoria, Producto


class ProductoAPITests(APITestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Herramientas Manuales')
        self.producto = Producto.objects.create(
            nombre='Martillo de Uña 16oz',
            stock=10,
            precio='8990.00',
            categoria=self.categoria,
            imagen='https://ejemplo.cl/martillo.png',
        )
        self.superuser = User.objects.create_superuser(
            username='admin_test',
            email='admin@example.com',
            password='AdminPassword123!',
        )
        self.list_url = reverse('api-producto-list')
        self.detail_url = reverse('api-producto-detail', args=[self.producto.id])
        self.token_url = reverse('token_obtain_pair')
        self.refresh_url = reverse('token_refresh')

    def _autenticar(self):
        response = self.client.post(
            self.token_url,
            {'username': 'admin_test', 'password': 'AdminPassword123!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return response.data

    def test_listado_publico(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_detalle_existente_publico(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nombre'], 'Martillo de Uña 16oz')

    def test_detalle_inexistente_retorna_404(self):
        url = reverse('api-producto-detail', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_escritura_sin_token_retorna_401(self):
        payload = {
            'nombre': 'Sin Token',
            'stock': 5,
            'precio': '5000.00',
            'categoria': self.categoria.id,
        }
        r_post = self.client.post(self.list_url, payload, format='json')
        r_patch = self.client.patch(self.detail_url, {'stock': 2}, format='json')
        r_delete = self.client.delete(self.detail_url)
        self.assertEqual(r_post.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(r_patch.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(r_delete.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_obtener_y_refrescar_token_con_rotacion_y_blacklist(self):
        tokens = self._autenticar()
        r_refresh = self.client.post(
            self.refresh_url,
            {'refresh': tokens['refresh']},
            format='json',
        )
        self.assertEqual(r_refresh.status_code, status.HTTP_200_OK)
        self.assertIn('access', r_refresh.data)
        self.assertIn('refresh', r_refresh.data)

        # El refresh anterior debe quedar en blacklist tras la rotación
        r_reuso = self.client.post(
            self.refresh_url,
            {'refresh': tokens['refresh']},
            format='json',
        )
        self.assertEqual(r_reuso.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_crear_producto_valido_con_token(self):
        self._autenticar()
        payload = {
            'nombre': 'Llave de Torque 1/2',
            'stock': 15,
            'precio': '34990.00',
            'categoria': self.categoria.id,
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Producto.objects.count(), 2)

    def test_crear_producto_invalido_retorna_400(self):
        self._autenticar()
        payload = {
            'nombre': 'Ab',
            'stock': -3,
            'precio': '0.00',
            'categoria': 9999,
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', response.data)
        self.assertIn('precio', response.data)
        self.assertIn('stock', response.data)
        self.assertIn('categoria', response.data)

    def test_actualizar_producto_patch_y_put_con_token(self):
        self._autenticar()
        r_patch = self.client.patch(
            self.detail_url,
            {'stock': 25, 'precio': '9500.00'},
            format='json',
        )
        self.assertEqual(r_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(r_patch.data['stock'], 25)

        r_put = self.client.put(
            self.detail_url,
            {
                'nombre': 'Martillo Profesional 16oz',
                'stock': 30,
                'precio': '10990.00',
                'categoria': self.categoria.id,
                'imagen': 'https://ejemplo.cl/martillo-pro.png',
            },
            format='json',
        )
        self.assertEqual(r_put.status_code, status.HTTP_200_OK)
        self.assertEqual(r_put.data['nombre'], 'Martillo Profesional 16oz')

    def test_eliminar_producto_con_token(self):
        self._autenticar()
        r_delete = self.client.delete(self.detail_url)
        self.assertEqual(r_delete.status_code, status.HTTP_204_NO_CONTENT)
        r_get = self.client.get(self.detail_url)
        self.assertEqual(r_get.status_code, status.HTTP_404_NOT_FOUND)
from rest_framework import generics
from .models import Producto
from .serializers import ProductoSerializer


class ProductoListAPIView(generics.ListAPIView):
    queryset = Producto.objects.select_related('categoria').order_by('id')
    serializer_class = ProductoSerializer


class ProductoDetailAPIView(generics.RetrieveAPIView):
    queryset = Producto.objects.select_related('categoria').all()
    serializer_class = ProductoSerializer
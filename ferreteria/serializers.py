from decimal import Decimal
from rest_framework import serializers
from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True,
    )
    imagen = serializers.URLField(
        max_length=500,
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    class Meta:
        model = Producto
        fields = [
            'id',
            'nombre',
            'stock',
            'precio',
            'categoria',
            'categoria_nombre',
            'imagen',
        ]

    def validate_nombre(self, value):
        nombre_limpio = value.strip()
        if len(nombre_limpio) < 3:
            raise serializers.ValidationError(
                'El nombre del producto debe tener al menos 3 caracteres.'
            )
        return nombre_limpio

    def validate_precio(self, value):
        if value is None or value <= Decimal('0'):
            raise serializers.ValidationError(
                'El precio debe ser mayor a 0.'
            )
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError(
                'El stock no puede ser negativo.'
            )
        return value
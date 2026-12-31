from django.db import models
from django.utils import timezone

from core.models import Cliente, Estado, Producto


class Pedido(models.Model):
    """Dato TRANSACCIONAL: cabecera de cada venta."""

    cliente = models.ForeignKey(Cliente, on_delete=models.RESTRICT, related_name="pedidos")
    estado = models.ForeignKey(Estado, on_delete=models.RESTRICT, related_name="pedidos")
    fecha = models.DateTimeField(default=timezone.now)
    observaciones = models.TextField(blank=True)

    class Meta:
        ordering = ["-fecha"]
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"
        indexes = [
            models.Index(fields=["cliente", "fecha"], name="pedido_cliente_fecha_idx"),
        ]

    def __str__(self):
        return f"Pedido {self.id} - {self.cliente.nombre}"

class LineaPedido(models.Model):
    """Dato TRANSACCIONAL: cada renglón del pedido (tabla intermedia Pedido-Producto)."""

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="lineas")
    producto = models.ForeignKey(Producto, on_delete=models.RESTRICT, related_name="lineas")
    cantidad = models.PositiveIntegerField(default=1)
    precio_aplicado = models.DecimalField(max_digits=10, decimal_places=2, blank=True)
    iva_aplicado = models.DecimalField(max_digits=4, decimal_places=2, blank=True)

    class Meta:
        verbose_name = "línea de pedido"
        verbose_name_plural = "líneas de pedido"
        constraints = [
            models.CheckConstraint(condition=models.Q(cantidad__gt=0), name="linea_cantidad_positiva"),
            models.UniqueConstraint(fields=["pedido", "producto"], name="linea_producto_unico_por_pedido"),
        ]

    def save(self, *args, **kwargs):
        if self.precio_aplicado is None:
            self.precio_aplicado = self.producto.precio
        if self.iva_aplicado is None:
            self.iva_aplicado = self.producto.iva
        super().save(*args, **kwargs)

    @property
    def importe(self):
        """Importe de la línea con IVA."""
        if self.precio_aplicado is None or self.iva_aplicado is None:
            return 0
        return round(self.precio_aplicado * self.cantidad * (1 + self.iva_aplicado / 100), 2)

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"
from django.db import models


class Cliente(models.Model):
    """Dato MAESTRO: se da de alta una vez y se usa en muchos pedidos."""

    nif = models.CharField("NIF", max_length=9, unique=True)
    nombre = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    telefono = models.CharField("teléfono", max_length=20, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "cliente"
        verbose_name_plural = "clientes"

    def __str__(self):
        return f"{self.nombre} ({self.nif})"


class Producto(models.Model):
    """Dato MAESTRO: el catálogo, se consulta en cada venta."""

    sku = models.CharField("SKU", max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    precio = models.DecimalField("precio (€)", max_digits=10, decimal_places=2)
    iva = models.DecimalField("IVA (%)", max_digits=4, decimal_places=2, default=21)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "producto"
        verbose_name_plural = "productos"
        constraints = [
            models.CheckConstraint(condition=models.Q(precio__gte=0), name="producto_precio_no_negativo"),
            models.CheckConstraint(condition=models.Q(iva__gte=0), name="producto_iva_no_negativo"),
        ]

    def __str__(self):
        return f"{self.sku} - {self.nombre}"


class Estado(models.Model):
    """Dato MAESTRO: lista fija de estados por los que pasa un pedido."""

    class Codigo(models.TextChoices):
        BORRADOR = "BORRADOR", "Borrador"
        CONFIRMADO = "CONFIRMADO", "Confirmado"
        FACTURADO = "FACTURADO", "Facturado"
        COBRADO = "COBRADO", "Cobrado"

    codigo = models.CharField(max_length=20, choices=Codigo.choices, unique=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden"]
        verbose_name = "estado"
        verbose_name_plural = "estados"
        constraints = [
            models.CheckConstraint(condition=models.Q(codigo__in=["BORRADOR", "CONFIRMADO", "FACTURADO", "COBRADO"]), name="estado_codigo_valido"),
        ]

    def __str__(self):
        return self.get_codigo_display()
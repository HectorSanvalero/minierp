from django.contrib import admin

from .models import Cliente, Estado, Producto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["nif", "nombre", "email", "telefono", "activo"]
    search_fields = ["nif", "nombre", "email"]
    list_filter = ["activo"]


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ["sku", "nombre", "precio", "iva", "activo"]
    search_fields = ["sku", "nombre"]
    list_filter = ["activo"]


@admin.register(Estado)
class EstadoAdmin(admin.ModelAdmin):
    list_display = ["codigo", "orden"]
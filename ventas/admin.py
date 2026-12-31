from django.contrib import admin

from .models import LineaPedido, Pedido


class LineaPedidoInline(admin.TabularInline):
    model = LineaPedido
    extra = 1
    autocomplete_fields = ["producto"]
    readonly_fields = ["importe"]


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["id", "cliente", "estado", "fecha", "total"]
    list_filter = ["estado"]
    search_fields = ["cliente__nombre", "cliente__nif"]
    autocomplete_fields = ["cliente"]
    inlines = [LineaPedidoInline]

    @admin.display(description="total (€)")
    def total(self, obj):
        return sum(linea.importe for linea in obj.lineas.all())
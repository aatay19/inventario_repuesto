from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User # Importamos el modelo original
from .models import Usuario, Proveedor, Cliente, Categoria, Producto, MovimientoInventario, Pedido, DetallePedido

# Desregistramos el modelo User original para evitar duplicados en el panel
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

# Configuración de Usuario personalizado
@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        (None, {'fields': ('rol',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {'fields': ('rol',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'rol', 'is_staff')
    list_filter = ('rol', 'is_staff', 'is_superuser', 'is_active')

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ('nombre_empresa', 'identificacion_fiscal', 'contacto_nombre', 'telefono', 'email')
    search_fields = ('nombre_empresa', 'identificacion_fiscal', 'contacto_nombre')

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre_completo', 'identificacion', 'telefono', 'email')
    search_fields = ('nombre_completo', 'identificacion')

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('sku', 'nombre', 'categoria', 'marca', 'stock_actual', 'stock_minimo', 'precio_venta')
    list_filter = ('categoria', 'marca')
    search_fields = ('sku', 'nombre', 'descripcion')
    readonly_fields = ('stock_actual',)

@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ('fecha_hora', 'producto', 'tipo_movimiento', 'cantidad', 'usuario')
    list_filter = ('tipo_movimiento', 'fecha_hora', 'usuario')
    search_fields = ('producto__nombre', 'referencia')
    readonly_fields = ('fecha_hora',)

class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 1

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'fecha', 'proveedor', 'usuario', 'estado', 'total_venta')
    list_filter = ('estado', 'fecha', 'usuario')
    search_fields = ('proveedor__nombre_empresa', 'id')
    inlines = [DetallePedidoInline]
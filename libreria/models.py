from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal

# 1. Usuarios (Extensión de AbstractUser)
class Usuario(AbstractUser):
    ROL_CHOICES = [
        ('ADMIN', 'Administrador'),
        ('VENDEDOR', 'Vendedor'),
        ('BODEGUERO', 'Bodeguero'),
    ]
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='VENDEDOR')
    
    # Se añaden related_name explícitos para evitar conflictos con el modelo User por defecto de Django
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name="usuario_set_custom",
        related_query_name="usuario",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="usuario_set_custom",
        related_query_name="usuario",
    )

    def __str__(self):
        return f"{self.username} ({self.get_rol_display()})"

# 2. Proveedores
class Proveedor(models.Model):
    nombre_empresa = models.CharField(max_length=150, verbose_name="Nombre de la Empresa")
    identificacion_fiscal = models.CharField(max_length=50, unique=True, verbose_name="Identificación Fiscal (RUT/NIT/DNI)")
    contacto_nombre = models.CharField(max_length=100, verbose_name="Persona de Contacto")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    email = models.EmailField(verbose_name="Correo Electrónico")
    direccion = models.TextField(verbose_name="Dirección")

    def __str__(self):
        return self.nombre_empresa

# 3. Clientes
class Cliente(models.Model):
    nombre_completo = models.CharField(max_length=150, verbose_name="Nombre Completo")
    identificacion = models.CharField(max_length=50, unique=True, verbose_name="Identificación")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    email = models.EmailField(verbose_name="Correo Electrónico")

    def __str__(self):
        return self.nombre_completo

# 4. Categorías
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de Categoría")

    def __str__(self):
        return self.nombre

# 5. Productos (Inventario)
class Producto(models.Model):
    sku = models.CharField(max_length=50, unique=True, verbose_name="SKU / Código de Barras")
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Producto")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, verbose_name="Categoría")
    marca = models.CharField(max_length=100, blank=True, null=True, verbose_name="Marca")
    stock_minimo = models.PositiveIntegerField(default=0, verbose_name="Stock Mínimo")
    stock_actual = models.IntegerField(default=0, verbose_name="Stock Actual")
    precio_compra = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))], verbose_name="Precio de Compra")
    precio_venta = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))], verbose_name="Precio de Venta")
    ubicacion_bodega = models.CharField(max_length=100, blank=True, null=True, verbose_name="Ubicación en Bodega")

    def __str__(self):
        return f"[{self.sku}] {self.nombre}"

# 6. Movimientos de Inventario
class MovimientoInventario(models.Model):
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('DEVOLUCION', 'Devolución'),
    ]
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True, blank=True, related_name='movimientos')
    producto_nombre_historico = models.CharField(max_length=150, blank=True, null=True, help_text="Almacena el nombre del producto en caso de que sea eliminado")
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT, verbose_name="Usuario responsable")
    tipo_movimiento = models.CharField(max_length=20, choices=TIPO_CHOICES)
    cantidad = models.PositiveIntegerField(verbose_name="Cantidad")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    referencia = models.CharField(max_length=100, blank=True, null=True, help_text="Ej: Factura #123 o Pedido #45")
    observaciones = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Guardar el nombre del producto histórico por si se elimina el producto
        if self.producto:
            self.producto_nombre_historico = self.producto.nombre

        # Lógica para actualizar el stock_actual del producto
        if not self.pk:  # Solo si es un movimiento nuevo
            if self.producto:
                if self.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                    self.producto.stock_actual += self.cantidad
                elif self.tipo_movimiento == 'SALIDA':
                    self.producto.stock_actual -= self.cantidad
                
                self.producto.save()
        else:
            # Es una edición
            old_movimiento = MovimientoInventario.objects.get(pk=self.pk)
            
            if self.producto:
                if self.producto == old_movimiento.producto:
                    # Deshacer viejo
                    if old_movimiento.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                        self.producto.stock_actual -= old_movimiento.cantidad
                    elif old_movimiento.tipo_movimiento == 'SALIDA':
                        self.producto.stock_actual += old_movimiento.cantidad
                    
                    # Aplicar nuevo
                    if self.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                        self.producto.stock_actual += self.cantidad
                    elif self.tipo_movimiento == 'SALIDA':
                        self.producto.stock_actual -= self.cantidad
                    
                    self.producto.save()
                else:
                    # Si el producto cambió
                    if old_movimiento.producto:
                        if old_movimiento.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                            old_movimiento.producto.stock_actual -= old_movimiento.cantidad
                        elif old_movimiento.tipo_movimiento == 'SALIDA':
                            old_movimiento.producto.stock_actual += old_movimiento.cantidad
                        old_movimiento.producto.save()
                    
                    # Aplicar nuevo
                    if self.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                        self.producto.stock_actual += self.cantidad
                    elif self.tipo_movimiento == 'SALIDA':
                        self.producto.stock_actual -= self.cantidad
                    self.producto.save()
            elif old_movimiento.producto:
                # Si ahora no hay producto, pero antes sí (ej. se seteó a null, aunque esto solo pasa via on_delete normalmente)
                if old_movimiento.tipo_movimiento in ['ENTRADA', 'DEVOLUCION']:
                    old_movimiento.producto.stock_actual -= old_movimiento.cantidad
                elif old_movimiento.tipo_movimiento == 'SALIDA':
                    old_movimiento.producto.stock_actual += old_movimiento.cantidad
                old_movimiento.producto.save()
        
        super().save(*args, **kwargs)

    def __str__(self):
        nombre_prod = self.producto.nombre if self.producto else (self.producto_nombre_historico or "Producto Eliminado")
        return f"{self.tipo_movimiento} - {nombre_prod} ({self.cantidad})"

# 8. Pedidos (Ventas)
class Pedido(models.Model):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('INCOMPLETO', 'Incompleto'),
        ('COMPLETADO', 'Completado'),
        ('CANCELADO', 'Cancelado'),
    ]
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT)
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT, verbose_name="Responsable")
    fecha = models.DateField(default=timezone.now)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    total_venta = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nota_incompleto = models.TextField(blank=True, null=True, verbose_name="Nota de pedido incompleto")

    def __str__(self):
        return f"Pedido #{self.id} - {self.proveedor.nombre_empresa}"

# 8. Detalle de Pedido
class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio_unitario_historico = models.DecimalField(max_digits=12, decimal_places=2, help_text="Precio al momento de la venta")

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre} (Pedido #{self.pedido_id})"

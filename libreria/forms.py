from django import forms
from .models import Usuario, Producto, Cliente, Proveedor, Categoria, MovimientoInventario, Pedido, DetallePedido
from django.forms import inlineformset_factory

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = '__all__'
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['sku', 'nombre', 'descripcion', 'categoria', 'marca', 'stock_minimo', 'precio_compra', 'precio_venta', 'ubicacion_bodega']
        widgets = {
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SKU o Código de Barras'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del Producto'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción opcional'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'stock_minimo': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio_compra': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'precio_venta': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Precio en dólares ($)'}),
            'ubicacion_bodega': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pasillo, Estante, etc.'}),
        }

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre_completo', 'identificacion', 'telefono', 'email']
        widgets = {
            'nombre_completo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre y Apellidos'}),
            'identificacion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI / CI / RUC'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre_empresa', 'identificacion_fiscal', 'contacto_nombre', 'telefono', 'email', 'direccion']
        widgets = {
            'nombre_empresa': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre Comercial'}),
            'identificacion_fiscal': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NIT / RUT / RIF'}),
            'contacto_nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del contacto'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class ProductoConStockField(forms.ModelChoiceField):
    """Campo personalizado que muestra el stock disponible junto al nombre del producto."""
    def label_from_instance(self, obj):
        return f"[{obj.sku}] {obj.nombre} — Stock: {obj.stock_actual}"

class MovimientoForm(forms.ModelForm):
    producto = ProductoConStockField(
        queryset=Producto.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = MovimientoInventario
        fields = ['producto', 'tipo_movimiento', 'cantidad', 'referencia', 'observaciones']
        widgets = {
            'tipo_movimiento': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'referencia': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Factura #123'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean(self):
        cleaned_data = super().clean()
        producto = cleaned_data.get('producto')
        tipo_movimiento = cleaned_data.get('tipo_movimiento')
        cantidad = cleaned_data.get('cantidad')

        if producto and tipo_movimiento == 'SALIDA' and cantidad is not None:
            if self.instance.pk:
                # Estamos editando
                if self.instance.producto == producto and self.instance.tipo_movimiento == 'SALIDA':
                    diferencia = cantidad - self.instance.cantidad
                    # Si la diferencia es positiva, estamos retirando más unidades de las que se retiraron originalmente
                    if diferencia > 0 and producto.stock_actual < diferencia:
                        raise forms.ValidationError(
                            f'Stock insuficiente para aumentar la salida en {diferencia} unidad(es). El stock actual es de {producto.stock_actual} unidad(es).'
                        )
                else:
                    # Si cambió el producto o el tipo de movimiento anterior no era SALIDA
                    if producto.stock_actual < cantidad:
                        raise forms.ValidationError(
                            f'Stock insuficiente. El stock actual es de {producto.stock_actual} unidad(es).'
                        )
            else:
                # Nuevo movimiento
                if producto.stock_actual < cantidad:
                    raise forms.ValidationError(
                        f'Stock insuficiente. El stock actual es de {producto.stock_actual} unidad(es).'
                    )
        
        return cleaned_data

# --- FORMULARIOS DE PEDIDOS ---

class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['proveedor', 'fecha', 'estado', 'nota_incompleto']
        widgets = {
            'proveedor': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-select', 'id': 'id_estado'}),
            'nota_incompleto': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'id': 'id_nota_incompleto'}),
        }

DetallePedidoFormSet = inlineformset_factory(
    Pedido, DetallePedido,
    fields=['producto', 'cantidad'],
    extra=1,
    can_delete=True,
    widgets={
        'producto': forms.Select(attrs={'class': 'form-select item-select'}),
        'cantidad': forms.NumberInput(attrs={'class': 'form-control item-qty', 'min': '1'}),
    }
)
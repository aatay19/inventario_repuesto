from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..models import Producto, MovimientoInventario, Pedido, Cliente, Proveedor

@login_required
def index(request):
    productos = Producto.objects.all()
    num_bajo_stock = sum(1 for p in productos if p.stock_actual <= p.stock_minimo)
    
    context = {
        'total_productos': productos.count(),
        'total_pedidos': Pedido.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_proveedores': Proveedor.objects.count(),
        'num_bajo_stock': num_bajo_stock,
        'ultimos_movimientos': MovimientoInventario.objects.all().order_by('-fecha_hora')[:5],
    }
    return render(request, 'index.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from ..models import Pedido, DetallePedido, Producto
from ..forms import PedidoForm, DetallePedidoFormSet
from ..services import procesar_movimiento_inventario

@login_required
def pedidos_index(request):
    pedidos = Pedido.objects.all().order_by('-fecha', '-id')
    return render(request, 'pedidos/index.html', {'pedidos': pedidos})

@login_required
def pedidos_crear(request):
    if request.method == 'POST':
        form = PedidoForm(request.POST)
        formset = DetallePedidoFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    # 1. Guardar el pedido (Maestro)
                    pedido = form.save(commit=False)
                    pedido.usuario = request.user
                    pedido.save()
                    
                    # 2. Guardar los detalles
                    detalles = formset.save(commit=False)
                    for detalle in detalles:
                        detalle.pedido = pedido
                        # Ya no capturamos precio histórico si no se usan precios
                        detalle.precio_unitario_historico = 0
                        detalle.save()
                        
                    return redirect(f"{reverse('pedidos.index')}?print={pedido.id}")
            except Exception as e:
                messages.error(request, f'Error al procesar el pedido: {str(e)}')
    else:
        form = PedidoForm()
        formset = DetallePedidoFormSet()
        
    return render(request, 'pedidos/crear.html', {'form': form, 'formset': formset})

@login_required
def pedidos_detalle(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    return render(request, 'pedidos/detalle.html', {'pedido': pedido})

@login_required
def pedidos_eliminar(request, id):
    # Implementar logica de anulación si es necesario (revertir stock)
    pedido = get_object_or_404(Pedido, id=id)
    if request.method == 'POST':
        # Nota: Aquí deberías decidir si al borrar se devuelve el stock
        pedido.delete()
        messages.success(request, 'Pedido eliminado del historial.')
        return redirect('pedidos.index')
    return render(request, 'pedidos/eliminar_confirmar.html', {'pedido': pedido})

@login_required
def pedidos_ticket(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    return render(request, 'pedidos/ticket.html', {'pedido': pedido})

@login_required
def pedidos_cambiar_estado(request, id, estado):
    pedido = get_object_or_404(Pedido, id=id)
    # Validar que el estado enviado esté dentro de las opciones permitidas
    estados_validos = [e[0] for e in Pedido.ESTADO_CHOICES]
    if estado in estados_validos:
        pedido.estado = estado
        pedido.save()
        messages.success(request, f'El estado del pedido #{pedido.id} cambió a {pedido.get_estado_display()}')
    else:
        messages.error(request, 'Estado inválido.')
    
    # Redirigir de vuelta de donde vino si manda el parametro "back=detalle" (opcional)
    if request.GET.get('back') == 'detalle':
        return redirect('pedidos.detalle', id=pedido.id)
    return redirect('pedidos.index')

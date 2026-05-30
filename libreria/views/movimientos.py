from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import MovimientoInventario
from ..forms import MovimientoForm
from ..services import procesar_movimiento_inventario

@login_required
def movimientos_index(request):
    movimientos = MovimientoInventario.objects.all().order_by('-fecha_hora')
    return render(request, 'movimientos/index.html', {'movimientos': movimientos})

@login_required
def movimientos_crear(request):
    if request.method == 'POST':
        form = MovimientoForm(request.POST)
        if form.is_valid():
            mov = form.save(commit=False)
            mov_guardado = procesar_movimiento_inventario(
                producto=mov.producto,
                cantidad=mov.cantidad,
                tipo=mov.tipo_movimiento,
                usuario=request.user,
                referencia=mov.referencia,
                observaciones=mov.observaciones
            )
            from django.urls import reverse
            return redirect(f"{reverse('movimientos.index')}?print={mov_guardado.id}")
        else:
            # Form invalid – fall through to render with form containing errors
            pass
    else:
        form = MovimientoForm()
    return render(request, 'movimientos/crear.html', {'form': form})

@login_required
def movimientos_detalle(request, id):
    movimiento = get_object_or_404(MovimientoInventario, id=id)
    return render(request, 'movimientos/detalle.html', {'movimiento': movimiento})

@login_required
def movimientos_ticket(request, id):
    movimiento = get_object_or_404(MovimientoInventario, id=id)
    return render(request, 'movimientos/ticket.html', {'movimiento': movimiento})

@login_required
def movimientos_editar(request, id):
    movimiento = get_object_or_404(MovimientoInventario, id=id)
    if request.method == 'POST':
        form = MovimientoForm(request.POST, instance=movimiento)
        if form.is_valid():
            form.save()
            messages.success(request, 'Movimiento actualizado exitosamente.')
            return redirect('movimientos.index')
    else:
        form = MovimientoForm(instance=movimiento)
    return render(request, 'movimientos/editar.html', {'form': form, 'movimiento': movimiento})

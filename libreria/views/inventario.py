from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from ..models import Producto
from ..forms import ProductoForm

@login_required
def inventario_index(request):
    q = request.GET.get('q', '')
    productos = Producto.objects.all()
    if q:
        productos = productos.filter(
            Q(nombre__icontains=q) | 
            Q(sku__icontains=q) |
            Q(marca__icontains=q)
        )
    return render(request, 'inventario/index.html', {'productos': productos, 'q': q})

@login_required
def inventario_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('inventario.index')
    else:
        form = ProductoForm()
    return render(request, 'inventario/crear.html', {'form': form})

@login_required
def inventario_editar(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado exitosamente.')
            return redirect('inventario.index')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'inventario/editar.html', {'form': form, 'producto': producto})

@login_required
def inventario_eliminar(request, id):
    from django.db.models import ProtectedError
    producto = get_object_or_404(Producto, id=id)
    if request.method == 'POST':
        try:
            producto.delete()
            messages.success(request, 'Producto eliminado exitosamente.')
        except ProtectedError:
            messages.error(request, 'No se puede eliminar el producto porque está incluido en uno o más pedidos.')
        return redirect('inventario.index')
    return render(request, 'inventario/eliminar_confirmar.html', {'producto': producto})

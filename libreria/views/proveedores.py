from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import Proveedor
from ..forms import ProveedorForm

@login_required
def proveedores_index(request):
    q = request.GET.get('q', '')
    proveedores = Proveedor.objects.all()
    if q:
        proveedores = proveedores.filter(nombre_empresa__icontains=q) | proveedores.filter(identificacion_fiscal__icontains=q)
    return render(request, 'proveedores/index.html', {'proveedores': proveedores, 'q': q})

@login_required
def proveedores_crear(request):
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor registrado exitosamente.')
            return redirect('proveedores.index')
    else:
        form = ProveedorForm()
    return render(request, 'proveedores/crear.html', {'form': form})

@login_required
def proveedores_editar(request, id):
    proveedor = get_object_or_404(Proveedor, id=id)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado exitosamente.')
            return redirect('proveedores.index')
    else:
        form = ProveedorForm(instance=proveedor)
    return render(request, 'proveedores/editar.html', {'form': form, 'proveedor': proveedor})

@login_required
def proveedores_eliminar(request, id):
    proveedor = get_object_or_404(Proveedor, id=id)
    if request.method == 'POST':
        proveedor.delete()
        messages.success(request, 'Proveedor eliminado exitosamente.')
        return redirect('proveedores.index')
    return render(request, 'proveedores/eliminar_confirmar.html', {'proveedor': proveedor})

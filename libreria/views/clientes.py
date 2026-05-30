from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import Cliente
from ..forms import ClienteForm

@login_required
def clientes_index(request):
    q = request.GET.get('q', '')
    clientes = Cliente.objects.all()
    if q:
        clientes = clientes.filter(nombre_completo__icontains=q) | clientes.filter(identificacion__icontains=q)
    return render(request, 'clientes/index.html', {'clientes': clientes, 'q': q})

@login_required
def clientes_crear(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente registrado exitosamente.')
            return redirect('clientes.index')
    else:
        form = ClienteForm()
    return render(request, 'clientes/crear.html', {'form': form})

@login_required
def clientes_editar(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente.')
            return redirect('clientes.index')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'clientes/editar.html', {'form': form, 'cliente': cliente})

@login_required
def clientes_eliminar(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado exitosamente.')
        return redirect('clientes.index')
    return render(request, 'clientes/eliminar_confirmar.html', {'cliente': cliente})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import Categoria

@login_required
def index(request):
    categorias = Categoria.objects.all().order_by('nombre')
    return render(request, 'categorias/index.html', {'categorias': categorias})

@login_required
def crear(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        if nombre:
            if Categoria.objects.filter(nombre__iexact=nombre).exists():
                messages.error(request, f'La categoría "{nombre}" ya existe.')
            else:
                Categoria.objects.create(nombre=nombre)
                messages.success(request, 'Categoría creada correctamente.')
                return redirect('categorias.index')
    return render(request, 'categorias/crear.html')

@login_required
def editar(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        if nombre:
            # Verificar si el nuevo nombre ya existe en otra categoría
            if Categoria.objects.filter(nombre__iexact=nombre).exclude(id=id).exists():
                messages.error(request, f'La categoría "{nombre}" ya existe.')
            else:
                categoria.nombre = nombre
                categoria.save()
                messages.success(request, 'Categoría actualizada correctamente.')
                return redirect('categorias.index')
    return render(request, 'categorias/editar.html', {'categoria': categoria})

@login_required
def eliminar(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    try:
        categoria.delete()
        messages.success(request, 'Categoría eliminada correctamente.')
    except Exception:
        messages.error(request, 'No se puede eliminar la categoría porque tiene productos asociados.')
    return redirect('categorias.index')

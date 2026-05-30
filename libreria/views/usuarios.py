from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import Group
from ..models import Usuario

def is_admin(user):
    return user.rol == 'ADMIN'

@login_required
@user_passes_test(is_admin)
def index(request):
    usuarios = Usuario.objects.all().order_by('username')
    return render(request, 'usuarios/index.html', {'usuarios': usuarios})

@login_required
@user_passes_test(is_admin)
def crear(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        nombre = request.POST.get('first_name')
        apellido = request.POST.get('last_name')
        password = request.POST.get('password')
        rol = request.POST.get('rol')
        
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, 'El nombre de usuario ya existe.')
        else:
            user = Usuario.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=nombre,
                last_name=apellido,
                rol=rol
            )
            # Asignar permisos si es necesario
            if rol == 'ADMIN':
                user.is_staff = True
                user.is_superuser = True
                user.save()
            
            messages.success(request, 'Usuario creado correctamente.')
            return redirect('usuarios.index')
            
    return render(request, 'usuarios/crear.html')

@login_required
@user_passes_test(is_admin)
def editar(request, id):
    usuario = get_object_or_404(Usuario, id=id)
    if request.method == 'POST':
        usuario.email = request.POST.get('email')
        usuario.first_name = request.POST.get('first_name')
        usuario.last_name = request.POST.get('last_name')
        usuario.rol = request.POST.get('rol')
        
        # Asignar/Remover permisos de admin
        if usuario.rol == 'ADMIN':
            usuario.is_staff = True
            usuario.is_superuser = True
        else:
            if not usuario.is_superuser or request.user.id != usuario.id:  # Nunca quitarse superuser a si mismo
                usuario.is_staff = False
                usuario.is_superuser = False
                
        password = request.POST.get('password')
        if password:  # Si escribió una contraseña, la cambiamos
            usuario.set_password(password)
            
        usuario.save()
        messages.success(request, 'Usuario actualizado correctamente.')
        return redirect('usuarios.index')
        
    return render(request, 'usuarios/editar.html', {'usuario_edit': usuario})

@login_required
@user_passes_test(is_admin)
def eliminar(request, id):
    usuario = get_object_or_404(Usuario, id=id)
    if usuario == request.user:
        messages.error(request, 'No puedes eliminar tu propio usuario.')
    elif usuario.is_superuser and request.user.username != 'admin':
        messages.error(request, 'No tienes permisos para eliminar este superusuario.')
    else:
        usuario.delete()
        messages.success(request, 'Usuario eliminado correctamente.')
    return redirect('usuarios.index')

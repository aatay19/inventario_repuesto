from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='login.html', redirect_authenticated_user=True), name='login'),
    path('logout/', views.custom_logout, name='logout'),
    
    # Inventario
    path('inventario/', views.inventario_index, name='inventario.index'),
    path('inventario/crear/', views.inventario_crear, name='inventario.crear'),
    path('inventario/editar/<int:id>/', views.inventario_editar, name='inventario.editar'),
    path('inventario/eliminar/<int:id>/', views.inventario_eliminar, name='inventario.eliminar'),

    # Proveedores
    path('proveedores/', views.proveedores_index, name='proveedores.index'),
    path('proveedores/crear/', views.proveedores_crear, name='proveedores.crear'),
    path('proveedores/editar/<int:id>/', views.proveedores_editar, name='proveedores.editar'),
    path('proveedores/eliminar/<int:id>/', views.proveedores_eliminar, name='proveedores.eliminar'),

    # Clientes
    path('clientes/', views.clientes_index, name='clientes.index'),
    path('clientes/crear/', views.clientes_crear, name='clientes.crear'),
    path('clientes/editar/<int:id>/', views.clientes_editar, name='clientes.editar'),
    path('clientes/eliminar/<int:id>/', views.clientes_eliminar, name='clientes.eliminar'),

    # Pedidos
    path('pedidos/', views.pedidos_index, name='pedidos.index'),
    path('pedidos/crear/', views.pedidos_crear, name='pedidos.crear'),
    path('pedidos/detalle/<int:id>/', views.pedidos_detalle, name='pedidos.detalle'),
    path('pedidos/estado/<int:id>/<str:estado>/', views.pedidos_cambiar_estado, name='pedidos.cambiar_estado'),
    path('pedidos/ticket/<int:id>/', views.pedidos_ticket, name='pedidos.ticket'),
    path('pedidos/eliminar/<int:id>/', views.pedidos_eliminar, name='pedidos.eliminar'),

    # Movimientos
    path('movimientos/', views.movimientos_index, name='movimientos.index'),
    path('movimientos/crear/', views.movimientos_crear, name='movimientos_crear'),
    path('movimientos/editar/<int:id>/', views.movimientos_editar, name='movimientos.editar'),
    path('movimientos/detalle/<int:id>/', views.movimientos_detalle, name='movimientos.detalle'),
    path('movimientos/ticket/<int:id>/', views.movimientos_ticket, name='movimientos.ticket'),

    # Categorías
    path('categorias/', views.categorias_index, name='categorias.index'),
    path('categorias/crear/', views.categorias_crear, name='categorias.crear'),
    path('categorias/editar/<int:id>/', views.categorias_editar, name='categorias.editar'),
    path('categorias/eliminar/<int:id>/', views.categorias_eliminar, name='categorias.eliminar'),

    # Usuarios
    path('usuarios/', views.usuarios_index, name='usuarios.index'),
    path('usuarios/crear/', views.usuarios_crear, name='usuarios.crear'),
    path('usuarios/editar/<int:id>/', views.usuarios_editar, name='usuarios.editar'),
    path('usuarios/eliminar/<int:id>/', views.usuarios_eliminar, name='usuarios.eliminar'),
]

from .auth import custom_logout
from .dashboard import index
from .inventario import inventario_index, inventario_crear, inventario_editar, inventario_eliminar
from .clientes import clientes_index, clientes_crear, clientes_editar, clientes_eliminar
from .movimientos import movimientos_index, movimientos_crear, movimientos_detalle, movimientos_ticket, movimientos_editar
from .pedidos import pedidos_index, pedidos_crear, pedidos_detalle, pedidos_eliminar, pedidos_ticket, pedidos_cambiar_estado
from .proveedores import proveedores_index, proveedores_crear, proveedores_editar, proveedores_eliminar
from .categorias import index as categorias_index, crear as categorias_crear, editar as categorias_editar, eliminar as categorias_eliminar
from .usuarios import index as usuarios_index, crear as usuarios_crear, editar as usuarios_editar, eliminar as usuarios_eliminar

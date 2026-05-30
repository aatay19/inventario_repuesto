from django.db import transaction
from .models import MovimientoInventario

def procesar_movimiento_inventario(producto, cantidad, tipo, usuario, referencia=None, observaciones=None):
    """
    Servicio centralizado para procesar cualquier movimiento de inventario.
    Garantiza la atomicidad y la actualización correcta del stock.
    """
    with transaction.atomic():
        movimiento = MovimientoInventario.objects.create(
            producto=producto,
            cantidad=cantidad,
            tipo_movimiento=tipo,
            usuario=usuario,
            referencia=referencia,
            observaciones=observaciones
        )
        
        # Nota: La actualización del stock ya está en el save() del modelo, 
        # pero tener este servicio permite añadir lógica extra (logs, notificaciones, etc.)
        
        return movimiento

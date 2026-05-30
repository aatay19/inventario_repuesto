import os
from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command

class Command(BaseCommand):
    """
    Comando de gestión para cargar (restaurar) una copia de seguridad desde un archivo json.
    """
    def handle(self, *args, **options):
        try:
            call_command('loaddata', 'backup_temp.json')
            self.stdout.write(self.style.SUCCESS('Copia de seguridad cargada correctamente desde backup_temp.json'))
        except Exception as e:
            raise CommandError(f'Ocurrió un error durante la restauración: {e}')

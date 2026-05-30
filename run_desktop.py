import sys
import os
import subprocess
import time
import webview

PORT = "8000"

def run_django_server():
    """
    Función que ejecuta el servidor web de Django.
    Esta función se ejecuta cuando el proceso secundario es invocado con el flag '--server'.
    """
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventario.settings')
    from django.core.management import execute_from_command_line
    
    # Ejecutamos las migraciones automáticamente en cada arranque para garantizar
    # que la base de datos SQLite esté completamente inicializada y actualizada
    try:
        execute_from_command_line([sys.argv[0], 'migrate', '--noinput'])
    except Exception as e:
        print(f"Error al ejecutar migraciones automáticas: {e}")
    
    # Ejecutamos el comando runserver sin recarga automática (--noreload)
    execute_from_command_line([sys.argv[0], 'runserver', f'127.0.0.1:{PORT}', '--noreload'])

if __name__ == '__main__':
    # Hilo secundario: si somos invocados con '--server', arrancamos Django y terminamos
    if len(sys.argv) > 1 and sys.argv[1] == '--server':
        run_django_server()
        sys.exit(0)

    # Hilo principal: somos la interfaz gráfica de usuario (UI)
    
    # 1. Arrancar el servidor de Django en segundo plano
    if getattr(sys, 'frozen', False):
        # En el ejecutable compilado, ejecutamos una nueva instancia del propio .exe con el flag '--server'
        # CREATE_NO_WINDOW evita que se abra una molesta ventana de consola negra
        creation_flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        django_process = subprocess.Popen(
            [sys.executable, '--server'],
            creationflags=creation_flags
        )
    else:
        # En modo desarrollo, llamamos a python manage.py runserver
        django_process = subprocess.Popen(
            [sys.executable, "manage.py", "runserver", f"127.0.0.1:{PORT}", "--noreload"]
        )

    # 2. Esperar 1.5 segundos a que el servidor de Django levante completamente
    time.sleep(1.5)

    try:
        # 3. Crear y abrir la ventana nativa de escritorio apuntando a Django
        webview.create_window(
            title="Inventario de Repuestos - Escritorio",
            url=f"http://127.0.0.1:{PORT}/",
            width=1280,
            height=720,
            resizable=True
        )
        
        # Iniciamos el bucle principal de la ventana
        webview.start()
        
    finally:
        # 4. Cuando el usuario cierra la ventana, detenemos el servidor de Django de inmediato
        django_process.terminate()
        django_process.wait()
        sys.exit(0)

import os
import re
import urllib.request
from urllib.parse import urljoin

# Definimos las carpetas de destino
static_css_dir = os.path.join("static", "css")
static_js_dir = os.path.join("static", "js")

# Creamos las carpetas si no existen
os.makedirs(static_css_dir, exist_ok=True)
os.makedirs(static_js_dir, exist_ok=True)

# Lista de recursos normales a descargar
assets = {
    # Bootstrap
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css": os.path.join(static_css_dir, "bootstrap.min.css"),
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js": os.path.join(static_js_dir, "bootstrap.bundle.min.js"),
    
    # jQuery
    "https://code.jquery.com/jquery-3.7.1.min.js": os.path.join(static_js_dir, "jquery.min.js"),
    
    # Select2
    "https://cdn.jsdelivr.net/npm/select2@4.1.0-rc.0/dist/css/select2.min.css": os.path.join(static_css_dir, "select2.min.css"),
    "https://cdn.jsdelivr.net/npm/select2@4.1.0-rc.0/dist/js/select2.min.js": os.path.join(static_js_dir, "select2.min.js"),
    "https://cdn.jsdelivr.net/npm/select2-bootstrap-5-theme@1.3.0/dist/select2-bootstrap-5-theme.min.css": os.path.join(static_css_dir, "select2-bootstrap-5-theme.min.css"),
    
    # SweetAlert2
    "https://cdn.jsdelivr.net/npm/sweetalert2@11/dist/sweetalert2.all.min.js": os.path.join(static_js_dir, "sweetalert2.all.min.js"),
    "https://cdn.jsdelivr.net/npm/sweetalert2@11/dist/sweetalert2.min.css": os.path.join(static_css_dir, "sweetalert2.min.css"),
}

def download_css_and_assets(css_url, dest_css_path):
    """
    Descarga un archivo CSS, analiza sus referencias de url(...) para fuentes u otros activos,
    descarga esas fuentes en su ruta relativa correspondiente y guarda todo en disco.
    """
    print(f"\nDescargando hoja de estilos avanzada: {css_url} -> {dest_css_path}...")
    os.makedirs(os.path.dirname(dest_css_path), exist_ok=True)
    
    try:
        # Descargamos el contenido del CSS usando un User-Agent de navegador para evitar bloqueos
        req = urllib.request.Request(css_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            css_content = response.read().decode('utf-8')
    except Exception as e:
        print(f"Error al descargar CSS desde {css_url}: {e}")
        return

    # Escribimos el archivo CSS a disco
    with open(dest_css_path, 'w', encoding='utf-8') as f:
        f.write(css_content)
    print("¡Archivo CSS descargado!")

    # Buscamos todas las referencias url(...)
    # Expresión regular para capturar url("...") o url('...') o url(...)
    url_pattern = re.compile(r'url\s*\(\s*[\'"]?([^\'"\)]+)[\'"]?\s*\)')
    urls = url_pattern.findall(css_content)
    unique_urls = list(set(urls))
    
    dest_dir = os.path.dirname(dest_css_path)
    print(f"Detectados {len(unique_urls)} recursos adicionales referenciados. Iniciando descarga...")

    for rel_url in unique_urls:
        # Limpiamos cadenas de consulta o hashes de la URL para guardarla localmente (ej: ?v=1.0 o #iefix)
        clean_rel_url = rel_url.split('?')[0].split('#')[0]
        if clean_rel_url.startswith('data:') or not clean_rel_url:
            continue  # Omitimos URIs embebidas en base64 o vacías
        
        # Construimos la URL absoluta remota del activo
        abs_asset_url = urljoin(css_url, rel_url)
        
        # Construimos la ruta de destino local en relación al archivo CSS
        normalized_rel_path = clean_rel_url.replace('/', os.sep)
        local_dest_path = os.path.normpath(os.path.join(dest_dir, normalized_rel_path))
        
        # Verificamos que no subamos más allá de la carpeta de estáticos por seguridad
        abs_local_dest = os.path.abspath(local_dest_path)
        abs_static_root = os.path.abspath('static')
        if not abs_local_dest.startswith(abs_static_root):
            # Si sube de nivel fuera de static, forzamos que se mantenga dentro
            local_dest_path = os.path.join('static', os.path.basename(clean_rel_url))

        # Creamos los subdirectorios locales si no existen
        os.makedirs(os.path.dirname(local_dest_path), exist_ok=True)
        
        print(f"  -> Descargando activo de fuente: {abs_asset_url} -> {local_dest_path}...")
        try:
            req_asset = urllib.request.Request(abs_asset_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req_asset) as asset_response:
                with open(local_dest_path, 'wb') as asset_file:
                    asset_file.write(asset_response.read())
            print("  ¡Completado!")
        except Exception as e:
            print(f"  Error al descargar activo desde {abs_asset_url}: {e}")

print("Iniciando descarga de recursos estáticos para modo offline...")

# 1. Descargamos los activos básicos
for url, path in assets.items():
    try:
        print(f"Descargando {url} -> {path}...")
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with open(path, 'wb') as f:
                f.write(response.read())
        print("¡Completado!")
    except Exception as e:
        print(f"Error al descargar {url}: {e}")

# 2. Descargamos las hojas de estilos de iconos con sus respectivas fuentes de forma dinámica
download_css_and_assets(
    "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css",
    os.path.join(static_css_dir, "bootstrap-icons.css")
)

download_css_and_assets(
    "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    os.path.join(static_css_dir, "all.min.css")
)

print("\n=======================================================")
print("Proceso de descarga finalizado. ¡Todos los recursos listos!")
print("=======================================================")

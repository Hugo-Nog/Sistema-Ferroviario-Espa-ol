
import json
import webbrowser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTADO_TXT = DATA_DIR / "resultado_ruta.txt"
OUTPUT_HTML = ROOT / "ruta.html"


PLANTILLA_HTML = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Ruta multimodal - Sistema Ferroviario Español</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  html, body, #mapa { height: 100%; margin: 0; }
  #leyenda {
    position: absolute; bottom: 24px; left: 24px; z-index: 1000;
    background: rgba(255,255,255,0.92); padding: 10px 14px;
    border-radius: 8px; font: 13px/1.4 sans-serif;
    box-shadow: 0 2px 8px rgba(0,0,0,0.25);
  }
  #leyenda b { display: block; margin-bottom: 4px; }
</style>
</head>
<body>
<div id="mapa"></div>
<div id="leyenda">
  <b>Ruta calculada</b>
  <span style="color:#d9534f">&#9679;</span> Origen &nbsp;
  <span style="color:#0275d8">&#9679;</span> Estación intermedia &nbsp;
  <span style="color:#5cb85c">&#9679;</span> Destino
</div>
<script>
const PARADAS = __PARADAS__;

const mapa = L.map('mapa');

L.tileLayer(
  'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
  { maxZoom: 19, attribution: 'Tiles &copy; Esri' }
).addTo(mapa);

const coords = PARADAS.map(p => [p.lat, p.lon]);

const linea = L.polyline(coords, { color: '#c0392b', weight: 5, opacity: 0.85 }).addTo(mapa);

PARADAS.forEach((p, idx) => {
  let color = '#0275d8';
  let etiqueta = 'INTERMEDIO';
  if (idx === 0) { color = '#d9534f'; etiqueta = 'ORIGEN'; }
  else if (idx === PARADAS.length - 1) { color = '#5cb85c'; etiqueta = 'DESTINO'; }

  const popup =
    '<b>[' + (idx + 1) + '] ' + p.nombre + '</b><br>' +
    'Función: ' + etiqueta + '<br>' +
    'Infraestructura: ' + p.tipo + '<br>' +
    'Siguiente tramo: ' + p.modo;

  L.circleMarker([p.lat, p.lon], {
    color: color, fillColor: color, fillOpacity: 0.9, radius: 8
  }).addTo(mapa).bindPopup(popup);
});

mapa.fitBounds(linea.getBounds(), { padding: [30, 30] });
</script>
</body>
</html>
"""


def leer_resultado():
    """Lee data/resultado_ruta.txt y devuelve la lista de paradas."""
    nodos_ruta = []

    with open(RESULTADO_TXT, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split(",")
            if len(parts) < 5:
                continue

            nodos_ruta.append({
                "id": int(parts[0]),
                "nombre": parts[1],
                "lat": float(parts[2]),
                "lon": float(parts[3]),
                "tipo": parts[4],
                "modo": parts[5] if len(parts) > 5 else "LLEGADA",
            })

    return nodos_ruta


def main():
    # 1. Comprobar existencia del fichero de resultado producido por C++
    if not RESULTADO_TXT.exists():
        print(f"[-] Error: No se ha encontrado el archivo '{RESULTADO_TXT}'.")
        print("    Asegúrate de haber ejecutado el binario en C++ primero.")
        return

    # 2. Lectura y parseo del resultado (formato CSV generado por main.cpp)
    nodos_ruta = leer_resultado()

    if not nodos_ruta:
        print("[-] Error: El archivo de resultado no contiene paradas.")
        return

    # 3. Construcción del HTML con los datos de la ruta
    paradas_json = json.dumps(nodos_ruta, ensure_ascii=False)
    html = PLANTILLA_HTML.replace("__PARADAS__", paradas_json)

    # 4. Guardar archivo ruta.html en el directorio raíz del proyecto
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[+] Mapa generado exitosamente en: '{OUTPUT_HTML}'")

    # 5. Apertura automática en el navegador
    try:
        webbrowser.open(OUTPUT_HTML.as_uri())
    except Exception as e:
        print(f"[!] No se pudo abrir automáticamente el navegador: {e}")
        print(f"    Puedes abrir manualmente el archivo '{OUTPUT_HTML}'.")


if __name__ == "__main__":
    main()


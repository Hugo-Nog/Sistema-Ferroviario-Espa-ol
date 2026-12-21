import os
import sys
import webbrowser
from pathlib import Path

# Definición de rutas relativas basadas en la raíz del proyecto (estilo aed-grafos-ejemplo)
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTADO_TXT = DATA_DIR / "resultado_ruta.txt"
OUTPUT_HTML = ROOT / "ruta.html"


def main():
    # 1. Comprobar existencia del fichero de resultado producido por C++
    if not RESULTADO_TXT.exists():
        print(f"[-] Error: No se ha encontrado el archivo '{RESULTADO_TXT}'.")
        print("    Asegúrate de haber ejecutado el binario en C++ primero.")
        return

    # 2. Lectura y parseo del resultado (formato CSV generado por main.cpp)
    nodos_ruta = []

    with open(RESULTADO_TXT, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line:
                parts = line.split(",")

                if len(parts) >= 5:
                    nodos_ruta.append({
                        "id": int(parts[0]),
                        "nombre": parts[1],
                        "lat": float(parts[2]),
                        "lon": float(parts[3]),
                        "tipo": parts[4],
                        "modo": parts[5] if len(parts) > 5 else "LLEGADA"
                    })

    if not nodos_ruta:
        print("[-] Error: El archivo de resultado no contiene paradas.")
        return

    # 3. Cálculo del centro geográfico del mapa
    lat_center = sum(n["lat"] for n in nodos_ruta) / len(nodos_ruta)
    lon_center = sum(n["lon"] for n in nodos_ruta) / len(nodos_ruta)

    # 4. Construcción de marcadores y coordenadas en sintaxis JavaScript Leaflet
    markers_js = []
    coords_js = []
    total_paradas = len(nodos_ruta)

    for idx, n in enumerate(nodos_ruta):
        coords_js.append(f"[{n['lat']}, {n['lon']}]")

        # Color del marcador según posición en la ruta
        if idx == 0:
            color = "#d9534f"  # Rojo (Origen)
            etiqueta = "ORIGEN"
        elif idx == total_paradas - 1:
            color = "#5cb85c"  # Verde (Destino)
            etiqueta = "DESTINO"
        else:
            color = "#0275d8"  # Azul (Transbordo / Estación intermedia)
            etiqueta = "INTERMEDIO"

        popup_html = (
            f"**[{idx + 1}] {n['nombre']}**\n"
            f"**Función:** {etiqueta}\n"
            f"**Infraestructura:** {n['tipo']}\n"
            f"**Siguiente tramo:** {n['modo']}"
        )

        marker_code = f"""
            L.circleMarker([{n['lat']}, {n['lon']}], {{
                color: '{color}',
                fillColor: '{color}',
                fillOpacity: 0.9,
                radius: 8
            }}).addTo(map).bindPopup("{popup_html}");
        """

        markers_js.append(marker_code)

    coords_str = ", ".join(coords_js)
    all_markers = "\n".join(markers_js)

    # 5. Plantilla HTML estática reutilizando la librería Leaflet (sin dependencias externas pip)
    html_template = f""" 
    """

    # 6. Guardar archivo ruta.html en el directorio raíz del proyecto
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_template)

    print(f"[+] Mapa generado exitosamente en: '{OUTPUT_HTML}'")

    # 7. Apertura automática en el navegador según el sistema operativo
    try:
        webbrowser.open(str(OUTPUT_HTML))
    except Exception as e:
        print(f"[!] No se pudo abrir automáticamente el navegador: {e}")
        print(f"    Puedes abrir manualmente el archivo '{OUTPUT_HTML}'.")


if __name__ == "__main__":
    main()

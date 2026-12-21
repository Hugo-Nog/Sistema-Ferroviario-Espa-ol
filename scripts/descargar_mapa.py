import csv
import math
import urllib.request
import urllib.parse
import json
import zipfile
import io
from pathlib import Path

# Configuración de rutas estandarizada según aed-grafos-ejemplo
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_GRAPH = DATA_DIR / "red_multimodal.graph"

# URLs oficiales de fuentes abiertas en Internet
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

OVERPASS_QUERY = """
[out:json][timeout:30];
(
  node["railway"="station"](36.0,-9.5,43.8,3.5);
  node["amenity"="bus_station"](36.0,-9.5,43.8,3.5);
);
out body;
"""

# URL pública de dataset GTFS oficial de transporte
GTFS_URL = "[suspicious link removed]"


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def obtener_nodos_desde_internet():
    nodes_list = []

    # Intento 1: Descarga directa del feed GTFS (.zip) desde su URL web
    try:
        print(f'Descargando dataset GTFS desde URL web: {GTFS_URL}...')

        req = urllib.request.Request(
            GTFS_URL,
            headers={'User-Agent': 'Mozilla/5.0'}
        )

        with urllib.request.urlopen(req) as response:
            zip_buffer = io.BytesIO(response.read())

        with zipfile.ZipFile(zip_buffer) as z:
            with z.open("stops.txt") as f:
                reader = csv.DictReader(
                    io.TextIOWrapper(f, encoding="utf-8")
                )

                for row in reader:
                    stop_id = row.get("stop_id", "")
                    tipo = "TREN" if "renfe" in stop_id.lower() or "station" in row.get("location_type", "") else "BUS"

                    nodes_list.append({
                        "id": len(nodes_list),
                        "nombre": row["stop_name"].replace(" ", "_").replace(",", ""),
                        "lat": float(row["stop_lat"]),
                        "lon": float(row["stop_lon"]),
                        "tipo": tipo
                    })

        print(f'[+] {len(nodes_list)} estaciones obtenidas desde el feed GTFS online.')

    except Exception as e:
        print(f'[-] No se pudo descargar el feed GTFS ({e}). Conectando a OpenStreetMap via Overpass API...')

        # Intento 2: Consulta web a la API de OpenStreetMap (Overpass API)
        data_query = urllib.parse.urlencode(
            {'data': OVERPASS_QUERY}
        ).encode('utf-8')

        req = urllib.request.Request(OVERPASS_URL, data=data_query)

        with urllib.request.urlopen(req) as response:
            resultado = json.loads(response.read().decode('utf-8'))

        for el in resultado.get('elements', []):
            tags = el.get('tags', {})

            if 'name' in tags:
                nombre = tags['name'].replace(" ", "_").replace(",", "")
                tipo = "TREN" if tags.get('railway') == 'station' else "BUS"

                nodes_list.append({
                    "id": len(nodes_list),
                    "nombre": nombre,
                    "lat": el['lat'],
                    "lon": el['lon'],
                    "tipo": tipo
                })

        print(f'[+] {len(nodes_list)} estaciones obtenidas desde la API de OpenStreetMap.')

    return nodes_list


def main():
    print('Descargando la red multimodal desde fuentes públicas de Internet...')

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Nodos obtenidos 100% desde Internet
    nodes_raw = obtener_nodos_desde_internet()
    nodes = sorted(nodes_raw, key=lambda item: int(item["id"]))

    # 2. Generación dinámica de aristas con pesos de Duración y Coste
    edges_list = []

    print('Calculando conexiones de red, duraciones y costes dinámicos...')

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            dist = haversine(
                nodes[i]["lat"],
                nodes[i]["lon"],
                nodes[j]["lat"],
                nodes[j]["lon"]
            )

            # Tramos interurbanos entre estaciones del mismo medio (< 150 km)
            if nodes[i]["tipo"] == nodes[j]["tipo"] and 10.0 <= dist <= 150.0:
                velocidad = 120.0 if nodes[i]["tipo"] == "TREN" else 80.0
                duracion = round((dist / velocidad) * 60, 1)
                precio = round(dist * (0.12 if nodes[i]["tipo"] == "TREN" else 0.07), 2)
                modo = "TREN_AVE" if (nodes[i]["tipo"] == "TREN" and dist > 80) else ("TREN_MD" if nodes[i]["tipo"] == "TREN" else "BUS_ALSA")

                edges_list.append({
                    "u": nodes[i]["id"],
                    "v": nodes[j]["id"],
                    "modo": modo,
                    "tiempo": duracion,
                    "precio": precio
                })

                edges_list.append({
                    "u": nodes[j]["id"],
                    "v": nodes[i]["id"],
                    "modo": modo,
                    "tiempo": duracion,
                    "precio": precio
                })

            # Transbordos urbanos a pie entre terminales distintas (< 3.0 km)
            elif nodes[i]["tipo"] != nodes[j]["tipo"] and dist <= 3.0:
                tiempo_transbordo = round(dist * 12 + 5, 1)

                edges_list.append({
                    "u": nodes[i]["id"],
                    "v": nodes[j]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50
                })

                edges_list.append({
                    "u": nodes[j]["id"],
                    "v": nodes[i]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50
                })

    # Ordenar arcos por origen (u), destino (v) y peso (tiempo)
    edges = sorted(
        edges_list,
        key=lambda item: (
            int(item["u"]),
            int(item["v"]),
            float(item["tiempo"])
        )
    )

    # 3. Guardar el contrato de datos en data/red_multimodal.graph
    print(f'Escribiendo la red multimodal en "{OUTPUT_GRAPH}"...')

    with open(OUTPUT_GRAPH, "w", encoding="utf-8") as f:
        f.write(f"{len(nodes)} {len(edges)}\n")

        for n in nodes:
            f.write(f"{n['id']} {n['nombre']} {n['lat']} {n['lon']} {n['tipo']}\n")

        for e in edges:
            f.write(f"{e['u']} {e['v']} {e['modo']} {e['tiempo']} {e['precio']}\n")

    print(f'Proceso completado exitosamente. Grafo generado con {len(nodes)} nodos y {len(edges)} aristas.')


if __name__ == "__main__":
    main()

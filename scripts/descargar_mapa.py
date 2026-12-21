import csv
import io
import math
import urllib.request
import urllib.parse
import json
import zipfile
from pathlib import Path

# Estructura estandarizada segun aed-grafos-ejemplo
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_GRAPH = DATA_DIR / "red_multimodal.graph"

# 1. Enlaces oficiales GTFS de Renfe (AVE/MD y Cercanias)
GTFS_URLS_RENFE = [
    "https://ssl.renfe.com/gtransit/Fichero_AV_LD/google_transit.zip",  # AVE / Larga y Media Distancia
    "https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip"  # Cercanias
]

# 2. API OpenStreetMap para estaciones de autobus
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
OVERPASS_QUERY = """
[out:json][timeout:30];
node["amenity"="bus_station"](36.0,-9.5,43.8,3.5);
out body;
"""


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


def main():
    print('Descargando la red multimodal combinada (AVE/MD, Cercanías y Autobuses)...')

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    nodes_dict = {}

    # Evitar estaciones duplicadas por nombre/coordenadas
    nodes_list = []

    # A) Procesar los dos paquetes GTFS de Renfe
    for url in GTFS_URLS_RENFE:
        try:
            print(f"[+] Descargando dataset GTFS desde: {url}")

            req = urllib.request.Request(
                url,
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
                        nombre = row["stop_name"].replace(" ", "_").replace(",", "")

                        if nombre not in nodes_dict:
                            nodo = {
                                "id": len(nodes_list),
                                "nombre": nombre,
                                "lat": float(row["stop_lat"]),
                                "lon": float(row["stop_lon"]),
                                "tipo": "TREN"
                            }

                            nodes_dict[nombre] = nodo
                            nodes_list.append(nodo)

        except Exception as e:
            print(f"[-] Error al descargar GTFS ({url}): {e}")

    # B) Procesar las estaciones de autobus desde OpenStreetMap
    try:
        print("[+] Descargando estaciones de autobús desde OpenStreetMap...")

        data_query = urllib.parse.urlencode(
            {'data': OVERPASS_QUERY}
        ).encode('utf-8')

        req = urllib.request.Request(
            OVERPASS_URL,
            data=data_query
        )

        with urllib.request.urlopen(req) as response:
            resultado = json.loads(response.read().decode('utf-8'))

        for el in resultado.get('elements', []):
            tags = el.get('tags', {})

            if 'name' in tags:
                nombre = tags['name'].replace(" ", "_").replace(",", "")

                if nombre not in nodes_dict:
                    nodo = {
                        "id": len(nodes_list),
                        "nombre": nombre,
                        "lat": el['lat'],
                        "lon": el['lon'],
                        "tipo": "BUS"
                    }

                    nodes_dict[nombre] = nodo
                    nodes_list.append(nodo)

    except Exception as e:
        print(f"[-] Error al conectar con OpenStreetMap: {e}")

    # Ordenar vértices por ID (estilo aed-grafos-ejemplo)
    nodes = sorted(nodes_list, key=lambda item: int(item["id"]))

    # C) Generación dinámica de aristas y transbordos a pie
    edges_list = []

    print("[+] Calculando conexiones interurbanas y transbordos a pie...")

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            dist = haversine(
                nodes[i]["lat"],
                nodes[i]["lon"],
                nodes[j]["lat"],
                nodes[j]["lon"]
            )

            # Conexiones interurbanas del mismo tipo (< 150 km)
            if (
                nodes[i]["tipo"] == nodes[j]["tipo"]
                and 10.0 <= dist <= 150.0
            ):
                velocidad = 120.0 if nodes[i]["tipo"] == "TREN" else 80.0
                duracion = round((dist / velocidad) * 60, 1)
                precio = round(
                    dist * (0.12 if nodes[i]["tipo"] == "TREN" else 0.07),
                    2
                )

                modo = (
                    "TREN_AVE"
                    if (nodes[i]["tipo"] == "TREN" and dist > 80)
                    else (
                        "TREN_MD"
                        if nodes[i]["tipo"] == "TREN"
                        else "BUS_ALSA"
                    )
                )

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

    edges = sorted(
        edges_list,
        key=lambda item: (
            int(item["u"]),
            int(item["v"]),
            float(item["tiempo"])
        )
    )

    # D) Guardar contrato de datos en data/red_multimodal.graph
    with open(OUTPUT_GRAPH, "w", encoding="utf-8") as f:
        f.write(f"{len(nodes)} {len(edges)}\n")

        for n in nodes:
            f.write(
                f"{n['id']} {n['nombre']} {n['lat']} {n['lon']} {n['tipo']}\n"
            )

        for e in edges:
            f.write(
                f"{e['u']} {e['v']} {e['modo']} {e['tiempo']} {e['precio']}\n"
            )

    print(
        f'[+] Grafo multimodal generado exitosamente con '
        f'{len(nodes)} nodos y {len(edges)} aristas.'
    )


if __name__ == "__main__":
    main()

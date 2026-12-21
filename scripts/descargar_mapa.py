import csv
import math
import urllib.request
import urllib.parse
import json
from pathlib import Path

# Rutas dinámicas al estilo exacto de aed-grafos-ejemplo
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_GRAPH = DATA_DIR / "red_multimodal.graph"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Consulta Overpass a OpenStreetMap para obtener paradas de tren y autobús en España
OVERPASS_QUERY = """
[out:json][timeout:30];
(
  node["railway"="station"](36.0,-9.5,43.8,3.5);
  node["amenity"="bus_station"](36.0,-9.5,43.8,3.5);
);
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
    print('Descargando la red multimodal desde fuentes abiertas de Internet (OpenStreetMap / GTFS)...')

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    nodes_list = []

    gtfs_stops_file = DATA_DIR / "stops.txt"

    # 1. Obtención de NODOS (Estaciones) 100% dinámicos desde Internet / GTFS
    if gtfs_stops_file.exists():
        print('Cargando estaciones desde dataset GTFS (stops.txt)...')

        with open(gtfs_stops_file, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for idx, row in enumerate(reader):
                stop_id = row.get("stop_id", "")
                tipo = "TREN" if "renfe" in stop_id.lower() or "station" in row.get("location_type", "") else "BUS"

                nodes_list.append({
                    "id": idx,
                    "nombre": row["stop_name"].replace(" ", "_").replace(",", ""),
                    "lat": float(row["stop_lat"]),
                    "lon": float(row["stop_lon"]),
                    "tipo": tipo
                })

    else:
        # Petición a la API web de OpenStreetMap u OSMnx
        try:
            print('Conectando a la API de OpenStreetMap (Overpass API)...')

            data_query = urllib.parse.urlencode({'data': OVERPASS_QUERY}).encode('utf-8')
            req = urllib.request.Request(OVERPASS_URL, data=data_query)

            with urllib.request.urlopen(req) as response:
                resultado = json.loads(response.read().decode('utf-8'))

            elementos = resultado.get('elements', [])

            for el in elementos:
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

        except Exception:
            import osmnx as ox

            print('Obteniendo estaciones con la librería OSMnx...')

            gdf = ox.features_from_place("Spain", tags={"railway": "station", "amenity": "bus_station"})

            for _, row in gdf.iterrows():
                if row.geometry.geom_type == 'Point' and 'name' in row and isinstance(row['name'], str):
                    nombre = row['name'].replace(" ", "_").replace(",", "")
                    tipo = "TREN" if row.get('railway') == 'station' else "BUS"

                    nodes_list.append({
                        "id": len(nodes_list),
                        "nombre": nombre,
                        "lat": row.geometry.y,
                        "lon": row.geometry.x,
                        "tipo": tipo
                    })

    # Ordenar vértices por ID (como en aed-grafos-ejemplo)
    nodes = sorted(nodes_list, key=lambda item: int(item["id"]))

    # 2. Obtención de ARISTAS (Conexiones) 100% dinámicas basadas en topología de red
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

            # Tramos interurbanos entre estaciones de la misma red (< 150 km)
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

            # Transbordos a pie entre terminales urbanas cercanas (< 3.0 km)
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

    # Ordenar arcos por origen, destino y peso
    edges = sorted(
        edges_list,
        key=lambda item: (int(item["u"]), int(item["v"]), float(item["tiempo"]))
    )

    # 3. Guardado en data/red_multimodal.graph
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

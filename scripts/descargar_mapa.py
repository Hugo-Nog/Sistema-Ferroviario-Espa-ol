
import csv
import io
import math
import urllib.parse
import urllib.request
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_GRAPH = DATA_DIR / "red_multimodal.graph"


# 1. Enlaces oficiales GTFS de Renfe (AVE/MD y Cercanias)
GTFS_URLS_RENFE = [
    ("TREN", "https://ssl.renfe.com/gtransit/Fichero_AV_LD/google_transit.zip"),  # AVE / Larga y Media Distancia
    ("CERCANIAS", "https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip"),  # Cercanias
]


# 2. API OpenStreetMap para estaciones de autobus.
#    Se prueban varios servidores Overpass por si alguno esta caido o saturado.
OVERPASS_ENDPOINTS = [
    # Espejo francés: es el que responde de forma fiable (probado hoy, 467 estaciones).
    "https://overpass.openstreetmap.fr/api/interpreter",
    # overpass-api.de está saturado a menudo (502/504); se deja como reserva.
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

OVERPASS_QUERY = """
[out:json][timeout:60];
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


def descargar_bytes(url, timeout=120):
    """Descarga una URL con cabecera de navegador y devuelve los bytes."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SistemaFerroviario/1.0 (proyecto AED1)",
            "Accept": "*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def leer_gtfs_stops(zip_bytes, tipo, nodes_dict, nodes_list):
    """Lee stops.txt de un ZIP GTFS y añade los nodos a las listas."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        with z.open("stops.txt") as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
            reader.fieldnames = [name.strip() for name in reader.fieldnames]

            for row in reader:
                try:
                    nombre = row["stop_name"].strip().replace(" ", "_").replace(",", "")
                    lat = float(row["stop_lat"])
                    lon = float(row["stop_lon"])
                except (KeyError, ValueError, AttributeError):
                    continue

                if not nombre:
                    continue

                if nombre not in nodes_dict:
                    nodo = {
                        "id": len(nodes_list),
                        "nombre": nombre,
                        "lat": lat,
                        "lon": lon,
                        "tipo": tipo,
                    }
                    nodes_dict[nombre] = nodo
                    nodes_list.append(nodo)


def descargar_osm_bus(nodes_dict, nodes_list):
    """Descarga las estaciones de autobús de Overpass API probando varios espejos."""
    query_encoded = urllib.parse.quote(OVERPASS_QUERY.strip())

    for endpoint in OVERPASS_ENDPOINTS:
        try:
            print(f"[+] Descargando estaciones de autobús desde OpenStreetMap ({endpoint})...")
            url = f"{endpoint}?data={query_encoded}"
            raw = descargar_bytes(url, timeout=90)

            try:
                resultado = json.loads(raw.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                print(f"[-] {endpoint} no devolvió JSON válido: {exc}")
                continue

            elements = resultado.get("elements", [])
            if not elements:
                print(f"[-] {endpoint} no devolvió estaciones.")
                continue

            for el in elements:
                tags = el.get("tags", {})
                if "name" not in tags:
                    continue

                nombre = tags["name"].replace(" ", "_").replace(",", "")
                if nombre in nodes_dict:
                    continue

                try:
                    lat = float(el["lat"])
                    lon = float(el["lon"])
                except (KeyError, ValueError, TypeError):
                    continue

                nodo = {
                    "id": len(nodes_list),
                    "nombre": nombre,
                    "lat": lat,
                    "lon": lon,
                    "tipo": "BUS",
                }
                nodes_dict[nombre] = nodo
                nodes_list.append(nodo)

            print(f"[+] OpenStreetMap: {len(elements)} estaciones descargadas de {endpoint}.")
            return True

        except Exception as exc:
            print(f"[-] Error al conectar con OpenStreetMap ({endpoint}): {exc}")
            continue

    print("[-] No se pudo conectar con ningún servidor Overpass. Se continúa solo con trenes.")
    return False


def generar_aristas(nodes):
    edges_list = []

    print("[+] Calculando conexiones interurbanas y transbordos a pie...")

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            dist = haversine(
                nodes[i]["lat"],
                nodes[i]["lon"],
                nodes[j]["lat"],
                nodes[j]["lon"],
            )

            # Conexiones interurbanas del mismo tipo (< 600 km)
            if (
                nodes[i]["tipo"] == nodes[j]["tipo"]
                and 10.0 <= dist <= 600.0
            ):
                velocidad = 120.0 if nodes[i]["tipo"] == "TREN" else 80.0
                duracion = round((dist / velocidad) * 60, 1)
                precio = round(
                    dist * (0.12 if nodes[i]["tipo"] == "TREN" else 0.07),
                    2,
                )

                if nodes[i]["tipo"] == "TREN" and dist > 80:
                    modo = "TREN_AVE"
                elif nodes[i]["tipo"] == "TREN":
                    modo = "TREN_MD"
                else:
                    modo = "BUS_ALSA"

                edges_list.append({
                    "u": nodes[i]["id"],
                    "v": nodes[j]["id"],
                    "modo": modo,
                    "tiempo": duracion,
                    "precio": precio,
                })
                edges_list.append({
                    "u": nodes[j]["id"],
                    "v": nodes[i]["id"],
                    "modo": modo,
                    "tiempo": duracion,
                    "precio": precio,
                })

            # Transbordos urbanos a pie entre terminales distintas (< 3 km)
            elif nodes[i]["tipo"] != nodes[j]["tipo"] and dist <= 3.0:
                tiempo_transbordo = round(dist * 12 + 5, 1)

                edges_list.append({
                    "u": nodes[i]["id"],
                    "v": nodes[j]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50,
                })
                edges_list.append({
                    "u": nodes[j]["id"],
                    "v": nodes[i]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50,
                })

    return edges_list


def main():
    print("Descargando la red multimodal combinada (AVE/MD, Cercanías y Autobuses)...")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    nodes_dict = {}
    nodes_list = []

    # A) Procesar los paquetes GTFS de Renfe
    for tipo, url in GTFS_URLS_RENFE:
        try:
            print(f"[+] Descargando dataset GTFS desde: {url}")
            zip_bytes = descargar_bytes(url, timeout=180)
            leer_gtfs_stops(zip_bytes, tipo, nodes_dict, nodes_list)
            print(f"[+] GTFS {tipo} procesado correctamente.")
        except Exception as exc:
            print(f"[-] Error al descargar GTFS ({url}): {exc}")

    # B) Procesar las estaciones de autobus desde OpenStreetMap
    descargar_osm_bus(nodes_dict, nodes_list)

    nodes = sorted(nodes_list, key=lambda item: int(item["id"]))
    edges_list = generar_aristas(nodes)

    edges = sorted(
        edges_list,
        key=lambda item: (
            int(item["u"]),
            int(item["v"]),
            float(item["tiempo"]),
        ),
    )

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
        f"[+] Grafo multimodal generado exitosamente con "
        f"{len(nodes)} nodos y {len(edges)} aristas en {OUTPUT_GRAPH}."
    )


if __name__ == "__main__":
    main()

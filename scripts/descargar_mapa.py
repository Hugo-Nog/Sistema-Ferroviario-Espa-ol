import urllib.request
import json
import math
import os

OUTPUT_GRAPH = "data/red_multimodal.graph"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Consulta Overpass para obtener estaciones de tren y autobús en España
OVERPASS_QUERY = """
[out:json][timeout:25];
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


def descargar_mapa_desde_internet():
    os.makedirs("data", exist_ok=True)

    print("[+] Conectando a la API de OpenStreetMap para obtener paradas reales...")

    # Petición HTTP a la API de OpenStreetMap
    data = urllib.parse.urlencode({'data': OVERPASS_QUERY}).encode('utf-8')
    req = urllib.request.Request(OVERPASS_URL, data=data)

    try:
        with urllib.request.urlopen(req) as response:
            resultado = json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"[-] Error al conectar con la API: {e}")
        return

    elementos = resultado.get('elements', [])

    print(f"[+] Se han obtenido {len(elementos)} estaciones reales desde Internet.")

    nodos = []

    for i, el in enumerate(elementos):
        tags = el.get('tags', {})
        nombre = tags.get('name', f"Estacion_{i}").replace(" ", "_")
        tipo = "TREN" if tags.get('railway') == 'station' else "BUS"

        nodos.append({
            "id": i,
            "nombre": nombre,
            "lat": el['lat'],
            "lon": el['lon'],
            "tipo": tipo
        })

    # Generación de aristas por proximidad geográfica y red conectada
    conexiones = []

    print("[+] Procesando aristas y enlaces intermodales...")

    for i in range(len(nodos)):
        for j in range(i + 1, len(nodos)):
            dist = haversine(
                nodos[i]["lat"],
                nodos[i]["lon"],
                nodos[j]["lat"],
                nodos[j]["lon"]
            )

            # Enlaces de media/larga distancia entre estaciones cercanas (< 150 km)
            if dist <= 150.0 and nodos[i]["tipo"] == nodos[j]["tipo"]:
                tiempo = round(dist * 0.8, 1)  # Estímulo de tiempo
                precio = round(dist * 0.12, 2)  # Estímulo de tarifa

                conexiones.append({
                    "u": nodos[i]["id"],
                    "v": nodos[j]["id"],
                    "modo": nodos[i]["tipo"],
                    "tiempo": tiempo,
                    "precio": precio
                })

                conexiones.append({
                    "u": nodos[j]["id"],
                    "v": nodos[i]["id"],
                    "modo": nodos[i]["tipo"],
                    "tiempo": tiempo,
                    "precio": precio
                })

            # Transbordos a pie o urbanos entre paradas de distinto tipo (< 2 km)
            elif dist <= 2.0 and nodos[i]["tipo"] != nodos[j]["tipo"]:
                tiempo_transbordo = round(dist * 12 + 5, 1)

                conexiones.append({
                    "u": nodos[i]["id"],
                    "v": nodos[j]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50
                })

                conexiones.append({
                    "u": nodos[j]["id"],
                    "v": nodos[i]["id"],
                    "modo": "TRANSBORDO",
                    "tiempo": tiempo_transbordo,
                    "precio": 1.50
                })

    # Guardar en data/red_multimodal.graph
    with open(OUTPUT_GRAPH, "w", encoding="utf-8") as f:
        f.write(f"{len(nodos)} {len(conexiones)}\n")

        for n in nodos:
            f.write(f"{n['id']} {n['nombre']} {n['lat']} {n['lon']} {n['tipo']}\n")

        for c in conexiones:
            f.write(f"{c['u']} {c['v']} {c['modo']} {c['tiempo']} {c['precio']}\n")

    print(
        f"[+] Archivo '{OUTPUT_GRAPH}' generado exitosamente "
        f"con {len(nodos)} nodos y {len(conexiones)} aristas."
    )


if __name__ == "__main__":
    descargar_mapa_desde_internet()

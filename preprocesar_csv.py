import csv
import math
import os

NODOS_CSV = "data/nodos.csv"
CONEXIONES_CSV = "data/conexiones.csv"
OUTPUT_GRAPH = "data/red_multimodal.graph"


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def generar_grafo_desde_csv():
    if not os.path.exists(NODOS_CSV) or not os.path.exists(CONEXIONES_CSV):
        print("[-] Error: Faltan los archivos CSV en la carpeta data/")
        return

    nodos = []
    with open(NODOS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nodos.append({
                "id": int(row["id"]),
                "nombre": row["nombre"],
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
                "tipo": row["tipo"]
            })

    conexiones = []
    with open(CONEXIONES_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            conexiones.append({
                "origen": int(row["origen"]),
                "destino": int(row["destino"]),
                "modo": row["modo"],
                "tiempo": float(row["tiempo"]),
                "precio": float(row["precio"])
            })

    # Detección automática de transbordos entre estaciones cercanas (< 3 km)
    for i in range(len(nodos)):
        for j in range(len(nodos)):
            if i != j and nodos[i]["tipo"] != nodos[j]["tipo"]:
                dist = haversine(nodos[i]["lat"], nodos[i]["lon"], nodos[j]["lat"], nodos[j]["lon"])
                if dist <= 3.0:
                    # Menos de 3 km
                    tiempo_transbordo = round(dist * 12 + 5, 1)
                    # Estímulo de caminata/traslado urbano
                    conexiones.append({
                        "origen": nodos[i]["id"],
                        "destino": nodos[j]["id"],
                        "modo": "TRANSBORDO",
                        "tiempo": tiempo_transbordo,
                        "precio": 1.50
                    })

    # Guardar en formato .graph para el motor C++
    with open(OUTPUT_GRAPH, "w", encoding="utf-8") as f:
        f.write(f"{len(nodos)} {len(conexiones)}\n")
        for n in nodos:
            f.write(f"{n['id']} {n['nombre']} {n['lat']} {n['lon']} {n['tipo']}\n")
        for c in conexiones:
            f.write(f"{c['origen']} {c['destino']} {c['modo']} {c['tiempo']} {c['precio']}\n")

    print(f"[+] Archivo '{OUTPUT_GRAPH}' generado automáticamente a partir de los datos CSV.")


if __name__ == "__main__":
    generar_grafo_desde_csv()

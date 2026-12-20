import folium
import os

RUTA_TXT = "data/resultado_ruta.txt"
MAPA_HTML = "ruta_multimodal.html"

COLOR_MODO = {
    "TREN_AVE": "red",
    "TREN_MD": "orange",
    "BUS_ALSA": "blue",
    "TRANSBORDO": "green"
}


def generar():
    if not os.path.exists(RUTA_TXT):
        print("[-] Error: Ejecuta el programa en C++ primero.")
        return

    nodos = []
    with open(RUTA_TXT, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 5:
                nodos.append({
                    "id": int(parts),
                    "nombre": parts[9],
                    "lat": float(parts[1]),
                    "lon": float(parts[10]),
                    "tipo": parts[2],
                    "modo": parts[11] if len(parts) > 5 else None
                })

    if not nodos:
        return

    mapa = folium.Map(location=[nodos["lat"], nodos["lon"]], zoom_start=7)

    for i, n in enumerate(nodos):
        color_icon = "red" if n["tipo"] == "TREN" else ("blue" if n["tipo"] == "BUS" else "purple")

        folium.Marker(
            location=[n["lat"], n["lon"]],
            popup=f"**{n['nombre']}**\
Tipo: {n['tipo']}",
            tooltip=f"{i+1}. {n['nombre']}",
            icon=folium.Icon(color=color_icon, icon="train" if n["tipo"] == "TREN" else "bus", prefix="fa")
        ).add_to(mapa)

        if i < len(nodos) - 1:
            sig = nodos[i+1]
            folium.PolyLine(
                locations=[[n["lat"], n["lon"]], [sig["lat"], sig["lon"]]],
                color=COLOR_MODO.get(n["modo"], "black"),
                weight=5,
                opacity=0.8,
                tooltip=f"Tramo: {n['modo']}"
            ).add_to(mapa)

    mapa.save(MAPA_HTML)
    print(f"[+] Mapa interactivo generado en '{MAPA_HTML}'.")


if __name__ == "__main__":
    generar()

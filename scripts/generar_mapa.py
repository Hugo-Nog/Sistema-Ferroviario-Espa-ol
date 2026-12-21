from pathlib import Path
import folium


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTADO_TXT = DATA_DIR / "resultado_ruta.txt"
OUTPUT_HTML = ROOT / "ruta_multimodal.html"


def main():
    if not RESULTADO_TXT.exists():
        print(
            f"[-] No se encontró el archivo '{RESULTADO_TXT}'. "
            "Ejecuta primero el binario de C++."
        )
        return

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
                        "modo": parts[5] if len(parts) > 5 else "FIN"
                    })

    if not nodos_ruta:
        print("[-] La ruta está vacía.")
        return

    m = folium.Map(
        location=[
            nodos_ruta[0]["lat"],
            nodos_ruta[0]["lon"]
        ],
        zoom_start=6
    )

    coords = []

    for i, n in enumerate(nodos_ruta):
        coords.append([n["lat"], n["lon"]])

        color = (
            "red"
            if i == 0
            else (
                "green"
                if i == len(nodos_ruta) - 1
                else "blue"
            )
        )

        folium.Marker(
            location=[n["lat"], n["lon"]],
            popup=(
                f"**[{i+1}] {n['nombre']}**\n"
                f"Tipo: {n['tipo']}\n"
                f"Siguiente vía: {n['modo']}"
            ),
            icon=folium.Icon(
                color=color,
                icon="info-sign"
            )
        ).add_to(m)

    folium.PolyLine(
        coords,
        color="purple",
        weight=4,
        opacity=0.8
    ).add_to(m)

    m.save(str(OUTPUT_HTML))

    print(
        f"[+] Mapa interactivo Folium generado exitosamente "
        f"en '{OUTPUT_HTML}'."
    )


if __name__ == "__main__":
    main()

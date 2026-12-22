# Optimización de Rutas en el Sistema Ferroviario Español (AED1 - Actividad T4)

Este repositorio contiene la solución a la **Actividad T4** de la asignatura **Estructuras de Datos (AED1)**.

El objetivo es modelar la red ferroviaria española como un **grafo dirigido y ponderado**, permitiendo encontrar el trayecto entre dos puntos según tres criterios elegidos por el usuario: **la ruta más rápida**, **la más barata** y **la que requiere menor número de transbordos**.

---

## 📄 Estructura y Desarrollo según las Fases T1-T5

### Definición del Objetivo

El proyecto implementa y evalúa algoritmos de grafos sobre la red ferroviaria para responder a las siguientes necesidades:

1. **Ruta más rápida:** Minimiza el tiempo acumulado de viaje (en minutos) calculando sobre el grafo ponderado mediante **Dijkstra**.
2. **Ruta más barata:** Minimiza el coste financiero acumulado (en euros) ponderando el precio de las tarifas de los trenes mediante **Dijkstra**.
3. **Menor número de transbordos:** Minimiza la cantidad de trenes a tomar utilizando **BFS (Breadth-First Search)** sobre el grafo no ponderado en saltos.

## Descargar el mapa

Primero habrá que descargar el mapa:

```bash
python3 scripts/descargar_mapa.py

make
```

### CALCULAR UNA RUTA

Hay que indicar las coordenadas de origen y destino (latitud y longitud) y la opción correspondiente (rápido, barato, transbordos):

```bash
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido 

./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 barato 

./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 transbordos
```

## Ver la ruta en un mapa
```bash
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido --mapa 
```



### Desarrollo de los Programas

El proyecto se divide en tres módulos:

* **T3.1 (Python):** Script (`scripts/descargar_mapa.py `) Descarga y preprocesamiento: genera data/red_multimodal.graph

* **T3.2 (C++):** Módulo principal (`src/main.cpp`) estructurado con **listas de adyacencia**. Ejecuta los algoritmos de **Dijkstra** y **BFS**  


* **T3.3 (Python / Leaflet):** Script de visualización (`scripts/generar_mapa.py`) que toma la salida del programa C++ y genera un mapa interactivo HTML sobre la península.

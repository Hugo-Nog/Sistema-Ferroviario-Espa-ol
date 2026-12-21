Navegación Multimodal en la Red Ferroviaria y de Autobuses de España
Proyecto didáctico de teoría de grafos (AED1 - Actividad T4): descarga la red multimodal de transportes de España (estaciones de tren GTFS de Renfe y terminales de autobús de OpenStreetMap), la guarda en un archivo de texto estructurado (data/red_multimodal.graph) y calcula rutas óptimas utilizando algoritmos sobre grafos implementados en C++.
La red es un grafo dirigido y ponderado. Cada vértice representa una estación o parada terminal con sus coordenadas geográficas; cada arco representa un tramo interurbano (con pesos de tiempo de recorrido en minutos y precio comercial en euros) o un enlace urbano de transbordo a pie entre terminales distintas. La clase GrafoMultimodal almacena las conexiones mediante listas de adyacencia. Las coordenadas GPS se emplean exclusivamente para identificar las estaciones más cercanas a los puntos de origen y destino solicitados.

Requisitos

Compilador y Herramientas: Linux, macOS o WSL con g++ (soporte C++17) y make.
Python: Python 3 (utilizando librerías estándar como urllib, json, zipfile y webbrowser).
Conexión a Internet: Requerida para descargar los ficheros GTFS oficiales de Renfe y las estaciones de OpenStreetMap.


Instalación y Configuración
Desde la carpeta raíz del proyecto:
# 1. Clonar el repositorio o posicionarse en la carpeta
cd Sistema-Ferroviario-Español

# 2. Descargar y generar el grafo multimodal de transportes
python3 scripts/descargar_mapa.py

# 3. Compilar el código fuente en C++
make


Uso: Cálculo de Rutas
El programa principal ./bin/rutas acepta las coordenadas GPS de origen y destino, así como el criterio de optimización deseado (rapido, barato o transbordos).
1. Ruta más rápida (Dijkstra por tiempo)
Calcula el trayecto que minimiza la duración total en minutos:
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido

2. Ruta más barata (Dijkstra por precio)
Calcula el trayecto que minimiza el coste económico total en euros (€):
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 barato

3. Menor número de transbordos (BFS por saltos)
Calcula el itinerario con el menor número de cambios de vehículo utilizando Búsqueda en Anchura:
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 transbordos


Visualización en Mapa Interactivo (--mapa)
Para dibujar la ruta resultante sobre un mapa interactivo de carreteras y estaciones, añade la bandera --mapa al final de cualquier comando:
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido --mapa

El programa genera automáticamente el archivo ruta.html utilizando la librería Leaflet.js y Esri World Street Map, y lo abre directamente en tu navegador predeterminado (open en macOS, xdg-open en Linux o explorer.exe en WSL).
Si deseas volver a visualizar la última ruta calculada manualmente:
python3 scripts/generar_mapa.py


Justificación Teórica y Estructura del Código (AED1 - Tema 4)
1. Representación en Memoria: Listas de Adyacencia
Se utiliza una representación basada en listas de adyacencia (std::vector<std::vector<Arista>>) en lugar de una matriz de adyacencia. Al tratarse de un grafo disperso/escaso ($A \ll V^2$), las listas de adyacencia reducen la complejidad espacial a $O(V + A)$, optimizando la memoria y la iteración sobre los vecinos directos de cada estación.
2. Algoritmo de Dijkstra ($O(A \log V)$)
Se implementa con una cola de prioridad (min-heap) para resolver los problemas de caminos mínimos en grafos ponderados con pesos estrictamente positivos ($W > 0$). Permite optimizar de forma independiente:

Duración del viaje: Evaluando el tiempo estimado en minutos.
Coste económico: Ponderando el precio comercial del billete en euros.

3. Búsqueda Primero en Anchura - BFS ($O(V + A)$)
Dado que minimiza la cantidad de saltos de vehículo sin considerar los pesos de tiempo o precio, BFS trata el grafo como una red no ponderada (pesos unitarios $W = 1$). Garantiza matemáticamente hallar el camino con el menor número de aristas/transbordos.
4. Fuentes de Datos

Renfe GTFS (AVE / Larga Distancia y Cercanías): Proporcionan las coordenadas exactas y nombres comerciales de las estaciones de tren oficiales.
OpenStreetMap (Overpass API): Suministra la ubicación de las estaciones de autobús para formar la red intermodal de transporte.
thumb_upContenido adecuado thumb_downContenido inadecuado 

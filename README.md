# Rutas Multimodales en España: Tren + Autobús (AED1 - Actividad T4)

Este repositorio contiene la solución a la **Actividad T4** de la asignatura **Algoritmos y Estructuras de Datos I (AED1)**.
Empleamos un algoritmo que implementa un sistema de transporte **multimodal y multicriterio** (Trenes AVE/Media Distancia, Autobuses ALSA y Transbordos urbanos a pie).

---

## 📄 Fases del Proyecto (T1 - T5)

### T1. Definición del Objetivo

El objetivo es encontrar la combinación de viaje óptima entre dos coordenadas geográficas de Origen y Destino en España evaluando tres criterios seleccionables por el usuario:

1. **Ruta más rápida:** Minimiza la duración del trayecto en minutos mediante el algoritmo de **Dijkstra**.
2. **Ruta más asequible:** Minimiza el coste económico total (€) mediante **Dijkstra**.
3. **Menor número de transbordos:** Minimiza la cantidad de saltos de vehículo utilizando **BFS**.

### T2. Selección y Justificación de Datasets

- **Red Ferroviaria (Adif / Renfe Open Data):** Estaciones de tren (AVE y Media Distancia) y duraciones de viaje.
- **Visor HERMES / ALSA:** Líneas de autobús interurbano por carretera y tarifas en euros.
- **OpenStreetMap / CNIG:** Coordenadas (latitud, longitud) para ubicar la terminal más cercana mediante la **fórmula geodésica de Haversine**.

### T3. Desarrollo de los Programas

- `scripts/descargar_mapa.py`: Procesa los datos de estaciones y conexiones dirigidas, generando automáticamente el fichero `data/red_multimodal.graph`.
- `src/main.cpp`: Carga el mapa en **listas de adyacencia** y ejecuta los algoritmos de **Dijkstra** (\(O(A \log V)\)) y **BFS** (\(O(V + A)\)).

### T4. Experimentación y Análisis de Resultados

El sistema compara trayectos como Sevilla ➔ Barcelona evaluando si resulta más conveniente utilizar la Alta Velocidad en ferrocarril, el autobús interurbano o realizar transbordos intermodales entre ambos medios.

### T5. Declaración de Uso de IA Generativa

Se utilizó IA Generativa para asistir en el diseño de la función de Haversine en C++ y la estructuración del Makefile. Todo el código ha sido verificado para garantizar su reproducibilidad y correcta ejecución. 
Se ha utilizado IA Generativa para la estructuración de la fórmula de Haversine en C++ y la simplificación de los scripts de lectura de archivos CSV. Toda la lógica algorítmica ha sido revisada y verificada para garantizar su reproducibilidad.
La IA también se ha utilizado para ayudar a la escritura de algunas partes del algoritmo, comprobar el correcto funcionamiento de los resultados mediante gráficas y para procesar los datos.

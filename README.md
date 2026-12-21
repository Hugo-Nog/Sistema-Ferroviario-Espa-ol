# Optimización de Rutas en el Sistema Ferroviario Español (AED1 - Actividad T4)

Este repositorio contiene la solución a la **Actividad T4** de la asignatura **Estructuras de Datos (AED1)**.

El objetivo es modelar la red ferroviaria española como un **grafo dirigido y ponderado**, permitiendo encontrar el trayecto entre dos puntos según tres criterios elegidos por el usuario: **la ruta más rápida**, **la más barata** y **la que requiere menor número de transbordos**.

---

## 📄 Estructura y Desarrollo según las Fases T1-T5

### T1. Definición del Objetivo

El proyecto implementa y evalúa algoritmos de grafos sobre la red ferroviaria para responder a las siguientes necesidades:

1. **Ruta más rápida:** Minimiza el tiempo acumulado de viaje (en minutos) calculando sobre el grafo ponderado mediante **Dijkstra**.
2. **Ruta más asequible:** Minimiza el coste financiero acumulado (en euros) ponderando el precio de las tarifas de los trenes mediante **Dijkstra**.
3. **Menor número de transbordos:** Minimiza la cantidad de trenes a tomar utilizando **BFS (Breadth-First Search)** sobre el grafo no ponderado en saltos.

### T2. Selección y Justificación del Dataset

* **Fuente de Datos:** Se utilizan datos abiertos procedentes del portal de **Open Data Adif** y del mapa oficial de la infraestructura de Adif ([Red Ferroviaria - Adif](https://www.adif.es/sobre-adif/red-ferroviaria/mapa)) complementados con especificaciones del formato de horarios **GTFS Renfe / Adif** en `datos.gob.es`.

* **Modelado del Grafo:**
  * **Vértices ($V$):** Estaciones ferroviarias de España (ej. Madrid-Atocha, Barcelona-Sants, Valencia-Joaquín Sorolla), almacenando nombre y coordenadas (latitud/longitud).
  * **Aristas ($A$):** Conexiones directas sin paradas intermedias.
  * **Pesos y Atributos:** Cada arista incluye el tipo de servicio (*AVE*, *Media Distancia*, *Cercanías*), tiempo de trayecto (minutos) y tarifa estimada (euros).

### CALCULAR UNA RUTA

python3 scripts/descargar_mapa.py



./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido --mapa 






### T3. Desarrollo de los Programas

El proyecto se divide en tres módulos:

* **T3.1 (Python):** Script (`scripts/preprocesar_adif.py`) encargado de leer, limpiar y transformar las estaciones y conexiones a la estructura `data/red_ferroviaria.graph`.

* **T3.2 (C++):** Módulo principal (`src/main.cpp`) estructurado con **listas de adyacencia**. Ejecuta los algoritmos de **Dijkstra** (complejidad $O(a \log n)$) y **BFS** (complejidad $O(a + n)$).

* **T3.3 (Python / Leaflet):** Script de visualización (`scripts/generar_mapa.py`) que toma la salida del programa C++ y genera un mapa interactivo HTML con el trazado geográfica sobre la península.

### T4. Experimentación y Análisis

Se realizaron pruebas comparativas entre distintos pares de ciudades:

* **Madrid - Barcelona:**
  * *Criterio Rápido:* Selecciona la línea directa de Alta Velocidad (**AVE**), 150 min, 75.00 €.
  * *Criterio Barato:* Combina tramos de **Media Distancia** vía Zaragoza, reduciendo el coste a 42.00 € pero incrementando la duración a 420 min.

* **Madrid - Zaragoza:**
  * *Criterio Transbordos:* BFS devuelve la ruta directa independientemente de si es AVE o Media Distancia (1 solo salto).

### T5. Documentación y Transparencia en IA Generativa

Este proyecto incluye la memoria justificativa en formato PDF requerida por la asignatura.

* **Uso de IA Generativa:** Se utilizó IA generativa (Gemini Notebook / ChatGPT) para acelerar el diseño inicial del código C++ (estructuras `std::priority_queue`) y la escritura del script Leaflet en Python, procediendo a la posterior revisión, refactorización y verificación manual de la corrección algorítmica.

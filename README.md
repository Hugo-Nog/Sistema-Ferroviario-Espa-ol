# Sistema Multimodal de Transporte Ferroviario y por Carretera (AED1 - Actividad T4)

Este repositorio contiene la solución completa para la **Actividad T4** de **Algoritmos y Estructuras de Datos I (AED1)**. El sistema procesa datasets CSV de transporte público para construir un **grafo dirigido multimodal** (Tren + Autobús) y calcula trayectos óptimos entre coordenadas geográficas mediante algoritmos en C++ [1, 3].

---

## 📄 Fases del Proyecto (T1 - T5)

### T1. Definición del Objetivo

El objetivo es encontrar la combinación de viaje óptima entre dos coordenadas (Origen y Destino) evaluando tres criterios [2]:

1. **Ruta más rápida:** Minimiza el tiempo de viaje (en minutos) con **Dijkstra** [5, 7].
2. **Ruta más económica:** Minimiza la suma de precios (€) con **Dijkstra** [5, 7].
3. **Menor número de transbordos:** Minimiza la cantidad de vehículos a utilizar mediante **BFS** [6, 8].

### T2. Datasets Empleados y Fuentes Oficiales

1. **Red Ferroviaria (Adif / Renfe Open Data):** [Mapa de Adif](https://www.adif.es/sobre-adif/red-ferroviaria/mapa). Nodos de tren (AVE, Media Distancia) y tiempos.

2. **Visor HERMES / ALSA (Ministerio de Transportes):** [Visor HERMES](https://mapas.fomento.gob.es/visorhermes/) y [ALSA](https://www.alsa.es/). Nodos de autobús interurbano y tarifas por carretera.

3. **CNIG - Redes de Transporte:** [Centro de Descargas CNIG](https://centrodedescargas.cnig.es/CentroDescargas/redes-transporte). Coordenadas exactas para la selección del nodo más próximo mediante la fórmula de Haversine.

### T3. Desarrollo Técnico

* **Preprocesamiento (Python):** El script `scripts/preprocesar_csv.py` lee directamente los archivos `data/nodos.csv` y `data/conexiones.csv` y genera automáticamente el grafo ponderado en `data/red_multimodal.graph` [1].

* **Algoritmos en C++:** Implementación sobre **listas de adyacencia** [4]. Emplea `std::priority_queue` para Dijkstra ($O(A \log V)$) y `std::queue` para BFS ($O(V + A)$) [6, 7].

* **Visualización (Leaflet):** Mapa HTML interactivo dibujado con la librería `folium`.

### T4. Experimentación y Resultados

Se comparan trayectos como Sevilla -> Barcelona:

* **Criterio Rápido:** Selecciona AVE vía Córdoba y Madrid (300 min).

* **Criterio Barato:** Combina trayectos en autobús ALSA vía la costa levantina o interior, reduciendo significativamente el precio comercial.

### T5. Declaración de Uso de IA Generativa

Se ha utilizado IA Generativa para la estructuración de la fórmula de Haversine en C++ y la simplificación de los scripts de lectura de archivos CSV. Toda la lógica algorítmica ha sido revisada y verificada para garantizar su reproducibilidad [1, 12].

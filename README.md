Red Multimodal de Transporte Español (Ferrocarril y Autobús)
Proyecto académico e investigador para la asignatura de Algoritmos y Estructuras de Datos I (AED1) de la Universidad de Murcia. El sistema modela la red nacional de transporte público (Alta Velocidad AVE, Media Distancia, Cercanías y Líneas de Autobús interurbano) como un grafo dirigido y ponderado multimodal, permitiendo calcular rutas óptimas bajo tres criterios diferenciados (tiempo, precio y número de transbordos) y visualizar los itinerarios resultantes sobre un mapa interactivo.

1. Modelado Teórico de la Red
La infraestructura de transporte se representa mediante un grafo dirigido $G = (V, A)$:

Vértices / Nodos ($V$): Representan estaciones de ferrocarril (TREN), terminales de autobús (BUS) o nodos intermodales (INTERMODAL). Cada nodo almacena su identificador único, nombre oficial, coordenadas geográficas (latitud, longitud) y tipo de infraestructura.
Aristas / Arcos ($A$): Representan los tramos comerciales de conexión directa:

TREN_AVE: Servicios ferroviarios de Alta Velocidad (hasta 600 km).
TREN_MD: Servicios ferroviarios de Media Distancia / Regionales.
BUS_ALSA: Líneas de autobús interurbano por carretera.
TRANSBORDO: Enlaces urbanos a pie entre terminales distintas pertenecientes a un mismo núcleo urbano ($\le 3.0$ km).


Pesos de las Aristas: Cada arista incluye una doble ponderación real y positiva:

Duración ($W_{tiempo}$): Tiempo estimado de recorrido en minutos.
Precio ($W_{precio}$): Coste comercial del billete en euros (€).




2. Aclaraciones y Justificación del Código (AED1 - Actividad T4)
Siguiendo las directrices y criterios de evaluación de la Actividad T4 de AED1:
A. Lenguaje del Núcleo Algorítmico (C++)
El procesamiento principal del grafo y la ejecución de los algoritmos están implementados íntegramente en C++ (src/main.cpp):

Estructura de Datos: Se emplean listas de adyacencia (vector<vector<Arista>>), que optimizan el consumo de memoria a $O(V + A)$. Esto resulta ideal para grafos de transporte escasos ($A \ll V^2$), evitando el desperdicio espacial $O(V^2)$ de una matriz de adyacencia.
Algoritmo de Dijkstra: Resuelve las búsquedas de la ruta más rápida (rapido) y la ruta más económica (barato). Mediante el uso de una cola de prioridad con min-heap (std::priority_queue), alcanza una complejidad computacional de $O(A \log V)$.
Algoritmo BFS (Breadth-First Search): Resuelve la búsqueda del menor número de transbordos (transbordos). En grafos no ponderados o con pesos unitarios por salto, BFS garantiza el camino con mínimo número de aristas en tiempo lineal $O(V + A)$.

B. Herramientas Auxiliares (Python)
Python se utiliza exclusivamente para tareas de preparación de datos y visualización:

scripts/descargar_mapa.py: Conecta con los feeds oficiales GTFS de Renfe (google_transit.zip y fomento_transit.zip) y la API Overpass de OpenStreetMap para extraer las coordenadas de estaciones y construir la red multimodal en el fichero estandarizado data/red_multimodal.graph.
scripts/generar_mapa.py: Lee el archivo de resultados data/resultado_ruta.txt generado por C++ y produce la interfaz web ruta.html utilizando la librería Leaflet.js sobre cartografía de Esri World Street Map.

C. Fuentes de Datos Reales
A diferencia de datasets sintéticos o no ponderados, la red utiliza datos reales de Renfe (data.renfe.com) y OpenStreetMap:

Aportan coordenadas GPS reales y ponderaciones genuinas en tiempo y precio.
Permiten verificar e interpretar intuitivamente las rutas obtenidas frente a la realidad operativa del transporte en España.

D. Reproducibilidad y Verificabilidad
El proyecto es 100% reproducible en cualquier entorno (Linux, macOS o WSL). La ejecución del binario en C++ no requiere intervención manual y escribe sus resultados intermedios y finales en ficheros planos estándar (.graph, .txt, .html).

3. Requisitos del Sistema

Compilador C++ compatible con C++17 (g++ o clang++) y utilidad make.
Python 3 (versión 3.8 o superior) con librerías nativas del sistema (no requiere paquetes externos pip).
Conexión a Internet para la descarga inicial de datasets y la carga de los tiles de Leaflet en el navegador.


4. Instalación y Compilación
Clona o descarga el repositorio y ejecuta make desde la raíz del proyecto:
make

Esto creará la carpeta bin/ y compilará el código fuente C++ (src/main.cpp) generando el ejecutable bin/rutas.

5. Generación de la Red Multimodal
Para descargar las estaciones y generar el grafo de transporte actualizado:
make descargar
# O bien: python3 scripts/descargar_mapa.py

El script procesará los feeds GTFS y OpenStreetMap, generando el archivo data/red_multimodal.graph. Este fichero sigue un formato sencillo de texto legible por el programa C++:

Primera línea: <N_NODOS> <N_ARISTAS>
Nodos: <ID> <NOMBRE> <LATITUD> <LONGITUD> <TIPO>
Aristas: <ORIGEN_ID> <DESTINO_ID> <MODO> <DURACION_MIN> <PRECIO_EUR>


6. Calcular una Ruta
Para calcular la ruta óptima, ejecuta el programa bin/rutas proporcionando el grafo, las coordenadas de origen (latitud, longitud), las coordenadas de destino y el criterio de optimización deseado (rapido, barato o transbordos):
Ejemplo 1: Ruta más Rápida (Dijkstra por Tiempo)
Entre Sevilla (37.3922, -5.9753) y Barcelona (41.3792, 2.1400):
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido

Ejemplo 2: Ruta más Económica (Dijkstra por Precio)
Entre Sevilla y Barcelona buscando la opción con menor coste en euros:
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 barato

Ejemplo 3: Menor Número de Transbordos (BFS)
Entre la estación de autobuses de Murcia (37.9862, -1.1375) y Valencia Sorolla (39.4667, -0.3775):
./bin/rutas data/red_multimodal.graph 37.9862 -1.1375 39.4667 -0.3775 transbordos

El programa localiza automáticamente el nodo más cercano a las coordenadas mediante la fórmula de la distancia ortodrómica (Haversine), ejecuta el algoritmo correspondiente e imprime por consola el itinerario detallado.

7. Ver la Ruta en un Mapa
Añade la opción --mapa al final de cualquier comando para dibujar la ruta calculada sobre un mapa interactivo:
./bin/rutas data/red_multimodal.graph 37.3922 -5.9753 41.3792 2.1400 rapido --mapa

Al incluir la bandera --mapa:

El ejecutable en C++ calcula la ruta y guarda el resultado en data/resultado_ruta.txt.
Invoca automáticamente scripts/generar_mapa.py.
Se genera el fichero ruta.html en la raíz del proyecto.
ruta.html dibuja el recorrido con la librería Leaflet sobre la capa cartográfica Esri World Street Map y lo abre en el navegador predeterminado (open en macOS, xdg-open en Linux, explorer.exe en WSL/Windows). Si el navegador no se abre automáticamente, puedes abrir ruta.html manualmente.
Se ha utilizado IA Generativa para la estructuración de la fórmula de Haversine en C++ y la simplificación de los scripts de lectura de archivos CSV. Toda la lógica algorítmica ha sido revisada y verificada para garantizar su reproducibilidad.
La IA también se ha utilizado para ayudar a la escritura de algunas partes del algoritmo, comprobar el correcto funcionamiento de los resultados mediante gráficas y para procesar los datos.

#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <queue>
#include <cmath>
#include <limits>
#include <algorithm>
#include <iomanip>

using namespace std;

const double PI = 3.14159265358979323846;
const double RADIO_TIERRA_KM = 6371.0;

// Cálculo de la distancia ortodrómica en kilómetros
double calcularHaversine(double lat1, double lon1, double lat2, double lon2) {
    double dLat = (lat2 - lat1) * PI / 180.0;
    double dLon = (lon2 - lon1) * PI / 180.0;
    double a = sin(dLat / 2.0) * sin(dLat / 2.0) +
               cos(lat1 * PI / 180.0) * cos(lat2 * PI / 180.0) *
               sin(dLon / 2.0) * sin(dLon / 2.0);
    return RADIO_TIERRA_KM * 2.0 * atan2(sqrt(a), sqrt(1.0 - a));
}

struct Nodo {
    int id;
    string nombre;
    double lat;
    double lon;
    string tipo;
};

struct Arista {
    int destino;
    string modo;
    double tiempo; // Duración fija en minutos
    double precio; // Coste en euros
};

class GrafoMultimodal {
private:
    int numVertices;
    vector<Nodo> nodos;
    vector<vector<Arista>> adj; // Lista de adyacencia (O(V + A))

public:
    GrafoMultimodal(int n) : numVertices(n), nodos(n), adj(n) {}

    void cargarNodo(int id, const string& nombre, double lat, double lon, const string& tipo) {
        nodos[id] = {id, nombre, lat, lon, tipo};
    }

    void agregarArista(int u, int v, const string& modo, double tiempo, double precio) {
        adj[u].push_back({v, modo, tiempo, precio});
    }

    // Busca el id del nodo más cercano a las coordenadas de origen/destino
    int buscarNodoMasCercano(double lat, double lon) const {
        int mejorId = -1;
        double Dist_minima = numeric_limits<double>::infinity();

        for (int i = 0; i < numVertices; ++i) {
            double dist = calcularHaversine(lat, lon, nodos[i].lat, nodos[i].lon);

            if (dist < Dist_minima) {
                Dist_minima = dist;
                mejorId = i;
            }
        }

        return mejorId;
    }

    // Dijkstra estándar para tiempo o precio (O(A log V))
    void ejecutarDijkstra(int origen, int destino, bool optimizarTiempo) const {
        vector<double> dist(numVertices, numeric_limits<double>::infinity());
        vector<int> padre(numVertices, -1);
        vector<Arista> aristaUsada(numVertices);

        priority_queue<pair<double, int>, vector<pair<double, int>>, greater<pair<double, int>>> pq;
        dist[origen] = 0.0;
        pq.push({0.0, origen});

        while (!pq.empty()) {
            double d = pq.top().first;
            int u = pq.top().second;
            pq.pop();

            if (d > dist[u]) continue;
            if (u == destino) break;

            for (const auto& arista : adj[u]) {
                double peso; 
                if (optimizarTiempo) { 
                    peso = arista.tiempo; 
                } else { 
                    peso = arista.precio; 
                }

                if (dist[u] + peso < dist[arista.destino]) {
                    dist[arista.destino] = dist[u] + peso;
                    padre[arista.destino] = u;
                    aristaUsada[arista.destino] = arista;
                    pq.push({dist[arista.destino], arista.destino});
                }
            }
        }

        string nombreCriterio;
        if (optimizarTiempo == true) { 
            nombreCriterio = "Tiempo Total (min)"; } 
        else { 
            nombreCriterio = "Precio Total (€)"; }
    }

    // BFS para minimizar la cantidad de transbordos 
    void ejecutarBFS(int origen, int destino) const {
        vector<bool> visitado(numVertices, false);
        vector<int> padre(numVertices, -1);
        vector<Arista> aristaUsada(numVertices);
        queue<int> q;

        visitado[origen] = true;
        q.push(origen);

        while (!q.empty()) {
            int u = q.front();
            q.pop();

            if (u == destino) break;

            for (const auto& arista : adj[u]) {
                int v = arista.destino;

                if (!visitado[v]) {
                    visitado[v] = true;
                    padre[v] = u;
                    aristaUsada[v] = arista;
                    q.push(v);
                }
            }
        }

        imprimirRuta(origen, destino, -1, padre, aristaUsada, "Menor Numero de Transbordos");
    }

private:
    void imprimirRuta(int origen, int destino, double valorOptimo,
                      const vector<int>& padre, const vector<Arista>& aristaUsada, const string& criterio) const {
        if (padre[destino] == -1 && origen != destino) {
            cout << "No existe conexion disponible entre las ubicaciones seleccionadas.\n";
            return; 
        }

        vector<int> camino;

        for (int v = destino; v != -1; v = padre[v]) {
            camino.push_back(v);
        }

        reverse(camino.begin(), camino.end());

        cout << "\n========================================================\n";
        cout << " RUTA OPTIMIZADA POR: " << criterio << "\n";
        cout << "========================================================\n";
        cout << "Origen detectado:  " << nodos[origen].nombre << " (" << nodos[origen].tipo << ")\n";
        cout << "Destino detectado: " << nodos[destino].nombre << " (" << nodos[destino].tipo << ")\n";

        if (valorOptimo >= 0) {
            cout << "Valor total optimizado: " << fixed << setprecision(2) << valorOptimo << "\n";
        }

        cout << "Tramos/Vehiculos totales: " << camino.size() - 1 << "\n";
        cout << "--------------------------------------------------------\n";

        ofstream out("data/resultado_ruta.txt");

        for (size_t i = 0; i < camino.size(); ++i) {
            int u = camino[i];

            cout << " [" << i + 1 << "] " << nodos[u].nombre << " (" << nodos[u].tipo << ")\n";
            out << nodos[u].id << "," << nodos[u].nombre << "," << nodos[u].lat << "," << nodos[u].lon << "," << nodos[u].tipo;

            if (i < camino.size() - 1) {
                int sig = camino[i + 1];
                const auto& arista = aristaUsada[sig];

                cout << "\n      ===> Via: " << arista.modo
                     << " | Duracion: " << arista.tiempo << " min"
                     << " | Coste: " << arista.precio << " € ===>\n";

                out << "," << arista.modo;
            }

            out << "\n";
        }

        cout << "\n========================================================\n";
        out.close();
    }
};

int main(int argc, char* argv[]) {
    if (argc < 6) { // Solo se ejecuta si lo introduzido es erroneo
        cout << "Uso: " << argv[0] << " <grafo.graph> <lat_origen> <lon_origen> <lat_destino> <lon_destino> [criterio: rapido|barato|transbordos]\n";
        return 1;
    }

    string rutaGrafo = argv[1];
    double latO = stod(argv[2]);
    double lonO = stod(argv[3]);
    double latD = stod(argv[4]);
    double lonD = stod(argv[5]);
    string criterio = (argc >= 7) ? argv[6] : "rapido";

    ifstream file(rutaGrafo);

    if (!file.is_open()) {
        cerr << "Error al abrir el archivo de grafo: " << rutaGrafo << endl;
        return 1;
    }

    int n, a;
    file >> n >> a;

    GrafoMultimodal grafo(n);

    for (int i = 0; i < n; ++i) {
        int id;
        string nombre, tipo;
        double lat, lon;

        file >> id >> nombre >> lat >> lon >> tipo;
        grafo.cargarNodo(id, nombre, lat, lon, tipo);
    }

    for (int i = 0; i < a; ++i) {
        int u, v;
        string modo;
        double tiempo, precio;

        file >> u >> v >> modo >> tiempo >> precio;
        grafo.agregarArista(u, v, modo, tiempo, precio);
    }

    file.close();

    int origenId = grafo.buscarNodoMasCercano(latO, lonO);
    int destinoId = grafo.buscarNodoMasCercano(latD, lonD);

    if (criterio == "rapido") {
        grafo.ejecutarDijkstra(origenId, destinoId, true);
    } else if (criterio == "barato") {
        grafo.ejecutarDijkstra(origenId, destinoId, false);
    } else if (criterio == "transbordos") {
        grafo.ejecutarBFS(origenId, destinoId);
    } else {
        cerr << "Criterio no valido. Opciones: rapido, barato, transbordos.\n";
    }

    return 0;
}

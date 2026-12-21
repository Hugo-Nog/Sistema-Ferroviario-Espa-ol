CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall
TARGET = bin/rutas

all: $(TARGET)

$(TARGET): src/main.cpp
	@mkdir -p bin
	$(CXX) $(CXXFLAGS) src/main.cpp -o $(TARGET)

descargar:
	python3 scripts/descargar_mapa.py

mapa:
	python3 scripts/generar_mapa.py

clean:
	rm -rf bin data/*.graph data/*.txt *.html

.PHONY: all descargar mapa clean

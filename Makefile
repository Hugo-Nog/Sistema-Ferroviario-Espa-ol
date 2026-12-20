CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall
TARGET = bin/rutas_multimodal

all: $(TARGET)

$(TARGET): src/main.cpp
	@mkdir -p bin
	$(CXX) $(CXXFLAGS) src/main.cpp -o $(TARGET)

preprocesar:
	python3 scripts/preprocesar_csv.py

mapa:
	python3 scripts/generar_mapa.py

clean:
	rm -rf bin data/*.graph data/*.txt *.html

.PHONY: all preprocesar mapa clean

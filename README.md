# Titanic

Begehbare, möglichst akkurate RMS Titanic mit physikalischer Flutung, gedacht als Umgebung für ein Roguelite (Unreal Engine 5.9, C++).

- Entwurf: [docs/DESIGN.md](docs/DESIGN.md), aktueller Stand: [docs/STATUS.md](docs/STATUS.md)
- Quellen und Maße: [docs/research](docs/research)

Der Simulationskern (`SimCore`) braucht kein Unreal, nur `g++`, `python3`, `numpy` und `scipy`:

```bash
Tools/test.sh                                   # baut und prüft den Kern
mkdir -p build && g++ -std=c++17 -O3 -ISimCore/include SimCore/src/TitanicSim.cpp SimCore/src/run_main.cpp -o build/sim_run
build/sim_run Data/hull.txt Data/ship.txt       # kompletter Untergang, dauert etwa 1 s
```

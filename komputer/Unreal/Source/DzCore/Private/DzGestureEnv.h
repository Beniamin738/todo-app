// Otoczenie gestu: gdzie na ekranie jest część i co się dzieje po udanym ruchu. Prywatne dla rdzenia.
#pragma once
#include "DzBench.h"

namespace dz {
struct GestWire { std::string color; Vec2 a, b; };
struct GestEnv {
	std::function<Vec2()> center; std::function<double()> radius;     // środek i promień części w pikselach
	std::function<std::vector<Vec2>()> joints; std::function<std::vector<GestWire>()> wires; std::function<void(int)> showWire;
	std::function<void(double)> done, bend, turn; std::function<void()> heal;
	std::function<void(const char*, double)> sound; std::function<void(const char*, int)> fx;
	Vec2 size{1920, 1080}; double top = 90, bottom = 220, U = 1; int lv = 0, rep = 0; bool tutorial = false; Rng* rng = nullptr;  // U: skala okna, 1 przy wysokości 1080
};
std::unique_ptr<Gesture> makeGesture(const std::string& kind, const GestEnv& env);

// Przerwany obwód: kafelki 4x4, bity połączeń 1 góra, 2 prawo, 4 dół, 8 lewo
struct Circuit {
	static constexpr int N = 4; int t[16]{}, turns[16]{}, r0 = 0, r1 = 0; bool fixed[16]{};
	void make(Rng& rng, int level); void turn(int i); uint32_t live() const; bool solved() const; Json json() const;
};
// Zamek bez klucza: każda zapadka wisi na innej głębokości i tak samo głęboko trzeba spiłować ząbek
struct KeyLock {
	static constexpr int N = 5, MAX = 6; int need[5]{}, cut[5]{}, state[5]{}; bool ok[5]{}; double q = 1, peek = 0; // state: 1 pasuje, 2 za płytko, 3 za głęboko
	void make(Rng& rng); bool file(int i); bool turn(); bool solved() const; double score() const { return std::max(.6, q); } Json json() const; // turn: false, gdy któryś ząbek trzeba zacząć od nowa
};
} // namespace dz

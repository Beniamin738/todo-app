// Praca przy stole: etapy, zadania, usterki, gesty i ścieranie warstw. Bez grafiki: warstwa Unreala pyta, gdzie co stoi, i oddaje ruchy myszy.
// Źródło zachowań: js/workshop.js, js/gestures.js, js/stanowiska.js, js/czesci.js.
#pragma once
#include "DzData.h"
#include <functional>
#include <memory>

namespace dz {
// Co leży na powierzchni. Wash: brud, Rust: rdza, Strip: stara farba, Paint: jeszcze niepomalowane, Polish: zmatowienie
enum class Layer : uint8_t { Wash, Rust, Strip, Paint, Polish, Count };
// Punkt próbny na powierzchni części, w układzie części. exposed: narzędzie tam dosięgnie
struct SurfPoint { float x, y, z, nx, ny, nz, area; uint8_t mat, exposed; }; // mat: numer materiału, patrz SurfaceData::mats
struct SurfaceData { std::vector<std::string> mats; std::map<std::string, std::vector<SurfPoint>> parts; };
// Plik dane/powierzchnie/<id>.dzs: "DZS1", u32 liczba materiałów, (u8 długość, tekst)*, u32 liczba części, (u8 długość, id, u32 n, n * 30 bajtów: 7 floatów i 2 bajty)*. Little endian.
bool loadSurface(const uint8_t* bytes, size_t n, SurfaceData& out, std::string& err);

// Maska części: siatka wokselowa w jej pudełku. Unreal wysyła ją jako teksturę 2D z płatami ułożonymi obok siebie.
class Mask {
public:
	int nx = 0, ny = 0, nz = 0; Vec3 lo; double cell = .05;   // środek woksela i: lo + (i + .5) * cell
	std::vector<uint8_t> rgba;                                  // nx*ny*nz*4: R brud, G rdza, B stara farba, A nowa farba (255 = pomalowane)
	bool dirty = false;                                         // coś się zmieniło od ostatniego wysłania
	void init(Vec3 min, Vec3 max, int maxAxis = 56);
	double sample(int ch, Vec3 p) const;                        // trójliniowo, 0..1
	// Ściera (add < 0) albo nakłada (add > 0) kulą o promieniu r; zwraca, czy coś się zmieniło
	bool dab(int ch, Vec3 p, double r, double add);
	void fill(int ch, uint8_t v);
	std::string pack() const; bool unpack(const std::string&);  // do zapisu w połowie pracy (RLE i base64)
};

struct Task { std::string id, kind, tool, gest; Vec3 dir; bool main = false; }; // kind: unfix, fix, take, lay, pull, put, gest; id części, mocowania albo kawałka
struct TrayItem { std::string key, id, label; double scale = 1; bool good = true; };
struct PartView { Xform x; bool visible = true; double dust = 0, rust = 0, dull = 0, broken = 0; int flash = 0; }; // flash: 1 działa, 2 tu stanęło, 3 podpowiedź
enum class PieceState : uint8_t { On, Table, Held };
// Kształty podpowiedzi i mierników, w pikselach ekranu
struct Mark { enum Kind { Line, Arc, Ring, Dot, Text, Gauge } kind = Line; std::vector<Vec2> pts; double r = 0, a0 = 0, a1 = 0, v = 0, lo = 0, hi = 0, w = 3; std::string color, text; }; // color: green, red, amber, blue, bone albo #rrggbb
// Gest naprawy. Współrzędne w pikselach okna.
class Gesture {
public:
	virtual ~Gesture() = default; std::string kind, id;
	virtual void down(Vec2) {} virtual void move(Vec2) {} virtual void up() {} virtual void tick(double) {}
	virtual void marks(std::vector<Mark>&, bool help) const = 0; virtual double progress() const = 0;
	virtual bool cancel() { return false; }                     // prawy przycisk albo Esc
};
struct Panel { std::string kind; Json data; };                // układy sterowania na osobnym panelu: code (obwód), key (klucz)

struct BenchEvents {                                          // wszystko opcjonalne
	std::function<void(const std::string& name, double v)> sound; // nazwy jak w js/audio.js: screw, wash, spray, no, part, stage, …
	std::function<void(const std::string& kind, Vec3 at, int n)> particles; // spark, dust, water, paint, smoke, steam, rust, glint
	std::function<void()> changed, saved; std::function<void(const std::string& stage)> stage; std::function<void()> done;
	std::function<void(const std::string& part, const std::string& fault)> info; // lupa pokazała część, fault puste: sprawna
	std::function<void(const std::string& part)> found; std::function<void(int n)> clue; std::function<void(const std::string&)> toast;
};
struct BenchLevels { int wash = 0, rust = 0, strip = 0, repair = 0, paint = 0, polish = 0; bool vise = false; };
struct Projector { std::function<Vec2(Vec3 item)> toScreen; std::function<double(const std::string& part)> radius; Vec2 size{1920, 1080}; double top = 90, bottom = 220; };

class Bench {
public:
	Bench(const GameData&, const ItemDef&, const SurfaceData&, Json& inst, BenchLevels, uint64_t seed, BenchEvents, Projector);
	~Bench();
	void tick(double dt);
	// Stan do narysowania
	std::string stage() const; int stageIndex() const, stageCount() const; double progress() const, opProgress() const;
	const std::vector<Task>& tasks() const; std::vector<std::string> tools() const; // narzędzia dostępne w tym etapie, w stałej kolejności
	std::vector<std::string> needed() const;                    // które narzędzia coś teraz zrobią (świecą się tylko w podpowiedzi)
	const std::string& tool() const; void setTool(const std::string&);
	PartView part(const std::string& id) const; PieceState piece(const std::string& id) const; Xform tableSpot(const std::string& piece) const;
	const std::string& held() const; const Mask* mask(const std::string& part) const; void maskSent(const std::string& part);
	std::vector<TrayItem> tray() const; Gesture* gesture() const; const Panel* panel() const; void panelInput(const Json&); // naciśnięcia na panelu
	Vec2 wantedView() const; bool viewRequested();              // obrót, który proponuje „Pokaż” albo nowy etap (y, x)
	bool helping() const; void showHelp();                     // „Pokaż”
	// Działania gracza. part puste: puste miejsce.
	bool clickPart(const std::string& part);                    // lewy przycisk: wkręt, wyjęcie, podniesienie kawałka, lupa
	bool workOn(const std::string& target, double dt, double effort); // trzymanie narzędzia na wkręcie albo ciągnięcie; effort 0..1. true: skończone
	bool brush(const std::string& part, Vec3 p, Vec3 n, double dt, double pressure = 1); // narzędzie powierzchniowe na trzymanym kawałku, p i n w układzie części
	bool dropTray(const std::string& key, const std::string& target); void putDown(); // odłożenie kawałka na stół
	void chooseColor(int c); void finishParts();               // „Wystarczy” w etapie części
	void startTrial(); bool trialRunning() const;              // „Próba”
	bool schematicKnown(const std::string& part) const; std::vector<std::string> schematicOrder() const;
	// Stanowiska: wanna (bath), kamień (sharp)
	struct Station { std::string kind; double a = 0, b = 0, c = 0, lo = 0, hi = 1, progress = 0; std::string hint; }; const Station* station() const; void stationInput(const std::string& what, double v);
	void pack();                                               // zapisuje postęp do inst["prog"]
private:
	struct Impl; std::unique_ptr<Impl> d;
};
} // namespace dz

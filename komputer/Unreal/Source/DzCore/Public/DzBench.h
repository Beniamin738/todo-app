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
	// edge: jak szybko siła rośnie od brzegu do środka (gąbka i strumień 1.8, fala kwasu 5)
	bool dab(int ch, Vec3 p, double r, double add, double edge = 1.8);
	void fill(int ch, uint8_t v);
	std::string pack() const; bool unpack(const std::string&);  // do zapisu w połowie pracy (RLE i base64)
	std::string packChannel(int ch) const; bool unpackChannel(int ch, const std::string&); // jedna warstwa, wymiary muszą się zgadzać
};

struct Task { std::string id, kind, tool, gest; Vec3 dir; bool main = false; }; // kind: unfix, fix, take, lay, pull, put, gest; id części, mocowania albo kawałka
struct TrayItem { std::string key, id, label; double scale = 1; bool good = true; };
struct PartView { Xform x; bool visible = true; double dust = 0, rust = 0, dull = 0, broken = 0; int flash = 0; }; // flash: 1 działa, 2 tu stanęło, 3 podpowiedź
enum class PieceState : uint8_t { On, Table, Held };
// Położenie części (PartView::x). Kawałek On: układ przedmiotu, jak at w przepisie. Kawałek Table albo Held: układ kawałka, początek w jego środku
// (PieceDef::center); całość ustawia warstwa graficzna: na blacie według tableSpot(), w dłoni według wantedView(). Do którego kawałka należy część, mówi pieceOf().
// Wnętrze i mocowania korpusu jadą razem z korpusem.
// Kształty podpowiedzi i mierników, w pikselach ekranu. Line: łamana z pts (r > 0: przerywana, v > 0: strzałka na końcu). Arc: środek pts[0], promień r, od a0 do a1. Ring, Dot: środek pts[0], promień r.
// Text: pts[0], wysokość r. Gauge z a0 != a1: łuk o promieniu r od a0 do a1; inaczej słupek, środek pts[0], rozmiar pts[1]. v wskazanie, lo..hi zielone pole, wszystko 0..1.
struct Mark { enum Kind { Line, Arc, Ring, Dot, Text, Gauge } kind = Line; std::vector<Vec2> pts; double r = 0, a0 = 0, a1 = 0, v = 0, lo = 0, hi = 0, w = 3; std::string color, text; }; // color: green, red, amber, blue, bone albo #rrggbb
// Gest naprawy. Współrzędne w pikselach okna.
class Gesture {
public:
	virtual ~Gesture() = default; std::string kind, id;
	virtual void down(Vec2) {} virtual void move(Vec2) {} virtual void up() {} virtual void tick(double) {}
	virtual void marks(std::vector<Mark>&, bool help) const = 0; virtual double progress() const = 0;
	virtual bool cancel() { return false; }                     // prawy przycisk albo Esc
	struct Cue { bool press = false, stop = false; double rot = 0; std::vector<Vec2> path; }; // co teraz zrobić: dla testów i samouczka
	virtual Cue cue() const { return {}; } virtual const char* tip() const { return ""; }
};
// Układy sterowania na osobnym panelu.
// code (obwód 4x4, prąd od lewej w rzędzie r0 do prawej w rzędzie r1): data {n, tiles: [bity 1 góra, 2 prawo, 4 dół, 8 lewo], turns: [ile obrotów w prawo], fixed: [numery], live: [numery], r0, r1, solved}; panelInput {"tile": numer}
// key (zamek): data {n, max, cut: [głębokość nacięć], ok: [bool], state: ["ok"|"high"|"low"|""], peek: bool, need: [długości zapadek, tylko gdy peek], solved}; panelInput {"tooth": numer} | {"peek": true} | {"turn": true}
struct Panel { std::string kind; Json data; };

struct BenchEvents {                                          // wszystko opcjonalne
	// Jednorazowe: tap pick no part(v numer) stage pop snap hammer tight oil tick(v wysokość 0..1) bell(v herce) unlock trial(v numer) fail(pudło) leak splash paper file(v głębokość 0..1) run (cały mechanizm działa).
	// Pętle narzędzi: wash rust strip air lut paint polish screw power hum; v 0..1 to głośność, 0 kończy pętlę.
	std::function<void(const std::string& name, double v)> sound;
	std::function<void(const std::string& kind, Vec3 at, int n)> particles; // spark, dust, water, paint, smoke, steam, rust, glint; at jak w PartView: układ przedmiotu, a przy części w dłoni układ kawałka
	std::function<void()> changed, saved; std::function<void(const std::string& stage)> stage; std::function<void()> done;
	std::function<void(const std::string& part, const std::string& fault)> info; // lupa pokazała część, fault puste: sprawna
	std::function<void(const std::string& part)> found; std::function<void(int n)> clue; std::function<void(const std::string&)> toast;
	std::function<void()> wrong;                               // złe narzędzie: niech to w dłoni się wzdrygnie
};
struct BenchLevels { int wash = 0, rust = 0, strip = 0, repair = 0, paint = 0, polish = 0; bool vise = false; };
// toScreen: punkt w układzie przedmiotu (przepisu) -> piksele okna; radius: promień części w pikselach (0: nieznany). top, bottom: pasy zajęte przez interfejs.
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
	PartView part(const std::string& id) const; PieceState piece(const std::string& id) const;
	// Miejsce kawałka na blacie: y = 0 to blat, z do gracza, początek pod środkiem przedmiotu na stole; mieści się w x -7.5..7.5, z -3.2..4.2
	Xform tableSpot(const std::string& piece) const;
	const std::string& held() const; const Mask* mask(const std::string& part) const; void maskSent(const std::string& part);
	std::vector<TrayItem> tray() const; Gesture* gesture() const; const Panel* panel() const; void panelInput(const Json&); // naciśnięcia na panelu
	Vec2 wantedView() const; bool viewRequested();              // obrót, który proponuje „Pokaż” albo nowy etap (y, x); q = obrót x razy obrót y, kąty jak ItemDef::view
	void setView(Vec2 yx);                                     // obecny obrót (gracz kręci sam): wtedy propozycje pojawiają się tylko, gdy nic do zrobienia nie widać
	bool busy() const;                                         // przejście między etapami, nic nie działa
	std::string pieceOf(const std::string& part) const;        // kawałek, z którym jedzie część
	std::string focus() const; Vec3 focusPoint(const std::string& part) const; // na co ma najechać kamera w mechanizmie (puste: całość) i punkt w układzie przedmiotu
	std::string tip() const;                                   // krótka podpowiedź słowna, pusta poza „Pokaż”
	std::string job() const, suspect() const; int fixedCount() const; // naprawiana część, część wskazana przez próbę, ile naprawiono
	bool canStartTrial() const, canFinish() const, allPartsDone() const; // czy pokazać „Próba”, „Wystarczy” (praca w toku) i „Dalej” (oba: finishParts)
	double brushRadius() const;                                // promień działania narzędzia na trzymanym kawałku, w jednostkach przepisu
	bool helping() const; void showHelp();                     // „Pokaż”
	// Działania gracza. part puste: puste miejsce.
	// Co jest pod kursorem: drobne wkręty i wskazane części łapie też obok. hit to część trafiona promieniem (może być pusta). Wynik podaj do clickPart i workOn.
	std::string target(Vec2 cursor, const std::string& hit) const;
	bool clickPart(const std::string& part);                    // lewy przycisk: wkręt, wyjęcie, podniesienie kawałka, lupa
	bool workOn(const std::string& target, double dt, double effort); // trzymanie narzędzia na wkręcie albo ciągnięcie; effort 0..1. true: skończone
	bool brush(const std::string& part, Vec3 p, Vec3 n, double dt, double pressure = 1); // narzędzie powierzchniowe na trzymanym kawałku, p i n w układzie części
	bool dropTray(const std::string& key, const std::string& target); void putDown(); // target: cokolwiek z przedmiotu, puste: obok (część wraca na tackę); putDown: odłożenie kawałka na stół
	bool dropTrayAt(const std::string& key, Vec2 cursor);      // to samo według kursora: wystarczy trafić blisko miejsca
	void restage();                                            // po Game::setFinish: wczytuje etap od nowa
	void chooseColor(int c); void finishParts();               // „Wystarczy” w etapie części
	void startTrial(); bool trialRunning() const;              // „Próba”
	bool schematicKnown(const std::string& part) const; std::vector<std::string> schematicOrder() const;
	std::string schematicState(const std::string& part) const; // fix: naprawione, bad: znana usterka, sus: tu staje, ok: działa, puste: nie wiadomo
	// Stanowiska: wanna (bath), kamień (sharp)
	// bath: a zanurzenie 0..1, b prąd 0..1 (zielone pole lo..hi), c uniesienie nad położenie w kąpieli (1: nad wodą).
	// sharp: a kąt w stopniach (zielone pole lo..hi), b 0 pierwsza strona, 1 druga, 2 próba na kartce, c miejsce na kamieniu -1..1 albo jak daleko przecięta kartka 0..1; p1, p2 postęp stron,
	// part ostrze, rot obrót ostrza wokół z, który kładzie je poziomo, flip 0..1 obrót na drugą stronę, lift 0..1 uniesienie nad kamień.
	// stationInput: "press" 1 albo 0, "dx" i "dy" ruch myszy w pikselach (w dół dodatnie).
	struct Station { std::string kind; double a = 0, b = 0, c = 0, lo = 0, hi = 1, progress = 0; std::string hint; double p1 = 0, p2 = 0, rot = 0, flip = 0, lift = 0; std::string part; }; const Station* station() const; void stationInput(const std::string& what, double v);
	void pack();                                               // zapisuje postęp do inst["prog"]
private:
	struct Impl; std::unique_ptr<Impl> im;
};
} // namespace dz

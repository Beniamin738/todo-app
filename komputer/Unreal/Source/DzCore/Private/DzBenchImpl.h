// Wnętrze stołu: wspólny stan dla DzBench.cpp (etapy, blat, powierzchnie), DzMechanizm.cpp i DzStation.cpp. Prywatne dla rdzenia.
#pragma once
#include "DzGestureEnv.h"
#include "DzSurf.h"
#include <set>

namespace dz {
Quat quatBetween(Vec3 a, Vec3 b); // najkrótszy obrót a na b
inline bool hasText(const std::vector<std::string>& l, const std::string& s) { return std::find(l.begin(), l.end(), s) != l.end(); }
inline void dropText(std::vector<std::string>& l, const std::string& s) { l.erase(std::remove(l.begin(), l.end(), s), l.end()); }
inline double decay(double v, double k, double dt) { return v * std::exp(-k * dt); }

struct Bench::Impl {
	// Część przedmiotu
	struct Prt {
		const PartDef* d = nullptr; int piece = -1; bool fix = false, inner = false, out = false, wire = false, hidden = false; // hidden: przewód wypadł z gniazda
		Vec3 home, focus; Quat q; double turn = 0, bend = 0, dust = 0, rust = 0, dull = 0, broken = 0, heal = -1;
		double fly = -1, land = -1, work = 0, workGo = 0, wob = 0, flash = 0; int flashKind = 0; int mask = -1;
	};
	// Element obudowy z maską
	struct Skin { std::string part; const std::vector<SurfPoint>* pts = nullptr; Mask m; std::vector<uint8_t> cls, rusty; double rustShare = 0; bool paint = false; };
	struct Pc { const PieceDef* d = nullptr; PieceState st = PieceState::On; bool rust = false; std::vector<std::string> ops; std::vector<int> skins; Xform spot; Vec3 face; Quat rest; };
	// Praca na powierzchni
	struct Pt { float x, y, z, nx, ny, nz, w; uint8_t on; uint16_t grp; };
	struct Grp { int skin = 0; double total = 0, left = 0; bool done = false, skip = false; };
	struct Seg { int skin; Vec3 off; Quat q; size_t first, count; };
	struct Job { std::string op; int ch = 0; bool inv = false, on = false; std::vector<Pt> pts; std::vector<Grp> grp; std::vector<Seg> seg; double total = 0, left = 0, prev = 0, stall = 0; } job;
	struct Fade { int skin, ch; uint8_t to; std::vector<uint32_t> vox; double t; };
	struct Wave { Vec3 p; double r, max, v, acc; };
	struct Later { double t; std::function<void()> f; };

	const GameData& data; const ItemDef& def; const SurfaceData& surf; Json& inst; BenchLevels lv; Rng rng; BenchEvents ev; Projector pj;
	std::vector<Prt> parts; std::map<std::string, int> byId; std::vector<Pc> pcs; std::vector<Skin> skins; std::vector<int> partPc;
	std::string s, tool, held, deep, maskKey; bool patina = false; int at = 0; bool busy = false, over = false; double now = 0, help = 0; std::vector<Later> later; std::vector<Task> list; std::vector<TrayItem> trayL;
	double tasksDone = 0, shine = -1; Vec2 want, view; bool asked = false, viewKnown = false; int lookN = -1; std::string focusId;
	// Postęp etapu, zapisywany do inst["prog"]
	struct Prog { std::vector<std::string> out, got, off, on, known, fixed, ok; std::string sus, job; int step = 0, wrong = 0; std::vector<double> q, sc; std::map<std::string, std::set<std::string>> done; std::map<std::string, Json> part; bool bath = false; double bSub = 0, bP = 0, bSc = 1, a = 0, b = 0, sharpSc = 1; } pr;
	// Trzymanie narzędzia na wkręcie albo ciągnięcie części
	std::string workId, autoId, wrongId; double workP = 0, workIdle = 9, workHit = 0, chainT = 9; int hits = 0; std::string loopName;
	// Pociągnięcia po powierzchni
	Vec3 lastP; bool hasLast = false; double brushIdle = 9, sinceDrop = 9, sprayT = 0; int chime = 0; bool brushWrong = false; std::vector<Fade> fades; std::vector<Wave> waves; Vec3 lastDrop;
	// Mechanizm
	std::vector<const PartDef*> order; std::unique_ptr<Gesture> gest, dying; double gestDone = -1, gestQ = 1, panelT = 0; std::string gestId; std::unique_ptr<Panel> panel; Circuit circ; KeyLock lock; bool panelEnd = false;
	struct Trial { bool run = false; double t = 0, th = 0, end = 0, back = -1; std::vector<std::string> seq; std::string stop; int i = -1; std::map<std::string, double> on; } tr;
	// Stanowisko
	bool stOn = false; Station st; struct StIn { bool press = false; double drag = 0; } in; double sAmp = 0, sT = 0, sHot = 0, sWarn = 0, sHum = 0, sOff = 0, sAng = 11, sZ = 0, sCut = 0, sTurn = -1, sEnd = -1, sSpark = 0, sFlip = 0, sOffT = 0; bool sPaper = false; int sNext = 0;
	struct BathVox { int skin; std::vector<uint32_t> i; std::vector<float> n; }; std::vector<BathVox> bathV;

	Impl(const GameData&, const ItemDef&, const SurfaceData&, Json&, BenchLevels, uint64_t, BenchEvents, Projector);
	// Zdarzenia
	void sound(const std::string& n, double v = 0) const { if (ev.sound) ev.sound(n, v); }
	void loop(const std::string& n, double v); // pętla narzędzia; puste kończy
	void fx(const char* k, Vec3 p, int n) const { if (ev.particles) ev.particles(k, p, n); }
	void changed() const { if (ev.changed) ev.changed(); }
	void save(); void store(); void restore(); void wrongTool(); void after(double t, std::function<void()> f) { later.push_back({t, std::move(f)}); }
	double scale() const { return clamp(pj.size.y / 1080, .4, 4); }
	Prt* prt(const std::string& id) { const auto i = byId.find(id); return i == byId.end() ? nullptr : &parts[static_cast<size_t>(i->second)]; }
	const Prt* prt(const std::string& id) const { const auto i = byId.find(id); return i == byId.end() ? nullptr : &parts[static_cast<size_t>(i->second)]; }
	Pc* pc(const std::string& id) { for (Pc& p : pcs) if (p.d->id == id) return &p; return nullptr; }
	const Pc* pc(const std::string& id) const { for (const Pc& p : pcs) if (p.d->id == id) return &p; return nullptr; }
	Pc& base() { for (Pc& p : pcs) if (p.d->base) return p; return pcs[0]; }
	// Etapy
	void enter(); void next(double score, bool scored); void finish(); void refresh(int how = 0); std::vector<Task> outTasks(); void masks(); void leftStage(const std::string& s0); void layTable(); void after_(double dt); // how: 1 początek etapu, 2 „Pokaż”
	Task fixTask(const std::string& id, bool in) const; const Task* task(const std::string& id, const char* k1, const char* k2 = "", const char* k3 = "") const; double speed() const;
	void turnTo(Vec2 yx, bool ask = true); Vec2 dirView(Vec3 d) const; Quat viewQ() const; bool sees(Vec3 d) const; void showHelp();
	void takeOff(Pc&); void putOn(Pc&); void wobble(const Pc&); void flash(const std::string& id, int kind, double t);
	bool click(const std::string& id); bool work(const std::string& id, double dt, double effort); void workEnd(); void workFinish(const Task& t); void workTick(double dt); void hammerHit(const Task& t); void fixIn(const std::string& id); void outPart(const std::string& id);
	Vec2 scr(const std::string& id) const; double radius(const std::string& id) const; double sizeOf(const PartDef&) const; std::string target(Vec2 c, const std::string& hit) const; const Task* nearTask(Vec2 c, double r, bool fixes, const std::string& hit) const;
	// Powierzchnie
	void enterParts(); std::vector<std::string> needs(const Pc&) const; std::vector<std::string> todo(const Pc&) const; const char* can(const Pc&, const std::string& tool) const; bool offers(const std::string& tool) const; void tally(); bool allDone() const;
	void hold(Pc&); void lower(); void arm2(); void scan(); void opDone(double score, bool scored); void packOp(); void wipe(const Pc&, const std::string& op); void startFade(int skin, int ch, uint8_t to, std::vector<uint32_t> vox); void flushFades(int skin, int ch); void groupDone(size_t g); void recheck(size_t seg, Vec3 c, double r); bool dabAll(Vec3 p, double r, double power, double edge);
	bool brush(const std::string& part, Vec3 p, Vec3 n, double dt, double pressure); void surfTick(double dt); double workScale() const; void tint(const Pc&, int c); void color(int c); void partsNext(); void bestView();
	double part01() const { return stOn && s == "parts" ? st.progress : job.on && job.total > 0 ? 1 - job.left / job.total : 0; }
	Vec3 inPiece(const Pc&, const PartDef&) const;
	// Mechanizm
	const Json* fault(const std::string& id) const; std::vector<Step> steps() const; void above(const std::string& id, std::set<std::string>& o) const; std::vector<Task> jobTasks() const; void spoil(const std::string& id, const std::string& k); void heal(Prt&, bool at_once); void showWires(const std::string& id, bool v);
	void trial(); void trialTick(double dt); void drive(const Prt&, Vec3& p, Quat& q, Vec3& sc) const; bool look(const std::string& id); void stepDone(double q, bool scored); void jobDone(); double repairScore() const; void makeTray(); void arm(); GestEnv env(const Task&); void gestTick(double dt); void panelIn(const Json&); void panelShow();
	bool dropTray(const std::string& key); std::string partName(const std::string& id) const;
	// Stanowiska
	void bathStart(); void bathTick(double dt); void bathPaint(size_t i, size_t from, size_t step); void sharpStart(); void sharpTick(double dt); void sharpMove(double dx, double dy); void sharpPaper(); void station(const std::string& what, double v); void stationEnd(); double bathMid() const;
};
} // namespace dz

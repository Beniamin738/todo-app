// Gracz bez ekranu: naprawia każdy z 30 przedmiotów, każdą usterkę na każdej części, z zapisem i odczytem w połowie etapów.
// stol <katalog dane> <część> <na ile części> [tylko te przedmioty…]
#include "DzBench.h"
#include "DzGame.h"
#include <algorithm>
#include <cstring>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <time.h>

using namespace dz;
namespace {
int fails = 0; std::string where; bool loud = false;
void bad(const std::string& what) { if (++fails <= 30) std::cerr << "BŁĄD: " << where << ": " << what << '\n'; }
void expect(bool ok, const std::string& what) { if (!ok) bad(what); }
bool readFile(const std::string& p, std::string& out) { std::ifstream f(p, std::ios::binary); if (!f) return false; std::ostringstream s; s << f.rdbuf(); out = s.str(); return true; }
bool has(const std::vector<std::string>& l, const std::string& s) { return std::find(l.begin(), l.end(), s) != l.end(); }
double ms() { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return double(t.tv_sec) * 1e3 + double(t.tv_nsec) / 1e6; } // czas procesora: inne programy nie przeszkadzają
std::string num(double v) { char b[32]; std::snprintf(b, sizeof b, "%.3g", v); return b; }

struct Stats { std::vector<float> frame; std::map<std::string, std::vector<float>> by; double worst = 0, ctor = 0, ctorMax = 0; std::string worstAt; int ctors = 0; size_t mask = 0, prog = 0; std::map<std::string, std::pair<int, double>> gest, stage; int runs = 0, reloads = 0, stalls = 0, seen = 0, aimed = 0, recolors = 0, enoughs = 0, patina = 0, shots = 0; } st;

/* ---------- zastępcze punkty: pudełka w miejscu części ---------- */
SurfaceData standIn(const ItemDef& d) {
	SurfaceData s; s.mats = {"paint", "steel", "wood", "fix"}; Rng r(7);
	for (const PieceDef& p : d.pieces) for (const std::string& id : p.ids) {
		const PartDef* q = d.part(id); if (!q || q->ghost) continue;
		const bool one = p.ids.size() == 1; Vec3 h{q->R, q->R, q->R * .5}, c; if (one) { h = p.size * .5; c = rotate(conj(q->q), p.center - q->at); const Vec3 e[3] = {rotate(q->q, {1, 0, 0}), rotate(q->q, {0, 1, 0}), rotate(q->q, {0, 0, 1})}; const auto dim = [&](Vec3 a) { return std::fabs(a.x) * h.x + std::fabs(a.y) * h.y + std::fabs(a.z) * h.z; }; h = {dim(e[0]), dim(e[1]), dim(e[2])}; }
		h = {std::max(h.x, .02), std::max(h.y, .02), std::max(h.z, .02)}; const double A = h.y * h.z, B = h.x * h.z, C = h.x * h.y, all = 8 * (A + B + C); const int n = static_cast<int>(clamp(all * 900, 200, 4000)); std::vector<SurfPoint>& o = s.parts[id];
		for (int i = 0; i < n; ++i) {
			const double k = r() * (A + B + C), side = r() < .5 ? -1 : 1, u = r() * 2 - 1, v = r() * 2 - 1; Vec3 a, m; if (k < A) { a = {side, u, v}; m = {side, 0, 0}; } else if (k < A + B) { a = {u, side, v}; m = {0, side, 0}; } else { a = {u, v, side}; m = {0, 0, side}; }
			const uint8_t mat = p.paint && u < .7 ? 0 : p.metal ? 1 : u > .9 ? 3 : 2;
			o.push_back({float(c.x + a.x * h.x), float(c.y + a.y * h.y), float(c.z + a.z * h.z), float(m.x), float(m.y), float(m.z), float(all / n), mat, static_cast<uint8_t>(r() < .93)});
		}
	}
	return s;
}

/* ---------- gracz ---------- */
struct Player {
	const GameData& D; const ItemDef& d; const SurfaceData& surf; Json inst; BenchLevels lv; uint64_t seed; std::unique_ptr<Bench> b; Rng rng;
	Vec2 view, mouse{960, 540}; bool down = false, finished = false, sloppy = false; double t = 0, stageT = 0, wait = 0, limit = 400; std::string stage; size_t leg = 0; std::string gid;
	double saveAt = .5; std::set<std::string> saved; int saves = 1; std::string aim, aimPart; Vec3 aimP, tipP; bool hasTip = false; double brushT = 0; bool triedWrong = false, finishTried = false; std::vector<std::string> log; int infos = 0, founds = 0, clues = 0; double gestT = 0, core = 0, chaos = 0; bool recolor = false, enough = false; std::function<void(Player&)> extra;
	Player(const GameData& G, const ItemDef& i, const SurfaceData& s, Json in, BenchLevels l, uint64_t sd) : D(G), d(i), surf(s), inst(std::move(in)), lv(l), seed(sd), rng(sd * 77 + 5) { build(); }
	Quat q() const { return Quat::axisAngle({1, 0, 0}, view.y) * Quat::axisAngle({0, 1, 0}, view.x); }
	double zoom() const { const bool close = b && !b->focus().empty(); return (close ? 420 : 330) / std::max(.4, close ? d.mechR : d.radius); }
	Vec2 screen(Vec3 p) const { const std::string f = b ? b->focus() : ""; const Vec3 c = f.empty() ? d.center : b->focusPoint(f), r = rotate(q(), p - c); return {960 + r.x * zoom(), 520 - r.y * zoom()}; }
	void build() {
		BenchEvents e; e.done = [this] { finished = true; }; e.info = [this](const std::string&, const std::string&) { ++infos; }; e.found = [this](const std::string& p) { ++founds; expect(b->suspect() == p, "próba wskazała co innego"); }; e.clue = [this](int) { ++clues; };
		e.sound = [this](const std::string& n, double) { log.push_back(n); if (log.size() > 60) log.erase(log.begin(), log.begin() + 30); };
		Projector p; p.toScreen = [this](Vec3 v) { return screen(v); }; p.radius = [this](const std::string& id) { const PartDef* x = d.part(id); return x ? x->R * zoom() : 0; };
		b.reset(); const double a = ms(); b = std::make_unique<Bench>(D, d, surf, inst, lv, seed + static_cast<uint64_t>(st.reloads), e, p); const double c = ms() - a; st.ctor += c; st.ctorMax = std::max(st.ctorMax, c); ++st.ctors;
		view = b->wantedView(); b->setView(view); down = false; leg = 0; gid.clear(); aim.clear(); hasTip = false; stage = b->stage();
		size_t m = 0; for (const PartDef& x : d.parts) if (const Mask* k = b->mask(x.id)) m += k->rgba.size(); st.mask = std::max(st.mask, m);
	}
	// Zapis, zamknięcie gry i powrót
	void reload() {
		const double p0 = b->progress(); const std::string s0 = b->stage(), held = b->held(); b->pack(); const std::string a = inst.dump(); st.prog = std::max(st.prog, a.size()); b.reset(); Json j; std::string err; if (!Json::parse(a, j, &err)) { bad("zapis: " + err); }
		inst = j; build(); ++st.reloads; expect(b->stage() == s0, "po wczytaniu etap " + b->stage() + " zamiast " + s0); const double p1 = b->progress(); expect(p1 > p0 - .35 && p1 < p0 + .35, "po wczytaniu postęp " + num(p1) + " zamiast " + num(p0) + " w " + s0);
		b->pack(); Json k; Json::parse(a, k); if (held.empty() && k["prog"] != inst["prog"]) bad("zapis po wczytaniu wygląda inaczej w " + s0 + "\n  " + k["prog"].dump().substr(0, 300) + "\n  " + inst["prog"].dump().substr(0, 300));
	}
	bool pointer(Vec2 to, double speed, double dt) { const Vec2 v = to - mouse; const double l = length(v), m = speed * dt; if (l <= m) { mouse = to; return true; } mouse = {mouse.x + v.x / l * m, mouse.y + v.y / l * m}; return false; }
	void gesture(Gesture& g, double dt) {
		if (gid != g.kind + g.id) { gid = g.kind + g.id; down = false; leg = 0; gestT = 0; chaos = rng() < .3 ? 1.2 : 0; std::vector<Mark> m; g.marks(m, true); expect(!m.empty(), "gest bez znaków: " + g.kind); for (const Mark& k : m) for (const Vec2 v : k.pts) expect(std::isfinite(v.x) && std::isfinite(v.y), "zły znak w " + g.kind); }
		if (chaos > 0) { // najpierw byle co: machanie, klikanie, prawy przycisk
			chaos -= dt; mouse = {mouse.x + (rng() - .5) * 160, mouse.y + (rng() - .5) * 160}; if (rng() < .1) mouse = g.cue().path.empty() ? mouse : g.cue().path[0]; if (rng() < .15) { g.down(mouse); down = true; } g.move(mouse); if (rng() < .1) { g.up(); down = false; } if (rng() < .02) g.cancel(); if (chaos <= 0) { g.up(); down = false; leg = 0; } return;
		}
		gestT += dt; auto& G = st.gest[g.kind]; if (gestT == dt) ++G.first; G.second = std::max(G.second, gestT); if (gestT > 60) { bad("gest nie do skończenia: " + g.kind + " " + g.id + " postęp " + num(g.progress())); gestT = -1e9; }
		const Gesture::Cue c = g.cue(); if (c.path.empty()) return;
		if (g.kind == "hammer") { mouse = c.path[0]; if (c.press) { g.down(mouse); g.up(); } return; }
		if (c.rot != 0) { // kręcenie wokół środka
			const Vec2 o = c.path[0]; const double R = 42; if (!down) { mouse = {o.x + R, o.y}; g.down(mouse); down = true; return; }
			const double a = std::atan2(mouse.y - o.y, mouse.x - o.x) + clamp(c.rot * .5, -1, 1) * std::min(.16, 9 * dt); if (c.stop) { g.up(); down = false; return; } mouse = {o.x + R * std::cos(a), o.y + R * std::sin(a)}; g.move(mouse); return;
		}
		if (c.stop) { if (down) { g.up(); down = false; } return; }
		if (!c.press && !down) return;
		if (leg >= c.path.size()) leg = 0;
		const bool there = pointer(c.path[leg], g.kind == "solder" ? 220 : 900, dt); if (down) g.move(mouse); else if (there) { g.down(mouse); down = true; }
		if (!there) return;
		if (leg + 1 < c.path.size()) ++leg; else if (g.kind == "leak") leg = 0; else if (g.kind == "wires") { g.up(); down = false; leg = 0; }
	}
	// Obwód: dowolna droga od lewej do prawej, potem obrót kafelków
	void code(const Json& p) {
		const int n = p["n"].integer(); std::vector<int> T; for (const Json& x : p["tiles"].items()) T.push_back(x.integer()); std::set<int> F; for (const Json& x : p["fixed"].items()) F.insert(x.integer());
		const auto turn = [](int v) { return ((v << 1) | (v >> 3)) & 15; }; std::vector<int> want(T.size(), -1); std::vector<bool> used(T.size(), false); const int dx[4] = {0, 1, 0, -1}, dy[4] = {-1, 0, 1, 0};
		std::function<bool(int, int, int)> go = [&](int x, int y, int in) { // in: strona wejścia
			if (x < 0 || y < 0 || x >= n || y >= n) return false;
			const int i = y * n + x; if (used[size_t(i)]) return false;
			used[size_t(i)] = true; int v = T[size_t(i)];
			for (int r = 0; r < (F.count(i) ? 1 : 4); ++r, v = turn(v)) if (v & (1 << in)) for (int o = 0; o < 4; ++o) if (o != in && (v & (1 << o))) { want[size_t(i)] = v; if (x == n - 1 && o == 1 && y == p["r1"].integer()) return true; if (go(x + dx[o], y + dy[o], (o + 2) % 4)) return true; }
			want[size_t(i)] = -1; used[size_t(i)] = false; return false; };
		if (!go(0, p["r0"].integer(), 3)) { bad("obwód bez rozwiązania"); return; }
		for (size_t i = 0; i < T.size(); ++i) if (want[i] >= 0 && want[i] != T[i]) { Json j = Json::object(); j.set("tile", static_cast<int>(i)); b->panelInput(j); return; }
	}
	std::vector<int> need;
	void key(const Json& p) {
		Json j = Json::object(); if (p["need"].size()) { need.clear(); for (const Json& x : p["need"].items()) need.push_back(x.integer()); } if (need.empty()) { j.set("peek", true); b->panelInput(j); return; }
		if (p["peek"].truthy()) return;
		for (int i = 0; i < p["n"].integer(); ++i) if (!p["ok"][i].truthy() && p["cut"][i].integer() < need[size_t(i)]) { j.set("tooth", i); b->panelInput(j); return; }
		j.set("turn", true); b->panelInput(j); need.clear();
	}
	static bool blind(const Mask& m, const SurfPoint& p) { return double(p.x) > m.lo.x + m.nx * m.cell * .86; } // niedbały gracz nigdy nie zagląda na jeden koniec części
	// Najbliższe miejsce, na którym jeszcze coś widać
	bool pick(int ch, bool inv) {
		double best = 1e9; std::string who; const SurfPoint* hit = nullptr; Vec3 at;
		for (const PartDef& x : d.parts) if (b->pieceOf(x.id) == b->held() && !x.in && x.fix.empty()) { const auto s = surf.parts.find(x.id); const Mask* m = b->mask(x.id); if (s == surf.parts.end() || !m) continue; const Xform X = b->part(x.id).x;
			const size_t step = std::max<size_t>(1, s->second.size() / 260); for (size_t i = rng.below(static_cast<int>(step)); i < s->second.size(); i += step) { const SurfPoint& p = s->second[i]; if (!p.exposed || (ch >= 2 && surf.mats[p.mat] != "paint") || (sloppy && blind(*m, p))) continue; const double v = m->sample(ch, {p.x, p.y, p.z}); if ((inv ? 1 - v : v) < .3) continue; const Vec3 w = X.pos + rotate(X.rot, {p.x, p.y, p.z}); double k = hasTip ? length(w - tipP) : rng(); if (hasTip && k < b->brushRadius() * .3) k += 5; // na wprost nie ma po co stać: gąbka ściera w ruchu
				 if (k < best) { best = k; who = x.id; hit = &p; at = w; } } }
		if (!hit) return false;
		aim = who; aimPart = who; aimP = at; return true;
	}
	void parts(double dt) {
		if (b->held().empty()) {
			if (b->allPartsDone()) { b->finishParts(); wait = .3; return; }
			for (const PieceDef& p : d.pieces) { b->clickPart(p.ids[0]); if (b->held() != p.id) { bad("nie da się podnieść " + p.id); continue; } if (b->needed().empty()) { b->putDown(); continue; } break; }
			aim.clear(); hasTip = false; wait = .2; return;
		}
		const std::vector<std::string> n = b->needed();
		if (n.empty() && !recolor && lv.paint == 1 && b->tool() == "paint" && b->piece(b->held()) == PieceState::Held && inst["strip"].truthy()) { recolor = true; const int c = (inst["colors"][b->held()].integer() + 1) % 5; const std::string h = b->held(); b->chooseColor(c); ++st.recolors; expect(inst["colors"][h].integer() == c && has(b->needed(), "paint"), "przemalowanie nie zaczyna pracy od nowa: " + h); return; }
		if (n.empty()) {
			if (b->allPartsDone()) b->finishParts();
			wait = .1; return;
		}
		if (b->tool() != n[0]) { expect(has(b->tools(), n[0]), "brak narzędzia " + n[0]); if (n[0] == "paint" && rng() < .5) b->chooseColor(rng.below(5)); b->setTool(n[0]); aim.clear(); if (b->needed().empty() || b->needed()[0] != n[0]) return; }
		if (const Bench::Station* s = b->station()) { if (s->a < 1) { b->stationInput("press", 1); b->stationInput("dy", 6); if (s->a >= 1) b->stationInput("press", 0); } else b->stationInput("press", s->b < (s->lo + s->hi) / 2 ? 1 : 0); return; }
		if (!enough && lv.wash == 1 && b->canFinish()) { enough = true; const double p0 = b->progress(); const std::string op = n[0], h = b->held(); b->finishParts(); ++st.enoughs; expect(b->progress() >= p0 - .01 && (b->needed().empty() || b->needed()[0] != op || b->held() != h), "„Wystarczy” nie kończy pracy: " + op); return; }
		const int ch = n[0] == "wash" ? 0 : n[0] == "rust" ? 1 : n[0] == "strip" ? 2 : 3; if (aim.empty() || (hasTip && length(aimP - tipP) < 1e-6)) if (!pick(ch, ch == 3)) { // nic nie widać: mazanie gdzie popadnie
			++st.stalls; for (const PartDef& x : d.parts) if (b->pieceOf(x.id) == b->held() && surf.parts.count(x.id) && b->mask(x.id)) { const auto& L = surf.parts.at(x.id); const SurfPoint& p = L[static_cast<size_t>(rng.below(static_cast<int>(L.size())))]; if (sloppy && blind(*b->mask(x.id), p)) continue;
				const Xform X = b->part(x.id).x; aim = x.id; aimP = X.pos + rotate(X.rot, {p.x, p.y, p.z}); break; } }
		if (aim.empty() && sloppy) return;
		if (aim.empty()) { bad("kawałek bez powierzchni: " + b->held()); wait = 1; return; }
		const double v = std::max(2., 7 * b->brushRadius()) * dt; if (!hasTip) { tipP = aimP; hasTip = true; } const Vec3 w = aimP - tipP; tipP = length(w) <= v ? aimP : tipP + w * (v / length(w));
		const Xform X = b->part(aim).x; const double c0 = ms(); b->brush(aim, rotate(conj(X.rot), tipP - X.pos), {0, 0, 1}, dt); core = ms() - c0; brushT += dt;
	}
	void hands(double dt) {
		const std::vector<Task>& L = b->tasks(); if (b->stage() == "repair" && L.empty()) {
			if (!b->job().empty()) return;
			if (b->suspect().empty()) { if (b->canStartTrial()) { b->startTrial(); expect(b->trialRunning(), "próba nie rusza"); } return; }
			b->setTool("lens"); const std::string s = b->suspect(), j = b->target(b->focus().empty() ? screen(b->focusPoint(s)) : screen(b->focusPoint(s)), ""); expect(j == s, "lupa trafia w " + j + " zamiast " + s); b->clickPart(s); expect(b->job() == s, "lupa nie zaczęła naprawy " + s); return;
		}
		if (L.empty()) return;
		const Task* z = nullptr; for (const Task& x : L) if (x.id == aim) z = &x;
		if (!z) z = &L[static_cast<size_t>(rng.below(static_cast<int>(L.size())))];
		const Task k = *z; aim = k.id;
		if (length(k.dir) > .1 && rotate(q(), normalize(k.dir)).z < .15 && b->stage() != "repair") { const Vec3 v = normalize(k.dir); view = {-std::atan2(v.x, v.z), clamp(std::atan2(v.y, std::hypot(v.x, v.z)), -1.4, 1.4)}; b->setView(view); }
		if (k.kind == "take" || k.kind == "lay") { std::string id = b->pieceOf(k.id); for (const PieceDef& p : d.pieces) if (p.id == k.id) id = p.ids[0]; expect(b->clickPart(id), "klik nie działa: " + k.kind + " " + k.id); aim.clear(); wait = .1; return; }
		if (k.kind == "put") {
			const std::vector<TrayItem> T = b->tray(); expect(!T.empty(), "pusta tacka"); int good = 0; for (const TrayItem& x : T) good += x.good && x.id == k.id; expect(good == 1, "na tacce nie ma dokładnie jednej dobrej części");
			for (const TrayItem& x : T) if (!x.good && !triedWrong) { triedWrong = true; expect(!b->dropTray(x.key, k.id), "zła część pasuje"); return; }
			for (const TrayItem& x : T) if (x.good && x.id == k.id) { const bool side = !b->dropTray(x.key, ""); expect(side, "część weszła obok"); ++st.shots; if (b->dropTrayAt(x.key, screen(b->focusPoint(k.id)))) ++st.aimed; else expect(b->dropTray(x.key, k.id), "dobra część nie wchodzi: " + k.id); break; }
			aim.clear(); wait = .1; return;
		}
		if (k.kind == "gest") { if (!k.tool.empty() && b->tool() != k.tool) { expect(has(b->tools(), k.tool), "brak narzędzia " + k.tool); b->setTool(k.tool); } wait = .05; return; }
		if (b->tool() != k.tool) { expect(has(b->tools(), k.tool), "brak narzędzia " + k.tool); b->setTool(k.tool); }
		++st.seen; const std::string hit = b->target(screen(b->focusPoint(k.id)), k.id); expect(hit == k.id, "kursor na " + k.id + " daje " + hit);
		if (rng() < .1) b->clickPart(k.id);
		b->workOn(k.id, dt, .8);
	}
	void frame(double dt) {
		core = 0; std::string was = b->stage() + "/" + b->tool();
		if (b->viewRequested()) view = b->wantedView();
		b->setView(view); if (wait > 0) wait -= dt; else if (!b->busy() && !b->trialRunning() && !finished) {
			if (Gesture* g = b->gesture()) gesture(*g, dt); else if (const Panel* p = b->panel()) { if (!p->data["solved"].truthy()) { auto& G = st.gest[p->kind]; if (gid != p->kind + b->job()) { gid = p->kind + b->job(); ++G.first; } if (p->kind == "code") code(p->data); else key(p->data); wait = .12; } }
			else if (b->stage() == "parts") { parts(dt); }
			else if (b->stage() == "sharp") sharp(); else if (!b->stage().empty()) hands(dt);
		}
		const double c = ms(); b->tick(dt); for (const PartDef& x : d.parts) if (const Mask* m = b->mask(x.id); m && m->dirty) b->maskSent(x.id);
		if (!was.empty()) { const double e = ms() - c + core; st.frame.push_back(static_cast<float>(e)); if (e > .5) st.by[was + (core > e / 2 ? " ruch" : " klatka")].push_back(static_cast<float>(e)); if (e > st.worst) { st.worst = e; st.worstAt = where + " " + was; } }
		t += dt; stageT += dt;
	}
	int swing = 1; double paperT = 0;
	void sharp() { const Bench::Station* s = b->station(); if (!s) { bad("brak kamienia"); wait = 1; return; } if (s->lift > 0) return; b->stationInput("press", 1); if (s->b >= 2) { b->stationInput("dy", 9); return; } if (s->c > .8) swing = -1; if (s->c < -.8) swing = 1; b->stationInput("dy", 14 * swing); b->stationInput("dx", clamp(((s->lo + s->hi) / 2 - s->a) * 3, -6, 6)); }
	bool run(const std::vector<double>& at) {
		std::string cur = b->stage(); size_t k = 0; double shown = 0;
		while (!finished) {
			if (b->stage() != cur) { auto& S = st.stage[cur]; ++S.first; S.second = std::max(S.second, stageT); if (loud) std::cerr << where << ' ' << cur << ' ' << num(stageT) << " s\n"; cur = b->stage(); stageT = 0; k = 0; triedWrong = false; aim.clear(); hasTip = false; }
			if (!b->busy() && !cur.empty() && k < at.size() && b->progress() >= at[k] && !b->trialRunning()) { ++k; reload(); cur = b->stage(); }
			if (static_cast<int>(stageT) % 25 == 12 && stageT - shown > 5) { b->showHelp(); (void)b->tip(); shown = stageT; }
			if (stageT < shown) shown = 0;
			if (extra && b->stage() == "parts" && b->progress() > .1 && !b->busy()) { extra(*this); extra = nullptr; }
			frame(1. / 60);
			if (stageT > limit) { std::string x; for (const Task& q2 : b->tasks()) x += " " + q2.kind + ":" + q2.id; bad("utknięcie w " + cur + ", postęp " + num(b->progress()) + "/" + num(b->opProgress()) + " narzędzie " + b->tool() + " w ręku " + b->held() + " naprawiane " + b->job() + " zadania" + x + (b->gesture() ? " gest " + b->gesture()->kind : "")); return false; }
		}
		check(); return true;
	}
	void check() {
		++st.runs; expect(inst["at"].integer() == static_cast<int>(inst["stages"].size()), "koniec przed ostatnim etapem"); double lo = 1; for (const Json& x : inst["scores"].items()) { lo = std::min(lo, x.num()); expect(x.num() >= .5 && x.num() <= 1, "ocena " + num(x.num())); }
		if (loud) std::cerr << where << " oceny " << inst["scores"].dump() << " czas " << num(t) << " s\n";
		expect(b->stage().empty(), "po końcu jest etap"); for (const PieceDef& p : d.pieces) expect(b->piece(p.id) == PieceState::On, "po końcu kawałek na blacie");
		for (const PartDef& x : d.parts) { const PartView v = b->part(x.id); expect(std::isfinite(v.x.pos.x) && std::isfinite(v.x.rot.w), "nieskończone położenie " + x.id); if (!x.in && x.fix.empty() && !x.ghost) { expect(v.visible, "po końcu nie widać " + x.id); expect(length(v.x.pos - x.at) < .01, "po końcu " + x.id + " nie na miejscu"); } expect(v.dust + v.rust + v.broken < .01, "po końcu zepsute " + x.id); }
		for (const PartDef& x : d.parts) if (const Mask* m = b->mask(x.id)) for (size_t i = 0; i < m->rgba.size(); i += 4) if (m->rgba[i] || (inst["finish"].str() != "patyna" && (m->rgba[i + 1] || m->rgba[i + 2]))) { bad("po końcu brud na " + x.id); break; }
	}
};
void table(const Bench& b, const ItemDef& d) {
	struct R { double x0, x1, z0, z1; std::string id; }; std::vector<R> L;
	for (const PieceDef& p : d.pieces) {
		const Xform s = b.tableSpot(p.id); double x = 0, z = 0, y = 0; for (int i = 0; i < 3; ++i) { const Vec3 e = rotate(s.rot, {i == 0 ? p.size.x : 0, i == 1 ? p.size.y : 0, i == 2 ? p.size.z : 0}) * s.scale.x; x += std::fabs(e.x) / 2; y += std::fabs(e.y) / 2; z += std::fabs(e.z) / 2; }
		R r{s.pos.x - x, s.pos.x + x, s.pos.z - z, s.pos.z + z, p.id}; if (!p.base) { expect(r.x0 > -7.6 && r.x1 < 7.6 && r.z0 > -3.3 && r.z1 < 4.3, "kawałek poza blatem: " + p.id + " x " + num(r.x0) + ".." + num(r.x1) + " z " + num(r.z0) + ".." + num(r.z1)); expect(std::fabs(s.pos.y - y) < .06 + y * .2, "kawałek nie leży na blacie: " + p.id); expect(s.scale.x > .45, "kawałek za bardzo zmniejszony: " + p.id + " " + num(s.scale.x)); }
		for (const R& o : L) if (r.x0 < o.x1 - .02 && r.x1 > o.x0 + .02 && r.z0 < o.z1 - .02 && r.z1 > o.z0 + .02 && !p.base && o.id != d.pieces[0].id) bad("na blacie zachodzą " + p.id + " i " + o.id);
		L.push_back(r);
	}
}
Json arr(const std::vector<std::string>& l) { Json a = Json::array(); for (const std::string& s : l) a.push(s); return a; }
} // namespace

int main(int argc, char** argv) {
	if (argc < 4) { std::cerr << "stol <dane> <część> <na ile> [przedmioty]\n"; return 2; }
	const std::string dir = argv[1]; const int me = std::atoi(argv[2]), of = std::max(1, std::atoi(argv[3])); std::set<std::string> only; for (int i = 4; i < argc; ++i) if (!std::strcmp(argv[i], "-v")) loud = true; else only.insert(argv[i]);
	std::string g, err; std::vector<std::string> recipes; if (!readFile(dir + "/gra.json", g)) { std::cerr << "brak gra.json\n"; return 2; }
	Json J; Json::parse(g, J); for (const Json& id : J["PRZEDMIOTY"].items()) { std::string t; if (!readFile(dir + "/przepisy/" + id.str() + ".json", t)) { std::cerr << "brak przepisu " << id.str() << '\n'; return 2; } recipes.push_back(std::move(t)); }
	GameData D; if (!loadGameData(g, recipes, D, err)) { std::cerr << err << '\n'; return 2; }
	int combos = 0, real = 0, n = 0; for (size_t ix = 0; ix < D.items.size(); ++ix) {
		if ((only.empty() && static_cast<int>(ix) % of != me) || (!only.empty() && !only.count(D.items[ix].id))) continue;
		const ItemDef& d = D.items[ix]; ++n; where = d.id; SurfaceData S; std::string raw; if (readFile(dir + "/powierzchnie/" + d.id + ".dzs", raw)) { if (!loadSurface(reinterpret_cast<const uint8_t*>(raw.data()), raw.size(), S, err)) bad("powierzchnia: " + err); else ++real; } if (S.parts.empty()) S = standIn(d);
		Game G(D, 11 + ix); G.fresh();
		// Trzy pełne naprawy: rdza kwasem i lakier; wanna; zwykła, z najlepszymi narzędziami i niedbałym graczem
		for (int v = 0; v < 3; ++v) {
			where = d.id + "/" + std::to_string(v); Json in = G.makeItem(d.id); in.set("strip", v < 2 && !d.nopaint); in.set("rust", v == 0 ? Json("rust") : v == 1 ? Json("bath") : Json()); Json c = Json::object(); c.set("who", "x"); c.set("got", 0); if (v == 0) in.set("clue", c);
			BenchLevels lv; if (v == 1) lv = {1, 1, 1, 2, 1, 1, false}; else if (v == 2) lv = {3, 3, 3, 3, 3, 3, true};
			Player p(D, d, S, in, lv, 100 + ix * 3 + static_cast<uint64_t>(v)); p.sloppy = v == 2; if (v == 0) table(*p.b, d);
			if (v == 0 && ix % 2) p.extra = [&](Player& x) { G.setFinish(x.inst, "patyna"); x.b->restage(); expect(x.b->stage() == "parts" && x.b->held().empty(), "wybór patyny psuje etap"); x.aim.clear(); x.hasTip = false; ++st.patina; };
			p.run(v == 0 ? std::vector<double>{.5} : v == 1 ? std::vector<double>{.15, .35, .6, .85} : std::vector<double>{}); if (v == 0) expect(p.inst["clue"]["got"].integer() == 3 && p.clues >= 2, "ślady: " + std::to_string(p.clues));
		}
		// Każda usterka na każdej części z puli: same naprawy
		std::vector<std::pair<std::string, std::string>> todo; for (const FaultOption& f : d.pool) { std::set<std::string> k(f.kinds.begin(), f.kinds.end()); if (!f.must.empty()) k.insert(f.must); for (const std::string& x : k) todo.emplace_back(f.id, x); }
		while (!todo.empty()) {
			Json F = Json::array(); std::set<std::string> used; for (size_t i = 0; i < todo.size() && F.size() < 4;) if (used.insert(todo[i].first).second) { Json f = Json::object(); f.set("p", todo[i].first); f.set("k", todo[i].second); F.push(f); todo.erase(todo.begin() + static_cast<std::ptrdiff_t>(i)); ++combos; } else ++i;
			where = d.id + "/" + F.dump(); Json in = G.makeItem(d.id); in.set("faults", F); in.set("stages", arr({"open", "parts", "repair"})); in.set("at", 2); BenchLevels lv; lv.repair = combos % 4; lv.polish = combos % 3; Player p(D, d, S, in, lv, 900 + static_cast<uint64_t>(combos)); p.limit = 200; p.run(combos % 2 ? std::vector<double>{.3, .8} : std::vector<double>{});
		}
	}
	std::sort(st.frame.begin(), st.frame.end()); double sum = 0; for (const float f : st.frame) sum += double(f); const auto pc = [&](double q) { return st.frame.empty() ? 0. : double(st.frame[static_cast<size_t>(q * static_cast<double>(st.frame.size() - 1))]); };
	std::cout << n << " przedmiotów (" << real << " z prawdziwą powierzchnią), " << st.runs << " napraw, " << combos << " par część-usterka, " << st.reloads << " wczytań, " << st.frame.size() << " klatek\n";
	std::cout << "tick: średnio " << num(sum / static_cast<double>(std::max<size_t>(1, st.frame.size()))) << " ms, 99% " << num(pc(.99)) << ", 99.9% " << num(pc(.999)) << ", najgorzej " << num(st.worst) << " (" << st.worstAt << "); wczytanie średnio " << num(st.ctor / std::max(1, st.ctors)) << ", najdłużej " << num(st.ctorMax) << " ms; maski do " << st.mask / 1024 << " KB, zapis do " << st.prog / 1024 << " KB\n";
	for (auto& [k, v] : st.by) { std::sort(v.begin(), v.end()); std::cout << "  ponad 0.5 ms: " << k << ' ' << v.size() << " razy, środkowa " << num(double(v[v.size() / 2])) << ", najgorzej " << num(double(v.back())) << '\n'; }
	std::cout << "etapy (razy, najdłużej s):"; for (const auto& [k, v] : st.stage) std::cout << ' ' << k << ' ' << v.first << '/' << num(v.second); std::cout << "\ngesty:"; for (const auto& [k, v] : st.gest) std::cout << ' ' << k << ' ' << v.first << '/' << num(v.second); std::cout << "\nupuszczenia na miejsce " << st.aimed << '/' << st.shots << ", przemalowania " << st.recolors << ", „Wystarczy” " << st.enoughs << ", patyna " << st.patina << ", machania po czystym " << st.stalls << '\n';
	if (fails) std::cerr << fails << " błędów\n";
	return fails ? 1 : 0;
}

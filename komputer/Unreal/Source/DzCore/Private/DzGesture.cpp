// Gesty napraw: każda usterka ma własny ruch. Przepisane z js/gestures.js; rysunki 1,5 raza większe niż na telefonie, celowanie ciaśniejsze, bo mysz jest dokładniejsza od palca.
#include "DzGestureEnv.h"

namespace dz {
namespace gesty {
constexpr double TAU = PI * 2;
inline double dist(Vec2 a, Vec2 b) { return std::hypot(a.x - b.x, a.y - b.y); }
inline double wrap(double a) { a = std::fmod(a + PI, TAU); return (a < 0 ? a + TAU : a) - PI; }
inline Vec2 mid(Vec2 a, Vec2 b, double t) { return {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t}; }
inline double sgn(double v) { return v < 0 ? -1 : 1; }
double pathLen(const std::vector<Vec2>& p) { double l = 0; for (size_t i = 1; i < p.size(); ++i) l += dist(p[i], p[i - 1]); return std::max(1e-6, l); }
Vec2 pathAt(const std::vector<Vec2>& p, double d, size_t* seg = nullptr) {
	for (size_t i = 1; i < p.size(); ++i) { const double l = dist(p[i], p[i - 1]); if (d <= l || i + 1 == p.size()) { if (seg) *seg = i; return mid(p[i - 1], p[i], l > 0 ? clamp(d / l, 0, 1) : 1); } d -= l; }
	if (seg) *seg = 0;
	return p.empty() ? Vec2{} : p[0];
}
Mark mk(Mark::Kind k, std::vector<Vec2> pts, const char* color, double w = 3) { Mark m; m.kind = k; m.pts = std::move(pts); m.color = color; m.w = w; return m; }
Mark ring(Vec2 c, double r, const char* color, double w = 3) { Mark m = mk(Mark::Ring, {c}, color, w); m.r = r; return m; }
Mark dot(Vec2 c, double r, const char* color) { Mark m = mk(Mark::Dot, {c}, color); m.r = r; return m; }
Mark arc(Vec2 c, double r, double a0, double a1, const char* color, double w = 3) { Mark m = mk(Mark::Arc, {c}, color, w); m.r = r; m.a0 = a0; m.a1 = a1; return m; }
Mark text(Vec2 c, double h, std::string s, const char* color) { Mark m = mk(Mark::Text, {c}, color); m.r = h; m.text = std::move(s); return m; }
Mark arrow(std::vector<Vec2> p, const char* color, double w = 3) { Mark m = mk(Mark::Line, std::move(p), color, w); m.v = 1; return m; }
Mark bar(Vec2 c, Vec2 s, double v, double lo, double hi, bool ok) { Mark m = mk(Mark::Gauge, {c, s}, ok ? "green" : "bone", 4); m.v = v; m.lo = lo; m.hi = hi; return m; }

class Base : public Gesture {
public:
	explicit Base(const GestEnv& e) : g(e), U(e.U), u(e.U * 1.5) {}
protected:
	GestEnv g; double U, u; // U: piksele przy 1080, u: miara z telefonu przeniesiona na duży ekran
	bool on = false; Vec2 f; double q = 1, last = 0; bool spun = false;
	Vec2 C() const { return g.center(); } double R() const { return g.radius(); } double rnd() const { return (*g.rng)(); }
	bool inReach(Vec2 p, double more) const { return dist(p, C()) <= R() + more; }
	Vec2 keep(Vec2 p, double mx, double my) const { return {clamp(p.x, mx, g.size.x - mx), clamp(p.y, g.top + my, g.size.y - g.bottom - my)}; }
	void spin0(Vec2 p) { const Vec2 c = C(); last = std::atan2(p.y - c.y, p.x - c.x); spun = dist(p, c) >= 7 * U; }
	double spin(Vec2 p) { const Vec2 c = C(); if (dist(p, c) < 7 * U) { spun = false; return 0; } const double b = std::atan2(p.y - c.y, p.x - c.x), d = spun ? wrap(b - last) : 0; last = b; spun = true; return d; }
	void curve(std::vector<Mark>& o, double r, double a0, double a1) const { Mark m = arc(C(), r, a0, a1, "blue"); m.v = 1; o.push_back(std::move(m)); }
};

// Oliwiarka: przytrzymaj i puść w zielonym polu
class Oil final : public Base {
	double lvl = .06, lo, hi, drip = 0, note = 0; bool dry = true;
public:
	explicit Oil(const GestEnv& e) : Base(e), lo(.6 - .03 * e.lv), hi(.8 + .035 * e.lv) {}
	const char* tip() const override { return "Przytrzymaj, a potem puść, gdy olej dojdzie do zielonego pola"; }
	void down(Vec2 p) override { if (!inReach(p, 50 * U)) return; on = true; g.sound("oil", 0); }
	void up() override {
		if (!on) return;
		on = false; if (lvl > hi) { q -= .16; lvl = .1; g.sound("no", 0); } else if (lvl >= lo) { g.heal(); g.done(q); } else if (!dry) g.sound("fail", 0);
	}
	bool cancel() override { const bool r = on; on = false; return r; }
	void tick(double dt) override { if (!on) return; lvl = std::min(1., lvl + dt * (.52 - .05 * g.lv)); dry = false; if ((drip -= dt) < 0) { drip = .04; g.fx("oil", 1); } if ((note -= dt) < 0) { note = .11; g.sound("bell", 260 + lvl * 700); } }
	double progress() const override { return lvl / hi; }
	void marks(std::vector<Mark>& o, bool help) const override {
		const Vec2 c = C(), p = keep({c.x + (c.x > g.size.x * .62 ? -1 : 1) * (R() + 44 * u), c.y}, 28 * u, 76 * u); o.push_back(bar(p, {26 * u, 132 * u}, lvl, lo, hi, lvl >= lo && lvl <= hi)); if (!on && help) o.push_back(ring(c, R(), "amber"));
	}
	Cue cue() const override { Cue k; k.path = {C()}; k.press = lvl < (lo + hi) / 2; k.stop = !k.press; return k; }
};
// Młotek: uderz, gdy krąg się zejdzie
class Hammer final : public Base {
	double t = 0, flash = 0, tol; int n = 0; static constexpr double T = 1.15; static constexpr int NEED = 3;
	double r0() const { return std::max(34 * u, R() * .8); } double rad() const { return r0() * (2.5 - 1.9 * (t / T)); } double err() const { return std::fabs(rad() / r0() - 1); }
public:
	explicit Hammer(const GestEnv& e) : Base(e), tol(.24 + .05 * e.lv) {}
	const char* tip() const override { return "Uderz, gdy krąg zejdzie się z celem"; }
	void down(Vec2 p) override {
		if (!inReach(p, 60 * U) || n >= NEED) return;
		const double e = err(); g.fx("spark", 5); g.sound("hammer", 0);
		if (e < tol) { ++n; flash = 1; g.sound("bell", 700 + n * 180); } else if (e < tol * 2.2) { ++n; q -= .05; g.sound("fail", 0); } else { q -= .03; g.sound("fail", 0); }
		g.bend(1 - static_cast<double>(n) / NEED); t = 0; if (n >= NEED) { g.heal(); g.done(q); }
	}
	void tick(double dt) override { t += dt * (1 - .06 * g.lv); if (t > T) t = 0; flash = std::max(0., flash - dt * 3); }
	double progress() const override { return static_cast<double>(n) / NEED; }
	void marks(std::vector<Mark>& o, bool) const override {
		const Vec2 c = C(); o.push_back(ring(c, r0(), "green", 4 + flash * 5)); o.push_back(ring(c, rad(), err() < tol ? "green" : "bone"));
		for (int i = 0; i < NEED; ++i) { const Vec2 p{c.x + (i - 1) * 24 * u, c.y + r0() + 26 * u}; o.push_back(i < n ? dot(p, 7 * u, "green") : ring(p, 7 * u, "bone", 2)); }
	}
	Cue cue() const override { Cue k; k.path = {C()}; k.press = err() < tol * .5; return k; }
};
// Lutownica: prowadź grot spokojnie wzdłuż pęknięcia
class Solder final : public Base {
	double s = 0, off = 0, warn = 0, puff = 0;
public:
	using Base::Base;
	const char* tip() const override { return "Prowadź grot powoli wzdłuż pęknięcia"; }
	void down(Vec2 p) override { const std::vector<Vec2> P = g.joints(); if (dist(p, pathAt(P, s * pathLen(P))) > 44 * U) { if (inReach(p, 60 * U)) g.sound("fail", 0); return; } on = true; f = p; g.sound("lut", .6); }
	void move(Vec2 p) override { if (on) f = p; }
	void up() override { if (on) g.sound("lut", 0); on = false; }
	bool cancel() override { const bool r = on; up(); return r; }
	void tick(double dt) override {
		if (!on || s >= 1) return;
		const std::vector<Vec2> P = g.joints(); const double L = pathLen(P), reach = 48 * U, d = dist(f, pathAt(P, s * L)); warn -= dt;
		if (d > reach) { off += dt; if (off > .25 && warn <= 0) { q -= .04; warn = 1.4; g.sound("fail", 0); } return; }
		off = 0; double best = s, bd = d; for (int k = 0; k <= 16; ++k) { const double v = std::min(1., s + k * std::max(.015, 4 * u / L)), z = dist(pathAt(P, v * L), f); if (z < bd - .05) { best = v; bd = z; } }
		s = std::min(best, s + dt * (105 + 25 * g.lv) * u / L); if ((puff -= dt) < 0) { puff = .06; g.fx("smoke", 1); }
		if (s >= .985) { s = 1; on = false; g.sound("lut", 0); g.sound("snap", 0); g.heal(); g.done(q); }
	}
	double progress() const override { return s; }
	void marks(std::vector<Mark>& o, bool) const override {
		const std::vector<Vec2> P = g.joints(); if (P.size() < 2) return;
		size_t seg = 1; const Vec2 a = pathAt(P, s * pathLen(P), &seg); std::vector<Vec2> crack{a}, done(P.begin(), P.begin() + static_cast<std::ptrdiff_t>(seg)); done.push_back(a);
		for (size_t i = seg; i < P.size(); ++i) { const Vec2 b = crack.back(); const int n = std::max(1, static_cast<int>(std::ceil(dist(b, P[i]) / (13 * u)))); for (int k = 1; k <= n; ++k) { Vec2 m = mid(b, P[i], static_cast<double>(k) / n); if (k < n) { m.x += (k % 2 ? 4 : -4) * u; m.y += (k % 2 ? 3 : -3) * u; } crack.push_back(m); } }
		o.push_back(mk(Mark::Line, std::move(crack), "#1d1c20", 4 * u)); if (s > 0) { o.push_back(mk(Mark::Line, done, "#6f757c", 8 * u)); o.push_back(mk(Mark::Line, std::move(done), "#e9eef2", 3.5 * u)); }
		o.push_back(dot(a, (on ? 6 : 10) * u, "amber")); o.push_back(ring(a, (on ? 9 : 15) * u, "red")); o.push_back(ring(P.back(), 7 * u, "green"));
	}
	Cue cue() const override { const std::vector<Vec2> P = g.joints(); Cue k; k.press = true; k.path = {pathAt(P, std::min(1., s + .05) * pathLen(P))}; return k; }
};
// Korbka: kręć zgodnie ze strzałką i nie przekręć
class Wind final : public Base {
	double lvl = .05, clk = 0, lo, hi;
public:
	explicit Wind(const GestEnv& e) : Base(e), lo(.74 - .03 * e.lv), hi(.92 + .015 * e.lv) {}
	const char* tip() const override { return "Kręć kółka zgodnie ze strzałką i puść w zielonym polu"; }
	void down(Vec2 p) override { if (!inReach(p, 90 * U)) return; on = true; spin0(p); }
	void move(Vec2 p) override {
		if (!on) return;
		const double d = spin(p); if (d <= 0) return;
		lvl += d / TAU / (3.4 - .35 * g.lv); g.turn(-d); clk += d; if (clk > .42) { clk = 0; g.sound("tick", lvl); } if (lvl > 1) { lvl = .4; q -= .12; g.sound("no", 0); }
	}
	void up() override { if (!on) return; on = false; if (lvl >= lo && lvl <= hi) { g.heal(); g.done(q); } else if (lvl > hi) { q -= .06; lvl = .6; g.sound("fail", 0); } }
	bool cancel() override { const bool r = on; on = false; return r; }
	double progress() const override { return std::min(1., lvl / lo); }
	void marks(std::vector<Mark>& o, bool help) const override {
		Mark m = arc(C(), R() + 30 * u, -PI * .5, -PI * .5 + TAU * .92, lvl >= lo && lvl <= hi ? "green" : "bone", 12 * u); m.kind = Mark::Gauge; m.v = std::min(1., lvl); m.lo = lo; m.hi = hi; o.push_back(std::move(m)); if (!on && help) curve(o, R() * .72 + 4 * u, -2.4, .9);
	}
	Cue cue() const override { Cue k; k.path = {C()}; k.rot = 1; k.stop = lvl >= (lo + hi) / 2; k.press = !k.stop; return k; }
};
// Miernik: obracaj, aż dwie fale się pokryją
class Tune final : public Base {
	double v = 0, hold = 0, t = 0, tol, note = 0; bool ended = false;
public:
	explicit Tune(const GestEnv& e) : Base(e), tol(.13 + .045 * e.lv) { const double s = rnd() < .5 ? -1 : 1; v = s * (1.5 + rnd() * 1.1); g.turn(v); }
	const char* tip() const override { return "Obracaj część, aż obie fale się pokryją"; }
	void down(Vec2 p) override { if (!inReach(p, 75 * U)) return; on = true; spin0(p); }
	void move(Vec2 p) override { if (!on || ended) return; const double d = spin(p) * .7, n = clamp(v - d, -3.1, 3.1); g.turn(n - v); v = n; }
	void up() override { on = false; }
	bool cancel() override { const bool r = on; on = false; return r; }
	void tick(double dt) override { t += dt; if (ended) return; note -= dt; if (std::fabs(v) < tol) { hold += dt; if (note < 0) { note = .09; g.sound("bell", 880); } } else { hold = 0; if (on && note < 0) { note = .12; g.sound("bell", 300 + 260 * std::max(0., 1 - std::fabs(v) / 2)); } } if (hold > .55) { ended = true; g.heal(); g.sound("tight", 0); g.done(1); } }
	double progress() const override { return clamp(1 - std::fabs(v) / 3.1, 0, 1); }
	void marks(std::vector<Mark>& o, bool help) const override {
		const Vec2 c = C(); const double w = std::min(230 * u, g.size.x - 40), h = 78 * u, up1 = c.y - R() - 66 * u; const Vec2 p = keep({c.x, up1 > g.top + 40 * u ? up1 : c.y + R() + 66 * u}, w / 2 + 12, h / 2 + 6); const bool ok = std::fabs(v) < tol; const double l = p.x - w / 2;
		o.push_back(mk(Mark::Line, {{l, p.y - h / 2}, {l + w, p.y - h / 2}, {l + w, p.y + h / 2}, {l, p.y + h / 2}, {l, p.y - h / 2}}, "bone", 2));
		const auto wave = [&](double ph, double a, double k, const char* col, double wd) { std::vector<Vec2> P; for (int i = 0; i < 61; ++i) P.push_back({l + 8 * u + i * (w - 16 * u) / 60, p.y + a * std::sin(i * .25 * k + t * 5 + ph)}); o.push_back(mk(Mark::Line, std::move(P), col, wd)); };
		wave(0, 24 * u, 1, "green", 5 * U); wave(v * 1.35, (24 - std::fabs(v) * 4) * u, 1 + v * .07, ok ? "green" : "red", 3 * U);
		if (!on && help) curve(o, R() + 16 * u, -2.5 * sgn(v) - 1.57 + (v > 0 ? 1.2 : -1.2), -1.57 + 1.1 * sgn(v));
		if (ok) o.push_back(arc(c, R() + 16 * u, -1.57, -1.57 + TAU * std::min(1., hold / .55), "green", 5 * U));
	}
	Cue cue() const override { Cue k; k.path = {C()}; k.press = true; k.rot = v / .7; return k; }
};
// Ustawienie nowego koła: znak na zębie ma trafić w strzałkę
class Align final : public Base {
	double v = 0, hold = 0, clk = 0, tol; bool ended = false;
public:
	explicit Align(const GestEnv& e) : Base(e), tol(.1 + .04 * e.lv) { const double s = rnd() < .5 ? -1 : 1; v = s * (.8 + rnd() * 1.3); g.turn(v); }
	const char* tip() const override { return "Obróć koło tak, żeby czerwony znak trafił w strzałkę"; }
	void down(Vec2 p) override { if (!inReach(p, 60 * U)) return; on = true; spin0(p); }
	void move(Vec2 p) override { if (!on || ended) return; const double d = spin(p); v = wrap(v - d); g.turn(-d); clk += std::fabs(d); if (clk > .2) { clk = 0; g.sound("tick", .7); } }
	void up() override { if (on && std::fabs(v) < tol * 1.6) hold = 1; on = false; }
	void tick(double dt) override { if (ended) return; if (std::fabs(v) < tol) hold += dt * 2.6; else if (hold < 1) hold = 0; if (hold >= 1) { ended = true; g.turn(-v); v = 0; g.sound("snap", 0); g.done(1); } }
	double progress() const override { return clamp(1 - std::fabs(v) / PI, 0, 1); }
	void marks(std::vector<Mark>& o, bool) const override {
		const Vec2 c = C(); const double r = R(), a = -PI / 2 - v; const bool ok = std::fabs(v) < tol; const char* k = ok ? "green" : "amber";
		o.push_back(mk(Mark::Line, {{c.x, c.y - r - 8 * u}, {c.x - 11 * u, c.y - r - 30 * u}, {c.x + 11 * u, c.y - r - 30 * u}, {c.x, c.y - r - 8 * u}}, k)); o.push_back(ring(c, r + 5 * u, "bone", 2)); o.push_back(dot({c.x + r * .9 * std::cos(a), c.y + r * .9 * std::sin(a)}, 8 * u, ok ? "green" : "red"));
	}
	Cue cue() const override { Cue k; k.path = {C()}; k.press = true; k.rot = v; return k; }
};
// Klucz na cieknącym złączu: ruchy tam i z powrotem, aż spadnie ciśnienie wycieku
class Leak final : public Base {
	int n = 0, dir = 0, need; double run = 0, jet = 0, his = 0;
public:
	explicit Leak(const GestEnv& e) : Base(e), need(std::max(3, 7 - e.rep)) {}
	const char* tip() const override { return "Ruszaj kluczem tam i z powrotem, aż przestanie cieknąć"; }
	void down(Vec2 p) override { if (!inReach(p, 75 * U)) return; on = true; f = p; dir = 0; run = 0; }
	void move(Vec2 p) override {
		if (!on || n >= need) return;
		const double dx = p.x - f.x, dy = p.y - f.y, v = std::fabs(dx) > std::fabs(dy) ? dx : dy, lim = 45 * U; f = p; if (v == 0) return;
		const int s = v < 0 ? -1 : 1; if (s != dir) { dir = s; run = 0; }
		const double r = run; run += std::fabs(v); if (run > lim && r <= lim) { ++n; g.sound("tick", static_cast<double>(n) / need); if (n >= need) { on = false; g.sound("tight", 0); g.heal(); g.done(1); } }
	}
	void up() override { on = false; }
	void tick(double dt) override { const double k = 1 - static_cast<double>(n) / need; if (k <= 0) return; if ((jet -= dt * k) < 0) { jet = .03; g.fx("steam", 1); } if ((his -= dt * k) < 0) { his = .2; g.sound("leak", k); } }
	double progress() const override { return static_cast<double>(n) / need; }
	void marks(std::vector<Mark>& o, bool help) const override {
		const Vec2 c = C(), p = keep({c.x + (c.x > g.size.x / 2 ? -1 : 1) * (R() + 62 * u), c.y - 46 * u}, 40 * u, 40 * u); const double k = 1 - static_cast<double>(n) / need, z = PI * (1 + k);
		o.push_back(ring(p, 32 * u, "bone")); o.push_back(arc(p, 23 * u, PI, PI * 1.22, "green", 7 * u)); o.push_back(arc(p, 23 * u, PI * 1.6, PI * 2, "red", 7 * u)); o.push_back(mk(Mark::Line, {p, {p.x + 21 * u * std::cos(z), p.y + 21 * u * std::sin(z)}}, "bone", 3 * U));
		if (!on && help) { const double r = R() * .5 + 24 * u, y = c.y + R() + 22 * u; o.push_back(arrow({{c.x, y}, {c.x + r, y}}, "blue")); o.push_back(arrow({{c.x, y}, {c.x - r, y}}, "blue")); }
	}
	Cue cue() const override { Cue k; k.press = true; const Vec2 c = C(); k.path = {{c.x - 35 * U, c.y}, {c.x + 35 * U, c.y}}; return k; }
};
// Gruszka: wydmuchaj kłęby kurzu
class Blow final : public Base {
	struct Puff { double x, y, vx, vy, s, stuck, a; }; std::vector<Puff> l; double R0, puff = 0; bool ended = false;
public:
	explicit Blow(const GestEnv& e) : Base(e), R0(std::max(46 * u, e.radius())) { for (int i = 0; i < 13; ++i) { const double a = i * 2.4, r = R0 * (.25 + .8 * std::sqrt(i / 13.)); l.push_back({r * std::cos(a), r * std::sin(a), 0, 0, (9 + rnd() * 9) * u, i % 3 == 0 ? .35 : 0, 1}); } }
	const char* tip() const override { return "Przytrzymaj gruszkę i zdmuchnij kłęby kurzu na boki"; }
	void down(Vec2 p) override { if (dist(p, C()) > R0 * 2 + 75 * U) return; on = true; f = p; g.sound("air", 1); }
	void move(Vec2 p) override { if (on) f = p; }
	void up() override { if (on) g.sound("air", 0); on = false; }
	bool cancel() override { const bool r = on; up(); return r; }
	void tick(double dt) override {
		if (ended) return;
		const Vec2 c = C(); if (on && (puff -= dt) < 0) { puff = .04; g.fx("dust", 1); }
		int whole = 0; bool fading = false;
		for (Puff& p : l) {
			if (p.a <= 0) continue;
			if (on) {
				const double dx = p.x + c.x - f.x, dy = p.y + c.y - f.y, d = std::max(9 * u, std::hypot(dx, dy)), reach = (105 + 18 * g.lv) * u;
				if (d < reach) { if (p.stuck > 0) { if (d < 62 * u) p.stuck -= dt; } else { const double k = (1 - d / reach) * (1500 + 250 * g.lv) * u * dt; p.vx += dx / d * k; p.vy += dy / d * k; } }
			}
			p.x += p.vx * dt; p.y += p.vy * dt; const double z = std::exp(-dt * 2.4); p.vx *= z; p.vy *= z; if (std::hypot(p.x, p.y) > R0 * 1.5 + 22 * u) p.a -= dt * 3.5;
			if (p.a >= 1) ++whole; else if (p.a > 0) fading = true;
		}
		if (whole <= 1 && !fading) { ended = true; up(); g.heal(); g.done(1); }
	}
	double progress() const override { int n = 0; for (const Puff& p : l) if (p.a < 1) ++n; return std::min(1., n / 12.); }
	void marks(std::vector<Mark>& o, bool help) const override { const Vec2 c = C(); for (const Puff& p : l) if (p.a > 0) { o.push_back(dot({p.x + c.x, p.y + c.y}, p.s * std::min(1., .4 + p.a * .6), "#b9b0a0")); o.push_back(ring({p.x + c.x, p.y + c.y}, p.s, "#5f584c", 2)); } if (!on && help) o.push_back(ring(c, R0 * 1.3, "amber")); }
	Cue cue() const override { Cue k; k.press = true; for (const Puff& p : l) if (p.a >= 1) { const Vec2 c = C(); k.path = {{c.x + p.x * .72, c.y + p.y * .72}}; break; } return k; }
};
// Magnes: wyłów zgubione śrubki i przenieś do pudełka
class Magnet final : public Base {
	struct Bit { double x, y, rot, ox, oy; bool on, in; }; std::vector<Bit> l; double R0; bool ended = false;
	Vec2 box() const { const Vec2 c = C(); return keep({c.x + (c.x > g.size.x / 2 ? -1 : 1) * (R0 + 78 * u), c.y + R0 * .7 + 30 * u}, 44 * u, 40 * u); }
public:
	explicit Magnet(const GestEnv& e) : Base(e), R0(std::max(44 * u, e.radius())) { for (int i = 0; i < 4; ++i) { const double a = i * 1.7 + rnd(), r = R0 * (.35 + .5 * rnd()); l.push_back({r * std::cos(a), r * std::sin(a), rnd() * 6, (i % 2 ? 1 : -1) * 11 * u, (i > 1 ? 13 : 3) * u, false, false}); } }
	const char* tip() const override { return "Zbierz magnesem śrubki i przenieś je do pudełka"; }
	void down(Vec2 p) override { if (dist(p, C()) > R0 * 2 + 100 * u && dist(p, box()) > 60 * u) return; on = true; f = p; }
	void move(Vec2 p) override { if (on) f = p; }
	void up() override { on = false; for (Bit& p : l) if (p.on) { p.on = false; const double a = rnd() * 6; p.x = R0 * .5 * std::cos(a); p.y = R0 * .5 * std::sin(a); } }
	bool cancel() override { const bool r = on; up(); return r; }
	void tick(double dt) override {
		if (!on || ended) return;
		const Vec2 c = C(), b = box(); bool all = true;
		for (Bit& p : l) {
			if (p.in) continue;
			if (!p.on && std::hypot(p.x + c.x - f.x, p.y + c.y - f.y) < (30 + 7 * g.lv) * u) { p.on = true; g.sound("tick", 1); }
			if (p.on) { const double k = 1 - std::exp(-dt * 20); p.x += (f.x + p.ox - c.x - p.x) * k; p.y += (f.y + p.oy - c.y - p.y) * k; if (dist(f, b) < 40 * u) { p.in = true; p.on = false; g.sound("snap", 0); } }
			all = all && p.in;
		}
		if (all) { ended = true; g.heal(); g.done(1); }
	}
	double progress() const override { int n = 0; for (const Bit& p : l) n += p.in; return n / 4.; }
	void marks(std::vector<Mark>& o, bool help) const override {
		const Vec2 b = box(), c = C(); int n = 0; bool any = false; for (const Bit& p : l) { n += p.in; any = any || p.on; } const double w = 34 * u, h = 21 * u;
		o.push_back(mk(Mark::Line, {{b.x - w, b.y - h}, {b.x + w, b.y - h}, {b.x + w, b.y + h}, {b.x - w, b.y + h}, {b.x - w, b.y - h}}, any ? "green" : "bone")); o.push_back(text(b, 20 * u, std::to_string(n) + "/4", "bone"));
		for (const Bit& p : l) if (!p.in) { const double x = p.x + c.x, y = p.y + c.y, cs = std::cos(p.rot), sn = std::sin(p.rot); const auto at = [&](double a, double s) { return Vec2{x + (a * cs - s * sn) * u, y + (a * sn + s * cs) * u}; }; o.push_back(mk(Mark::Line, {at(-9, 0), at(12, 0)}, "#d2d8dc", 6 * u)); o.push_back(mk(Mark::Line, {at(-11, -7), at(-11, 7)}, "#eef1f3", 6 * u)); if (!on && help) o.push_back(ring({x, y}, 17 * u, "amber", 2)); }
	}
	Cue cue() const override { Cue k; k.press = true; const Vec2 c = C(); for (const Bit& p : l) if (!p.in && !p.on) { k.path = {{p.x + c.x, p.y + c.y}}; return k; } k.path = {box()}; return k; }
};
// Szczypce: wepnij przewody do gniazd w tym samym kolorze
class Wires final : public Base {
	std::vector<bool> got; std::vector<size_t> ord; int cur = -1;
	Vec2 rest(size_t i) const { size_t k = 0; while (k + 1 < ord.size() && ord[k] != i) ++k; const Vec2 c = C(); return keep({c.x + (static_cast<double>(k) - (static_cast<double>(got.size()) - 1) / 2) * 72 * u, c.y + R() + 74 * u}, 30 * u, 26 * u); }
	static const char* col(const std::string& s) { return s == "czerwony" ? "red" : s == "niebieski" ? "blue" : s == "zielony" ? "green" : "amber"; }
public:
	explicit Wires(const GestEnv& e) : Base(e), got(e.wires().size(), false) { for (size_t i = 0; i < got.size(); ++i) ord.push_back(i); std::stable_sort(ord.begin(), ord.end(), [](size_t a, size_t b) { return (a * 7 + 3) % 5 < (b * 7 + 3) % 5; }); }
	const char* tip() const override { return "Przeciągnij wtyczki do gniazd z tym samym numerem i kolorem"; }
	void down(Vec2 p) override { double b = 34 * u; cur = -1; for (size_t i = 0; i < got.size(); ++i) { const double d = dist(p, rest(i)); if (!got[i] && d < b) { b = d; cur = static_cast<int>(i); } } if (cur >= 0) { f = p; g.sound("pick", 0); } }
	void move(Vec2 p) override { if (cur >= 0) f = p; }
	void up() override {
		if (cur < 0) return;
		const std::vector<GestWire> W = g.wires(); double b = 34 * u; int s = -1; for (size_t i = 0; i < W.size(); ++i) { const double d = dist(f, W[i].b); if (!got[i] && d < b) { b = d; s = static_cast<int>(i); } }
		const int i = cur; cur = -1; if (s < 0) return;
		if (s != i) { q -= .07; g.sound("no", 0); return; }
		got[static_cast<size_t>(i)] = true; g.showWire(i); g.sound("snap", 0); if (std::find(got.begin(), got.end(), false) == got.end()) { g.heal(); g.done(q); }
	}
	bool cancel() override { const bool r = cur >= 0; cur = -1; return r; }
	double progress() const override { return got.empty() ? 1 : static_cast<double>(std::count(got.begin(), got.end(), true)) / static_cast<double>(got.size()); }
	void marks(std::vector<Mark>& o, bool) const override {
		const std::vector<GestWire> W = g.wires();
		for (size_t i = 0; i < W.size() && i < got.size(); ++i) {
			if (got[i]) continue;
			const char* c = col(W[i].color); const Vec2 a = W[i].a, b = W[i].b, e = cur == static_cast<int>(i) ? f : rest(i), m{(a.x + e.x) / 2 + (e.y - a.y) * .16, (a.y + e.y) / 2 + 26 * u}; const std::string no = std::to_string(i + 1); std::vector<Vec2> p; for (int k = 0; k <= 16; ++k) p.push_back(mid(mid(a, m, k / 16.), mid(m, e, k / 16.), k / 16.));
			o.push_back(ring(b, 15 * u, c, 4 * U)); o.push_back(text(b, 17 * u, no, c)); o.push_back(mk(Mark::Line, std::move(p), c, 6 * u)); o.push_back(dot(e, 15 * u, c)); o.push_back(text(e, 17 * u, no, "bone"));
		}
	}
	Cue cue() const override { Cue k; const std::vector<GestWire> W = g.wires(); for (size_t i = 0; i < got.size(); ++i) if (!got[i]) { k.press = true; k.path = {rest(i), W[i].b}; break; } return k; }
};
} // namespace gesty

std::unique_ptr<Gesture> makeGesture(const std::string& kind, const GestEnv& e) {
	std::unique_ptr<Gesture> g; using namespace gesty;
	if (kind == "oil") g = std::make_unique<Oil>(e); else if (kind == "hammer") g = std::make_unique<Hammer>(e); else if (kind == "solder") g = std::make_unique<Solder>(e); else if (kind == "wind") g = std::make_unique<Wind>(e);
	else if (kind == "tune") g = std::make_unique<Tune>(e); else if (kind == "align") g = std::make_unique<Align>(e); else if (kind == "leak") g = std::make_unique<Leak>(e); else if (kind == "blow") g = std::make_unique<Blow>(e);
	else if (kind == "magnet") g = std::make_unique<Magnet>(e); else if (kind == "wires") g = std::make_unique<Wires>(e);
	if (g) g->kind = kind;
	return g;
}

/* ---------- łamigłówki na panelu ---------- */
void Circuit::make(Rng& rng, int level) {
	static const int DX[4] = {0, 1, 0, -1}, DY[4] = {-1, 0, 1, 0}, FILL[5] = {3, 6, 5, 10, 7}; const auto op = [](int b) { return b < 4 ? b * 4 : b / 4; };
	for (;;) {
		int c[16] = {}, x = 0, y = rng.below(N); r0 = y; std::vector<int> path{y * N}; bool seen[16] = {}; seen[y * N] = true; c[y * N] |= 8; bool dead = false;
		for (int guard = 0; guard < 90 && !dead; ++guard) {
			if (x == N - 1 && path.size() >= 5) break;
			int o[4], n = 0; for (int d = 0; d < 4; ++d) { const int u = x + DX[d], v = y + DY[d]; if (u >= 0 && v >= 0 && u < N && v < N && !seen[v * N + u] && (DX[d] >= 0 || rng() < .4)) o[n++] = d; }
			if (!n) { dead = x != N - 1; break; }
			const int d = o[rng.below(n)], bit = 1 << d; c[y * N + x] |= bit; x += DX[d]; y += DY[d]; c[y * N + x] |= op(bit); seen[y * N + x] = true; path.push_back(y * N + x);
		}
		if (dead || x != N - 1) continue;
		r1 = y; c[y * N + x] |= 2; for (int& b : c) if (!b) b = FILL[rng.below(5)];
		for (int i = 0; i < 16; ++i) { fixed[i] = false; turns[i] = 0; }
		for (size_t i = 0; i < path.size() && static_cast<int>(i) < level; ++i) fixed[path[i]] = true;
		for (int i = 0; i < 16; ++i) { t[i] = c[i]; if (!fixed[i]) for (int k = 1 + rng.below(3); k > 0; --k) t[i] = (t[i] << 1 | t[i] >> 3) & 15; }
		if (!solved()) return;
	}
}
void Circuit::turn(int i) { if (i < 0 || i >= N * N || fixed[i]) return; t[i] = (t[i] << 1 | t[i] >> 3) & 15; ++turns[i]; }
uint32_t Circuit::live() const {
	uint32_t on = 0; std::vector<int> q; if (t[r0 * N] & 8) q.push_back(r0 * N);
	while (!q.empty()) {
		const int i = q.back(); q.pop_back(); if (on >> i & 1u) continue;
		on |= 1u << i; const int x = i % N, y = i / N;
		if (y > 0 && t[i] & 1 && t[i - N] & 4) q.push_back(i - N);
		if (x < N - 1 && t[i] & 2 && t[i + 1] & 8) q.push_back(i + 1);
		if (y < N - 1 && t[i] & 4 && t[i + N] & 1) q.push_back(i + N);
		if (x > 0 && t[i] & 8 && t[i - 1] & 2) q.push_back(i - 1);
	}
	return on;
}
bool Circuit::solved() const { const int e = r1 * N + N - 1; return (live() >> e & 1u) != 0 && (t[e] & 2) != 0; }
Json Circuit::json() const {
	Json d = Json::object(), T = Json::array(), K = Json::array(), F = Json::array(), L = Json::array(); const uint32_t on = live(); for (int i = 0; i < N * N; ++i) { T.push(t[i]); K.push(turns[i]); if (fixed[i]) F.push(i); if (on >> i & 1u) L.push(i); }
	d.set("n", N); d.set("tiles", T); d.set("turns", K); d.set("fixed", F); d.set("live", L); d.set("r0", r0); d.set("r1", r1); d.set("solved", solved()); return d;
}
void KeyLock::make(Rng& rng) { *this = {}; for (int n = 0; n < N;) { const int d = 1 + rng.below(5); int c = 0; for (int i = 0; i < n; ++i) c += need[i] == d; if ((n && need[n - 1] == d) || c > 1) continue; need[n++] = d; } }
bool KeyLock::file(int i) { if (i < 0 || i >= N || ok[i] || cut[i] >= MAX) return false; ++cut[i]; state[i] = 0; return true; }
bool KeyLock::turn() { bool clean = true; for (int i = 0; i < N; ++i) { ok[i] = cut[i] == need[i]; state[i] = ok[i] ? 1 : cut[i] < need[i] ? 2 : 3; if (state[i] == 3) { cut[i] = 0; q -= .05; clean = false; } } return clean; }
bool KeyLock::solved() const { for (const bool b : ok) if (!b) return false; return true; }
Json KeyLock::json() const {
	static const char* const ST[4] = {"", "ok", "high", "low"}; Json d = Json::object(), c = Json::array(), o = Json::array(), s = Json::array(), n = Json::array(); for (int i = 0; i < N; ++i) { c.push(cut[i]); o.push(ok[i]); s.push(ST[state[i]]); n.push(need[i]); }
	d.set("n", N); d.set("max", MAX); d.set("cut", c); d.set("ok", o); d.set("state", s); d.set("peek", peek > 0); if (peek > 0) d.set("need", n);
	d.set("solved", solved()); return d;
}
} // namespace dz

// Mechanizm: próba z przepływem energii, lupa, kolejność wyjmowania i wkładania, tacka i gesty naprawy.
#include "DzBenchImpl.h"

namespace dz {
namespace mech {
Vec3 axis(char c) { return {c == 'x' ? 1. : 0., c == 'y' ? 1. : 0., c == 'x' || c == 'y' ? 0. : 1.}; }
} // namespace mech

/* ---------- usterki ---------- */
const Json* Bench::Impl::fault(const std::string& id) const { if (id.empty() || hasText(pr.fixed, id)) return nullptr; for (const Json& f : inst["faults"].items()) if (f["p"].str() == id) return &f; return nullptr; }
std::vector<Step> Bench::Impl::steps() const { const Json* f = fault(pr.job); const PartDef* d = def.part(pr.job); return f && d ? stepsFor(data, (*f)["k"].str(), d->kind) : std::vector<Step>{}; }
std::string Bench::Impl::partName(const std::string& id) const { const PartDef* d = def.part(id); if (!d) return "część"; if (!d->fix.empty()) return d->fix == "screw" ? "wkręt" : d->fix == "nut" ? "nakrętka" : "kołek"; return d->name.empty() ? "część" : d->name; }
void Bench::Impl::showWires(const std::string& id, bool v) { for (Prt& p : parts) if (p.wire && p.d->wire->of == id) p.hidden = !v; }
void Bench::Impl::spoil(const std::string& id, const std::string& k) {
	Prt* p = prt(id); if (!p) return;
	if (k == "dry") p->rust = .5; else if (k == "dust") p->dust = .75; else if (k == "bent") p->bend = 1; else if (k == "wires") showWires(id, false); else if (k == "unwound" || k == "tune") p->dull = 1;
	else if (k == "worn") { p->rust = .68; if (p->d->discs.empty()) p->bend = .4; else p->broken = 1; }
}
void Bench::Impl::heal(Prt& p, bool once) {
	if (once) { p.dust = p.rust = p.dull = p.broken = p.bend = p.turn = 0; p.heal = -1; return; }
	p.heal = 0; p.turn = std::fmod(p.turn, 2 * PI); if (p.turn > PI) p.turn -= 2 * PI; if (p.turn < -PI) p.turn += 2 * PI;
}

/* ---------- co przykrywa część ---------- */
void Bench::Impl::above(const std::string& id, std::set<std::string>& o) const { std::vector<std::string> q{id}; while (!q.empty()) { const std::string x = q.back(); q.pop_back(); const auto c = def.cover.find(x); if (c == def.cover.end()) continue; for (const std::string& y : c->second) if (y != id && o.insert(y).second) q.push_back(y); } }
std::vector<Task> Bench::Impl::jobTasks() const {
	std::vector<Task> o; const std::string& j = pr.job; if (j.empty()) return o;
	const std::vector<Step> S = steps(); const Step* st0 = pr.step >= 0 && pr.step < static_cast<int>(S.size()) ? &S[static_cast<size_t>(pr.step)] : nullptr; const auto outed = [&](const std::string& x) { return hasText(pr.out, x); };
	const auto mk = [&](const std::string& id, const char* k, const char* t, bool main) { Task q; q.id = id; q.kind = k; q.tool = t; q.dir = def.part(id)->nrm; q.main = main; return q; };
	if (st0 && st0->g == "pull") {
		std::set<std::string> a; above(j, a); std::vector<std::string> rem, top; for (const std::string& x : a) if (!outed(x) && def.part(x)) rem.push_back(x);
		if (rem.empty()) { o.push_back(mk(j, "pull", "pliers", true)); return o; }
		for (const std::string& x : rem) { const auto c = def.cover.find(x); if (c == def.cover.end() || std::all_of(c->second.begin(), c->second.end(), outed)) top.push_back(x); }
		for (const std::string& x : top.empty() ? rem : top) { bool fixed = false; for (const PartDef& f : def.parts) if (!f.fix.empty() && f.of == x && !outed(f.id)) { fixed = true; o.push_back(fixTask(f.id, false)); } if (!fixed) o.push_back(mk(x, "pull", "pliers", false)); }
		return o;
	}
	if (st0 && st0->g == "put") { o.push_back(mk(j, "put", "", true)); return o; }
	if (st0) { Task t = mk(j, "gest", st0->tool.c_str(), true); t.gest = st0->g; o.push_back(t); return o; }
	// Składanie: od spodu, potem mocowania
	std::vector<std::string> gone, low; for (const std::string& x : pr.out) if (def.part(x) && def.part(x)->fix.empty()) gone.push_back(x);
	for (const std::string& x : gone) if (std::none_of(gone.begin(), gone.end(), [&](const std::string& y) { const auto c = def.cover.find(y); return c != def.cover.end() && hasText(c->second, x); })) low.push_back(x);
	for (const std::string& x : low.empty() ? gone : low) o.push_back(mk(x, "put", "", false));
	if (o.empty()) for (const std::string& x : pr.out) if (def.part(x)) o.push_back(fixTask(x, true));
	return o;
}

/* ---------- próba ---------- */
void Bench::Impl::trial() { // energia idzie po kolei od źródła, aż trafi na usterkę
	std::set<std::string> ok; tr = {}; for (const PartDef* p : order) { if (!std::all_of(p->from.begin(), p->from.end(), [&](const std::string& f) { return ok.count(f) > 0; })) continue; if (fault(p->id)) { tr.stop = p->id; break; } ok.insert(p->id); tr.seq.push_back(p->id); }
	tr.run = true; focusId.clear(); help = 0; turnTo(def.open); sound("pick"); changed();
}
void Bench::Impl::trialTick(double dt) {
	Trial& r = tr; const int m = static_cast<int>(r.seq.size()); const double gap = std::max(.15, .4 - m * .018); r.t += dt; const int n = static_cast<int>(std::floor(r.t / gap)) - 1; if (r.back < 0) r.th += dt * 1.5 * std::min(1., r.t);
	while (r.i < std::min(n, m - 1)) { const std::string& id = r.seq[static_cast<size_t>(++r.i)]; r.on[id] = r.t; flash(id, 1, .5); sound("trial", r.i); }
	if (n >= m && r.end <= 0) { r.end = r.t; pr.ok = r.seq; pr.sus = r.stop; if (!r.stop.empty()) { sound("no"); sound("trial", -1); flash(r.stop, 2, 1.3); save(); } else sound("run"); }
	if (r.end > 0 && r.t - r.end > (r.stop.empty() ? 3 : 1.15)) {
		if (r.back < 0) r.back = 1;
		r.back = std::max(0., r.back - dt * 3.5); if (r.back > 0) return;
		const std::string stop = r.stop; tr = {}; if (!stop.empty()) { focusId = stop; refresh(); if (ev.found) ev.found(stop); } else { tasksDone = 1; const double q = repairScore(); next(q, true); inst.set("scores").push(q); }
	}
}
// Ustawia część w chwili próby; k to stopień rozpędzenia
void Bench::Impl::drive(const Prt& p, Vec3& pos, Quat& q, Vec3& sc) const {
	const PartDef& d = *p.d; const Trial& r = tr; const auto it = r.on.find(d.id); if (it == r.on.end()) { if (d.id == r.stop && r.end > 0 && r.back < 0) { const double e = std::exp(-(r.t - r.end) * 3); pos.x += std::sin(r.t * 70) * .018 * e; pos.y += std::cos(r.t * 57) * .012 * e; } return; }
	const double k = r.back >= 0 ? r.back : std::min(1., (r.t - it->second) / .3), raw = r.th, th = def.rock ? std::sin(raw * .9) * .95 : raw, puls = .5 - .5 * std::cos(raw * 3), lin = def.rock ? th : puls;
	if (d.spin) q = q * Quat::axisAngle(mech::axis(d.spin->first), d.spin->second * (d.sway ? lin : th) * k); // sway: koło chodzi razem z listwą
	if (d.orbit) { const PartDef* w = def.part(d.orbit->of); const double a = d.orbit->a, R = d.orbit->r, b = a + (w && w->spin ? w->spin->second : 0) * th * k; pos = pos + rotate(p.q, {R * (std::cos(b) - std::cos(a)), R * (std::sin(b) - std::sin(a)), 0}); } // część wisi na czopie koła
	if (d.swing) q = q * Quat::axisAngle(mech::axis(d.swing->axis), d.swing->amp * k * std::sin(raw * d.swing->f));
	if (d.dip != 0) q = q * Quat::axisAngle({0, 0, 1}, d.dip * k * lin);
	if (d.slide) pos = pos + rotate(p.q, *d.slide * (lin * k));
	if (d.squash) { const double v = 1 - .12 * k * puls; (d.squash == 'x' ? sc.x : d.squash == 'y' ? sc.y : sc.z) = v; }
	static const char* const HUM[] = {"board", "chip", "coil", "plug", "wires", "pipe", "comb"}; if (!d.wire && !d.slide) for (const char* h : HUM) if (d.kind == h) { sc = sc * (1 + .025 * k * (.5 + .5 * std::sin(raw * 9))); break; }
}

/* ---------- lupa ---------- */
bool Bench::Impl::look(const std::string& id0) {
	const Prt* p = prt(id0); if (p && p->wire) p = prt(p->d->wire->of);
	if (p && p->fix) p = prt(p->d->of);
	if (!p || !p->inner || (p->d->does.empty() && p->d->kind.empty())) return false;
	std::string id = p->d->id; if (tool != "lens") { if (pr.job.empty()) wrongTool(); return false; }
	// Podejrzana część bywa schowana pod innymi
	if (pr.job.empty() && !pr.sus.empty() && id != pr.sus && !fault(id)) { std::set<std::string> a; above(pr.sus, a); if (a.count(id)) id = pr.sus; }
	const auto tell = [&](const Json* f) { if (ev.info) ev.info(id, f ? (*f)["k"].str() : std::string()); }; const Json* f = fault(id); if (!pr.job.empty()) { tell(id == pr.job ? f : nullptr); return true; }
	sound("pick"); if (!f) { focusId = def.part(id)->kind.empty() ? "" : id; flash(id, 1, .7); tell(nullptr); return true; }
	pr.known.push_back(id); pr.job = id; pr.step = 0; pr.sus.clear(); focusId = id; sound("bell", 520); save(); tell(f); refresh(); return true;
}
void Bench::Impl::stepDone(double q, bool scored) { help = 0; if (scored) pr.q.push_back(clamp(q, .5, 1)); ++pr.step; if (gest) { dying = std::move(gest); } panel.reset(); loop("", 0); flash(pr.job, 1, .5); save(); refresh(); }
void Bench::Impl::jobDone() {
	const std::string id = pr.job; pr.fixed.push_back(id); pr.job.clear(); pr.step = 0; pr.sus.clear(); fx("glint", prt(id)->focus + Vec3{0, 0, .2}, 12); sound("part", static_cast<double>(pr.fixed.size()) * 2); flash(id, 1, .7); save(); after(.55, [this] { if (pr.job.empty()) { focusId.clear(); changed(); } });
}
double Bench::Impl::repairScore() const { double a = 0; for (const double v : pr.q) a += v; return clamp((pr.q.empty() ? 1 : a / static_cast<double>(pr.q.size())) - .04 * pr.wrong, .6, 1); }

/* ---------- tacka ---------- */
void Bench::Impl::makeTray() {
	trayL.clear(); const Task* t = nullptr; for (const Task& q : list) if (q.kind == "put") { t = &q; break; } if (!t) return;
	if (!t->main) { for (const Task& q : list) if (q.kind == "put") trayL.push_back({q.id, q.id, partName(q.id), 1, true}); return; }
	const int64_t seed = static_cast<int64_t>(inst["seed"].num()) + static_cast<int64_t>(t->id.size()); struct O { TrayItem i; int64_t k; }; std::vector<O> o; static const char* const KEY[3] = {"a", "b", "c"}; static const double S[3] = {1, .74, 1.27};
	for (int i = 0; i < (inst["tutorial"].truthy() ? 2 : 3); ++i) o.push_back({{t->id + KEY[i], t->id, "", S[i], i == 0}, seed * (i + 3) * 7 % 11});
	std::stable_sort(o.begin(), o.end(), [](const O& a, const O& b) { return a.k < b.k; }); for (size_t i = 0; i < o.size(); ++i) { o[i].i.label = std::string(1, static_cast<char>('A' + i)); trayL.push_back(o[i].i); }
}
bool Bench::Impl::dropTray(const std::string& key) {
	if (busy || tr.run) return false;
	TrayItem e; for (const TrayItem& t : trayL) if (t.key == key) e = t;
	const Task* t = e.key.empty() ? nullptr : task(e.id, "put"); if (!t) return false;
	if (!e.good) { ++pr.wrong; sound("no"); save(); return false; }
	Prt& p = *prt(e.id); p.out = false; p.land = 0; heal(p, true); if (t->main) { stepDone(0, false); return true; }
	dropText(pr.out, e.id); save(); refresh(); return true;
}

/* ---------- gest naprawy ---------- */
GestEnv Bench::Impl::env(const Task& t) {
	GestEnv e; const std::string id = t.id; e.size = pj.size; e.top = pj.top; e.bottom = pj.bottom; e.U = scale(); e.lv = lv.polish + (lv.vise ? 1 : 0); e.rep = lv.repair; e.rng = &rng;
	e.center = [this, id] { return scr(id); }; e.radius = [this, id] { return radius(id); }; e.sound = [this](const char* n, double v) { sound(n, v); }; e.fx = [this, id](const char* k, int n) { fx(k, prt(id)->focus + Vec3{0, 0, .1}, n); };
	e.done = [this](double q) { if (gestDone < 0) { gestDone = 0; gestQ = q; } }; e.heal = [this, id] { heal(*prt(id), false); }; e.bend = [this, id](double k) { Prt& p = *prt(id); p.bend = std::min(p.bend, k); }; e.turn = [this, id](double a) { prt(id)->turn += a; };
	e.joints = [this, id] {
		const Prt& p = *prt(id); std::vector<Vec3> l = p.d->joints; if (l.size() < 2) { const double r = sizeOf(*p.d); l = {{-.7 * r, -.3 * r, .1}, {-.25 * r, .25 * r, .1}, {.2 * r, -.2 * r, .1}, {.65 * r, .35 * r, .1}}; }
		std::vector<Vec2> q; Vec2 c; for (const Vec3 v : l) { q.push_back(pj.toScreen ? pj.toScreen(p.home + rotate(p.q, v)) : Vec2{v.x * 300, v.y * -300}); c = c + q.back(); } const double n = static_cast<double>(q.size()); c = {c.x / n, c.y / n};
		double ext = 0; for (const Vec2 b : q) ext = std::max(ext, length(b - c)); const double k = std::max(1., 87 * scale() / std::max(9., ext)); for (Vec2& b : q) b = {c.x + (b.x - c.x) * k, c.y + (b.y - c.y) * k}; return q;
	};
	const auto wires = [this, id] { std::vector<const Prt*> o; for (const Prt& p : parts) if (p.wire && p.d->wire->of == id) o.push_back(&p); return o; };
	e.wires = [this, wires] { std::vector<GestWire> o; for (const Prt* p : wires()) o.push_back({p->d->wire->color, pj.toScreen ? pj.toScreen(p->home) : Vec2{}, pj.toScreen ? pj.toScreen(p->d->wire->b) : Vec2{}}); return o; };
	e.showWire = [this, wires](int i) { const std::vector<const Prt*> l = wires(); if (i >= 0 && i < static_cast<int>(l.size())) prt(l[static_cast<size_t>(i)]->d->id)->hidden = false; };
	return e;
}
void Bench::Impl::arm() { // gest pojawia się dopiero z właściwym narzędziem w dłoni
	const Task* t = nullptr; for (const Task& q : list) if (q.kind == "gest") { t = &q; break; }
	if (!t || busy || (!t->tool.empty() && t->tool != tool)) { if (gest && gestDone < 0) { gest->cancel(); dying = std::move(gest); if (Prt* p = prt(gestId)) { const Json* f = fault(gestId); if (f && (*f)["k"].str() != "worn") p->turn = 0; } } panel.reset(); loop("", 0); return; }
	if ((gest && gestId == t->id && gest->kind == t->gest) || (panel && panel->kind == t->gest)) return;
	gestDone = -1; gestId = t->id; prt(t->id)->turn = 0; if (t->gest == "code" || t->gest == "key") { panel = std::make_unique<Panel>(); panel->kind = t->gest; panelEnd = false; if (t->gest == "code") circ.make(rng, std::max(0, lv.polish)); else lock.make(rng); panelShow(); return; }
	gest = makeGesture(t->gest, env(*t)); if (gest) gest->id = t->id; else gestDone = 0, gestQ = 1; // nieznany gest nie może zatrzymać gry
}
void Bench::Impl::gestTick(double dt) {
	if (gestDone >= 0) { if ((gestDone += dt) > .12) { gestDone = -1; stepDone(gestQ, true); } return; }
	if (panel && panel->kind == "key" && lock.peek > 0 && (lock.peek -= dt) <= 0) panelShow();
	if (panel) { if (panelEnd && (panelT -= dt) <= 0) { const double q = panel->kind == "key" ? lock.score() : 1; heal(*prt(gestId), false); stepDone(q, true); } return; }
	if (gest && !tr.run) gest->tick(dt);
}
void Bench::Impl::panelShow() { if (panel) panel->data = panel->kind == "code" ? circ.json() : lock.json(); changed(); }
void Bench::Impl::panelIn(const Json& j) {
	if (!panel || panelEnd) return;
	if (panel->kind == "code") {
		const int i = j.isNumber() ? j.integer() : j["tile"].isNumber() ? j["tile"].integer() : -1; if (i < 0 || i > 15 || circ.fixed[i]) return;
		const auto cnt = [](uint32_t v) { int n = 0; for (; v; v &= v - 1) ++n; return n; }; const int a = cnt(circ.live()); circ.turn(i); const int b = cnt(circ.live()); sound("tap"); if (b > a) sound("bell", 440 + b * 70); if (circ.solved()) { panelEnd = true; panelT = .75; sound("stage"); }
	} else if (j["peek"].truthy()) { sound("pick"); lock.peek = 2.3 + .7 * (lv.polish + (lv.vise ? 1 : 0)); }
	else if (j["turn"].truthy()) { lock.peek = 0; const bool clean = lock.turn(); if (lock.solved()) { panelEnd = true; panelT = .75; sound("unlock"); } else sound(clean ? "fail" : "no"); }
	else if (j["tooth"].isNumber()) { if (lock.peek > 0) return; if (lock.file(j["tooth"].integer())) sound("file", lock.cut[j["tooth"].integer()] / 6.); else sound("no"); }
	panelShow();
}
} // namespace dz

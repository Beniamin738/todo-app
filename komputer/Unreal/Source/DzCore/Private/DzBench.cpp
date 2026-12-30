// Stół: etapy pracy, rozbieranie i składanie, blat i praca na powierzchni kawałka trzymanego w ręku.
#include "DzBenchImpl.h"

namespace dz {
namespace stol {
const char* const HANDS[] = {"screw", "wrench", "pliers", "hammer"};
const char* const OUTSIDE[] = {"wash", "strip", "rust", "bath", "paint"};
const char* const INSIDE[] = {"lens", "screw", "wrench", "pliers", "hammer", "oil", "lut", "air", "magnet", "crank", "meter", "link", "file"};
struct Lvl { double size, power; }; constexpr Lvl LEVELS[4] = {{1, 1}, {1.28, 1.35}, {1.55, 1.8}, {1.9, 2.5}};
Lvl level(int l) { return LEVELS[std::max(0, std::min(3, l))]; }
double comp(Vec3 v, int k) { return k == 0 ? v.x : k == 1 ? v.y : v.z; }
Vec3 unit(int k, double v = 1) { return {k == 0 ? v : 0, k == 1 ? v : 0, k == 2 ? v : 0}; }
const std::string& opOf(const std::string& t) { static const std::string rust = "rust", none; if (t == "bath") return rust; return t == "wash" || t == "strip" || t == "rust" || t == "paint" ? t : none; }
int channel(const std::string& op) { return op == "wash" ? 0 : op == "rust" ? 1 : op == "strip" ? 2 : 3; }
const char* toolWord(const std::string& t) {
	static const char* const N[][2] = {{"wash", "gąbka"}, {"strip", "piaskarka"}, {"rust", "kwas"}, {"bath", "wanna"}, {"paint", "pistolet"}, {"lens", "lupa"}, {"screw", "wkrętak"}, {"wrench", "klucz"}, {"pliers", "szczypce"}, {"hammer", "młotek"}, {"oil", "oliwiarka"}, {"lut", "lutownica"}, {"air", "gruszka"}, {"magnet", "magnes"}, {"crank", "korbka"}, {"meter", "miernik"}, {"link", "złącze"}, {"file", "pilnik"}};
	for (const auto& n : N) if (t == n[0]) return n[1];
	return "";
}
Vec3 vabs(Vec3 v) { return {std::fabs(v.x), std::fabs(v.y), std::fabs(v.z)}; }
// Rozmiar pudełka po obrocie
Vec3 boxed(Quat q, Vec3 s) { return vabs(rotate(q, {s.x, 0, 0})) + vabs(rotate(q, {0, s.y, 0})) + vabs(rotate(q, {0, 0, s.z})); }
Json textsJson(const std::vector<std::string>& l) { Json a = Json::array(); for (const std::string& t : l) a.push(t); return a; }
Json numsJson(const std::vector<double>& l) { Json a = Json::array(); for (const double t : l) a.push(t); return a; }
std::vector<std::string> readTexts(const Json& a) { std::vector<std::string> o; for (const Json& t : a.items()) if (t.isString()) o.push_back(t.str()); return o; }
std::vector<double> readNums(const Json& a) { std::vector<double> o; for (const Json& t : a.items()) if (t.isNumber()) o.push_back(t.num()); return o; }
} // namespace stol
using namespace stol;

Quat quatBetween(Vec3 a, Vec3 b) {
	a = normalize(a); b = normalize(b); const double r = dot(a, b) + 1; Quat q;
	if (r < 1e-9) q = std::fabs(a.x) > std::fabs(a.z) ? Quat{-a.y, a.x, 0, 0} : Quat{0, -a.z, a.y, 0}; else { const Vec3 c = cross(a, b); q = {c.x, c.y, c.z, r}; }
	const double l = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w); return {q.x / l, q.y / l, q.z / l, q.w / l};
}

/* ---------- budowa ---------- */
Bench::Impl::Impl(const GameData& D, const ItemDef& d, const SurfaceData& sf, Json& js, BenchLevels l, uint64_t seed, BenchEvents e, Projector p) : data(D), def(d), surf(sf), inst(js), lv(l), rng(seed), pj(std::move(p)) {
	const auto pieceIx = [&](const std::string& id) { for (size_t i = 0; i < def.pieces.size(); ++i) if (hasText(def.pieces[i].ids, id)) return static_cast<int>(i); return -1; }; int baseIx = 0; for (size_t i = 0; i < def.pieces.size(); ++i) if (def.pieces[i].base) baseIx = static_cast<int>(i);
	pcs.resize(def.pieces.size()); for (size_t i = 0; i < pcs.size(); ++i) pcs[i].d = &def.pieces[i];
	parts.resize(def.parts.size());
	for (size_t i = 0; i < parts.size(); ++i) {
		Prt& q = parts[i]; const PartDef& x = def.parts[i]; q.d = &x; byId[x.id] = static_cast<int>(i); q.fix = !x.fix.empty(); q.wire = x.wire.has_value(); const PartDef* of = q.fix ? def.part(x.of) : nullptr; q.inner = x.in || (of && of->in); q.home = x.at; q.q = q.fix ? quatBetween({0, 1, 0}, x.dir) : x.q;
		const int k = pieceIx(q.fix ? x.of : x.id); q.piece = q.inner || k < 0 ? baseIx : k; Vec3 o{0, 0, .04}; if (q.fix) o = {0, .03 * x.s, 0}; else if (!x.discs.empty()) { double m = -99; for (const Disc& c : x.discs) m = std::max(m, c.l); o = {0, 0, (m + .5) * .09}; }
		q.focus = q.home + rotate(q.q, o); if (!q.fix && !q.inner && k >= 0 && x.kind.empty()) q.focus = pcs[static_cast<size_t>(k)].d->ids.size() == 1 ? pcs[static_cast<size_t>(k)].d->center : q.home;
		if (q.inner || q.fix || x.ghost || k < 0) continue;
		const auto sp = surf.parts.find(x.id); if (sp == surf.parts.end() || sp->second.empty()) continue;
		Skin sk; sk.part = x.id; sk.pts = &sp->second; Vec3 a{1e9, 1e9, 1e9}, b{-1e9, -1e9, -1e9}; for (const SurfPoint& t : *sk.pts) { a = {std::min(a.x, double(t.x)), std::min(a.y, double(t.y)), std::min(a.z, double(t.z))}; b = {std::max(b.x, double(t.x)), std::max(b.y, double(t.y)), std::max(b.z, double(t.z))}; }
		sk.m.init(a, b); classify(sk.m, *sk.pts, surf.mats, sk.cls); for (const SurfPoint& t : *sk.pts) if (t.mat < surf.mats.size() && surf.mats[t.mat] == "paint") { sk.paint = true; break; }
		if (pcs[static_cast<size_t>(k)].d->ids.size() == 1) q.focus = q.home + rotate(q.q, (a + b) * .5);
		q.mask = static_cast<int>(skins.size()); pcs[static_cast<size_t>(k)].skins.push_back(q.mask); skins.push_back(std::move(sk));
	}
	for (const std::string& id : def.order) if (const PartDef* x = def.part(id)) order.push_back(x);
	layTable(); want = view = def.view; at = inst["at"].integer(); enter(); ev = std::move(e); after(0, [this] { if (ev.stage) ev.stage(s); changed(); if (over && ev.done) ev.done(); });
}
Vec3 Bench::Impl::inPiece(const Pc& p, const PartDef& d) const { const auto o = p.d->offset.find(d.id); return d.at - p.d->center + (o == p.d->offset.end() ? Vec3{} : o->second); }

// Jak część leży na blacie: na największej ściance, zewnętrzną stroną do góry. Potem wszystkie po bokach przedmiotu, w rzędach.
void Bench::Impl::layTable() {
	struct Slot { Pc* p; Vec3 b; }; std::vector<Slot> L;
	for (Pc& p : pcs) {
		const PieceDef& d = *p.d; int k[3] = {0, 1, 2}; std::stable_sort(k, k + 3, [&](int a, int b) { return comp(d.size, a) < comp(d.size, b); }); const bool flat = !d.base && comp(d.size, k[0]) < comp(d.size, k[2]) * .72; Vec3 a = flat ? unit(k[0]) : Vec3{0, 1, 0}; if (flat && dot(d.dir, a) < -.2) a = a * -1;
		const Quat q = quatBetween(a, {0, 1, 0}); const Vec3 u = rotate(q, std::fabs(a.y) > .5 ? Vec3{0, 0, -1} : Vec3{0, 1, 0}); const int c = d.id.empty() ? 0 : static_cast<uint8_t>(d.id[0]);
		const double yaw = d.base ? def.open.x + .12 : (u.z > .3 ? PI : 0) + (((c * 7 + static_cast<int>(d.id.size()) * 13) % 11) / 11. - .5) * .7; p.face = a; p.rest = Quat::axisAngle({0, 1, 0}, yaw) * q; const Vec3 b = boxed(p.rest, d.size);
		p.spot = {{0, comp(d.size, flat ? k[0] : 1) / 2, 0}, p.rest, {1, 1, 1}}; if (!d.base) L.push_back({&p, b});
	}
	const Vec3 bs = base().d->size; const double x0 = std::min(4., std::hypot(bs.x, bs.z) / 2) + .35, XM = 7.5, Z0 = -3.2, Z1 = 4.2, G = .18; std::stable_sort(L.begin(), L.end(), [](const Slot& a, const Slot& b) { return a.b.x > b.b.x; });
	for (double k = 1;; k *= .93) {
		struct Side { double x, z, w; } S[2] = {{x0, Z0, 0}, {x0, Z0, 0}}; bool ok = true;
		for (Slot& t : L) {
			const double w = t.b.x * k + G, h = t.b.z * k + G; bool put = false; const int first = S[0].x + S[0].z * .01 <= S[1].x + S[1].z * .01 ? 0 : 1;
			for (int n = 0; n < 2 && !put; ++n) {
				const int i = n ? 1 - first : first; Side c = S[i]; if (c.z + h > Z1 && c.z > Z0) { c.x += c.w; c.z = Z0; c.w = 0; }
				if (c.z + h > Z1 || c.x + std::max(c.w, w) > XM) continue;
				c.w = std::max(c.w, w); t.p->spot.pos = {(i ? -1 : 1) * (c.x + w / 2), t.p->spot.pos.y, c.z + h / 2}; c.z += h; S[i] = c; put = true;
			}
			ok = ok && put;
		}
		if (ok || k < .15) { for (Slot& t : L) { t.p->spot.scale = {k, k, k}; t.p->spot.pos.y *= k; } break; }
	}
}

/* ---------- zapis ---------- */
void Bench::Impl::store() {
	if (s.empty() || over) return;
	Json j = Json::object(); j.set("s", s);
	if (s == "repair") {
		j.set("out", textsJson(pr.out)); j.set("known", textsJson(pr.known)); j.set("fixed", textsJson(pr.fixed)); j.set("ok", textsJson(pr.ok)); j.set("sus", pr.sus.empty() ? Json() : Json(pr.sus)); j.set("job", pr.job.empty() ? Json() : Json(pr.job)); j.set("step", pr.step); j.set("q", numsJson(pr.q)); j.set("wrong", pr.wrong);
	} else if (s == "parts") {
		Json ok = Json::object(), q = Json::object(); for (const auto& [id, ops] : pr.done) { Json o = Json::object(); for (const std::string& x : ops) o.set(x, 1); ok.set(id, std::move(o)); }
		for (const auto& [k, v] : pr.part) q.set(k, v);
		j.set("ok", std::move(ok)); j.set("q", std::move(q)); j.set("sc", numsJson(pr.sc)); if (pr.bath) { Json b = Json::object(); b.set("sub", pr.bSub); b.set("p", pr.bP); b.set("sc", pr.bSc); j.set("bath", std::move(b)); }
	} else if (s == "sharp") { j.set("a", pr.a); j.set("b", pr.b); j.set("sc", pr.sharpSc); } else { j.set("out", textsJson(pr.out)); j.set("got", textsJson(pr.got)); j.set("off", textsJson(pr.off)); j.set("on", textsJson(pr.on)); }
	inst.set("prog", std::move(j));
}
void Bench::Impl::restore() {
	pr = {}; const Json& j = inst["prog"]; if (j["s"].str() != s) return;
	const auto known = [&](std::vector<std::string> l) { l.erase(std::remove_if(l.begin(), l.end(), [&](const std::string& t) { return !byId.count(t); }), l.end()); return l; };
	pr.out = known(readTexts(j["out"])); pr.got = known(readTexts(j["got"])); pr.off = readTexts(j["off"]); pr.on = readTexts(j["on"]); pr.known = readTexts(j["known"]); pr.fixed = readTexts(j["fixed"]); pr.wrong = j["wrong"].integer();
	if (s == "repair") { pr.ok = readTexts(j["ok"]); pr.sus = byId.count(j["sus"].str()) ? j["sus"].str() : ""; pr.job = byId.count(j["job"].str()) ? j["job"].str() : ""; pr.step = j["step"].integer(); pr.q = readNums(j["q"]); }
	if (s == "parts") { for (const auto& [id, o] : j["ok"].members()) for (const auto& [op, v] : o.members()) if (v.truthy()) pr.done[id].insert(op); for (const auto& [k, v] : j["q"].members()) pr.part[k] = v; pr.sc = readNums(j["sc"]); const Json& b = j["bath"]; if (b.isObject()) { pr.bath = true; pr.bSub = b["sub"].num(); pr.bP = b["p"].num(); pr.bSc = b["sc"].num(1); } }
	if (s == "sharp") { pr.a = j["a"].num(); pr.b = j["b"].num(); pr.sharpSc = j["sc"].num(1); }
}
void Bench::Impl::save() { store(); if (ev.saved) ev.saved(); }
void Bench::Impl::wrongTool() { sound("no"); if (ev.wrong) ev.wrong(); }
void Bench::Impl::loop(const std::string& n, double v) { if (loopName != n) { if (!loopName.empty()) sound(loopName, 0); loopName = n; } if (!n.empty()) sound(n, v); }
void Bench::Impl::flash(const std::string& id, int kind, double t) { if (Prt* p = prt(id)) { p->flash = t; p->flashKind = kind; } }

/* ---------- etapy ---------- */
// Co widać na powierzchniach przed bieżącym etapem i po nim
void Bench::Impl::masks() {
	const Json& st0 = inst["stages"]; int ip = 1; for (size_t i = 0; i < st0.size(); ++i) if (st0[i].str() == "parts") ip = static_cast<int>(i);
	const bool raw = at <= ip, pat = inst["finish"].str() == "patyna", strip = inst["strip"].truthy(), rust = inst["rust"].truthy(); const Json& pre = inst["pre"]; const double sd = std::fmod(inst["seed"].num(), 97), thr = pat ? .57 : rust ? inst["rust"].str() == "bath" ? .22 : .34 : 0;
	const std::string key = std::to_string(raw) + (pat ? "p" : "") + (strip ? "s" : "") + (inst["chip"].truthy() ? "c" : "") + inst["rust"].str() + pre.dump(); if (key == maskKey) return; // te same powierzchnie co w poprzednim etapie
	maskKey = key; const bool same = pat && patina, spots = !same && (pat || (raw && rust)); patina = pat; // patyny nikt nie ściera, więc wzór zostaje
	for (Skin& k : skins) {
		const PartDef& d = *def.part(k.part); k.m.fill(0, raw && !pre["wash"].truthy() ? 255 : 0); fillClass(k.m, k.cls, 2, VOX_PAINT, (raw && strip && !pre["strip"].truthy()) || (pat && inst["chip"].truthy()) ? 255 : 0); fillClass(k.m, k.cls, 3, VOX_PAINT, strip && (!raw || pre["paint"].truthy()) ? 255 : 0);
		if (spots) rustPattern(k.m, k.cls, d.at, sd, thr); else if (!same) k.m.fill(1, 0);
		k.rusty.assign(k.pts->size(), 0); double a = 0, b = 0;
		if (spots && !pat) for (size_t i = 0; i < k.pts->size(); ++i) { const SurfPoint& p = (*k.pts)[i]; if (p.mat >= surf.mats.size() || !rusts(surf.mats[p.mat])) { if (p.exposed) b += double(p.area); continue; } if (p.exposed) b += double(p.area); if (k.m.sample(1, {p.x, p.y, p.z}) > .5) { k.rusty[i] = 1; if (p.exposed) a += double(p.area); } }
		k.rustShare = b > 0 ? a / b : 0; if (!pat && (!raw || pre["rust"].truthy())) k.m.fill(1, 0);
	}
}
void Bench::Impl::enter() {
	const Json& st0 = inst["stages"]; at = inst["at"].integer(); s = at >= 0 && at < static_cast<int>(st0.size()) ? st0[static_cast<size_t>(at)].str() : ""; stationEnd(); gest.reset(); gestDone = -1; panel.reset(); tr = {}; job = {}; waves.clear(); fades.clear(); list.clear(); trayL.clear(); held.clear(); focusId.clear(); workEnd(); autoId.clear(); busy = false; tasksDone = 0; loop("", 0);
	masks(); restore(); int ir = 2; for (size_t i = 0; i < st0.size(); ++i) if (st0[i].str() == "repair") ir = static_cast<int>(i);
	const bool open = s == "open" || s == "parts" || s == "repair" || s == "close";
	for (Prt& p : parts) {
		const std::string& id = p.d->id; p.out = false; p.turn = p.bend = p.dust = p.rust = p.dull = p.broken = p.work = p.workGo = p.wob = 0; p.heal = p.fly = p.land = -1; p.hidden = false;
		if (p.fix && !p.inner) { if (!pcs[static_cast<size_t>(p.piece)].d->base) p.out = s == "open" ? hasText(pr.out, id) : s == "close" ? !hasText(pr.got, id) : s == "parts" || s == "repair"; } else if (p.inner && s == "repair") p.out = hasText(pr.out, id);
	}
	for (Pc& p : pcs) { const std::string& id = p.d->id; const bool tab = p.d->base ? s == "parts" : s == "open" ? hasText(pr.off, id) : s == "close" ? !hasText(pr.on, id) : open; p.st = tab ? PieceState::Table : PieceState::On; }
	if (at <= ir) for (const Json& f : inst["faults"].items()) if (!(s == "repair" && hasText(pr.fixed, f["p"].str()))) spoil(f["p"].str(), f["k"].str());
	if (s.empty()) { over = true; return; }
	if (s == "parts") enterParts(); else if (s == "sharp") { turnTo(def.view); sharpStart(); } else if (s == "repair") {
		if (!pr.job.empty() && !fault(pr.job)) { pr.job.clear(); pr.step = 0; }
		if (!pr.job.empty()) { focusId = pr.job; const std::vector<Step> S = steps(); Prt& p = *prt(pr.job); const bool put = pr.step >= 0 && pr.step < static_cast<int>(S.size()) && S[static_cast<size_t>(pr.step)].g == "put"; if (put) p.out = true; else if (pr.step > 0) heal(p, true); }
		turnTo(def.open); refresh();
	} else refresh(1);
	if (ev.stage) ev.stage(s);
	changed();
}
// Po etapie wychodzą na jaw ślady i policyjny numer
void Bench::Impl::leftStage(const std::string& s0) {
	const int k = s0 == "open" ? 0 : s0 == "parts" ? 1 : s0 == "repair" ? 2 : -1; if (k < 0) return;
	if (inst["clue"].isObject() && inst["clue"]["got"].integer() <= k) { inst.set("clue").set("got", k + 1); after(1.3, [this, k] { if (ev.clue) ev.clue(k + 1); }); }
	if (k == 0 && inst["hot"].truthy()) after(1.3, [this] { if (ev.toast) ev.toast(data.gra["HOT"].str()); });
}
void Bench::Impl::next(double score, bool scored) {
	if (busy || s.empty()) return;
	busy = true; if (scored) { Json& a = inst.set("scores"); a.push(score); }
	loop("", 0); gest.reset(); gestDone = -1; panel.reset(); focusId.clear(); waves.clear(); list.clear(); trayL.clear(); workEnd(); leftStage(s); sound("stage"); for (int i = 0; i < 6; ++i) fx("glint", def.center + Vec3{(rng() - .5) * def.radius, (rng() - .5) * def.radius, def.radius * .5}, 3);
	inst.set("at", ++at); inst.set("prog", Json()); if (ev.saved) ev.saved(); changed();
	const bool end = at >= static_cast<int>(inst["stages"].size()); after(end ? .5 : 1, [this, end] { if (end) finish(); else enter(); });
}
void Bench::Impl::finish() { stationEnd(); s.clear(); turnTo(def.view); masks(); for (Prt& p : parts) p.out = false; for (Pc& p : pcs) p.st = PieceState::On; sound("bell", 700); shine = 0; after(1.1, [this] { shine = -1; busy = false; over = true; enter(); if (ev.done) ev.done(); }); }
double Bench::Impl::speed() const { static const double V[4] = {1, .72, .48, .28}; return V[std::max(0, std::min(3, lv.repair))] * (lv.vise ? .8 : 1); }

/* ---------- co można teraz zrobić ---------- */
Task Bench::Impl::fixTask(const std::string& id, bool back) const {
	const PartDef& d = *def.part(id); Task t; t.id = id; t.kind = back ? "fix" : "unfix"; t.dir = d.dir; t.tool = d.fix == "screw" ? "screw" : d.fix == "nut" ? "wrench" : back ? "hammer" : "pliers"; return t;
}
std::vector<Task> Bench::Impl::outTasks() {
	std::vector<Task> o; const auto on = [&](const std::string& id) { const Pc* p = pc(id); return p && p->st == PieceState::On; }; const auto piece = [](const Pc& p, const char* k) { Task t; t.id = p.d->id; t.kind = k; t.dir = p.d->dir; return t; };
	if (s == "open") for (const Pc& p : pcs) {
		if (p.d->base || p.st != PieceState::On || std::any_of(p.d->after.begin(), p.d->after.end(), on)) continue;
		bool f = false; for (const std::string& i : p.d->fixes) if (!prt(i)->out) { f = true; o.push_back(fixTask(i, false)); }
		if (!f) o.push_back(piece(p, "take"));
	}
	if (s == "close") for (const Pc& p : pcs) {
		if (p.d->base) continue;
		bool ready = true; for (const Pc& x : pcs) if (!x.d->base && hasText(x.d->after, p.d->id)) { if (x.st != PieceState::On) ready = false; for (const std::string& i : x.d->fixes) if (prt(i)->out) ready = false; }
		if (!ready) continue;
		if (p.st != PieceState::On) o.push_back(piece(p, "lay")); else for (const std::string& i : p.d->fixes) if (prt(i)->out) o.push_back(fixTask(i, true));
	}
	return o;
}
const Task* Bench::Impl::task(const std::string& id, const char* k1, const char* k2, const char* k3) const { for (const Task& t : list) if (t.id == id && (t.kind == k1 || t.kind == k2 || t.kind == k3)) return &t; return nullptr; }
Vec2 Bench::Impl::dirView(Vec3 d) const { return {-std::atan2(d.x, d.z), std::atan2(d.y, std::hypot(d.x, d.z))}; }
Quat Bench::Impl::viewQ() const { const Vec2 v = viewKnown ? view : want; return Quat::axisAngle({1, 0, 0}, v.y) * Quat::axisAngle({0, 1, 0}, v.x); }
bool Bench::Impl::sees(Vec3 d) const { return rotate(viewQ(), normalize(d)).z > .5; }
void Bench::Impl::turnTo(Vec2 v, bool ask) { const double cur = viewKnown ? view.x : want.x; want = {v.x + std::round((cur - v.x) / (2 * PI)) * 2 * PI, clamp(v.y, -1.4, 1.4)}; if (ask) asked = true; }
void Bench::Impl::refresh(int how) {
	list = s == "repair" ? jobTasks() : outTasks(); trayL.clear();
	if (s == "repair") {
		if (!pr.job.empty() && list.empty()) jobDone();
		const double n = static_cast<double>(inst["faults"].size()); tasksDone = n > 0 ? (static_cast<double>(pr.fixed.size()) + (pr.job.empty() ? 0 : pr.step / (static_cast<double>(steps().size()) + 1))) / n : 1;
		if (!list.empty()) focusId = list[0].main ? pr.job : list.size() == 1 ? list[0].id : list[0].kind == "put" ? pr.job : "";
		makeTray(); arm(); changed(); return;
	}
	double all = 0, done = 0; for (const Pc& p : pcs) if (!p.d->base) { const bool up = s == "close"; all += 1 + static_cast<double>(p.d->fixes.size()); done += (p.st == PieceState::On) == up; for (const std::string& i : p.d->fixes) done += prt(i)->out != up; }
	tasksDone = all > 0 ? done / all : 1;
	if (list.empty()) { tasksDone = 1; changed(); if (how) after(.3, [this] { next(0, false); }); else next(0, false); return; }
	// Obrót sam z siebie tylko wtedy, gdy z tej strony nie ma już nic do zrobienia. „Pokaż” obraca kolejno do każdego miejsca.
	std::vector<Vec3> fixed, D; for (const Task& t : list) if (length(t.dir) > .1) { D.push_back(normalize(t.dir)); if (t.kind == "fix" || t.kind == "unfix") fixed.push_back(D.back()); }
	Vec3 d; const auto seesIt = [&](Vec3 v) { return sees(v); };
	if (how == 2) { std::vector<Vec3> u2; for (const Vec3 v : D) if (std::none_of(u2.begin(), u2.end(), [&](Vec3 w) { return dot(v, w) > .8; })) u2.push_back(v); if (!u2.empty()) d = u2[static_cast<size_t>(lookN = (lookN + 1) % static_cast<int>(u2.size()))]; }
	else if (how == 1 || std::none_of(D.begin(), D.end(), seesIt)) { const std::vector<Vec3>& F = fixed.empty() ? D : fixed; for (const Vec3 v : F) d = d + v; if (length(d) < .35 && !F.empty()) d = F[0]; }
	if (length(d) > .1) { d = normalize(d); const Vec2 v = dirView(d); const bool up = std::fabs(d.y) > .8; turnTo(up ? Vec2{def.open.x, (d.y < 0 ? -1 : 1) * std::max(.75, std::min(1.05, std::fabs(def.open.y)))} : Vec2{v.x + .18, v.y + .16}); }
	changed();
}
void Bench::Impl::takeOff(Pc& p) { pr.off.push_back(p.d->id); p.st = PieceState::Table; sound("pop"); save(); refresh(); }
void Bench::Impl::putOn(Pc& p) { pr.on.push_back(p.d->id); p.st = PieceState::On; sound("pick"); after(.45, [this] { sound("snap"); }); save(); refresh(); }
void Bench::Impl::wobble(const Pc& p) { sound("no"); for (const std::string& i : p.d->ids) prt(i)->wob = .3; }

/* ---------- wkręty, nakrętki, kołki i wyciąganie ---------- */
void Bench::Impl::workEnd() { if (Prt* p = prt(workId)) p->workGo = 0; workId.clear(); workP = 0; hits = 0; workHit = 0; if (loopName == "screw" || loopName == "power") loop("", 0); }
void Bench::Impl::outPart(const std::string& id) { Prt& p = *prt(id); p.out = true; p.fly = 0; p.work = p.workGo = 0; }
void Bench::Impl::fixIn(const std::string& id) { Prt& p = *prt(id); p.out = false; p.work = p.workGo = 0; if (s == "close") pr.got.push_back(id); else dropText(pr.out, id); sound("tight"); save(); refresh(); }
void Bench::Impl::workFinish(const Task& t0) {
	const Task t = t0; workEnd(); autoId.clear(); chainT = 0;
	if (t.kind == "fix") return fixIn(t.id);
	outPart(t.id); sound("pop"); if (t.kind == "pull") fx("dust", prt(t.id)->focus, 8);
	if (t.main) { heal(*prt(t.id), true); stepDone(0, false); return; }
	pr.out.push_back(t.id); save(); refresh();
}
void Bench::Impl::hammerHit(const Task& t) {
	if (workId != t.id) { workEnd(); workId = t.id; }
	workIdle = 0; hits += lv.repair >= 2 ? 2 : 1; workHit = 0; sound("hammer"); fx("spark", prt(t.id)->focus, 5); prt(t.id)->work = prt(t.id)->workGo = std::min(.99, hits / 3.); if (hits >= 3) workFinish(t);
}
bool Bench::Impl::work(const std::string& id, double dt, double effort) {
	if (busy || tr.run || s.empty() || s == "parts" || s == "sharp") return false;
	const Task* t = task(id, "unfix", "fix", "pull"); effort = clamp(effort, 0, 1); dt = clamp(dt, 0, .1);
	// Zestaw mechanika: sam przechodzi na następny wkręt, gdy trzymasz dalej
	if (!t && lv.repair >= 3 && chainT < .5 && !workId.empty()) t = task(workId, "unfix", "fix");
	if (!t && lv.repair >= 3 && chainT < .2) { const Prt* me = prt(id); double bd = 1e9; for (const Task& q : list) if ((q.kind == "unfix" || q.kind == "fix") && q.tool == tool && me) { const double d = length(prt(q.id)->focus - me->focus); if (d < bd) { bd = d; t = &q; } } }
	if (!t) return false;
	if (tool != t->tool) { if (wrongId != t->id) { wrongId = t->id; wrongTool(); } workIdle = 0; return false; }
	wrongId.clear(); if (workId != t->id) { workEnd(); workId = t->id; }
	workIdle = 0; chainT = 0; Prt& p = *prt(t->id); const std::string& f = p.d->fix; const double w = speed();
	if (f == "peg" && t->kind == "fix") { workHit += dt * effort; if (workHit >= .38) { const std::string d = t->id; hammerHit(*t); return !task(d, "fix"); } return false; }
	if (f == "screw") { loop(lv.repair >= 2 ? "power" : "screw", .6 * effort); workP += dt * effort / (w * .95); }
	else if (f == "nut") { const double q = workP; workP += dt * effort / (1.05 * std::sqrt(w)); if (std::floor(q * 4) < std::floor(workP * 4)) sound("tick", .3); }
	else workP += dt * effort / (f == "peg" ? .3 : .38);
	p.work = p.workGo = std::min(.999, workP); if (workP < 1) return false;
	workFinish(*t); return true;
}
void Bench::Impl::workTick(double dt) {
	workIdle += dt; chainT += dt; if (workIdle > .25) wrongId.clear();
	if (!autoId.empty() && !busy) { if (const Task* t = task(autoId, "unfix", "pull")) { workIdle = 0; workId = autoId; workP += dt / .36; Prt& p = *prt(autoId); p.work = p.workGo = std::min(.999, workP); if (workP >= 1) workFinish(*t); } else autoId.clear(); }
	if (workIdle > (hits ? 1.2 : .15) && !workId.empty()) workEnd();
	for (Prt& p : parts) if (p.workGo == 0 && p.work > 0) { p.work = decay(p.work, 14, dt); if (p.work < .01) p.work = 0; }
}
bool Bench::Impl::click(const std::string& id0) {
	if (busy || tr.run || s.empty() || s == "sharp") return false;
	const Prt* p = prt(id0); if (p && p->wire && p->d->wire) p = prt(p->d->wire->of);
	if (s == "parts") {
		if (stOn && st.b > 0) return false;
		if (!p) { if (held.empty()) return false; lower(); return true; }
		Pc& q = pcs[static_cast<size_t>(p->piece)]; if (q.d->id == held) return false;
		hold(q); return true;
	}
	if (!p) return false;
	const std::string id = p->d->id; if (const Task* t = task(id, "unfix", "fix", "pull")) {
		if (tool != t->tool) { if (tool == "lens" && s == "repair") return look(id); wrongTool(); return false; }
		if (t->tool == "hammer") hammerHit(*t); else if (t->kind == "pull" || p->d->fix == "peg") { if (autoId != id) { workEnd(); autoId = id; sound("tap"); } }
		return true;
	}
	if (s == "repair") return look(p->fix ? p->d->of : id);
	if (p->inner) return false;
	Pc& q = pcs[static_cast<size_t>(p->piece)]; if (q.d->base) return false;
	if (s == "open" && q.st == PieceState::On) { if (task(q.d->id, "take")) { takeOff(q); return true; } wobble(q); for (const std::string& i : q.d->fixes) if (!prt(i)->out && tool != "screw" && tool != "wrench" && tool != "pliers") { if (ev.wrong) ev.wrong(); break; } return false; }
	if (s == "close" && q.st == PieceState::Table) { if (task(q.d->id, "lay")) { putOn(q); return true; } wobble(q); }
	return false;
}

/* ---------- celowanie ---------- */
Vec2 Bench::Impl::scr(const std::string& id) const { const Prt* p = prt(id); return p && pj.toScreen ? pj.toScreen(p->focus) : Vec2{pj.size.x / 2, pj.size.y / 2}; }
double Bench::Impl::sizeOf(const PartDef& d) const { double m = 0; for (const Disc& c : d.discs) m = std::max(m, c.r); return m > 0 ? m : d.R; }
double Bench::Impl::radius(const std::string& id) const { const double U = scale(), r = pj.radius ? pj.radius(id) : 0; return clamp(r > 0 ? r : 60 * U, 48 * U, 190 * U); }
const Task* Bench::Impl::nearTask(Vec2 c, double r, bool fixes, const std::string& hit) const {
	const Task* b = nullptr; for (const Task& t : list) { if (((t.kind == "unfix" || t.kind == "fix") != fixes) || (!fixes && t.kind != "pull" && t.kind != "gest")) continue; if (t.id != hit && viewKnown && rotate(viewQ(), normalize(t.dir)).z < .05) continue; const double d = t.id == hit ? 0 : length(scr(t.id) - c); if (d < r) { r = d; b = &t; } } return b;
}
std::string Bench::Impl::target(Vec2 c, const std::string& hit) const {
	const double U = scale(); if (s == "parts" || s.empty()) return hit;
	const Prt* h = prt(hit); if (s == "open" || s == "close") {
		bool freed = false; if (h && !h->fix) freed = task(pcs[static_cast<size_t>(h->piece)].d->id, "take", "lay") != nullptr;
		const Task* t = nearTask(c, (freed ? 14 : 32) * U, true, hit); return t && !(freed && t->tool != tool) ? t->id : hit;
	}
	if (s != "repair") return hit;
	if (pr.job.empty()) { if (!pr.sus.empty() && length(scr(pr.sus) - c) < std::max(34 * U, radius(pr.sus) * .9)) return pr.sus; }
	else { if (const Task* t = nearTask(c, 32 * U, true, hit)) return t->id; if (task(hit, "pull")) return hit; if (const Task* t = nearTask(c, 50 * U, false, hit)) return t->id; }
	if (h && h->wire && h->d->wire) return h->d->wire->of;
	if (h && h->fix) return h->d->of;
	if (h && h->inner && !h->d->does.empty()) return hit;
	double bd = 40 * U; std::string b = hit; for (const PartDef* p : order) { if (prt(p->id)->out) continue; const double d = length(scr(p->id) - c); if (d < bd) { bd = d; b = p->id; } } return b;
}

/* ---------- praca nad kawałkami ---------- */
std::vector<std::string> Bench::Impl::needs(const Pc& p) const {
	const Json& pre = inst["pre"]; std::vector<std::string> o; const bool lak = inst["strip"].truthy() && p.d->paint; if (!pre["wash"].truthy()) o.push_back("wash");
	if (lak && !pre["strip"].truthy()) o.push_back("strip");
	if (p.rust && inst["rust"].truthy()) o.push_back("rust");
	if (lak && !pre["paint"].truthy()) o.push_back("paint");
	return o;
}
std::vector<std::string> Bench::Impl::todo(const Pc& p) const { std::vector<std::string> o; const auto d = pr.done.find(p.d->id); for (const std::string& x : p.ops) if (d == pr.done.end() || !d->second.count(x)) o.push_back(x); return o; }
void Bench::Impl::tally() { double a = 0, b = 0; for (const Pc& p : pcs) { b += static_cast<double>(p.ops.size()); a += static_cast<double>(p.ops.size() - todo(p).size()); } tasksDone = b > 0 ? a / b : 1; }
bool Bench::Impl::allDone() const { if (s != "parts") return false; for (const Pc& p : pcs) if (!todo(p).empty()) return false; return true; }
bool Bench::Impl::offers(const std::string& t) const { const std::string& op = opOf(t); for (const Pc& p : pcs) if (hasText(p.ops, op) && (op != "rust" || (t == "bath") == (p.d->id == deep))) return true; return false; }
const char* Bench::Impl::can(const Pc& p, const std::string& t) const {
	const std::string& op = opOf(t); if (op.empty() || !hasText(p.ops, op)) return "no";
	const std::vector<std::string> left = todo(p); if (!hasText(left, op)) return "done";
	if (op != "wash" && hasText(left, "wash")) return "wait";
	if (op == "paint" && hasText(left, "strip")) return "wait";
	if (op == "rust" && (t == "bath") != (p.d->id == deep)) return "no";
	return "ok";
}
void Bench::Impl::wipe(const Pc& p, const std::string& op) { for (const int i : p.skins) { Skin& k = skins[static_cast<size_t>(i)]; if (op == "paint") fillClass(k.m, k.cls, 3, VOX_PAINT, 255); else k.m.fill(channel(op), 0); } }
void Bench::Impl::enterParts() {
	const bool strip = inst["strip"].truthy(); std::string first; maskKey.clear(); // odtąd maski zmienia gracz
	for (Pc& p : pcs) {
		double sh = 0; for (const int i : p.skins) sh = std::max(sh, skins[static_cast<size_t>(i)].rustShare);
		p.rust = sh > .004; if (!p.rust) for (const int i : p.skins) if (inst["rust"].truthy()) skins[static_cast<size_t>(i)].m.fill(1, 0);
		p.ops = needs(p); if (p.rust && (first.empty() || p.d->id == def.deep)) first = p.d->id;
		const auto d = pr.done.find(p.d->id); if (d != pr.done.end()) for (const std::string& o : d->second) wipe(p, o);
		for (const std::string& o : p.ops) { const auto q = pr.part.find(p.d->id + "/" + o); if (q != pr.part.end()) for (const int i : p.skins) { Skin& k = skins[static_cast<size_t>(i)]; const Json& v = q->second[k.part]; if (v.isString()) k.m.unpackChannel(channel(o), v.str()); } }
	}
	deep = inst["rust"].str() == "bath" ? first : ""; if (strip && inst["brush"].isNull()) inst.set("brush", rng.below(std::max(1, std::min(5, static_cast<int>(data.gra["COLORS"].size() ? data.gra["COLORS"].size() : 5)))));
	tally();
}
void Bench::Impl::hold(Pc& p) {
	if (held == p.d->id) return;
	if (!held.empty()) lower();
	held = p.d->id; p.st = PieceState::Held; sound("pick"); if (p.d->base) turnTo(def.view); else { const Vec3 f = p.face; const Vec2 v = dirView(std::fabs(f.y) > .7 ? Vec3{.35, f.y < 0 ? -.75 : .75, .8} : f); turnTo({v.x + .28, v.y + .18}); }
	hasLast = false; arm2(); changed();
}
void Bench::Impl::lower() { Pc* p = pc(held); if (!p) return; packOp(); stationEnd(); held.clear(); job = {}; waves.clear(); loop("", 0); p->st = PieceState::Table; sound("tap"); save(); changed(); }
double Bench::Impl::workScale() const { const Pc* p = pc(held); return p ? std::max(p->d->r / 1.8, 1 / 3.4) : 1; } // narzędzie trzyma proporcję do kawałka, jak w wersji na telefon
void Bench::Impl::tint(const Pc& p, int c) { Json& o = inst.set("colors"); for (const std::string& i : p.d->ids) o.set(i, c); }
void Bench::Impl::arm2() {
	if (s != "parts") return;
	packOp(); stationEnd(); job = {}; waves.clear(); hasLast = false; Pc* p = pc(held); if (!p || std::string(can(*p, tool)) != "ok") return;
	job.op = opOf(tool); job.ch = channel(job.op); job.inv = job.op == "paint"; if (job.inv && inst["colors"][held].isNull()) tint(*p, inst["brush"].integer());
	if (tool == "bath") { bathStart(); return; }
	scan(); job.on = true; if (job.total <= 0 || job.left <= 0) opDone(0, false);
}
void Bench::Impl::scan() {
	const Pc& p = *pc(held); job.total = job.left = job.stall = 0; std::map<std::pair<int, int>, size_t> ix;
	for (const int i : p.skins) {
		const Skin& k = skins[static_cast<size_t>(i)]; const PartDef& d = *def.part(k.part); job.seg.push_back({i, inPiece(p, d), d.q, job.pts.size(), 0});
		for (size_t n = 0; n < k.pts->size(); ++n) {
			const SurfPoint& q = (*k.pts)[n]; const bool lak = q.mat < surf.mats.size() && surf.mats[q.mat] == "paint"; if (!q.exposed || q.area <= 0 || ((job.op == "strip" || job.op == "paint") && !lak) || (job.op == "rust" && !k.rusty[n])) continue;
			const auto g = ix.try_emplace({i, q.mat}, job.grp.size()); if (g.second) { job.grp.emplace_back(); job.grp.back().skin = i; }
			const double v = k.m.sample(job.ch, {q.x, q.y, q.z}); const bool done = (job.inv ? 1 - v : v) < .3; Grp& G = job.grp[g.first->second]; G.total += double(q.area); if (!done) G.left += double(q.area);
			job.pts.push_back({q.x, q.y, q.z, q.nx, q.ny, q.nz, q.area, static_cast<uint8_t>(done ? 2 : 1), static_cast<uint16_t>(g.first->second)});
		}
		job.seg.back().count = job.pts.size() - job.seg.back().first;
	}
	double t = 0; for (const Grp& g : job.grp) t += g.total;
	for (Grp& g : job.grp) { g.skip = g.total < t * .004; g.done = g.skip || g.left <= 0; if (!g.skip) { job.total += g.total; job.left += g.left; } }
	for (size_t i = 0; i < job.grp.size(); ++i) if (!job.grp[i].done && job.grp[i].left < job.grp[i].total * .28 && job.grp.size() > 1) groupDone(i);
	job.prev = job.left;
}
void Bench::Impl::startFade(int skin, int ch, uint8_t to, std::vector<uint32_t> vox) { if (!vox.empty()) fades.push_back({skin, ch, to, std::move(vox), 0}); }
void Bench::Impl::flushFades(int skin, int ch) { for (size_t i = 0; i < fades.size();) { const Fade& f = fades[i]; if (f.skin != skin || f.ch != ch) { ++i; continue; } Mask& m = skins[static_cast<size_t>(skin)].m; for (const uint32_t v : f.vox) m.rgba[size_t(v) * 4 + static_cast<size_t>(ch)] = f.to; m.dirty = true; fades.erase(fades.begin() + static_cast<std::ptrdiff_t>(i)); } }
// Jeden materiał prawie gotowy: reszta sama znika, żeby nie szukać okruchów
void Bench::Impl::groupDone(size_t gi) {
	Grp& g = job.grp[gi]; g.done = true; if (!g.skip) job.left -= g.left;
	g.left = 0; Skin& k = skins[static_cast<size_t>(g.skin)]; const Mask& m = k.m; const size_t N = m.rgba.size() / 4; std::vector<uint8_t> seen(N, 0); std::vector<uint32_t> vox; const uint8_t to = job.inv ? 255 : 0;
	for (const Pt& p : job.pts) if (p.grp == gi) {
		const int a = static_cast<int>(std::floor((double(p.x) - m.lo.x) / m.cell)), b = static_cast<int>(std::floor((double(p.y) - m.lo.y) / m.cell)), c = static_cast<int>(std::floor((double(p.z) - m.lo.z) / m.cell));
		for (int z = std::max(0, c - 1); z <= std::min(m.nz - 1, c + 1); ++z) for (int y = std::max(0, b - 1); y <= std::min(m.ny - 1, b + 1); ++y) for (int x = std::max(0, a - 1); x <= std::min(m.nx - 1, a + 1); ++x) { const size_t o = (static_cast<size_t>(z) * static_cast<size_t>(m.ny) + static_cast<size_t>(y)) * static_cast<size_t>(m.nx) + static_cast<size_t>(x); if (!seen[o]) { seen[o] = 1; if (m.rgba[o * 4 + static_cast<size_t>(job.ch)] != to) vox.push_back(static_cast<uint32_t>(o)); } }
	}
	for (Pt& p : job.pts) if (p.grp == gi) p.on = 2;
	startFade(g.skin, job.ch, to, std::move(vox)); if (g.total > job.total * .012) { sound("part", ++chime); const Pc& p = *pc(held); fx("glint", inPiece(p, *def.part(k.part)), 4); }
}
void Bench::Impl::recheck(size_t si, Vec3 c, double r) {
	const Seg& g = job.seg[si]; const Mask& m = skins[static_cast<size_t>(g.skin)].m; const float x = static_cast<float>(c.x), y = static_cast<float>(c.y), z = static_cast<float>(c.z), R = static_cast<float>(r + 2 * m.cell), R2 = R * R;
	for (size_t i = g.first, e = g.first + g.count; i < e; ++i) {
		Pt& p = job.pts[i]; if (p.on != 1) continue;
		const float dx = p.x - x, dy = p.y - y, dz = p.z - z; if (dx * dx + dy * dy + dz * dz > R2) continue;
		const double v = m.sample(job.ch, {p.x, p.y, p.z}); if ((job.inv ? 1 - v : v) >= .3) continue;
		p.on = 2; Grp& q = job.grp[p.grp]; q.left -= double(p.w); if (!q.skip) job.left -= double(p.w);
	}
}
bool Bench::Impl::dabAll(Vec3 P, double r, double power, double edge) {
	bool hit = false; for (size_t i = 0; i < job.seg.size(); ++i) {
		const Seg& g = job.seg[i]; Mask& m = skins[static_cast<size_t>(g.skin)].m; const Vec3 l = rotate(conj(g.q), P - g.off); const Vec3 h = m.lo + Vec3{m.nx * m.cell, m.ny * m.cell, m.nz * m.cell};
		if (l.x < m.lo.x - r || l.y < m.lo.y - r || l.z < m.lo.z - r || l.x > h.x + r || l.y > h.y + r || l.z > h.z + r) continue;
		if (m.dab(job.ch, l, r, job.inv ? power : -power, edge)) { hit = true; recheck(i, l, r); }
	}
	if (hit) for (size_t i = 0; i < job.grp.size(); ++i) { const Grp& g = job.grp[i]; if (!g.done && g.left < g.total * (g.total < job.total * .05 ? .42 : .28)) groupDone(i); }
	return hit;
}
bool Bench::Impl::brush(const std::string& part, Vec3 p, Vec3 n, double dt, double pressure) {
	if (busy || s != "parts" || held.empty()) return false;
	const PartDef* d = def.part(part); const Pc& q = *pc(held); if (!d || !hasText(q.d->ids, part)) return false;
	const bool press = brushIdle > .12; brushIdle = 0; dt = clamp(dt, 0, .1); if (stOn) return false;
	if (!job.on) { if (press && !tool.empty() && !todo(q).empty()) wrongTool(); return false; }
	const Vec3 P = inPiece(q, *d) + rotate(d->q, p), N = rotate(d->q, n); const double ws = workScale(), pw = clamp(pressure, 0, 2); if (press) hasLast = false;
	const double dist = hasLast ? length(P - lastP) : 0; bool hit = false; const char* spray = nullptr;
	if (job.op == "wash") {
		const Lvl L = level(lv.wash); const double r = .62 * L.size * ws, a = clamp(.34 * L.power * pw, 0, .97); const bool jump = !hasLast || dist > 1.8 * r; const double cnt = jump ? 1 : std::max(dt * 60 * std::min(1., dist / (r * .03)), dist / (.4 * r)); const int k = jump ? 1 : std::min(10, std::max(1, static_cast<int>(std::ceil(dist / (.4 * r))))); if (cnt > .02) for (int i = 1; i <= k && job.on; ++i) hit = dabAll(jump ? P : lastP + (P - lastP) * (static_cast<double>(i) / k), r, 1 - std::pow(1 - a, cnt / k), 1.8) || hit;
		loop("wash", clamp(dist / r / std::max(.004, dt) / 25, 0, 1)); spray = "water";
	} else if (job.op == "strip" || job.op == "paint") {
		const bool sand = job.op == "strip"; const Lvl L = level(sand ? lv.strip : lv.paint); const double r = (sand ? .62 : .74) * L.size * ws; const bool jump = !hasLast || dist > 3 * r; const int k = jump ? 1 : std::min(6, std::max(1, static_cast<int>(std::ceil(dist / (.45 * r))))); const double a = 1 - std::exp(-(dt * (sand ? 16 : 12) + (jump ? 0 : dist / r * .3)) * L.power * pw / k); for (int i = 1; i <= k && job.on; ++i) hit = dabAll(jump ? P : lastP + (P - lastP) * (static_cast<double>(i) / k), r, a, 1.8) || hit;
		loop(sand ? "strip" : "paint", hit ? .9 : .35); spray = sand ? "dust" : "paint";
	} else if (job.op == "rust") {
		const Lvl L = level(lv.rust); const double m = .95 * L.size * ws; if (waves.size() < 6 && (press || (sinceDrop > .2 && length(P - lastDrop) > m * .4) || sinceDrop > .6)) { waves.push_back({P, .12 * ws, m, .75 * L.power * ws, 0}); lastDrop = P; sinceDrop = 0; sound("oil"); hit = true; }
	}
	lastP = P; hasLast = true; if (spray && (hit || !sprayT) && sprayT <= 0) { sprayT = .05; fx(spray, P + N * .08, hit ? 2 : 1); if (hit && std::string(spray) == "dust") fx("spark", P + N * .08, 1); }
	return true;
}
void Bench::Impl::surfTick(double dt) {
	brushIdle += dt; sinceDrop += dt; sprayT -= dt; if (brushIdle > .1 && (loopName == "wash" || loopName == "strip" || loopName == "paint")) { loop("", 0); hasLast = false; packOp(); }
	for (size_t i = 0; i < fades.size();) { Fade& f = fades[i]; f.t += dt; Mask& m = skins[static_cast<size_t>(f.skin)].m; const bool end = f.t > .35; const double k = std::exp(-dt * 12); for (const uint32_t v : f.vox) { uint8_t& b = m.rgba[size_t(v) * 4 + static_cast<size_t>(f.ch)]; b = end ? f.to : static_cast<uint8_t>(f.to + (b - f.to) * k); } m.dirty = true; if (end) fades.erase(fades.begin() + static_cast<std::ptrdiff_t>(i)); else ++i; }
	if (!job.on) return;
	const bool working = brushIdle < .1 || !waves.empty();
	for (size_t i = 0; i < waves.size();) { Wave& w = waves[i]; w.r += w.v * dt; w.acc += dt; if (w.acc >= 1. / 30) { w.acc = 0; dabAll(w.p, w.r, 1, 5); if (rng() < .5) fx("rust", w.p + Vec3{(rng() - .5) * w.r, (rng() - .5) * w.r, .1}, 1); } if (waves[i].r >= waves[i].max) waves.erase(waves.begin() + static_cast<std::ptrdiff_t>(i)); else ++i; }
	// Zakamarki: jeśli przy końcu dalsza praca nic nie daje, uznajemy część za skończoną
	job.stall = job.prev - job.left > job.total * .048 * dt ? 0 : job.stall + (working ? dt : 0); job.prev = job.left;
	const double part = part01(); if (job.left <= job.total * .1 || (part > .75 && job.stall > 1.6) || (part > .6 && job.stall > 3.2)) opDone(1, true);
}
void Bench::Impl::opDone(double score, bool scored) {
	Pc* p = pc(held); if (!p || job.op.empty()) return;
	const std::string op = job.op; pr.done[held].insert(op); pr.part.erase(held + "/" + op); const int ch = channel(op); const uint8_t to = op == "paint" ? 255 : 0;
	for (const int i : p->skins) { Skin& k = skins[static_cast<size_t>(i)]; std::vector<uint32_t> v; for (size_t n = 0; n < k.cls.size(); ++n) if (k.m.rgba[n * 4 + static_cast<size_t>(ch)] != to && (to == 0 || k.cls[n] & VOX_PAINT)) v.push_back(static_cast<uint32_t>(n)); startFade(i, ch, to, std::move(v)); }
	if (scored) { pr.sc.push_back(score); sound("part", 3 + static_cast<double>(pr.sc.size() % 6)); fx("glint", {0, 0, p->d->size.z * .5}, 10); }
	if (op == "wash") inst.set("hidden", Json());
	job = {}; stationEnd(); waves.clear(); loop("", 0); help = 0; tally(); save(); changed();
	if (todo(*p).empty()) { const std::string id = held; after(.75, [this, id] { Pc* q = pc(id); if (held == id && q && todo(*q).empty() && job.op.empty()) { lower(); if (allDone()) sound("stage"); changed(); } }); } else if (!scored) arm2();
}
void Bench::Impl::packOp() {
	if (!job.on || job.op.empty() || held.empty() || busy) return;
	Json o = Json::object(); for (const Seg& g : job.seg) {
		const Skin& k = skins[static_cast<size_t>(g.skin)]; bool f = false; for (const Fade& x : fades) f = f || (x.skin == g.skin && x.ch == job.ch);
		if (!f) { o.set(k.part, k.m.packChannel(job.ch)); continue; }
		Mask m = k.m; for (const Fade& x : fades) if (x.skin == g.skin && x.ch == job.ch) for (const uint32_t v : x.vox) m.rgba[size_t(v) * 4 + static_cast<size_t>(x.ch)] = x.to;
		o.set(k.part, m.packChannel(job.ch));
	}
	pr.part[held + "/" + job.op] = std::move(o); save();
}
void Bench::Impl::color(int c) {
	inst.set("brush", c); Pc* p = pc(held); if (!p || !p->d->paint || !inst["strip"].truthy()) return;
	const Json& old = inst["colors"][held]; if (old.isNumber() && old.integer() == c) return;
	if (std::string(can(*p, "paint")) == "wait") return;
	tint(*p, c); if (pr.done[held].erase("paint")) { for (const int i : p->skins) { flushFades(i, 3); skins[static_cast<size_t>(i)].m.fill(3, 0); } tally(); job = {}; arm2(); }
	save(); changed();
}
void Bench::Impl::partsNext() {
	if (!allDone() || busy) return;
	lower(); const Pc* big = nullptr; for (const Pc& p : pcs) if (p.d->paint && !inst["colors"][p.d->id].isNull() && (!big || (p.d->base && !big->d->base) || (p.d->base == big->d->base && p.d->r > big->d->r))) big = &p;
	if (big) { const Json c = inst["colors"][big->d->id]; inst.set("color", c); }
	inst.erase("pre"); double q = 0; for (const double v : pr.sc) q += v;
	next(pr.sc.empty() ? 1 : q / static_cast<double>(pr.sc.size()), true);
}
// Obrót do strony, z której widać najwięcej niedokończonej roboty
void Bench::Impl::bestView() {
	Vec3 best; double bv = 0; for (int y = 0; y < 8; ++y) for (const double p : {-.8, .1, .85}) {
		const Vec3 d{std::sin(y * .785) * std::cos(p), std::sin(p), std::cos(y * .785) * std::cos(p)}; double v = 0;
		for (const Seg& g : job.seg) { const Vec3 l = rotate(conj(g.q), d); for (size_t i = g.first; i < g.first + g.count; i += 2) { const Pt& q = job.pts[i]; if (q.on == 1) { const double c = q.nx * l.x + q.ny * l.y + q.nz * l.z; if (c > .35) v += double(q.w) * c; } } }
		if (v > bv) { bv = v; best = d; }
	}
	if (bv > 0) turnTo(dirView(best));
}
void Bench::Impl::showHelp() {
	help = 6; if (busy || s.empty() || s == "sharp" || stOn) { changed(); return; }
	if (s == "parts") { if (job.on) bestView(); } else if (s == "repair") { turnTo(def.open); if (pr.job.empty() && !pr.sus.empty()) focusId = pr.sus; } else refresh(2);
	changed();
}

/* ---------- klatka ---------- */
void Bench::Impl::after_(double dt) { // opóźnione zdarzenia; mogą dokładać następne
	std::vector<Later> run; for (size_t i = 0; i < later.size();) if ((later[i].t -= dt) <= 0) { run.push_back(std::move(later[i])); later.erase(later.begin() + static_cast<std::ptrdiff_t>(i)); } else ++i;
	for (const Later& l : run) l.f();
}

/* ---------- to, co widać z zewnątrz ---------- */
Bench::Bench(const GameData& D, const ItemDef& d, const SurfaceData& sf, Json& inst, BenchLevels l, uint64_t seed, BenchEvents e, Projector p) : im(std::make_unique<Impl>(D, d, sf, inst, l, seed, std::move(e), std::move(p))) {}
Bench::~Bench() = default;
void Bench::tick(double dt) {
	dt = clamp(dt, 0, .1); im->now += dt; im->dying.reset(); if (im->help > 0 && (im->help -= dt) <= 0) im->changed();
	im->after_(dt); if (im->shine >= 0) im->shine += dt;
	for (Impl::Prt& p : im->parts) {
		if (p.fly >= 0 && (p.fly += dt / .5) >= 1) p.fly = -1;
		if (p.land >= 0 && (p.land += dt / .2) >= 1) { p.land = -1; im->sound("snap"); }
		if (p.wob > 0) p.wob = std::max(0., p.wob - dt);
		if (p.flash > 0 && (p.flash -= dt) <= 0) p.flashKind = 0;
		if (p.heal >= 0) { p.heal += dt; for (double* v : {&p.dust, &p.rust, &p.dull, &p.bend, &p.turn}) *v = decay(*v, 8, dt); if (p.heal > .5) { p.dust = p.rust = p.dull = p.broken = p.bend = p.turn = 0; p.heal = -1; } }
	}
	im->workTick(dt); if (im->busy) return;
	if (im->s == "parts") im->surfTick(dt);
	if (im->stOn) { if (im->s == "sharp") im->sharpTick(dt); else im->bathTick(dt); }
	if (im->tr.run) im->trialTick(dt);
	im->gestTick(dt);
}
std::string Bench::stage() const { return im->s; }
int Bench::stageIndex() const { return im->at; }
int Bench::stageCount() const { return static_cast<int>(im->inst["stages"].size()); }
double Bench::progress() const { return im->over || im->busy ? 1 : im->s == "sharp" ? im->st.progress : im->s == "parts" ? std::min(1., im->tasksDone + (im->job.op.empty() ? 0 : im->part01() / std::max(1., [&] { double n = 0; for (const Impl::Pc& p : im->pcs) n += static_cast<double>(p.ops.size()); return n; }()))) : im->tasksDone; }
double Bench::opProgress() const { return im->s == "parts" ? std::min(1., im->part01() / .9) : im->gest ? im->gest->progress() : progress(); }
const std::vector<Task>& Bench::tasks() const { return im->list; }
std::vector<std::string> Bench::tools() const {
	std::vector<std::string> o; if (im->s == "open" || im->s == "close") o.assign(std::begin(HANDS), std::end(HANDS));
	else if (im->s == "parts") { for (const char* t : OUTSIDE) if (im->offers(t)) o.push_back(t); }
	else if (im->s == "repair") { bool key = false; for (const Json& f : im->inst["faults"].items()) key = key || f["k"].str() == "key"; const std::string skip = key ? "link" : "file"; for (const char* t : INSIDE) if (skip != t) o.push_back(t); }
	return o;
}
std::vector<std::string> Bench::needed() const {
	std::vector<std::string> o; if (im->busy || im->tr.run || im->s.empty() || im->s == "sharp") return o;
	if (im->s == "parts") { const Impl::Pc* p = im->pc(im->held); if (p) { const std::vector<std::string> t = im->todo(*p); if (!t.empty()) o.push_back(t[0] == "rust" && im->held == im->deep ? "bath" : t[0]); } return o; }
	if (im->s == "repair" && im->pr.job.empty()) return {"lens"};
	for (const Task& t : im->list) if (!t.tool.empty() && !hasText(o, t.tool)) o.push_back(t.tool);
	return o;
}
const std::string& Bench::tool() const { return im->tool; }
void Bench::setTool(const std::string& id) { if (im->tool == id) return; im->tool = id; im->workEnd(); im->autoId.clear(); if (im->busy) return; if (im->s == "parts") im->arm2(); else im->arm(); im->changed(); }
PieceState Bench::piece(const std::string& id) const { const Impl::Pc* p = im->pc(id); return p ? p->st : PieceState::On; }
Xform Bench::tableSpot(const std::string& id) const { const Impl::Pc* p = im->pc(id); return p ? p->spot : Xform{}; }
const std::string& Bench::held() const { return im->held; }
const Mask* Bench::mask(const std::string& id) const { const Impl::Prt* p = im->prt(id); return p && p->mask >= 0 ? &im->skins[static_cast<size_t>(p->mask)].m : nullptr; }
void Bench::maskSent(const std::string& id) { const Impl::Prt* p = im->prt(id); if (p && p->mask >= 0) im->skins[static_cast<size_t>(p->mask)].m.dirty = false; }
std::string Bench::pieceOf(const std::string& id) const { const Impl::Prt* p = im->prt(id); return p && !im->pcs.empty() ? im->pcs[static_cast<size_t>(p->piece)].d->id : ""; }
PartView Bench::part(const std::string& id) const {
	PartView v; const Impl::Prt* p = im->prt(id); if (!p) { v.visible = false; return v; }
	const PartDef& x = *p->d; const std::string& s = im->s; const bool open = s == "open" || s == "parts" || s == "repair" || s == "close"; const Impl::Pc& c = im->pcs[static_cast<size_t>(p->piece)]; Vec3 pos = p->home; Quat q = p->q;
	if (x.ghost) v.visible = s.empty(); else if (p->inner) v.visible = open || x.peek || (s.empty() && x.peek);
	if (p->hidden) v.visible = false;
	const Vec3 dir = normalize(p->fix ? x.dir : x.nrm); if (p->out) v.visible = v.visible && (p->fly >= 0 || (p->fix && p->work > 0));
	if (p->turn != 0) q = q * Quat::axisAngle({0, 0, 1}, p->turn);
	if (p->bend > 0) q = q * Quat::axisAngle({1, 0, 0}, p->bend * .24) * Quat::axisAngle({0, 1, 0}, p->bend * .16);
	if (im->tr.run) im->drive(*p, pos, q, v.x.scale);
	if (p->work > 0) {
		if (p->fix) { const bool peg = x.fix == "peg"; const double e = p->out ? 1 - p->work : p->work; pos = pos + dir * ((peg ? .24 : .3) * e * x.s); if (!peg) q = q * Quat::axisAngle({0, 1, 0}, (p->out ? -1 : 1) * p->work * 14); } else pos = pos + dir * (.35 * p->work);
	}
	if (p->fly >= 0 && p->out) { const double t = p->fly; pos = pos + dir * (.3 + 1.6 * t) + Vec3{0, .5 * t, 0}; q = q * Quat::axisAngle({1, 0, 0}, t * 2); }
	if (p->land >= 0) pos = pos + dir * (.8 * (1 - p->land * p->land));
	if (p->wob > 0) pos.x += std::sin(p->wob * 73) * .035 * (p->wob / .3);
	if (p->fix) v.x.scale = {x.s, x.s, x.s};
	if (c.st != PieceState::On) { pos = pos - c.d->center; if (!p->inner && !p->fix) { const auto o = c.d->offset.find(id); if (o != c.d->offset.end()) pos = pos + o->second; } }
	v.x.pos = pos; v.x.rot = q; v.dust = p->dust; v.rust = p->rust; v.dull = p->dull; v.broken = p->broken;
	if (!p->inner && !p->fix && !x.ghost) { const bool pat = im->inst["finish"].str() == "patyna"; v.dull = pat ? .62 : s.empty() ? 0 : 1; if (!pat && im->shine >= 0) v.dull = clamp((im->def.center.y + im->def.radius * (1 - 2 * im->shine / 1.1) - p->focus.y) / (im->def.radius * .3) + .5, 0, 1); }
	v.flash = p->flash > 0 ? p->flashKind : 0; if (!v.flash && im->help > 0 && !im->busy && !im->tr.run) { for (const Task& t : im->list) if (t.id == id || ((t.kind == "take" || t.kind == "lay") && c.d->id == t.id && !p->inner && !p->fix)) v.flash = 3; if (s == "parts" && im->held.empty() && !p->inner && !p->fix && !im->todo(c).empty()) v.flash = 3; if (s == "repair" && im->pr.job.empty() && im->pr.sus == id) v.flash = 3; }
	return v;
}
std::vector<TrayItem> Bench::tray() const { return im->trayL; }
Gesture* Bench::gesture() const { return im->gestDone >= 0 || im->busy ? nullptr : im->gest.get(); }
const Panel* Bench::panel() const { return im->panel.get(); }
void Bench::panelInput(const Json& j) { im->panelIn(j); }
Vec2 Bench::wantedView() const { return im->want; }
bool Bench::viewRequested() { const bool r = im->asked; im->asked = false; return r; }
void Bench::setView(Vec2 v) { im->view = v; im->viewKnown = true; }
bool Bench::busy() const { return im->busy; }
std::string Bench::focus() const { return im->s == "repair" && !im->tr.run ? im->focusId : ""; }
Vec3 Bench::focusPoint(const std::string& id) const { const Impl::Prt* p = im->prt(id); return p ? p->focus : im->def.mechO ? *im->def.mechO : im->def.center; }
std::string Bench::job() const { return im->pr.job; }
std::string Bench::suspect() const { return im->pr.sus; }
int Bench::fixedCount() const { return static_cast<int>(im->pr.fixed.size()); }
bool Bench::canStartTrial() const { return im->s == "repair" && im->pr.job.empty() && !im->tr.run && !im->busy; }
bool Bench::canFinish() const { return im->s == "parts" && !im->busy && !im->stOn && im->job.on && im->part01() >= .6; }
bool Bench::allPartsDone() const { return !im->busy && im->allDone(); }
double Bench::brushRadius() const { const std::string& op = opOf(im->tool); const Lvl L = level(op == "wash" ? im->lv.wash : op == "strip" ? im->lv.strip : op == "rust" ? im->lv.rust : im->lv.paint); return op.empty() ? 0 : (op == "paint" ? .74 : op == "rust" ? .95 : .62) * L.size * im->workScale(); }
bool Bench::helping() const { return im->help > 0; }
void Bench::showHelp() { im->showHelp(); }
std::string Bench::target(Vec2 c, const std::string& hit) const { return im->target(c, hit); }
bool Bench::clickPart(const std::string& id) { return im->click(id); }
bool Bench::workOn(const std::string& id, double dt, double effort) { return im->work(id, dt, effort); }
bool Bench::brush(const std::string& part, Vec3 p, Vec3 n, double dt, double pressure) { return im->brush(part, p, n, dt, pressure); }
bool Bench::dropTray(const std::string& key, const std::string& tg) { return !tg.empty() && im->dropTray(key); }
bool Bench::dropTrayAt(const std::string& key, Vec2 c) { for (const TrayItem& t : im->trayL) if (t.key == key) { const Vec2 p = im->scr(t.id); return length(p - c) < std::max(80 * im->scale(), im->radius(t.id)) && im->dropTray(key); } return false; }
void Bench::putDown() { if (!im->busy) im->lower(); }
void Bench::chooseColor(int c) { if (!im->busy && im->s == "parts") im->color(c); }
void Bench::finishParts() { if (canFinish()) im->opDone(std::min(.94, im->part01()), true); else if (allPartsDone()) im->partsNext(); }
void Bench::restage() { if (im->busy || im->s.empty()) return; im->inst.set("prog", Json()); im->enter(); im->save(); }
void Bench::startTrial() { if (!canStartTrial()) return; im->pr.sus.clear(); im->trial(); }
bool Bench::trialRunning() const { return im->tr.run; }
bool Bench::schematicKnown(const std::string& id) const { return !schematicState(id).empty(); }
std::vector<std::string> Bench::schematicOrder() const { return im->def.order; }
std::string Bench::schematicState(const std::string& id) const { if (hasText(im->pr.fixed, id)) return "fix"; if (hasText(im->pr.known, id) && im->fault(id)) return "bad"; if (im->pr.sus == id) return "sus"; return hasText(im->pr.ok, id) || im->at > 2 ? "ok" : ""; }
const Bench::Station* Bench::station() const { return im->stOn && !im->busy ? &im->st : nullptr; }
void Bench::stationInput(const std::string& w, double v) { if (im->stOn && !im->busy) im->station(w, v); }
void Bench::pack() { if (im->busy || im->s.empty()) return; if (im->job.on) im->packOp(); else im->save(); }
std::string Bench::tip() const {
	const std::string& s = im->s; if (im->busy || s.empty() || im->tr.run) return "";
	if (im->stOn) return im->help > 0 ? im->st.hint : "";
	if (im->help <= 0) return "";
	const auto take = [](const std::string& t) { return "Weź do ręki: " + std::string(toolWord(t)); };
	if (s == "parts") {
		if (im->allDone()) return "Możesz jeszcze przemalować części albo iść dalej";
		if (im->held.empty()) return "Weź część do ręki";
		if (im->job.on) return im->job.op == "wash" ? "Pocieraj, aż zejdzie brud" : im->job.op == "strip" ? "Prowadź strumień piasku po starej farbie" : im->job.op == "rust" ? "Dotykaj plam rdzy. Każda kropla rozchodzi się sama" : "Przytrzymaj i prowadź pistolet równo po części";
		const std::vector<std::string> n = needed(); return n.empty() ? "Ta część jest gotowa. Odłóż ją" : take(n[0]);
	}
	const Impl::Prog& pr = im->pr; if (s == "repair" && pr.job.empty()) return !pr.sus.empty() ? im->tool == "lens" ? "Kliknij część ze znakiem zapytania" : take("lens") : pr.fixed.empty() ? "Uruchom próbę i zobacz, gdzie mechanizm staje" : "Uruchom próbę i zobacz, co dalej";
	const Task* q = nullptr; for (const Task& t : im->list) if (!t.tool.empty() && t.tool == im->tool) { q = &t; break; }
	if (!q) { if (im->list.empty()) return ""; q = &im->list[0]; }
	if (q->kind == "take") return "Kliknij część, a zejdzie";
	if (q->kind == "lay") return "Kliknij część na blacie, a wróci na miejsce";
	if (q->kind == "put") return q->main ? "Która część pasuje? Przeciągnij ją na ślad" : "Załóż z powrotem: " + im->partName(q->id);
	if (!q->tool.empty() && q->tool != im->tool) return take(q->tool);
	if (q->kind == "gest") return im->panel ? im->panel->kind == "key" ? "Zajrzyj do zamka i opiłuj ząbki klucza" : "Obracaj kafelki, aż prąd przejdzie z lewej na prawą" : im->gest ? im->gest->tip() : "";
	const std::string& f = im->prt(q->id)->d->fix; const bool out = q->kind == "unfix";
	if (f == "screw") return out ? "Przytrzymaj wkrętak na śrubie" : "Przytrzymaj wkrętak w otworze";
	if (f == "nut") return out ? "Przytrzymaj klucz, aż nakrętka puści" : "Przytrzymaj klucz, aż nakrętka siądzie";
	if (f == "peg") return out ? "Złap kołek szczypcami i pociągnij" : "Wbij kołek młotkiem";
	return (q->main ? "Zużyte. Złap i wyciągnij: " : "Złap i pociągnij: ") + im->partName(q->id);
}
} // namespace dz

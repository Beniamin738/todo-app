// Stanowiska: wanna z prądem na grubą rdzę i kamień do ostrzenia. Przepisane z js/stanowiska.js.
#include "DzBenchImpl.h"

namespace dz {
namespace stan {
struct Edge { const char *item, *part; double rot; }; constexpr Edge EDGES[] = {{"scyzoryk", "ostrze", -.82}, {"bagnet", "glownia", 0}, {"katana", "klinga", 0}};
} // namespace stan

void Bench::Impl::stationEnd() { if (stOn && loopName == "polish") loop("", 0); stOn = false; st = {}; in = {}; bathV.clear(); sEnd = -1; }

/* ---------- kąpiel elektrolityczna ---------- */
void Bench::Impl::bathStart() {
	if (!pr.bath) { pr.bath = true; pr.bSub = 0; pr.bP = 0; pr.bSc = 1; }
	st = {}; in = {}; st.kind = "bath"; stOn = true; sAmp = sT = sHot = sWarn = sHum = 0; sEnd = -1; sNext = 0; bathV.clear();
	for (const int i : pc(held)->skins) {
		const Skin& k = skins[static_cast<size_t>(i)]; BathVox b; b.skin = i; const Mask& m = k.m;
		for (int z = 0, n = 0; z < m.nz; ++z) for (int y = 0; y < m.ny; ++y) for (int x = 0; x < m.nx; ++x, ++n) if (m.rgba[static_cast<size_t>(n) * 4 + 1] > 127) { b.i.push_back(static_cast<uint32_t>(n)); b.n.push_back(static_cast<float>(vnoise((m.lo.x + (x + .5) * m.cell) * 4 + 9, (m.lo.y + (y + .5) * m.cell) * 4, (m.lo.z + (z + .5) * m.cell) * 4) * .55 + ((n * 7919LL) % 101) / 101. * .4)); }
		if (!b.i.empty()) bathV.push_back(std::move(b));
	}
	if (pr.bP > 0) for (size_t i = 0; i < bathV.size(); ++i) bathPaint(i, 0, 1);
	bathTick(0);
}
void Bench::Impl::bathPaint(size_t b, size_t from, size_t step) { BathVox& v = bathV[b]; Mask& m = skins[static_cast<size_t>(v.skin)].m; for (size_t i = from; i < v.i.size(); i += step) m.rgba[size_t(v.i[i]) * 4 + 1] = static_cast<uint8_t>(clamp((double(v.n[i]) - pr.bP) / .1 + .5, 0, 1) * 255); m.dirty = true; }
double Bench::Impl::bathMid() const { return .56 + .17 * std::sin(sT * .7) + .06 * std::sin(sT * 1.9); }
void Bench::Impl::bathTick(double dt) {
	const int l = lv.rust + (lv.vise ? 1 : 0); sT += dt; sWarn -= dt; const double hw = .13 + .022 * l, mid = bathMid(); st.lo = mid - hw; st.hi = std::min(1., mid + hw); st.a = pr.bSub; st.b = sAmp; st.progress = pr.bP; st.c = 1 - pr.bSub + (pr.bSub >= 1 ? std::sin(sT * 1.3) * .015 : 0);
	st.hint = pr.bSub < 1 ? "Przeciągnij w dół, żeby zanurzyć" : "Przytrzymaj, żeby dodać prądu. Trzymaj wskaźnik w zielonym polu";
	if (sEnd >= 0) { sEnd += dt; st.c = std::sin(std::min(1., sEnd / .8) * PI) * .5; if (sEnd >= .8) { const double q = clamp(pr.bSc, .6, 1); pr.bath = false; opDone(q, true); } return; }
	if (pr.bSub < 1) { if (!in.press && pr.bSub > 0) pr.bSub = std::max(0., pr.bSub - dt * .8); return; }
	sAmp = clamp(sAmp + dt * (in.press ? .62 : -.5), 0, 1); st.b = sAmp; const bool ok = sAmp >= st.lo && sAmp <= st.hi; pr.bP += dt * (ok ? .125 + .018 * l : sAmp > st.hi ? 0 : .02 + .05 * sAmp);
	if (sAmp > st.hi) { sHot += dt; if (sHot > .55 && sWarn <= 0) { pr.bSc -= .03; sWarn = 1.2; sHot = 0; sAmp = st.lo * .5; sound("no"); } } else sHot = std::max(0., sHot - dt);
	loop("hum", .25 + .75 * sAmp); for (size_t i = 0; i < bathV.size(); ++i) bathPaint(i, static_cast<size_t>(sNext % 6), 6);
	++sNext; if ((sHum -= dt) < 0) { sHum = .12 - .08 * sAmp; const Pc& p = *pc(held); const Vec3 at0{(rng() - .5) * p.d->size.x, (rng() - .5) * p.d->size.y, (rng() - .5) * p.d->size.z}; fx("water", at0, 1); if (rng() < .3 && pr.bP < .95) fx("rust", at0, 1); }
	if (pr.bP >= 1) { pr.bP = 1; st.progress = 1; sEnd = 0; for (size_t i = 0; i < bathV.size(); ++i) bathPaint(i, 0, 1); sound("part", 4); loop("", 0); }
}

/* ---------- ostrzenie: kamień, dwie strony i kartka papieru ---------- */
void Bench::Impl::sharpStart() {
	st = {}; in = {}; stOn = true; st.kind = "sharp"; for (const stan::Edge& e : stan::EDGES) if (def.id == e.item) { st.part = e.part; st.rot = e.rot; }
	sT = sOff = sWarn = sZ = sCut = sSpark = 0; sAng = 11; sTurn = sEnd = -1; sFlip = pr.a >= 1 ? 1 : 0; sPaper = pr.b >= 1; if (sPaper) sharpPaper(); sharpTick(0);
}
void Bench::Impl::sharpPaper() { sPaper = true; in = {}; changed(); }
void Bench::Impl::sharpTick(double dt) {
	const int l = lv.polish + (lv.vise ? 1 : 0); sT += dt; sWarn -= dt; const double old = sTurn; if (sTurn >= 0) { sTurn += dt / .55; const bool last = pr.b >= 1; if (!last) sFlip = std::min(1., sTurn); if (sTurn >= 1 && old < 1) { sTurn = -1; if (last) sharpPaper(); else { sFlip = 1; sZ = 0; } changed(); } }
	if (sEnd >= 0) { sEnd += dt; if (sEnd >= 1) { sEnd = -1; next(clamp(pr.sharpSc, .6, 1), true); return; } }
	st.lo = 15 - .8 * l; st.hi = 25 + .8 * l; st.a = clamp(sAng + 5 * std::sin(sT * .9) + 3 * std::sin(sT * 1.7 + 1), 0, 60); st.b = sPaper ? 2 : pr.a >= 1 && sFlip >= .5 ? 1 : 0; st.c = sPaper ? sCut : sZ / 1.35; st.p1 = pr.a; st.p2 = pr.b; st.flip = sFlip; st.lift = sTurn >= 0 ? std::sin(std::min(1., sTurn) * PI) : 0;
	st.progress = (pr.a + pr.b) * .45 + sCut * .1; st.hint = sPaper ? "Próba: przeciągnij ostrzem przez kartkę, z góry na dół" : pr.a >= 1 ? "Teraz druga strona. Pilnuj zielonego pola" : "Ruszaj myszą w górę i w dół. Kąt poprawiasz lekko w bok";
	if (sSpark > 60 * scale()) { sSpark = 0; fx("spark", {(rng() - .5) * 1.3, .05, sZ}, 3); }
	if (loopName == "polish" && (sOffT += dt) > .08) loop("", 0);
}
void Bench::Impl::sharpMove(double dx, double dy) {
	const double U = scale(); if (sEnd >= 0) return;
	if (sPaper) { if (!in.press) return; in.drag += dy; const double c0 = sCut; sCut = std::max(sCut, clamp(in.drag / (360 * U), 0, 1)); if (sCut > c0) { if ((sOff += sCut - c0) > .05) { sOff = 0; sound("paper", sCut); } } if (sCut >= 1) { sEnd = 0; in.press = false; sound("part", 5); } return; }
	if (!in.press) return;
	sAng = clamp(sAng + dx * .09 / U, 4, 40); sZ = clamp(sZ + dy * .0075 / U, -1.35, 1.35); const double v = std::fabs(dy); const int l = lv.polish + (lv.vise ? 1 : 0); loop("polish", clamp(v / (20 * U), 0, 1)); sOffT = 0; if (sTurn >= 0 || (pr.a >= 1) != (sFlip >= 1)) return;
	double& side = pr.a >= 1 ? pr.b : pr.a; const bool first = pr.a < 1, ok = st.a >= st.lo && st.a <= st.hi; side = std::min(1., side + v / ((1150 - 110 * l) * 1.6 * U) * (ok ? 1 : .22));
	if (!ok) { sOff += v; if (sOff > 400 * U && sWarn <= 0) { pr.sharpSc -= .025; sOff = 0; sWarn = 1.6; sound("no"); } } else if (v > 3) sSpark += v;
	if (side >= 1) { in.press = false; loop("", 0); sound("part", first ? 1 : 3); sTurn = 0; sOff = 0; save(); }
}
void Bench::Impl::station(const std::string& w, double v) {
	if (s == "sharp") {
		if (w == "press") { const bool was = in.press; in.press = v > 0; if (in.press && !was) { in.drag = sCut * 360 * scale(); } if (!in.press && was) { loop("", 0); if (sPaper && sCut > .75 && sEnd < 0) { sCut = 1; sEnd = 0; sound("part", 5); } save(); } }
		else if (w == "dy") sharpMove(0, v); else if (w == "dx") sharpMove(v, 0);
		return;
	}
	if (w == "press") { const bool was = in.press; in.press = v > 0; if (in.press && !was) in.drag = pr.bSub * 230 * scale(); if (was && !in.press && pr.bSub >= 1) save(); }
	else if (w == "dy" && in.press && pr.bSub < 1) { in.drag += v; const double q = pr.bSub; pr.bSub = std::max(q, clamp(in.drag / (230 * scale()), 0, 1)); if (pr.bSub >= 1) { in.press = false; sound("splash"); save(); changed(); } }
}
} // namespace dz

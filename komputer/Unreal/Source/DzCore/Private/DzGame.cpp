// Ekonomia gry. Kolejność losowań jest taka sama jak w js/state.js, więc przy tym samym losie obie wersje dają ten sam stan (testy/porownaj.mjs).
#include "DzGame.h"
#include <chrono>
#include <ctime>
#include <initializer_list>

namespace dz {
namespace {
constexpr int STOCK_MAX = 6, LOTS = 4, MECH = 11;
constexpr double COINS_MAX = 1e9;
using Texts = std::vector<std::string>;

/* ---------- drobiazgi ---------- */
double jsRound(double x) { const double f = std::floor(x); return x - f >= .5 ? f + 1 : f; }
int toInt(double x) { return x >= -2147483648.0 && x <= 2147483647.0 ? static_cast<int>(x) : 0; }
int len(const Json& j) { return static_cast<int>(j.size()); }
Json object(std::initializer_list<Json::Member> l) { Json o = Json::object(); for (const Json::Member& m : l) o.set(m.first, m.second); return o; }
std::vector<Json>& list(Json& o, const char* k) { Json& a = o.set(k); if (!a.isArray()) a = Json::array(); return a.items(); }
void add(Json& o, const char* k, double v) { Json& f = o.set(k); f = Json(f.num() + v); }
bool includes(const Json& a, const std::string& s) { for (const Json& x : a.items()) if (x.isString() && x.str() == s) return true; return false; }
bool includes(const Json& a, int n) { for (const Json& x : a.items()) if (x.isNumber() && x.num() == n) return true; return false; }
bool includes(const Texts& a, const std::string& s) { return std::find(a.begin(), a.end(), s) != a.end(); }
bool sameId(const Json& i, int uid) { return i.isObject() && i["id"].isNumber() && i["id"].num() == uid; }
Json* byUid(std::vector<Json>& l, int uid) { for (Json& i : l) if (sameId(i, uid)) return &i; return nullptr; }
const Json* byId(const Json& l, const std::string& id) { for (const Json& x : l.items()) if (x["id"].str() == id) return &x; return nullptr; }
void drop(Json& S, int uid) { std::vector<Json>& l = list(S, "stock"); l.erase(std::remove_if(l.begin(), l.end(), [&](const Json& x) { return sameId(x, uid); }), l.end()); }
void gain(Json& S, double coins, double earned) { add(S, "coins", coins); add(S.set("stats"), "earned", earned); }
void gain(Json& S, double coins) { gain(S, coins, coins); }
int stat(const Json& S, const char* k) { return S["stats"][k].integer(); }
int stockSize(const Json& S) { return len(S["stock"]); }

/* ---------- los ---------- */
bool chance(const Game& g, double p) { return g.rng() < p; }
int roll(const Game& g, int n) { return static_cast<int>(g.rng() * n); }
template <class T> const T& pick(const Game& g, const std::vector<T>& a) { return a[static_cast<size_t>(roll(g, static_cast<int>(a.size())))]; }
// a.sort(() => Math.random() - .5) dokładnie tak, jak robi to V8 dla krótkich tablic
template <class T> void shuffle(const Game& g, std::vector<T>& a) {
	const size_t n = a.size(); if (n < 2) return;
	const auto less = [&] { return g.rng() - .5 < 0; };
	const bool desc = less(); size_t run = 2; while (run < n && less() == desc) ++run;
	if (desc) std::reverse(a.begin(), a.begin() + static_cast<std::ptrdiff_t>(run));
	for (size_t s = run; s < n; ++s) {
		size_t l = 0, r = s; while (l < r) { const size_t m = l + ((r - l) >> 1); if (less()) r = m; else l = m + 1; }
		std::rotate(a.begin() + static_cast<std::ptrdiff_t>(l), a.begin() + static_cast<std::ptrdiff_t>(s), a.begin() + static_cast<std::ptrdiff_t>(s) + 1);
	}
}
using Defs = std::vector<const ItemDef*>;
// Los z wagami: rzadziej to, co było ostatnio na stole, częściej to, czego jeszcze nie było
double weigh(const Game& g, const ItemDef& d) { const Json& a = g.S["album"][d.id]; return (includes(g.S["recent"], d.id) ? .06 : 1) * (a.isObject() ? 1 / (1 + .35 * a["n"].num()) : 2.2); }
const ItemDef& draw(const Game& g, const Defs& a) {
	double sum = 0; for (const ItemDef* d : a) sum += weigh(g, *d);
	double r = g.rng() * sum; for (const ItemDef* d : a) if ((r -= weigh(g, *d)) < 0) return *d;
	return *a.back();
}

/* ---------- przedmioty ---------- */
Json fault(const std::string& p, const std::string& k) { return object({{"p", p}, {"k", k}}); }
Json tutorialFaults() { Json f = Json::array(); f.push(fault("wal", "dry")); f.push(fault("docisk", "worn")); return f; }
Json texts(const Texts& l) { Json a = Json::array(); for (const std::string& s : l) a.push(s); return a; }
void freshStock(Game& g, const std::string& cat) {
	std::vector<Json>& m = list(g.S, "market"); size_t k = 0; while (k < m.size() && !m[k]["sold"].truthy()) ++k;
	if (k == m.size() && m.size() >= static_cast<size_t>(LOTS)) k = static_cast<size_t>(roll(g, LOTS));
	Defs of; for (const ItemDef& d : g.data.items) if (d.cat == cat) of.push_back(&d);
	if (of.empty()) return;
	Json it = g.makeItem(draw(g, of).id);
	if (k < m.size()) m[k] = std::move(it); else m.push_back(std::move(it));
}
void trace(const Game& g, Json& i) { const std::vector<Json::Member>& t = g.data.gra["TRAITS"].members(); i.set("clue", object({{"who", pick(g, t).first}, {"got", 0}})); }

/* ---------- klienci ---------- */
// Dopłaty za gust, z js/data/customers.js
double bonus(const std::string& who, const Json& i, const ItemDef& d) {
	const auto cat = [&](const char* a, const char* b) { return d.cat == a || d.cat == b; };
	if (who == "kolekcjoner") return (cat("skarby", "antyk") ? .12 : 0) + (i["rare"].truthy() ? .15 : 0) + (i["stars"].integer() == 3 ? .06 : 0);
	if (who == "studentka") return cat("technika", "cyber") ? .16 : 0;
	if (who == "babcia") return (cat("kuchnia", "dom") ? .12 : 0) + (i["color"].isNull() ? .05 : 0);
	if (who == "dekorator") return i["color"].isNull() ? 0 : .16;
	if (who == "zero") return (d.cat == "cyber" ? .14 : 0) + (i["rare"].truthy() ? .12 : 0);
	return 0; // Handlarz bierze wszystko
}
std::vector<const Json*> forSale(const Game& g) { std::vector<const Json*> o; for (const Json& i : g.S["shelf"].items()) if (i.isObject() && !g.fitsOrder(i)) o.push_back(&i); return o; }
Json newJob(Game& g) {
	Json& S = g.S; std::vector<const Json*> open, told; Json recent = Json::array(); for (int k = 0; k < 2 && k < len(S["recent"]); ++k) recent.push(S["recent"][k]);
	for (const Json& c : g.data.gra["CUSTOMERS"].items()) {
		const std::string& id = c["id"].str(); bool busy = S["lastWho"].str() == id; for (const Json& i : S["stock"].items()) busy = busy || i["job"]["who"].str() == id;
		if (busy) continue;
		open.push_back(&c); const Json h = g.chapter(c); if (h.isObject() && !includes(recent, h["type"].str())) told.push_back(&c);
	}
	const Json& c = *pick(g, told.empty() ? open : told); const Json h = g.chapter(c);
	Json i = g.makeItem(h.isObject() ? h["type"].str() : draw(g, g.openItems()).id, object({{"rare", false}}));
	const double pay = jsRound(i["value"].num() * .62 * g.decorMul()); i.set("price", 0); i.set("job", object({{"who", c["id"]}, {"pay", pay}, {"ch", h["n"]}}));
	const Json line = h.isObject() ? h["in"] : pick(g, c["jobs"].items());
	S.set("customer", object({{"type", c["id"]}, {"job", i}, {"offer", pay}, {"line", line}})); return S["customer"];
}

/* ---------- zapisy z poprzednich wersji ---------- */
int stageAt(const Json& i, const std::string& s) { const Json& l = i["stages"]; for (int k = 0; k < len(l); ++k) if (l[k].str() == s) return k; return -1; }
void oldDone(Json& i) {
	Json st = Json::array(); for (const Json& s : i["stages"].items()) if (s.str() != "polish") st.push(s);
	i.set("at", len(st)); i.set("stages", std::move(st)); i.set("prog", Json()); i.set("faults", Json::array()); i.erase("broken"); i.erase("lost");
}
void oldWork(Game& g, Json& i) {
	if (i["done"].truthy()) { oldDone(i); return; }
	const Json n = g.makeItem(i["type"].str(), object({{"junk", i["junk"]}, {"tutorial", i["tutorial"]}, {"strip", stageAt(i, "strip") >= 0}, {"rare", i["rare"]}}));
	for (const char* k : {"stages", "strip", "rust", "faults", "hidden"}) i.set(k, n[k]);
	i.set("at", 0); i.set("prog", Json()); i.set("scores", Json::array()); i.erase("broken"); i.erase("lost");
}
// Wersja 8 czyściła i malowała całą rzecz naraz. Co już zrobione, zostaje zrobione: pre to etapy zaliczone dla wszystkich części.
void modern(const Game& g, Json& i) {
	if (!i.isObject() || stageAt(i, "parts") >= 0) return;
	const int at = i["at"].integer(), count = len(i["stages"]), open = stageAt(i, "open"), repair = stageAt(i, "repair");
	const auto past = [&](const char* k) { const int n = stageAt(i, k); return n >= 0 && n < at; };
	std::string rk; for (const Json& s : i["stages"].items()) if (rk.empty() && (s.str() == "rust" || s.str() == "bath")) rk = s.str();
	const bool strip = stageAt(i, "strip") >= 0, washed = past("wash"), stripped = past("strip"), derusted = !rk.empty() && past(rk.c_str()), painted = past("paint") || (at >= count && strip), inRepair = i["stages"][at].str() == "repair";
	i.set("strip", strip); i.set("rust", rk.empty() ? Json() : Json(rk)); i.set("stages", texts(g.stagesOf(*g.data.item(i["type"].str()))));
	if (i["done"].truthy()) { i.set("at", len(i["stages"])); return; }
	if (i["hidden"].truthy()) i.set("hidden", i["hidden"].str() == rk ? Json("rust") : Json());
	Json pre = Json::object(); if (washed) pre.set("wash", 1); if (stripped) pre.set("strip", 1); if (derusted) pre.set("rust", 1); if (painted) pre.set("paint", 1);
	if (pre.size()) i.set("pre", pre);
	Json left = Json::array(); if (inRepair || at <= repair) for (const Json& f : i["faults"].items()) if (!inRepair || !includes(i["prog"]["fixed"], f["p"].str())) left.push(f);
	i.set("faults", left); i.set("at", at > open ? 1 : 0); i.set("prog", Json());
}
// Mechanizmy zmieniły części: usterka części, której już nie ma, przechodzi na inną
void refit(Game& g, Json& i) {
	if (!i.isObject() || i["faults"].size() == 0 || i["done"].truthy() || i["at"].integer() > stageAt(i, "repair")) return;
	const ItemDef& d = *g.data.item(i["type"].str()); bool all = true;
	for (const Json& f : i["faults"].items()) { bool ok = false; for (const FaultOption& p : d.pool) ok = ok || (p.id == f["p"].str() && includes(p.kinds, f["k"].str())); all = all && ok; }
	if (all) return;
	const bool here = i["stages"][i["at"].integer()].str() == "repair"; const Json& fixed = i["prog"]["fixed"]; int left = len(i["faults"]);
	if (here && fixed.isArray()) { left = 0; for (const Json& f : i["faults"].items()) left += !includes(fixed, f["p"].str()); if (!left) left = 1; }
	i.set("faults", i["tutorial"].truthy() ? tutorialFaults() : g.makeFaults(d, left)); if (here) i.set("prog", Json());
}

/* ---------- uszkodzone zapisy ---------- */
double number(const Json& j, double lo, double hi, double def) { return j.isNumber() && j.num() == j.num() ? std::floor(clamp(j.num(), lo, hi)) : def; }
void fixNumber(Json& o, const char* k, double lo, double hi, double def) { const double v = number(o[k], lo, hi, def); if (!o[k].isNumber() || o[k].num() != v) o.set(k, v); }
// Licznik spoza rozsądku wraca do wartości początkowej
void fixCount(Json& o, const char* k, double lo, double def) { const Json& j = o[k]; if (!j.isNumber() || !(j.num() >= lo && j.num() <= COINS_MAX)) o.set(k, def); else fixNumber(o, k, lo, COINS_MAX, def); }
// Pole nieobowiązkowe: źle zapisane znika
void maybeNumber(Json& o, const char* k, double lo, double hi) { const Json& j = o[k]; if (!j.isNull() && (!j.isNumber() || !(j.num() >= lo && j.num() <= hi) || j.num() != std::floor(j.num()))) o.erase(k); }
void maybeColor(Json& o, const char* k, int count) { const Json& j = o[k]; if (!j.isNull() && (!j.isNumber() || !(j.num() >= 0 && j.num() < count) || j.num() != std::floor(j.num()))) o.set(k, Json()); }
void keepKnown(Json& S, const char* k, const std::function<bool(const std::string&)>& known, bool once) {
	Json o = Json::array(); for (const Json& x : S[k].items()) if (x.isString() && known(x.str()) && !(once && includes(o, x.str()))) o.push(x);
	S.set(k, std::move(o));
}
// Kwota do wypłaty: cała, dodatnia i w granicach rozsądku
bool goodPay(const Json& j) { return j.isNumber() && j.num() >= 1 && j.num() <= 1e6 && j.num() == std::floor(j.num()); }
bool sameList(const Json& a, const Texts& b) { if (a.size() != b.size()) return false; for (size_t k = 0; k < b.size(); ++k) if (a[k].str() != b[k]) return false; return true; }
bool fixItem(const Game& g, Json& i) {
	const ItemDef* d = i.isObject() ? g.data.item(i["type"].str()) : nullptr; if (!d) return false;
	const Json& gra = g.data.gra; const bool done = i["done"].truthy(); const int colors = len(gra["COLORS"]);
	fixCount(i, "id", 0, 0); fixNumber(i, "seed", 0, 1e5, 1); fixNumber(i, "value", 1, 1e6, d->value); fixNumber(i, "price", 0, 1e6, 0); fixNumber(i, "story", 0, len(d->def["stories"]) - 1, 0);
	maybeNumber(i, "v", 0, std::max(0, len(d->def["variants"]) - 1)); maybeNumber(i, "old", 0, colors - 1); maybeColor(i, "color", colors); maybeColor(i, "brush", colors);
	if (i.has("colors")) { bool ok = i["colors"].isObject(); for (const Json::Member& m : i["colors"].members()) ok = ok && m.second.isNumber() && m.second.num() >= 0 && m.second.num() < colors; if (!ok) i.erase("colors"); }
	bool ok = i["stages"].size() > 0; for (const Json& s : i["stages"].items()) ok = ok && includes(Texts{"wash", "strip", "rust", "bath", "open", "parts", "repair", "close", "sharp", "paint", "polish"}, s.str());
	if (!ok) { i.set("stages", texts(g.stagesOf(*d))); i.set("at", 0); i.set("prog", Json()); }
	fixNumber(i, "at", done ? len(i["stages"]) : 0, len(i["stages"]), done ? len(i["stages"]) : 0);
	if (i.has("prog") && !i["prog"].isObject() && !i["prog"].isNull()) i.set("prog", Json());
	if (i.has("pre") && !i["pre"].isObject()) i.erase("pre");
	Json sc = Json::array(); for (const Json& s : i["scores"].items()) if (s.isNumber() && s.num() == s.num()) sc.push(clamp(s.num(), 0, 1));
	i.set("scores", std::move(sc));
	if (i.has("faults")) {
		if (!i["faults"].isArray()) i.erase("faults");
		else { Json f = Json::array(); for (const Json& x : i["faults"].items()) if (x["p"].isString() && gra["FAULTS"].has(x["k"].str())) f.push(x); if (f.size() > 5 || (!f.size() && !done && !i["at"].integer())) i.erase("faults"); else i.set("faults", std::move(f)); }
	}
	for (const char* k : {"rust", "hidden"}) if (const Json& r = i[k]; !r.isNull() && r.str() != "rust" && r.str() != "bath") i.set(k, Json());
	if (done) fixNumber(i, "stars", 1, 3, 1);
	for (const char* k : {"owed", "night"}) maybeNumber(i, k, 0, 1e6);
	maybeNumber(i, "letter", 0, len(gra["LETTERS"]) - 1);
	if (const Json& j = i["job"]; !j.isNull()) { const Json* c = byId(gra["CUSTOMERS"], j["who"].str()); const Json& ch = j["ch"]; if (!c || !goodPay(j["pay"]) || !(ch.isNull() || (ch.isNumber() && ch.num() >= 0 && ch.num() < len((*c)["story"])))) i.erase("job"); }
	if (const Json& c = i["clue"]; !c.isNull()) { if (!gra["TRAITS"].has(c["who"].str())) i.erase("clue"); else fixNumber(i.set("clue"), "got", 0, 3, 0); }
	return true;
}
// Po migracji każda rzecz ma mieć dzisiejsze etapy
void fixStages(Game& g, Json& i) {
	if (!i.isObject()) return;
	const ItemDef& d = *g.data.item(i["type"].str()); const Texts st = g.stagesOf(d), core(st.begin(), st.begin() + 4); if (!i["faults"].isArray()) i.set("faults", i["done"].truthy() ? Json::array() : g.makeFaults(d));
	if (d.nopaint && i["strip"].truthy()) i.set("strip", false);
	if (!sameList(i["stages"], st) && !sameList(i["stages"], core)) { i.set("stages", texts(st)); i.set("at", i["done"].truthy() ? static_cast<int>(st.size()) : 0); i.set("prog", Json()); }
}
void keepItems(const Game& g, Json& S, const char* k, bool holes) {
	std::vector<Json>& l = list(S, k); Json o = Json::array();
	for (Json& i : l) { const bool ok = fixItem(g, i) && (!holes || i["done"].truthy()); if (ok) o.push(std::move(i)); else if (holes) o.push(Json()); }
	S.set(k, std::move(o));
}
// Wszystko, co w zapisie nie pasuje do danych gry, znika albo wraca do rozsądnej wartości. Dobry zapis przechodzi bez zmian.
void repairSave(Game& g) {
	Json& S = g.S; const Json& gra = g.data.gra; const auto item = [&](const std::string& t) { return g.data.item(t) != nullptr; };
	for (const char* k : {"uid", "worked", "heat", "vise"}) fixCount(S, k, 0, 0);
	fixCount(S, "coins", 0, 160); fixCount(S, "day", 1, 1); fixNumber(S, "shelves", 0, len(gra["SHELF"]["costs"]), 0); fixNumber(S, "paints", 0, len(gra["PAINTS"]["costs"]), 0);
	fixNumber(S, "last", 0, 9e15, static_cast<double>(g.now()));
	for (const Json& t : gra["TOOLS"].items()) fixNumber(S.set("tools"), t["id"].str().c_str(), 0, len(t["costs"]), 0);
	for (Json::Member& m : S.set("stats").members()) if (!m.second.isNumber() || !(m.second.num() >= 0 && m.second.num() < 1e9)) m.second = Json(0); // zepsuty licznik zaczyna od zera
	keepKnown(S, "cats", [&](const std::string& s) { return byId(gra["CATEGORIES"], s) != nullptr; }, true); if (!includes(S["cats"], gra["CATEGORIES"][0]["id"].str())) list(S, "cats").insert(list(S, "cats").begin(), gra["CATEGORIES"][0]["id"]);
	keepKnown(S, "decor", [&](const std::string& s) { return byId(gra["DECOR"], s) != nullptr; }, true); keepKnown(S, "sets", [&](const std::string& s) { return byId(gra["COLLECTIONS"], s) != nullptr; }, true);
	keepKnown(S, "recent", item, true); keepKnown(S, "lastSold", item, false); keepKnown(S, "odds", item, true);
	const auto letter = [&](const Json& j) { return j.isNumber() && j.num() >= 0 && j.num() < len(gra["LETTERS"]) && j.num() == std::floor(j.num()); };
	Json l = Json::array(); for (const Json& x : S["letters"].items()) if (letter(x)) l.push(x);
	S.set("letters", std::move(l));
	Json mail = Json::array(); for (const Json& m : S["mail"].items()) if (letter(m["l"]) && item(m["type"].str())) { Json c = m; fixNumber(c, "pay", 0, 1e6, 0); mail.push(std::move(c)); }
	S.set("mail", std::move(mail));
	Json story = Json::object(); for (const Json& c : gra["CUSTOMERS"].items()) if (const Json& n = S["story"][c["id"].str()]; !n.isNull()) story.set(c["id"].str(), number(n, 0, len(c["story"]), 0));
	S.set("story", std::move(story));

	keepItems(g, S, "stock", false); keepItems(g, S, "market", false); keepItems(g, S, "shelf", true);
	bool debt = false; // na kreskę można mieć jedną rzecz naraz
	for (const char* k : {"stock", "shelf"}) for (Json& i : list(S, k)) if (i["owed"].truthy()) { if (debt) i.erase("owed"); debt = true; }
	Json album = Json::object();
	for (Json::Member& m : S.set("album").members()) {
		if (!item(m.first) || !m.second.isObject()) continue;
		Json a = std::move(m.second); fixCount(a, "n", 1, 1); fixNumber(a, "best", 0, 3, 1); fixCount(a, "top", 0, 0);
		if (a.has("v")) { Json v = Json::array(); for (const Json& x : a["v"].items()) if (x.isNumber() && x.num() >= 0 && x.num() < len(g.data.item(m.first)->def["variants"]) && !includes(v, x.integer(-1))) v.push(x); a.set("v", std::move(v)); }
		if (a["snap"]["type"].str() != m.first || !fixItem(g, a.set("snap"))) { Json s = g.makeItem(m.first, object({{"rare", false}})); s.set("done", true); s.set("stars", std::max(1, a["best"].integer())); s.set("at", len(s["stages"])); a.set("snap", std::move(s)); }
		album.set(m.first, std::move(a));
	}
	S.set("album", std::move(album));
	if (const Json& p = S["parcel"]; !p.isNull() && (!letter(p["l"]) || !fixItem(g, S.set("parcel").set("item")))) S.set("parcel", Json());
	if (const Json& o = S["order"]; !o.isNull()) { if (!item(o["type"].str()) || !goodPay(o["pay"])) S.set("order", Json()); else maybeColor(S.set("order"), "color", len(gra["COLORS"])); }
	if (const Json& n = S["night"]; !n.isNull() && (!item(n["type"].str()) || !goodPay(n["pay"]) || !n["d"].isString())) S.set("night", Json());
	if (!byId(gra["CUSTOMERS"], S["lastWho"].str())) S.set("lastWho", Json());
	if (const Json& c = S["customer"]; !c.isNull()) {
		bool ok = byId(gra["CUSTOMERS"], c["type"].str()) != nullptr && (goodPay(c["offer"]) || (c["job"].truthy() && c["offer"].isNumber()));
		if (ok && !c["job"].isNull()) { Json& j = S.set("customer").set("job"); ok = fixItem(g, j) && j["job"].isObject(); }
		else if (ok) { ok = false; for (const Json& i : S["shelf"].items()) ok = ok || (i.isObject() && c["item"].isNumber() && sameId(i, c["item"].integer())); }
		if (!ok) S.set("customer", Json());
	}
	// Numery rzeczy muszą być różne, bo po nich gra je znajduje. Sprzedana rzecz na targu dzieli numer ze swoją kopią w warsztacie
	std::vector<Json*> all; for (const char* k : {"shelf", "stock", "market"}) for (Json& i : list(S, k)) if (i.isObject() && !i["sold"].truthy()) all.push_back(&i);
	if (S["customer"]["job"].isObject()) all.push_back(&S.set("customer").set("job"));
	if (S["parcel"].isObject()) all.push_back(&S.set("parcel").set("item"));
	int top = S["uid"].integer(); for (const Json* i : all) top = std::max(top, (*i)["id"].integer());
	std::vector<int> used; for (Json* i : all) { const int id = (*i)["id"].integer(); if (id < 1 || std::find(used.begin(), used.end(), id) != used.end()) i->set("id", ++top); used.push_back((*i)["id"].integer()); }
	if (top > S["uid"].integer()) S.set("uid", top);
}
void migrate(Game& g) {
	Json& S = g.S; std::vector<Json*> shelf, work, extra;
	for (Json& i : list(S, "shelf")) shelf.push_back(&i);
	for (Json::Member& m : S.set("album").members()) shelf.push_back(&m.second.set("snap"));
	for (const char* k : {"stock", "market"}) for (Json& i : list(S, k)) work.push_back(&i);
	if (S["customer"]["job"].isObject()) extra.push_back(&S.set("customer").set("job"));
	if (S["parcel"].isObject()) extra.push_back(&S.set("parcel").set("item"));
	for (Json* i : shelf) if (i->isObject() && !(*i)["faults"].isArray()) oldDone(*i);
	for (Json* i : work) if (!(*i)["faults"].isArray()) oldWork(g, *i);
	for (const auto* l : {&shelf, &work, &extra}) for (Json* i : *l) { modern(g, *i); fixStages(g, *i); }
	for (const auto* l : {&work, &extra}) for (Json* i : *l) refit(g, *i);
	S.set("mech", MECH);
}
} // namespace

Game::Game(const GameData& gd, uint64_t seed) : data(gd), rng(seed) {
	now = [] { return static_cast<int64_t>(std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count()); };
	today = [] {
		const std::time_t t = std::time(nullptr); std::tm l{};
#if defined(_WIN32)
		localtime_s(&l, &t);
#else
		localtime_r(&t, &l);
#endif
		char b[48]; std::snprintf(b, sizeof b, "%04d-%02d-%02d", l.tm_year + 1900, l.tm_mon + 1, l.tm_mday); return std::string(b);
	};
	fresh();
}

/* ---------- stan i zapis ---------- */
void Game::fresh() {
	const auto none = [] { return Json(); }; const auto empty = [] { return Json::array(); };
	Json tools = Json::object(); for (const Json& t : data.gra["TOOLS"].items()) tools.set(t["id"].str(), 0);
	Json cats = Json::array(); cats.push(data.gra["CATEGORIES"][0]["id"]);
	S = object({{"v", 1}, {"mech", MECH}, {"uid", 0}, {"coins", 160}, {"day", 1}, {"worked", 0}, {"market", empty()}, {"stock", empty()}, {"shelf", empty()}, {"tools", tools}, {"shelves", 0}, {"paints", 0}, {"cats", cats}, {"decor", empty()}, {"album", Json::object()},
		{"order", none()}, {"customer", none()}, {"recent", empty()}, {"lastSold", empty()}, {"lastWho", none()}, {"story", Json::object()}, {"sets", empty()}, {"odds", empty()}, {"letters", empty()}, {"mail", empty()}, {"parcel", none()}, {"night", none()}, {"heat", 0}, {"vise", 0},
		{"seen", Json::object()}, {"set", object({{"sound", true}, {"haptic", true}, {"fx", true}, {"q", 3}})}, {"last", now()},
		{"stats", object({{"sold", 0}, {"restored", 0}, {"earned", 0}, {"bought", 0}, {"jobs", 0}, {"found", 0}, {"honest", 0}, {"sent", 0}, {"nights", 0}})}});
	newMarket(); Json first = makeItem("mlynek", object({{"tutorial", true}})); first.set("old", 1); list(S, "stock").push_back(std::move(first));
}
bool Game::load(const std::string& json, Json* gone) {
	if (gone) *gone = Json();
	newCats = Json::array(); Json raw; const bool ok = Json::parse(json, raw) && raw.isObject() && raw["v"].isNumber() && raw["v"].num() == 1;
	fresh(); if (!ok) return false;
	for (Json::Member& m : raw.members()) {
		const Json& b = S[m.first]; const bool fits = b.isNull() || b.type() == m.second.type() || ((b.isNumber() || b.type() == Json::Type::Bool) && (m.second.isNumber() || m.second.type() == Json::Type::Bool)); if (!fits) continue;
		if (m.first == "tools" || m.first == "set" || m.first == "stats") { Json& o = S.set(m.first); for (Json::Member& f : m.second.members()) o.set(f.first, std::move(f.second)); }
		else S.set(m.first, std::move(m.second));
	}
	repairSave(*this); migrate(*this); newCats = unlock();
	const Json sold = away(now() - static_cast<int64_t>(S["last"].num())); if (gone) *gone = sold;
	return true;
}
std::string Game::save() { S.set("last", now()); return S.dump(); }
void Game::reset() { const Json keep = S["set"]; fresh(); S.set("set", keep); }

Json* Game::findStock(int uid) { return byUid(list(S, "stock"), uid); }
Json* Game::find(int uid) {
	if (sameId(S["customer"]["job"], uid)) return &S.set("customer").set("job");
	for (const char* k : {"stock", "market", "shelf"}) if (Json* i = byUid(list(S, k), uid)) return i;
	for (Json::Member& m : S.set("album").members()) if (sameId(m.second["snap"], uid)) return &m.second.set("snap");
	return nullptr;
}
int Game::colorsOpen() const { const Json& p = data.gra["PAINTS"]; return std::min(len(data.gra["COLORS"]), p["start"].integer() + S["paints"].integer() * p["step"].integer()); }
int Game::shelfSize() const { return data.gra["SHELF"]["start"].integer() + S["shelves"].integer(); }
double Game::decorMul() const { return 1 + len(S["decor"]) * data.gra["DECOR_BONUS"].num(.02) + len(S["sets"]) * data.gra["COLLECT_BONUS"].num(.02); }
std::vector<const ItemDef*> Game::openItems() const { Defs o; for (const ItemDef& d : data.items) if (includes(S["cats"], d.cat)) o.push_back(&d); return o; }
std::string Game::nameOf(const Json& i) const {
	const ItemDef* d = data.item(i["type"].str()); if (!d) return "";
	if (i["odd"].truthy() && !i["done"].truthy()) return "Nie wiadomo co";
	if (i["rare"].truthy()) return d->rareName;
	const Json& v = d->def["variants"][i["v"].integer(-1)]; return v.isObject() ? v["name"].str() : d->name;
}

/* ---------- przedmioty ---------- */
// Etapy są zawsze te same: rozbieranie, praca nad częściami, mechanizm, składanie. Ostrza dochodzą na końcu do kamienia.
std::vector<std::string> Game::stagesOf(const ItemDef& d) const { Texts s{"open", "parts", "repair", "close"}; if (d.blade) s.push_back("sharp"); return s; }
// 2–4 usterki, każda innego rodzaju i w innej części
Json Game::makeFaults(const ItemDef& d, int n) {
	struct F { std::string p, k; }; if (n < 0) n = 2 + (d.value > 157);
	const size_t want = static_cast<size_t>(n); std::vector<F> best; Texts all; for (const FaultOption& p : d.pool) for (const std::string& k : p.kinds) if (!includes(all, k)) all.push_back(k);
	for (int t = 0; t < 40 && best.size() < want; ++t) {
		std::vector<F> out; for (const FaultOption& p : d.pool) if (!p.must.empty()) out.push_back({p.id, p.must});
		Texts kinds = all; shuffle(*this, kinds);
		for (const std::string& k : kinds) {
			if (std::any_of(out.begin(), out.end(), [&](const F& f) { return f.k == k; })) continue;
			std::vector<const FaultOption*> o; for (const FaultOption& p : d.pool) if (includes(p.kinds, k) && std::none_of(out.begin(), out.end(), [&](const F& f) { return f.p == p.id; })) o.push_back(&p);
			if (!o.empty() && out.size() < want) out.push_back({pick(*this, o)->id, k});
		}
		if (out.size() > best.size()) best = std::move(out);
	}
	Json r = Json::array(); for (const F& f : best) r.push(fault(f.p, f.k)); return r;
}
Json Game::makeItem(const std::string& type, const Json& opts) {
	const ItemDef* def = data.item(type); if (!def) return {};
	const ItemDef& d = *def; const bool junk = opts["junk"].truthy(), tutorial = opts["tutorial"].truthy(), night = opts["night"].truthy(), later = stat(S, "restored") >= 3;
	const bool rare = opts["rare"].isNull() ? !junk && !tutorial && chance(*this, .05) : opts["rare"].truthy();
	const bool strip = !d.nopaint && (opts["strip"].isNull() || opts["strip"].truthy());
	const bool rust = night || (!tutorial && chance(*this, d.blade ? .85 : .5)), bath = night || (later && chance(*this, d.blade ? .5 : .4));
	const Json faults = tutorial ? tutorialFaults() : makeFaults(d, night ? 4 : -1);
	double margin = .78 + .15 * rust + .07 * len(faults); margin = margin + rng() * .16 - .08;
	const double value = jsRound(d.value * (.9 + rng() * .2) * (rare ? 2.2 : 1) * (junk ? .55 : 1));
	int v = 0; const int variants = len(d.def["variants"]);
	if (variants) { std::vector<int> unseen; for (int k = 0; k < variants; ++k) if (!includes(S["album"][type]["v"], k)) unseen.push_back(k); v = !unseen.empty() && chance(*this, .75) ? pick(*this, unseen) : roll(*this, variants); }
	add(S, "uid", 1); const int seed = roll(*this, 100000); const bool hidden = rust && !night && chance(*this, .4); const int old = roll(*this, 8), story = roll(*this, len(d.def["stories"]));
	return object({{"id", S["uid"]}, {"v", v}, {"type", type}, {"seed", seed}, {"rare", rare}, {"junk", junk}, {"stages", texts(stagesOf(d))}, {"strip", strip}, {"rust", rust ? Json(bath ? "bath" : "rust") : Json()}, {"faults", faults}, {"hidden", hidden ? Json("rust") : Json()}, {"old", old}, {"color", Json()}, {"value", value},
		{"price", junk || tutorial ? 0. : std::max(5., jsRound(value / (1 + margin)))}, {"at", 0}, {"scores", Json::array()}, {"prog", Json()}, {"stars", 0}, {"story", story}, {"tutorial", tutorial}});
}

/* ---------- targ ---------- */
void Game::newMarket() {
	const Defs all = openItems(); std::vector<Json> out; Texts cats; const Json order = S["order"];
	const auto put = [&](const ItemDef& d, const Json& o) { cats.push_back(d.cat); out.push_back(makeItem(d.id, o)); };
	const ItemDef* asked = order.isObject() ? data.item(order["type"].str()) : nullptr;
	if (asked && chance(*this, .6)) { Json o = Json::object(); if (!order["color"].isNull()) o.set("strip", true); put(*asked, o); }
	while (out.size() < static_cast<size_t>(LOTS)) {
		Defs p, q; for (const ItemDef* d : all) if (std::none_of(out.begin(), out.end(), [&](const Json& o) { return o["type"].str() == d->id; })) p.push_back(d);
		if (p.empty()) p = all;
		for (const ItemDef* d : p) if (!includes(cats, d->cat)) q.push_back(d);
		put(draw(*this, q.empty() ? p : q), Json::object());
	}
	if (stat(S, "restored") >= 3) {
		const auto cheaper = [](Json& i, double k) { i.set("price", std::max(5., jsRound(i["price"].num() * k))); };
		std::vector<Json*> plain; for (Json& i : out) if (!(asked && i["type"].str() == asked->id) && !i["rare"].truthy()) plain.push_back(&i);
		shuffle(*this, plain);
		if (!plain.empty() && chance(*this, .3)) { Json& i = *plain.back(); plain.pop_back(); i.set("hot", 1); cheaper(i, .45); }
		const auto odd = std::find_if(plain.begin(), plain.end(), [&](const Json* i) { return !includes(S["odds"], (*i)["type"].str()); });
		if (odd != plain.end() && chance(*this, .38)) { Json& i = **odd; i.set("odd", 1); cheaper(i, .75); plain.erase(odd); }
		if (!plain.empty() && chance(*this, .45)) trace(*this, *plain[0]);
	}
	shuffle(*this, out); list(S, "market") = std::move(out);
}
// Na kreskę: biorę bez pieniędzy, płacę 20% więcej po sprzedaży. Jedna taka rzecz naraz.
double Game::creditPrice(const Json& i) const { return std::ceil(i["price"].num() * 1.2); }
bool Game::hasDebt() const { for (const char* k : {"stock", "shelf"}) for (const Json& i : S[k].items()) if (i["owed"].truthy()) return true; return false; }
Json Game::buy(int uid, bool credit) {
	Json* i = byUid(list(S, "market"), uid); if (!i || (*i)["sold"].truthy() || stockSize(S) >= STOCK_MAX || (credit ? hasDebt() : S["coins"].num() < (*i)["price"].num())) return {};
	Json n = *i; if (credit) { const double p = creditPrice(*i); n.set("price", p); n.set("owed", p); } else add(S, "coins", -(*i)["price"].num());
	i->set("sold", true); add(S.set("stats"), "bought", 1); list(S, "stock").push_back(n); return n;
}
Json Game::junkItem() { Defs o; const Json& r = S["recent"]; for (const ItemDef* d : openItems()) if (r[0].str() != d->id && r[1].str() != d->id) o.push_back(d); return makeItem(draw(*this, o).id, object({{"junk", true}})); }
bool Game::canJunk() const { for (const Json& i : S["stock"].items()) if (i["junk"].truthy() && !i["done"].truthy()) return false; return stockSize(S) < STOCK_MAX; }
bool Game::takeJunk() { if (!canJunk()) return false; Json i = junkItem(); list(S, "stock").push_back(std::move(i)); return true; }
bool Game::canNextDay() const { if (S["worked"].num() > 0) return true; for (const Json& i : S["market"].items()) if (!i["sold"].truthy()) return false; return true; }
Json Game::nextDay() {
	add(S, "day", 1); S.set("worked", 0); Json ev = Json::array();
	const Json mail = S["mail"]; for (const Json& m : mail.items()) { gain(S, m["pay"].num()); Json e = object({{"k", "mail"}}); for (const Json::Member& f : m.members()) e.set(f.first, f.second); ev.push(std::move(e)); }
	S.set("mail", Json::array());
	if (S["heat"].truthy()) { if (chance(*this, .35)) { const double fine = std::min(S["coins"].num(), jsRound(S["heat"].num() * .5)); add(S, "coins", -fine); ev.push(object({{"k", "kontrola"}, {"fine", fine}})); } S.set("heat", 0); }
	if (!S["parcel"].truthy() && stat(S, "restored") >= 3 && chance(*this, .4)) {
		const int count = len(data.gra["LETTERS"]); std::vector<int> l; for (int k = 0; k < count; ++k) if (!includes(S["letters"], k)) l.push_back(k);
		if (l.empty()) { S.set("letters", Json::array()); for (int k = 0; k < count; ++k) l.push_back(k); }
		const int k = pick(*this, l); Json i = makeItem(draw(*this, openItems()).id, object({{"rare", false}})); i.set("price", 0); S.set("letters").push(k); S.set("parcel", object({{"l", k}, {"item", i}})); ev.push(object({{"k", "paczka"}}));
	}
	newMarket(); if (!S["order"].truthy() && stat(S, "sold") >= 1) newOrder();
	return ev;
}

/* ---------- zagadki, podejrzany towar, paczki, zlecenie nocy ---------- */
std::vector<std::string> Game::marksOf(const Json& i) const { Texts o; const Json& t = data.gra["TRAITS"][i["clue"]["who"].str()]; for (int k = 0; k < i["clue"]["got"].integer() && k < len(t); ++k) o.push_back(t[k].str()); return o; }
std::vector<std::string> Game::suspects(const Json& i) const {
	const Json& all = data.gra["TRAITS"]; const std::string w = i["clue"]["who"].str(); if (!all.has(w)) return {};
	Texts like, l{w}; const int64_t seed = i["seed"].integer(); const auto order = [&](size_t at, int64_t mul, int64_t mod) { return [=](const std::string& a, const std::string& b) { return static_cast<unsigned char>(a[at]) * mul % mod < static_cast<unsigned char>(b[at]) * mul % mod; }; };
	for (const Json::Member& m : all.members()) { bool some = false; for (int n = 0; n < len(m.second); ++n) some = some || m.second[n] == all[w][n]; if (some && m.first != w) like.push_back(m.first); }
	std::stable_sort(like.begin(), like.end(), order(1, seed, 7)); for (size_t k = 0; k < like.size() && k < 3; ++k) l.push_back(like[k]);
	std::stable_sort(l.begin(), l.end(), order(0, seed + 3, 11)); return l;
}
int Game::cluePay(const Json& i) const { return toInt(jsRound(estimate(i) * 1.55)); }
Json Game::guess(int uid, const std::string& who) {
	Json* p = findStock(uid); if (!p || !(*p)["done"].truthy() || !(*p)["clue"].truthy()) return {};
	const std::string owner = (*p)["clue"]["who"].str(); if (owner != who) { p->erase("clue"); p->set("miss", 1); return object({{"ok", false}, {"who", owner}}); }
	const Json i = *p; const int pay = cluePay(i); drop(S, uid); gain(S, pay - i["owed"].num(), pay); add(S.set("stats"), "found", 1); return object({{"ok", true}, {"who", who}, {"pay", pay}, {"i", i}});
}
// Podejrzany towar: oddać, spytać Handlarza albo sprzedać po cichu i liczyć na szczęście
int Game::hotPay(const std::string& how, const Json& i) const { return toInt(jsRound(estimate(i) * (how == "oddaj" ? .5 : how == "handlarz" ? .72 : 0))); }
Json Game::settleHot(int uid, const std::string& how) {
	const Json* p = findStock(uid); if (!p || !(*p)["done"].truthy() || !(*p)["hot"].truthy()) return {};
	if (how == "cicho") { if (!toShelf(uid)) return {}; byUid(list(S, "shelf"), uid)->set("hot", 2); return object({{"pay", 0}}); }
	if (how != "oddaj" && how != "handlarz") return {};
	const int pay = hotPay(how, *p); const double owed = (*p)["owed"].num(); drop(S, uid); gain(S, pay - owed, pay); add(S.set("stats"), "sold", 1); if (how == "oddaj") add(S.set("stats"), "honest", 1);
	return object({{"pay", pay}});
}
// Paczka od nieznajomego: list, darmowa rzecz i odpowiedź następnej nocy
Json Game::openParcel() {
	if (!S["parcel"].truthy() || stockSize(S) >= STOCK_MAX) return {};
	Json p = S["parcel"]; S.set("parcel", Json()); p.set("item").set("letter", p["l"]); list(S, "stock").push_back(p["item"]); return p;
}
Json Game::sendBack(int uid) {
	const Json* i = findStock(uid); if (!i || !(*i)["done"].truthy() || (*i)["letter"].isNull()) return {};
	const double pay = jsRound(estimate(*i) * .85); S.set("mail").push(object({{"l", (*i)["letter"]}, {"pay", pay}, {"type", (*i)["type"]}})); drop(S, uid); add(S.set("stats"), "sent", 1); return object({{"pay", pay}});
}
// Zlecenie nocy: jedna mocno zniszczona rzecz na każdy dzień kalendarza
Json Game::nightJob() {
	if (stat(S, "restored") < 2) return {};
	const std::string d = today();
	if (S["night"]["d"].str() != d) { int h = 7; for (const char c : d) h = (h * 31 + static_cast<unsigned char>(c)) % 100003; const Defs o = openItems(); const ItemDef& t = *o[static_cast<size_t>(h) % o.size()]; S.set("night", object({{"d", d}, {"type", t.id}, {"pay", jsRound(t.value * 1.9)}})); }
	return S["night"];
}
bool Game::takeNight() {
	const Json n = nightJob(); if (!n.isObject() || n["taken"].truthy() || stockSize(S) >= STOCK_MAX) return false;
	Json i = makeItem(n["type"].str(), object({{"strip", true}, {"rare", false}, {"night", true}})); if (!i.isObject()) return false;
	i.set("price", 0); i.set("night", n["pay"]); S.set("night").set("taken", 1); std::vector<Json>& l = list(S, "stock"); l.insert(l.begin(), std::move(i)); return true; // od razu na stole, jak w main.js
}
Json Game::returnNight(int uid) {
	const Json* p = findStock(uid); if (!p || !(*p)["done"].truthy() || !(*p)["night"].truthy()) return {};
	const Json i = *p; const double pay = jsRound(i["night"].num() * (i["stars"].integer() == 3 ? 1.15 : 1)); drop(S, uid); gain(S, pay); add(S.set("stats"), "nights", 1); return object({{"pay", pay}, {"i", i}});
}

/* ---------- kolekcje, wykończenie, koniec naprawy ---------- */
Vec2 Game::progressOf(const Json& c) const {
	const Json& album = S["album"]; if (c["odd"].truthy()) return {static_cast<double>(std::min(c["odd"].integer(), len(S["odds"]))), c["odd"].num()};
	if (c["set"].isArray()) { int n = 0; for (const Json& t : c["set"].items()) n += album[t.str()].isObject(); return {static_cast<double>(n), static_cast<double>(len(c["set"]))}; }
	const ItemDef* d = data.item(c["of"].str()); const int n = d ? len(d->def["variants"]) : 0; return {static_cast<double>(std::min(n, len(album[c["of"].str()]["v"]))), static_cast<double>(n)};
}
Json Game::claimSets() {
	Json l = Json::array(); for (const Json& c : data.gra["COLLECTIONS"].items()) { const Vec2 p = progressOf(c); if (p.x >= p.y && !includes(S["sets"], c["id"].str())) l.push(c); }
	for (const Json& c : l.items()) { S.set("sets").push(c["id"]); gain(S, c["gold"].num()); }
	return l;
}
bool Game::keepVise(int uid) {
	const Json* i = findStock(uid); if (!i || !(*i)["done"].truthy() || (*i)["type"].str() != "imadlo" || S["vise"].truthy()) return false;
	S.set("coins", std::max(0., S["coins"].num() - (*i)["owed"].num())); drop(S, uid); S.set("vise", 1); return true;
}
// Jak nowe czy z patyną: patyna zostawia starą farbę i rdzawy nalot, więc części tylko się myje
void Game::setFinish(Json& i, const std::string& how) { i.set("finish", how); if (how == "patyna") { const Json strip = i["strip"]; i.set("chip", strip); i.set("strip", false); i.set("rust", Json()); i.set("hidden", Json()); } }
Json Game::finishItem(Json& i) {
	const ItemDef* d = data.item(i["type"].str()); if (!d || i["done"].truthy()) return Json::array();
	double sum = 0; for (Json& s : i.set("scores").items()) { if (!(s.num() >= 0 && s.num() <= 1)) s = Json(s.num() > 1 ? 1 : 0); sum += s.num(); }
	const double avg = sum / std::max(1, len(i["scores"])); const int stars = avg >= .93 ? 3 : avg >= .8 ? 2 : 1;
	i.set("stars", stars); i.set("done", true); i.set("prog", Json()); i.set("at", len(i["stages"])); add(S, "worked", 1); add(S.set("stats"), "restored", 1);
	Json& a = S.set("album").set(d->id); if (!a.isObject()) a = object({{"n", 0}, {"best", 0}, {"top", 0}});
	add(a, "n", 1); if (i["rare"].truthy()) a.set("rare", 1);
	if (d->def["variants"].isArray() && !includes(a["v"], i["v"].integer())) a.set("v").push(i["v"].integer());
	if (i["odd"].truthy() && !includes(S["odds"], d->id)) S.set("odds").push(d->id);
	if (!a["snap"].isObject() || stars >= a["best"].integer() || i["rare"].truthy()) a.set("snap", Json(i));
	a.set("best", std::max(a["best"].integer(), stars));
	Json recent = Json::array(); recent.push(d->id); const int most = std::max(1, std::min(6, static_cast<int>(openItems().size()) - 3));
	for (const Json& t : S["recent"].items()) if (t.str() != d->id && len(recent) < most) recent.push(t);
	S.set("recent", std::move(recent)); return unlock();
}
// Kolejne źródła towaru po odpowiedniej liczbie napraw
Json Game::unlock() {
	Json n = Json::array(); for (const Json& c : data.gra["CATEGORIES"].items()) if (stat(S, "restored") >= c["at"].integer() && !includes(S["cats"], c["id"].str())) n.push(c);
	for (const Json& c : n.items()) { S.set("cats").push(c["id"]); freshStock(*this, c["id"].str()); }
	return n;
}

/* ---------- zamówienia i zlecenia ---------- */
void Game::newOrder() {
	const ItemDef& d = *pick(*this, openItems()); Json color; if (!d.nopaint && chance(*this, .5)) color = Json(roll(*this, colorsOpen()));
	const Json line = pick(*this, data.gra["ORDER_LINES"].items()); S.set("order", object({{"type", d.id}, {"color", color}, {"line", line}, {"pay", jsRound(d.value * (color.isNull() ? 1.5 : 1.75) * decorMul())}}));
}
bool Game::fitsOrder(const Json& i) const {
	const Json& o = S["order"]; return o.isObject() && i["done"].truthy() && !i["job"].truthy() && !i["night"].truthy() && i["letter"].isNull() && !(i["hot"].isNumber() && i["hot"].num() == 1) && i["type"].str() == o["type"].str() && (o["color"].isNull() || hasColor(i, o["color"].integer()));
}
// Kolor zamówienia liczy się, gdy ma go choć jedna pomalowana część
bool Game::hasColor(const Json& i, int c) const { if (i["color"].integer(-1) == c) return true; for (const Json::Member& m : i["colors"].members()) if (m.second.isNumber() && m.second.num() == c) return true; return false; }
Json Game::deliverOrder(int uid) {
	const Json o = S["order"]; const Json* i = findStock(uid); if (!i) i = byUid(list(S, "shelf"), uid);
	if (!i || !fitsOrder(*i)) return {};
	Json r = sell(uid, o["pay"].integer()); S.set("order", Json()); return r;
}
void Game::skipOrder() { S.set("order", Json()); }
Json Game::chapter(const Json& c) const {
	const int n = S["story"][c["id"].str()].integer(); const Json& h = c["story"][n]; const ItemDef* d = h.isObject() ? data.item(h["type"].str()) : nullptr; if (!d || !includes(S["cats"], d->cat)) return {};
	Json r = h; r.set("n", n); return r;
}
bool Game::canJob() const { int n = 0; for (const Json& i : S["stock"].items()) n += i["job"].truthy(); return stockSize(S) < STOCK_MAX && n < 2; }
bool Game::takeJob() {
	if (!S["customer"]["job"].truthy() || !canJob()) return false;
	const Json i = S["customer"]["job"]; list(S, "stock").push_back(i); S.set("customer", Json()); S.set("lastWho", i["job"]["who"]); return true; // lastWho ustawia main.js
}
// Oddanie zlecenia: za trzy gwiazdki napiwek
Json Game::returnJob(int uid) {
	const Json* p = findStock(uid); if (!p || !(*p)["job"].truthy() || !(*p)["done"].truthy()) return {};
	const Json i = *p; const Json& job = i["job"]; const Json* c = byId(data.gra["CUSTOMERS"], job["who"].str()); if (!c) return {};
	const Json h = job["ch"].isNull() ? Json() : (*c)["story"][job["ch"].integer()]; const double pay = job["pay"].num(), tip = i["stars"].integer() == 3 ? jsRound(pay * .15) : 0;
	drop(S, uid); gain(S, pay + tip); add(S.set("stats"), "jobs", 1); if (h.isObject()) S.set("story").set((*c)["id"].str(), job["ch"].integer() + 1);
	const Json line = h.isObject() ? h["out"] : pick(*this, data.gra["JOB_DONE"].items());
	return object({{"c", *c}, {"i", i}, {"tip", tip}, {"pay", pay}, {"line", line}, {"last", h.isObject() && job["ch"].integer() == len((*c)["story"]) - 1}});
}

/* ---------- sprzedaż ---------- */
int Game::estimate(const Json& i) const {
	static constexpr double mul[] = {0, .82, .93, 1.08};
	return toInt(jsRound(i["value"].num() * mul[std::max(0, std::min(3, i["stars"].integer()))] * decorMul() * (i["finish"].str() == "patyna" ? .92 : 1)));
}
int Game::offerFor(const Json& i, const Json& c, bool fav) const {
	const ItemDef* d = data.item(i["type"].str()); if (!d) return 0;
	const std::string& finish = i["finish"].str(); const double pat = c["pat"].num();
	const double m = c["base"].num() + bonus(c["id"].str(), i, *d) + (fav ? .08 : 0) + (includes(S["lastSold"], d->id) ? 0 : .06) + (finish == "patyna" ? pat : finish == "nowe" && pat < 0 ? -pat * .5 : 0);
	return toInt(std::max(std::ceil(i["price"].num() * 1.12) + 3, jsRound(estimate(i) * m * (.95 + rng() * .1))));
}
bool Game::canSpawn() const { return !forSale(*this).empty() || (stat(S, "sold") > 0 && canJob()); }
Json Game::spawnCustomer() {
	const std::vector<const Json*> items = forSale(*this); if (stat(S, "sold") && canJob() && (items.empty() || chance(*this, .38))) return newJob(*this);
	if (items.empty()) return {};
	std::vector<const Json*> who; for (const Json& c : data.gra["CUSTOMERS"].items()) if (c["id"].str() != S["lastWho"].str()) who.push_back(&c);
	const Json& c = *pick(*this, who); const int fav = roll(*this, colorsOpen()); std::vector<double> w; double sum = 0;
	for (const Json* i : items) { w.push_back(1 + 6 * std::max(0., bonus(c["id"].str(), *i, *data.item((*i)["type"].str())))); sum += w.back(); }
	double r = rng() * sum; const Json* t = items[0]; for (size_t k = 0; k < items.size(); ++k) if ((r -= w[k]) < 0) { t = items[k]; break; }
	const Json& color = (*t)["color"]; const int shown = color.isNumber() ? color.integer() : data.item((*t)["type"].str())->nopaint ? -1 : (*t)["old"].integer(-1);
	const int offer = offerFor(*t, c, fav == shown); const Json line = pick(*this, c["lines"].items());
	S.set("customer", object({{"type", c["id"]}, {"item", (*t)["id"]}, {"offer", offer}, {"line", line}})); return S["customer"];
}
void Game::dismiss() { const Json who = S["customer"]["type"]; if (!who.isNull()) S.set("lastWho", who); S.set("customer", Json()); }
Json Game::sell(int uid, int price) {
	Json* p = byUid(list(S, "shelf"), uid); const bool shelf = p != nullptr; if (!p) p = findStock(uid);
	if (!p) return {};
	const Json i = *p; const std::string type = i["type"].str(); if (shelf) *p = Json(); else drop(S, uid);
	gain(S, price - i["owed"].num(), price); add(S.set("stats"), "sold", 1);
	Json last = Json::array(); last.push(type); for (int k = 0; k < 2 && k < len(S["lastSold"]); ++k) last.push(S["lastSold"][k]);
	S.set("lastSold", std::move(last)); if (S["album"].has(type)) { Json& a = S.set("album").set(type); a.set("top", std::max(a["top"].num(), static_cast<double>(price))); }
	if (i["hot"].truthy()) add(S, "heat", price);
	if (S["customer"]["item"].isNumber() && S["customer"]["item"].num() == uid) dismiss();
	return i;
}
bool Game::toShelf(int uid) {
	std::vector<Json>& shelf = list(S, "shelf"); while (static_cast<int>(shelf.size()) < shelfSize()) shelf.push_back(Json());
	const auto k = std::find_if(shelf.begin(), shelf.end(), [](const Json& i) { return i.isNull(); }); const Json* i = findStock(uid); if (k == shelf.end() || !i || !(*i)["done"].truthy() || (*i)["job"].truthy() || (*i)["night"].truthy()) return false;
	*k = *i; drop(S, uid); return true;
}

/* ---------- ulepszenia i nieobecność ---------- */
int Game::upgradeCost(const std::string& kind, const std::string& id) const {
	const Json& gra = data.gra; const auto next = [](const Json& costs, int k) { return k >= 0 && k < len(costs) ? costs[k].integer(-1) : -1; };
	if (kind == "tool") { const Json* t = byId(gra["TOOLS"], id); return t ? next((*t)["costs"], S["tools"][id].integer()) : -1; }
	if (kind == "shelf") return next(gra["SHELF"]["costs"], S["shelves"].integer());
	if (kind == "paint") return next(gra["PAINTS"]["costs"], S["paints"].integer());
	if (kind == "decor") { const Json* c = byId(gra["DECOR"], id); return c && !includes(S["decor"], id) ? (*c)["cost"].integer(-1) : -1; }
	return -1;
}
bool Game::buyUpgrade(const std::string& kind, const std::string& id) {
	const int c = upgradeCost(kind, id); if (c < 0 || S["coins"].num() < c) return false;
	add(S, "coins", -c); if (kind == "tool") add(S.set("tools"), id.c_str(), 1); else if (kind == "shelf") add(S, "shelves", 1); else if (kind == "paint") add(S, "paints", 1); else S.set("decor").push(id);
	return true;
}
// Sprzedaż pod nieobecność: najwyżej 3 rzeczy, mniej więcej jedna na 20 minut.
Json Game::away(int64_t ms) {
	const int64_t n = std::min<int64_t>(3, ms / 1200000); if (n < 1) return {};
	std::vector<int> ids; for (const Json* i : forSale(*this)) if (static_cast<int64_t>(ids.size()) < n) ids.push_back((*i)["id"].integer());
	Json sold = Json::array();
	for (const int uid : ids) { const Json i = *byUid(list(S, "shelf"), uid); const double price = std::max(std::ceil(i["price"].num() * 1.1) + 2, jsRound(estimate(i) * .92)); sell(uid, toInt(price)); sold.push(object({{"i", i}, {"price", price}})); }
	if (!sold.size()) return {};
	S.set("customer", Json()); return sold;
}
} // namespace dz

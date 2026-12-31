// Testy ekonomii: wczytanie danych, powtórzenie ruchów z js/state.js, setki losowych nocy, uszkodzone zapisy i tempo gry.
// gra <katalog dane> <plik z porownaj.mjs>; DZ_ROZNICA=1 wypisuje stan, który zmienił się przy drugim wczytaniu
#include "DzGame.h"
#include <algorithm>
#include <cstring>
#include <ctime>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>

using namespace dz;
namespace {
int fails = 0;
void expect(bool ok, const std::string& what) { if (!ok && ++fails <= 25) std::cerr << "BŁĄD: " << what << '\n'; }
bool readFile(const std::string& p, std::string& out) { std::ifstream f(p, std::ios::binary); if (!f) return false; std::ostringstream s; s << f.rdbuf(); out = s.str(); return true; }

/* ---------- skrót stanu, taki sam jak w porownaj.mjs ---------- */
std::string canon(const Json& x) {
	switch (x.type()) {
	case Json::Type::Null: return "n"; case Json::Type::Bool: return x.truthy() ? "t" : "f"; case Json::Type::String: return '"' + x.str() + '"';
	case Json::Type::Number: { char b[40]; const double v = x.num(); if (v == std::floor(v)) std::snprintf(b, sizeof b, "%.0f", v == 0 ? 0. : v); else { uint64_t u; std::memcpy(&u, &v, 8); std::snprintf(b, sizeof b, "x%016llx", static_cast<unsigned long long>(u)); } return b; }
	case Json::Type::Array: { std::string o = "["; for (const Json& i : x.items()) { if (o.size() > 1) o += ','; o += canon(i); } return o + ']'; }
	default: { std::map<std::string, const Json*> m; for (const Json::Member& f : x.members()) if (!f.second.isNull()) m[f.first] = &f.second; std::string o = "{"; for (const auto& f : m) { if (o.size() > 1) o += ','; o += f.first; o += ':'; o += canon(*f.second); } return o + '}'; }
	}
}
std::string hash(const std::string& t) { uint32_t a = 2166136261u, b = 5381; for (const char c : t) { const uint8_t u = static_cast<uint8_t>(c); a = (a ^ u) * 16777619u; b = b * 33 + u; } char o[24]; std::snprintf(o, sizeof o, "%08x%08x", a, b); return o; }
Json arr(std::initializer_list<Json> l) { Json a = Json::array(); for (const Json& x : l) a.push(x); return a; }
Json texts(const std::vector<std::string>& l) { Json a = Json::array(); for (const std::string& x : l) a.push(x); return a; }
Json pairOf(Vec2 v) { return arr({v.x, v.y}); }

std::vector<std::pair<std::string, std::string>> goals(const GameData& d) {
	std::vector<std::pair<std::string, std::string>> o; for (const Json& t : d.gra["TOOLS"].items()) o.emplace_back("tool", t["id"].str());
	o.emplace_back("shelf", ""); o.emplace_back("paint", ""); for (const Json& t : d.gra["DECOR"].items()) o.emplace_back("decor", t["id"].str());
	return o;
}
std::vector<const Json*> all(const Game& g) { std::vector<const Json*> o; for (const char* k : {"stock", "shelf", "market"}) for (const Json& i : g.S[k].items()) if (i.isObject()) o.push_back(&i); return o; }
int shownColor(const GameData& d, const Json& i) { return i["color"].isNumber() ? i["color"].integer() : d.item(i["type"].str())->nopaint ? -1 : i["old"].integer(-1); }

/* ---------- tempo, jak w tests/economy.mjs ---------- */
struct Pace { double min = 0; int items = 0; double first = 0; };
Pace pace(const GameData& d, int seed, int64_t now) {
	Game g(d, 1); g.now = [now] { return now; }; g.rng = Rng(static_cast<uint64_t>(seed)); g.fresh(); Json& S = g.S; Pace r; const auto ids = goals(d);
	while (r.items < 2000) {
		int best = -1; std::pair<std::string, std::string> goal; const auto next = [&] { best = -1; for (const auto& i : ids) { const int c = g.upgradeCost(i.first, i.second); if (c >= 0 && (best < 0 || c < best)) { best = c; goal = i; } } };
		next(); if (best < 0) break;
		if (S["customer"].isNull() && g.canSpawn()) g.spawnCustomer();
		if (!S["customer"]["job"].isNull()) g.takeJob();
		int id = 0; for (const Json& i : S["stock"].items()) if (!id && !i["done"].truthy()) id = i["id"].integer();
		std::vector<int> m; if (!id) for (const Json& i : S["market"].items()) if (!i["sold"].truthy()) m.push_back(i["id"].integer());
		for (const bool credit : {false, true}) for (const int i : m) if (!id && !g.buy(i, credit).isNull()) id = i;
		if (!id) { Json i = g.junkItem(); id = i["id"].integer(); S.set("stock").push(i); }
		Json& it = *g.findStock(id); double lvl = 0; for (const Json::Member& t : S["tools"].members()) lvl += t.second.num();
		lvl /= 18; r.min += (static_cast<double>(it["stages"].size()) * .5 + 2 + static_cast<double>(it["faults"].size()) * .75 + .8) * (1 - .4 * lvl); it.set("scores", arr({1})); g.finishItem(it);
		if (it["job"].truthy()) g.returnJob(id); else if (g.fitsOrder(it)) g.deliverOrder(id); else g.toShelf(id);
		if (S["customer"].isNull()) g.spawnCustomer();
		if (const Json c = S["customer"]; !c["item"].isNull()) g.sell(c["item"].integer(), c["offer"].integer());
		r.min += .3; ++r.items; expect(S["coins"].num() >= 0, "dług w teście tempa");
		next(); if (best >= 0 && S["coins"].num() >= best + 60) { g.buyUpgrade(goal.first, goal.second); if (r.first == 0) r.first = r.min; }
		if (g.canNextDay()) g.nextDay();
	}
	expect(r.items < 2000, "nie da się wszystkiego odblokować"); return r;
}

/* ---------- powtórzenie ruchów z JavaScriptu ---------- */
void replay(const GameData& d, const std::string& file) {
	std::ifstream f(file); std::string line; Game g(d, 1); Json& S = g.S; int64_t now = 1798660800000; int run = 0, at = 0, total = 0, broken = -1; std::vector<Pace> paces;
	const auto date = [&] { const std::time_t t = static_cast<std::time_t>(now / 1000); char b[16]; std::strftime(b, sizeof b, "%Y-%m-%d", std::gmtime(&t)); return std::string(b); };
	g.now = [&] { return now; }; g.today = date;
	while (std::getline(f, line)) {
		Json o; if (!Json::parse(line, o)) { expect(false, "zły wiersz ruchów"); return; }
		const std::string n = o[0].str(); const Json& a = o[1]; const int id = a[0].integer(); Json r, gone; const auto stock = [&]() -> Json& { return *g.findStock(id); };
		if (n == "start") { run = id; at = 0; } else ++at;
		if (run == broken && n != "tempo") continue; // po pierwszej różnicy dalszy ciąg tej rozgrywki nic nie mówi
		if (n == "start") { now = static_cast<int64_t>(a[1].num()); g.rng = Rng(static_cast<uint64_t>(id)); g.fresh(); }
		else if (n == "czas") { now += static_cast<int64_t>(a[0].num()); r = date(); } else if (n == "buy") r = g.buy(id, a[1].truthy()); else if (n == "junk") r = g.takeJunk(); else if (n == "day") r = g.nextDay();
		else if (n == "slady") stock().set("clue").set("got", a[1]); else if (n == "kolor") { stock().set("color", a[1]); Json& c = stock().set("colors"); if (!c.isObject()) c = Json::object(); c.set(a[2].str(), a[1]); }
		else if (n == "finish") g.setFinish(stock(), a[1].str()); else if (n == "done") { stock().set("scores", a[1]); r = g.finishItem(stock()); }
		else if (n == "takejob") r = g.takeJob(); else if (n == "givejob") r = g.returnJob(id); else if (n == "shelf") r = g.toShelf(id); else if (n == "deliver") r = g.deliverOrder(id); else if (n == "skip") g.skipOrder();
		else if (n == "spawn") r = g.spawnCustomer(); else if (n == "accept") { const Json c = S["customer"]; r = g.sell(c["item"].integer(), c["offer"].integer()); } else if (n == "dismiss") g.dismiss();
		else if (n == "guess") r = g.guess(id, a[1].str()); else if (n == "hot") r = g.settleHot(id, a[1].str()); else if (n == "parcel") r = g.openParcel(); else if (n == "back") r = g.sendBack(id);
		else if (n == "night") r = g.nightJob(); else if (n == "takenight") r = g.takeNight(); else if (n == "givenight") r = g.returnNight(id); else if (n == "sets") r = g.claimSets(); else if (n == "vise") r = g.keepVise(id); else if (n == "up") r = g.buyUpgrade(a[0].str(), a[1].str());
		else if (n == "zapis") { const std::string t = g.save(); now += static_cast<int64_t>(a[0].num()); g.load(t, &gone); r = arr({gone, g.newCats}); }
		else if (n == "wczytaj") { g.rng = Rng(static_cast<uint64_t>(a[1].num())); g.load(a[0].str(), &gone); r = arr({gone, g.newCats}); } else if (n == "reset") g.reset(); else if (n == "monety") S.set("coins", a[0]);
		else if (n == "pytaj") {
			const Json& c = d.gra["CUSTOMERS"][id % 6]; Json things = Json::array(), costs = Json::array(), sets = Json::array(), told = Json::array(), open = Json::array();
			for (const Json* i : all(g)) things.push(arr({g.nameOf(*i), g.estimate(*i), g.creditPrice(*i), g.cluePay(*i), g.hotPay("oddaj", *i), g.hotPay("handlarz", *i), texts(g.marksOf(*i)), texts(g.suspects(*i)), g.fitsOrder(*i), g.hasColor(*i, id % 5), g.offerFor(*i, c, id % 5 == shownColor(d, *i))}));
			for (const auto& i : goals(d)) costs.push(g.upgradeCost(i.first, i.second));
			for (const Json& i : d.gra["COLLECTIONS"].items()) sets.push(pairOf(g.progressOf(i)));
			const Json night = g.nightJob(); for (const Json& i : d.gra["CUSTOMERS"].items()) told.push(g.chapter(i));
			for (const ItemDef* i : g.openItems()) open.push(i->id);
			r = Json::object(); r.set("rzeczy", things); r.set("ceny", costs); r.set("zestawy", sets); r.set("noc", night); r.set("rozdzialy", told); r.set("reszta", arr({g.decorMul(), g.colorsOpen(), g.shelfSize(), g.hasDebt(), g.canJunk(), g.canNextDay(), g.canJob(), g.canSpawn(), open}));
		} else if (n == "siatka") {
			r = Json::array(); for (const ItemDef& t : d.items) {
				Json l = arr({texts(g.stagesOf(t))});
				for (int stars = 1; stars < 4; ++stars) for (const char* fin : {"", "nowe", "patyna"}) for (const int color : {-1, 2}) {
					Json i = Json::object(); i.set("type", t.id); i.set("value", t.value * (stars == 2 ? 2.2 : 1)); i.set("price", std::floor(t.value / 2 + .5)); i.set("stars", stars); if (*fin) i.set("finish", fin);
					if (color >= 0) i.set("color", color);
					i.set("old", 1); i.set("rare", stars == 2); i.set("done", true); l.push(g.estimate(i)); l.push(g.creditPrice(i)); int k = 0; for (const Json& c : d.gra["CUSTOMERS"].items()) l.push(g.offerFor(i, c, k++ == shownColor(d, i)));
				}
				r.push(l);
			}
		} else if (n == "usterki") {
			r = Json::array(); for (const Json::Member& q : d.gra["FAULTS"].members()) for (const Json::Member& k : d.gra["KINDS"].members()) { Json st = Json::array(); for (const Step& s : stepsFor(d, q.first, k.first)) st.push(arr({s.g, s.tool})); r.push(arr({st, faultText(d, q.first, k.first)})); }
		} else if (n == "tempo") { const Pace p = pace(d, id, now); paces.push_back(p); r = arr({p.min, p.items, p.first}); }
		else expect(false, "nieznany ruch " + n);
		const std::string cr = canon(r), cs = o[3].str().empty() ? "" : canon(S); ++total;
		if (hash(cr) != o[2].str() || (!cs.empty() && hash(cs) != o[3].str())) {
			broken = run; expect(false, "inaczej niż w JS: rozgrywka " + std::to_string(run) + ", ruch " + std::to_string(at) + " " + n + (hash(cr) != o[2].str() ? " (wynik)" : " (stan)")); std::ofstream(file + ".cpp." + std::to_string(run) + ".txt") << cr << '\n' << canon(S) << '\n';
		}
	}
	expect(total > 5000 && paces.size() >= 21, "za mało ruchów do porównania"); if (paces.size() < 21) return;
	const auto mid = [&](auto key) { std::vector<double> v; for (const Pace& p : paces) v.push_back(key(p)); std::sort(v.begin(), v.end()); return v[v.size() / 2]; }; const double h = mid([](const Pace& p) { return p.min / 60; });
	std::printf("zgodność z js/state.js: %d ruchów i wyliczeń\ntempo: pełne odblokowanie po %.1f h (mediana), %.0f przedmiotów, pierwsze ulepszenie po %.1f min\n", total, h, mid([](const Pace& p) { return static_cast<double>(p.items); }), mid([](const Pace& p) { return p.first; })); expect(h > 6 && h < 10, "tempo gry daleko od 7,8 h");
}

/* ---------- niezmienniki ---------- */
void sane(const Game& g, const std::string& where) {
	const Json& S = g.S; const auto bad = [&](bool ok, const char* w) { expect(ok, where + ": " + w); };
	bad(S["coins"].isNumber() && S["coins"].num() >= 0 && S["coins"].num() == std::floor(S["coins"].num()), "monety ujemne albo ułamkowe"); bad(S["stock"].size() <= 6, "za dużo rzeczy w warsztacie"); bad(static_cast<int>(S["shelf"].size()) <= 8, "za długa półka");
	bad(S["worked"].num() >= 0 && S["day"].num() >= 1 && S["heat"].num() >= 0, "licznik poniżej zera"); bad(S["cats"].size() >= 1, "brak działów");
	std::set<int> ids; int owed = 0;
	std::vector<const Json*> l = all(g); if (S["parcel"].isObject()) l.push_back(&S["parcel"]["item"]);
	if (S["customer"]["job"].isObject()) l.push_back(&S["customer"]["job"]);
	for (const Json* p : l) {
		const Json& i = *p; const ItemDef* d = g.data.item(i["type"].str()); if (!d) { bad(false, "nieznany przedmiot"); continue; }
		bad(i["sold"].truthy() || ids.insert(i["id"].integer()).second, "powtórzony numer rzeczy"); bad(i["id"].integer() >= 1 && i["id"].integer() <= S["uid"].integer(), "numer rzeczy spoza licznika"); bad(!g.nameOf(i).empty(), "rzecz bez nazwy"); bad(i["value"].num() > 0 && i["price"].num() >= 0, "zła cena");
		bad(i["at"].num() >= 0 && i["at"].num() <= static_cast<double>(i["stages"].size()) && i["stages"].size() >= 4 && i["stages"][1].str() == "parts", "złe etapy"); bad(i["story"].integer(-1) >= 0 && i["story"].num() < static_cast<double>(d->def["stories"].size()), "zła historia"); bad(!(d->nopaint && i["strip"].truthy()), "malowanie niemalowanej rzeczy");
		std::set<std::string> ps, ks; for (const Json& f : i["faults"].items()) { ps.insert(f["p"].str()); ks.insert(f["k"].str()); if (i["at"].integer() < 2) bad(d->part(f["p"].str()) != nullptr, "usterka nieznanej części"); }
		bad(i["faults"].size() <= 5 && (i["at"].integer() > 0 || i["done"].truthy() || i["faults"].size() >= 1), "zła liczba usterek"); owed += i["owed"].truthy();
		if (i["done"].truthy()) { const int e = g.estimate(i); bad(e > 0, "wycena zero"); for (const Json& c : g.data.gra["CUSTOMERS"].items()) bad(g.offerFor(i, c, false) > i["price"].num(), "oferta poniżej zakupu"); }
	}
	bad(owed <= 1, "dwie rzeczy na kreskę");
	for (const Json& i : S["shelf"].items()) bad(i.isNull() || (i["done"].truthy() && !i["job"].truthy() && !i["night"].truthy()), "na półce coś, czego nie wolno sprzedać");
	if (const Json& c = S["customer"]; !c.isNull() && c["job"].isNull()) { bool here = false; for (const Json& i : S["shelf"].items()) here = here || (i.isObject() && i["id"] == c["item"]); bad(here, "klient chce rzeczy, której nie ma"); }
}

/* ---------- losowy gracz ---------- */
void night(Game& g, Rng& R, bool strict) {
	Json& S = g.S; const auto p = [&](double x) { return R() < x; }; const auto ids = [&](const char* k, bool done) { std::vector<int> o; for (const Json& i : S[k].items()) if (i.isObject() && i["done"].truthy() == done && !i["sold"].truthy()) o.push_back(i["id"].integer()); return o; };
	g.nightJob(); if (p(.3)) g.takeNight();
	if (p(.6)) g.openParcel();
	for (const int id : ids("market", false)) if (p(.4)) { const double c = S["coins"].num(); const Json i = g.buy(id, p(.2)); if (!i.isNull()) expect(i["owed"].truthy() ? S["coins"].num() == c : S["coins"].num() == c - i["price"].num(), "zła zapłata za towar"); }
	if (p(.4)) g.takeJunk();
	for (const int id : ids("stock", false)) {
		if (!p(.75)) continue;
		Json& i = *g.findStock(id); if (strict) { std::set<std::string> ps, ks; for (const Json& f : i["faults"].items()) { ps.insert(f["p"].str()); ks.insert(f["k"].str()); } const size_t n = i["faults"].size(); expect(n >= 2 && n <= 4 && ps.size() == n && ks.size() == n, "usterki mają być różne, 2 do 4"); }
		if (i["clue"].isObject()) i.set("clue").set("got", 3);
		if (p(.6)) g.setFinish(i, p(.5) ? "patyna" : "nowe");
		if (i["strip"].truthy() && p(.5)) i.set("color", R.below(g.colorsOpen()));
		Json s = Json::array(); for (int k = R.below(6); k >= 0; --k) s.push(.6 + .4 * R());
		i.set("scores", s); const int done = S["stats"]["restored"].integer(); g.finishItem(i); expect(S["stats"]["restored"].integer() == done + 1 && i["stars"].integer() >= 1 && i["stars"].integer() <= 3, "zły koniec naprawy"); g.finishItem(i); expect(S["stats"]["restored"].integer() == done + 1, "drugi koniec tej samej naprawy");
	}
	g.claimSets();
	for (const int id : ids("stock", true)) {
		const Json i = *g.findStock(id); const double c = S["coins"].num(); Json r;
		if (i["job"].truthy()) { r = g.returnJob(id); expect(S["coins"].num() > c, "zlecenie bez zapłaty"); } else if (i["night"].truthy()) { r = g.returnNight(id); expect(S["coins"].num() > c, "zlecenie nocy bez zapłaty"); } else if (!i["letter"].isNull() && p(.8)) r = g.sendBack(id);
		else if (i["hot"].truthy() && p(.8)) r = g.settleHot(id, p(.4) ? "oddaj" : p(.5) ? "handlarz" : "cicho"); else if (i["clue"].truthy() && p(.8)) { const auto l = g.suspects(i); expect(l.size() == 4, "ma być czterech podejrzanych"); r = g.guess(id, l[static_cast<size_t>(R.below(4))]); }
		else if (g.fitsOrder(i)) { const double pay = S["order"]["pay"].num(); r = g.deliverOrder(id); expect(S["coins"].num() == c + pay - i["owed"].num() && S["order"].isNull(), "zła zapłata za zamówienie"); } else if (i["type"].str() == "imadlo") g.keepVise(id); else g.toShelf(id);
	}
	for (int k = 0; k < 4; ++k) {
		if (S["customer"].isNull() && g.canSpawn()) expect(!g.spawnCustomer().isNull(), "klient nie przyszedł");
		const Json c = S["customer"]; if (c.isNull()) continue;
		if (p(.2)) g.dismiss(); else if (c["job"].isObject()) { if (!g.takeJob()) g.dismiss(); } else { const double m = S["coins"].num(); g.sell(c["item"].integer(), c["offer"].integer()); expect(S["coins"].num() > m || !strict, "sprzedaż bez zysku"); }
	}
	const auto up = goals(g.data); const auto& u = up[static_cast<size_t>(R.below(static_cast<int>(up.size())))]; const int cost = g.upgradeCost(u.first, u.second); const double c = S["coins"].num(); if (g.buyUpgrade(u.first, u.second)) expect(cost >= 0 && S["coins"].num() == c - cost, "zła cena ulepszenia"); else expect(cost < 0 || c < cost, "nie da się kupić ulepszenia");
	if (g.canNextDay()) { g.nextDay(); expect(S["market"].size() == 4, "na targu mają być cztery rzeczy"); }
}
void nights(const GameData& d) {
	int played = 0; std::set<std::string> cats, items, sets; int found = 0, mail = 0, vise = 0, jobs = 0, story = 0;
	for (int seed = 1; seed <= 40; ++seed) {
		Game g(d, static_cast<uint64_t>(seed) * 7919); Rng R(static_cast<uint64_t>(seed)); int64_t now = 1798660800000; g.now = [&] { return now; }; g.today = [&] { return "2027-01-" + std::to_string(10 + now / 86400000 % 20); };
		for (int n = 0; n < 15; ++n, ++played) {
			now += 86400000; night(g, R, true); sane(g, "ziarno " + std::to_string(seed) + " noc " + std::to_string(n));
			if (n % 5 == 4) { const std::string t = g.save(), a = canon(g.S); Json gone; expect(g.load(t, &gone) && gone.isNull(), "zapis się nie wczytał"); expect(canon(g.S) == a, "zapis po wczytaniu wygląda inaczej"); }
		}
		for (const Json::Member& a : g.S["album"].members()) items.insert(a.first);
		for (const Json& c : g.S["cats"].items()) cats.insert(c.str());
		for (const Json& c : g.S["sets"].items()) sets.insert(c.str());
		found += g.S["stats"]["found"].integer(); mail += g.S["stats"]["sent"].integer(); vise += g.S["vise"].integer(); jobs += g.S["stats"]["jobs"].integer(); for (const Json::Member& s : g.S["story"].members()) story += s.second.integer();
	}
	expect(items.size() == d.items.size() && cats.size() == 8 && !sets.empty() && found && mail && vise && jobs && story, "losowy gracz nie zobaczył całej gry"); std::printf("losowe rozgrywki: %d nocy, %zu różnych przedmiotów, %d zleceń, %d rozdziałów, %d trafionych zagadek, %d odesłanych paczek\n", played, items.size(), jobs, story, found, mail);
}

/* ---------- uszkodzone zapisy ---------- */
Json junk(Rng& R) { switch (R.below(9)) { case 0: return Json(); case 1: return Json(-1); case 2: return Json(1e300); case 3: return Json("krowa"); case 4: return Json::array(); case 5: return Json::object(); case 6: return Json(.5); case 7: return Json(true); default: return Json(R.below(100000)); } }
void spoil(Json& j, Rng& R) {
	const int n = static_cast<int>(j.size()); if (!n || R() < .12) { j = junk(R); return; }
	const size_t k = static_cast<size_t>(R.below(n)); Json& c = j.isArray() ? j.at(k) : j.members()[k].second;
	if (R() < .05) { if (j.isObject()) j.members().erase(j.members().begin() + static_cast<std::ptrdiff_t>(k)); else j.push(Json(c)); } else spoil(c, R);
}
void damaged(const GameData& d) {
	Rng R(5); std::vector<std::string> good; for (int s = 1; s <= 6; ++s) { Game g(d, static_cast<uint64_t>(s)); g.S.set("coins", 2000); for (int n = 0; n < 5 * s; ++n) night(g, R, true); good.push_back(g.save()); }
	int loaded = 0, total = 0; Game g(d, 9); int64_t now = 1798660800000;
	if (const char* z = std::getenv("DZ_ZIARNO")) R = Rng(static_cast<uint64_t>(std::atoi(z)));
	g.now = [&] { return now; }; g.today = [&] { return "2027-01-" + std::to_string(10 + now / 86400000 % 20); };
	for (int t = 0; t < 1200; ++t, ++total) {
		std::string x = good[static_cast<size_t>(R.below(6))]; const int kind = t % 5;
		if (kind == 0) x.resize(static_cast<size_t>(R.below(static_cast<int>(x.size()))));
		else if (kind == 1) for (int k = 0; k < 4; ++k) x[static_cast<size_t>(R.below(static_cast<int>(x.size())))] = static_cast<char>(R.below(256));
		else { Json j; Json::parse(x, j); for (int k = 0; k < 1 + (kind - 2) * 4; ++k) spoil(j.members()[static_cast<size_t>(R.below(static_cast<int>(j.size())))].second, R); j.set("v", 1); x = j.dump(); }
		const bool ok = g.load(x, nullptr); loaded += ok; const std::string w = "uszkodzony zapis " + std::to_string(t); sane(g, w + " po wczytaniu"); if (fails > 20) return;
		if (t % 3 == 0) { night(g, R, false); sane(g, w + " po nocy"); g.S.set("last", g.now()); const std::string a = canon(g.S); expect(g.load(g.S.dump(), nullptr) && canon(g.S) == a, w + ": naprawiony zapis zmienia się przy drugim wczytaniu"); if (std::getenv("DZ_ROZNICA") && canon(g.S) != a) { std::cout << a << '\n' << canon(g.S) << '\n'; return; } }
	}
	expect(!g.load("", nullptr) && g.S["coins"].integer() == 160 && g.S["stock"].size() == 1, "pusty zapis ma dać nową grę"); expect(!g.load(std::string(100000, '['), nullptr), "głębokie zagnieżdżenie"); std::printf("uszkodzone zapisy: %d, z tego %d dało się odzyskać, reszta zaczyna nową grę\n", total, loaded);
}

/* ---------- dane ---------- */
bool loadAll(const std::string& dir, GameData& d) {
	std::string gra, err; if (!readFile(dir + "/gra.json", gra)) { std::cerr << "brak " << dir << "/gra.json\n"; return false; }
	Json j; Json::parse(gra, j); std::vector<std::string> l; for (const Json& id : j["PRZEDMIOTY"].items()) { std::string t; readFile(dir + "/przepisy/" + id.str() + ".json", t); l.push_back(t); }
	if (!loadGameData(gra, l, d, err)) { std::cerr << err << '\n'; return false; }
	size_t parts = 0, spins = 0, wires = 0, overs = 0; for (const ItemDef& i : d.items) {
		std::set<std::string> in; int covers = 0; for (const PartDef& p : i.parts) { ++parts; spins += p.spin.has_value(); wires += p.wire.has_value(); overs += !p.over.empty(); expect(!p.raw.has("bryly"), "bryły zostały w pamięci"); covers += p.raw.has("cover"); expect(p.kind.empty() || p.nrm.x || p.nrm.y || p.nrm.z, "część bez normalnej"); }
		for (const PieceDef& p : i.pieces) for (const std::string& s : p.ids) expect(in.insert(s).second, i.id + ": część w dwóch kawałkach");
		expect(!i.order.empty() && i.pool.size() >= 2 && i.mechO && i.radius > .5, i.id + ": niepełny opis"); expect(covers > 0 || i.pieces.size() > 1, i.id + ": nic nie da się zdjąć");
	}
	expect(d.items.size() == 30 && d.items[0].id == "mlynek" && spins && wires && overs, "niepełne dane");
	const ItemDef& a = *d.item("antykythera"); expect(a.part("ksiezyc") && a.nopaint && std::fabs(a.center.y + .085) < 1e-6 && a.deep == "plyta" && a.cover.at("ksiezyc").size() == 4, "źle wczytana antykythera"); bool orbit = false; for (const ItemDef& i : d.items) for (const PartDef& p : i.parts) orbit = orbit || (p.orbit && i.part(p.orbit->of)); expect(orbit, "brak części na czopie");
	// Złe dane mają dać opis błędu
	GameData e; std::vector<std::string> m = l; m.pop_back(); expect(!loadGameData(gra, m, e, err) && !err.empty(), "brak przepisu przeszedł"); m = l; m[3].resize(500); expect(!loadGameData(gra, m, e, err) && !err.empty(), "ucięty przepis przeszedł"); m = l; m[1] = m[0]; expect(!loadGameData(gra, m, e, err), "podwójny przepis przeszedł"); expect(!loadGameData("{}", l, e, err), "pusta gra.json przeszła"); m = l; m[2] = "{}"; expect(!loadGameData(gra, m, e, err), "pusty przepis przeszedł");
	std::printf("dane: %zu przedmiotów, %zu części\n", d.items.size(), parts); return true;
}
} // namespace

int main(int argc, char** argv) {
	if (argc < 3) { std::cerr << "gra <dane> <ruchy>\n"; return 2; }
	GameData d; if (!loadAll(argv[1], d)) return 1;
	replay(d, argv[2]); nights(d); damaged(d);
	{ Game g(d, 3); const std::string t = g.today(); expect(t.size() == 10 && t[4] == '-' && g.now() > 1700000000000, "zła data"); expect(g.away(-5) .isNull() && g.away(59000).isNull(), "sprzedaż bez upływu czasu"); expect(g.makeItem("krowa").isNull() && g.upgradeCost("tool", "krowa") < 0 && !g.buyUpgrade("krowa"), "nieznane nazwy"); }
	if (fails) { std::cerr << "błędów: " << fails << '\n'; return 1; }
	std::puts("OK"); return 0;
}

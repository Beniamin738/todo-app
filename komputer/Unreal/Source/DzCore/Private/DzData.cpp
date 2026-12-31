// Wczytanie danych gry z tekstu plików JSON. Bez dostępu do dysku i bez wyjątków.
#include "DzData.h"

namespace dz {
namespace {
Vec3 vec3(const Json& j, Vec3 def = {}) { return j.isArray() && j.size() >= 3 ? Vec3{j[0].num(), j[1].num(), j[2].num()} : def; }
Vec2 vec2(const Json& j) { return j.isArray() && j.size() >= 2 ? Vec2{j[0].num(), j[1].num()} : Vec2{}; }
char axisOf(const Json& j, char def) { const std::string& s = j.str(); return s == "x" || s == "y" || s == "z" ? s[0] : def; }
// Tekst albo tablica tekstów
std::vector<std::string> texts(const Json& j) {
	std::vector<std::string> o;
	if (j.isString()) o.push_back(j.str());
	for (const Json& x : j.items()) if (x.isString()) o.push_back(x.str());
	return o;
}

PartDef readPart(Json& c) {
	PartDef p; p.id = c["id"].str(); p.name = c["name"].str(); p.kind = c["kind"].str(); p.does = c["does"].str();
	p.from = texts(c["from"]); p.over = texts(c["over"]); p.at = vec3(c["at"]); p.nrm = vec3(c["nrm"], p.nrm); p.uv = vec2(c["uv"]); p.R = c["R"].num(p.R);
	if (const Json& q = c["q"]; q.size() == 4) p.q = {q[0].num(), q[1].num(), q[2].num(), q[3].num()};
	p.in = c["in"].truthy(); p.peek = c["peek"].truthy(); p.ghost = c["ghost"].truthy();
	p.fix = c["fix"].str(); p.of = c["of"].str(); p.dir = vec3(c["dir"], p.dir); p.s = c["s"].num(p.s);
	if (const Json& s = c["spin"]; s.isObject()) p.spin = {axisOf(s["axis"], 'z'), s["rate"].num()};
	if (const Json& s = c["swing"]; s.isObject()) p.swing = PartDef::Swing{axisOf(s["axis"], 'z'), s["amp"].num(), s["f"].num()};
	if (const Json& o = c["orbit"]; o.size() == 3) p.orbit = PartDef::Orbit{o[0].str(), o[1].num(), o[2].num()};
	if (const Json& s = c["slide"]; s.isArray()) p.slide = vec3(s);
	p.squash = axisOf(c["squash"], 0); p.dip = c["dip"].num(); p.sway = c["sway"].truthy();
	if (const Json& w = c["wire"]; w.isObject()) p.wire = PartDef::Wire{w["of"].str(), w["c"].str(), vec3(w["b"])};
	for (const Json& d : c["discs"].items()) p.discs.push_back({d["rp"].num(), d["r"].num(), d["m"].num(), d["l"].num(), d["rot"].num(), d["t"].integer()});
	for (const Json& v : c["joints"].items()) p.joints.push_back(vec3(v));
	c.erase("bryly"); p.raw = std::move(c); // bryły są tylko dla Blendera
	return p;
}

PieceDef readPiece(const Json& c) {
	PieceDef p; p.id = c["id"].str(); p.ids = texts(c["ids"]); p.after = texts(c["po"]); p.fixes = texts(c["mocowania"]);
	p.base = c["baza"].truthy(); p.paint = c["farba"].truthy(); p.metal = c["metal"].truthy();
	p.center = vec3(c["srodek"]); p.size = vec3(c["rozmiar"]); p.dir = vec3(c["kierunek"]); p.r = c["r"].num(1);
	for (const Json::Member& m : c["przesuniecia"].members()) p.offset[m.first] = vec3(m.second);
	return p;
}

// Zwraca opis pierwszej niezgodności albo pusty tekst
std::string mistake(const ItemDef& d) {
	if (d.id.empty() || d.name.empty() || d.cat.empty() || !(d.value > 0)) return "brak nazwy, działu albo wartości";
	if (d.parts.empty() || d.pieces.empty()) return "brak części albo kawałków";
	if (d.byId.size() != d.parts.size()) return "powtórzone id części";
	if (d.def["stories"].size() == 0) return "brak historii";
	for (const PartDef& p : d.parts) {
		if (!p.fix.empty() && !d.part(p.of)) return "mocowanie " + p.id + " bez części";
		if (p.wire && !d.part(p.wire->of)) return "przewód " + p.id + " bez części";
		if (p.orbit && !d.part(p.orbit->of)) return "część " + p.id + " krąży wokół nieznanej";
		for (const std::string& s : p.from) if (!d.part(s)) return "część " + p.id + " ma nieznane źródło " + s;
	}
	int bases = 0; bool deep = false;
	for (const PieceDef& p : d.pieces) {
		bases += p.base; deep = deep || p.id == d.deep;
		for (const std::string& s : p.ids) if (!d.part(s)) return "kawałek " + p.id + " z nieznaną częścią " + s;
		for (const std::string& s : p.fixes) if (!d.part(s)) return "kawałek " + p.id + " z nieznanym mocowaniem " + s;
	}
	if (bases != 1) return "potrzebny jest dokładnie jeden korpus";
	if (!deep) return "nieznany kawałek do kąpieli";
	if (d.pool.size() < 2) return "za mało usterek";
	for (const FaultOption& f : d.pool) if (!d.part(f.id) || f.kinds.empty()) return "usterka nieznanej części " + f.id;
	for (const std::string& s : d.order) if (!d.part(s)) return "nieznana część w kolejności " + s;
	return "";
}

bool readItem(const std::string& text, ItemDef& d, std::string& err) {
	Json r; if (!Json::parse(text, r, &err)) return false;
	d.def = r["def"]; const Json& f = d.def;
	d.id = f["id"].str(); d.name = f["name"].str(); d.rareName = f["rareName"].str(); d.cat = f["cat"].str(); d.sound = f["sound"].str(); d.raw = f["raw"].str(); d.value = f["value"].num();
	d.nopaint = f["nopaint"].truthy(); d.blade = f["blade"].truthy(); d.rock = f["rock"].truthy(); d.view = vec2(f["view"]); d.open = vec2(f["open"]);
	d.center = vec3(r["srodek"]); d.radius = r["promien"].num(1); d.ls = r["ls"].num(.1); d.deep = r["gleboka"].str();
	if (const Json& m = r["mech"]; m.isObject()) { d.mechO = vec3(m["o"]); d.mechN = vec3(m["n"], {0, 0, 1}); d.mechR = m["R"].num(.5); }
	for (Json& c : r.set("czesci").items()) { d.parts.push_back(readPart(c)); d.byId.emplace(d.parts.back().id, static_cast<int>(d.parts.size()) - 1); }
	for (const Json& c : r["kawalki"].items()) d.pieces.push_back(readPiece(c));
	for (const Json& u : r["usterki"].items()) d.pool.push_back({u["id"].str(), u["must"].str(), texts(u["kinds"])});
	for (const Json::Member& m : r["przykrywa"].members()) d.cover[m.first] = texts(m.second);
	d.order = texts(r["kolejnosc"]);
	const std::string bad = mistake(d); if (!bad.empty()) { err = (d.id.empty() ? std::string("przepis bez id") : d.id) + ": " + bad; return false; }
	return true;
}
} // namespace

bool loadGameData(const std::string& graJson, const std::vector<std::string>& recipes, GameData& out, std::string& err) {
	out = GameData(); err.clear();
	if (!Json::parse(graJson, out.gra, &err)) { err = "gra.json: " + err; return false; }
	for (const char* k : {"CATEGORIES", "COLORS", "CUSTOMERS", "JOB_DONE", "ORDER_LINES", "DECOR", "TOOLS", "LEVELS", "COLLECTIONS", "LETTERS", "PRZEDMIOTY"})
		if (out.gra[k].size() == 0 || !out.gra[k].isArray()) { err = std::string("gra.json: brak listy ") + k; return false; }
	for (const char* k : {"PAINTS", "SHELF", "TRAITS", "MARKS", "FAULTS", "KINDS", "STEPS"})
		if (out.gra[k].size() == 0 || !out.gra[k].isObject()) { err = std::string("gra.json: brak działu ") + k; return false; }

	std::map<std::string, ItemDef> read;
	for (size_t i = 0; i < recipes.size(); ++i) {
		ItemDef d; if (!readItem(recipes[i], d, err)) { err = "przepis " + std::to_string(i + 1) + ": " + err; return false; }
		std::string id = d.id; if (!read.emplace(id, std::move(d)).second) { err = "przepis " + id + " podany dwa razy"; return false; }
	}
	// Kolejność z gra.json ma znaczenie dla losowania i zlecenia nocy
	for (const Json& j : out.gra["PRZEDMIOTY"].items()) {
		const auto i = read.find(j.str()); if (i == read.end()) { err = "brak przepisu " + j.str(); return false; }
		out.byId.emplace(j.str(), static_cast<int>(out.items.size())); out.items.push_back(std::move(i->second)); read.erase(i);
	}
	for (const Json& c : out.gra["CATEGORIES"].items()) {
		bool any = false; for (const ItemDef& d : out.items) any = any || d.cat == c["id"].str();
		if (!any) { err = "pusty dział " + c["id"].str(); return false; }
	}
	return true;
}

std::vector<Step> stepsFor(const GameData& data, const std::string& fault, const std::string& kind) {
	const Json& all = data.gra["STEPS"][fault]; const Json& l = all.has(kind) ? all[kind] : all["plug"]; // plug: bez wykończenia
	std::vector<Step> o; for (const Json& s : l.items()) o.push_back({s["g"].str(), s["tool"].str()});
	return o;
}
std::string faultText(const GameData& data, const std::string& fault, const std::string& kind) {
	const Json& f = data.gra["FAULTS"][fault]; return f.has(kind) ? f[kind].str() : f["any"].str();
}
} // namespace dz

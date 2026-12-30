// Opis przedmiotów wczytany z dane/przepisy/*.json i dane/gra.json. Rdzeń dostaje gotowy tekst plików, sam nie czyta dysku.
#pragma once
#include "DzJson.h"
#include "DzMath.h"
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace dz {
struct Disc { double rp = 0, r = 0, m = 0, l = 0, rot = 0; int t = 0; };
struct PartDef {
	std::string id, name, kind, does; // kind puste: część bez zadania w mechanizmie
	std::vector<std::string> from, over;
	Vec3 at; Quat q; Vec3 nrm{0, 0, 1}; Vec2 uv; double R = .3;
	bool in = false, peek = false, ghost = false;     // in: wnętrze, peek: widoczne mimo zamkniętej obudowy, ghost: tylko w działającym przedmiocie
	std::string fix, of; Vec3 dir{0, 0, 1}; double s = 1; // fix: screw, nut albo peg
	std::optional<std::pair<char, double>> spin;       // oś i prędkość
	struct Swing { char axis = 'z'; double amp = 0, f = 0; }; std::optional<Swing> swing;
	struct Orbit { std::string of; double a = 0, r = 0; }; std::optional<Orbit> orbit;
	std::optional<Vec3> slide; char squash = 0; double dip = 0; bool sway = false;
	struct Wire { std::string of, color; Vec3 b; }; std::optional<Wire> wire;
	std::vector<Disc> discs; std::vector<Vec3> joints;
	Json raw; // pełny opis, gdyby czegoś brakowało
};
struct PieceDef { std::string id; std::vector<std::string> ids, after, fixes; bool base = false, paint = false, metal = false; Vec3 center, size, dir; double r = 1; std::map<std::string, Vec3> offset; };
struct FaultOption { std::string id, must; std::vector<std::string> kinds; };
struct ItemDef {
	std::string id, name, rareName, cat, sound, raw; double value = 0; bool nopaint = false, blade = false, rock = false;
	Vec2 view, open; // obrót przedmiotu: y, x w radianach
	Vec3 center; double radius = 1, ls = .1; std::optional<Vec3> mechO, mechN; double mechR = .5;
	std::vector<PartDef> parts; std::map<std::string, int> byId; std::vector<PieceDef> pieces; std::string deep;
	std::vector<FaultOption> pool; std::map<std::string, std::vector<std::string>> cover; std::vector<std::string> order;
	Json def; // surowe pola: variants, stories, rareStory…
	const PartDef* part(const std::string& pid) const { const auto i = byId.find(pid); return i == byId.end() ? nullptr : &parts[static_cast<size_t>(i->second)]; }
};
struct GameData {
	std::vector<ItemDef> items; std::map<std::string, int> byId; Json gra;
	const ItemDef* item(const std::string& id) const { const auto i = byId.find(id); return i == byId.end() ? nullptr : &items[static_cast<size_t>(i->second)]; }
};
// recipes: treść plików z dane/przepisy w kolejności gra.json/PRZEDMIOTY
bool loadGameData(const std::string& graJson, const std::vector<std::string>& recipes, GameData& out, std::string& err);
struct Step { std::string g, tool; };                                  // gest i narzędzie, tool puste: ręka
std::vector<Step> stepsFor(const GameData&, const std::string& fault, const std::string& kind);
std::string faultText(const GameData&, const std::string& fault, const std::string& kind);
} // namespace dz

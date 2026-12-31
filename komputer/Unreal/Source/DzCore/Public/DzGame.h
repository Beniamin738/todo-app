// Stan gry i ekonomia: przepisane 1:1 z js/state.js. Stan S to JSON o tych samych polach co w wersji na telefon.
#pragma once
#include "DzData.h"
#include <functional>

namespace dz {
class Game {
public:
	Game(const GameData& data, uint64_t seed);
	Json S;                                              // cały stan; interfejs czyta go bezpośrednio
	const GameData& data;
	Json newCats = Json::array();                        // źródła towaru otwarte przy ostatnim load()
	std::function<int64_t()> now;                       // milisekundy od 1970; do podmiany w testach
	std::function<std::string()> today;                 // RRRR-MM-DD

	void fresh(); bool load(const std::string& json, Json* away); std::string save(); void reset();
	Json* find(int uid);                                 // rzecz z zaplecza, półki albo targu
	Json* findStock(int uid);
	int colorsOpen() const, shelfSize() const; double decorMul() const; std::vector<const ItemDef*> openItems() const;
	std::string nameOf(const Json& inst) const; std::vector<std::string> stagesOf(const ItemDef&) const;
	Json makeItem(const std::string& type, const Json& opts = Json::object()); // junk, tutorial, strip, rare, night
	Json makeFaults(const ItemDef&, int n = -1);
	// targ
	void newMarket(); double creditPrice(const Json&) const; bool hasDebt() const; Json buy(int uid, bool credit); Json junkItem(); bool canJunk() const, takeJunk(), canNextDay() const; Json nextDay();
	// zagadki, podejrzany towar, paczki, zlecenie nocy
	std::vector<std::string> marksOf(const Json&) const, suspects(const Json&) const; int cluePay(const Json&) const; Json guess(int uid, const std::string& who); int hotPay(const std::string& how, const Json&) const; Json settleHot(int uid, const std::string& how);
	Json openParcel(), sendBack(int uid); Json nightJob(); bool takeNight(); Json returnNight(int uid);
	// kolekcje, wykończenie, koniec naprawy
	Vec2 progressOf(const Json& set) const; Json claimSets(); bool keepVise(int uid); void setFinish(Json& inst, const std::string& how); Json finishItem(Json& inst); Json unlock();
	// klienci, zamówienia, zlecenia
	void newOrder(); bool fitsOrder(const Json&) const; bool hasColor(const Json&, int color) const; Json chapter(const Json& customer) const; bool canJob() const, takeJob(); Json returnJob(int uid); int estimate(const Json&) const; int offerFor(const Json& inst, const Json& customer, bool fav) const; bool canSpawn() const; Json spawnCustomer(); void dismiss(); Json sell(int uid, int price); bool toShelf(int uid);
	// ulepszenia
	int upgradeCost(const std::string& kind, const std::string& id = "") const; /* -1: wszystko już kupione */ bool buyUpgrade(const std::string& kind, const std::string& id = ""); Json away(int64_t ms);
	// Kartka pod drzwiami: oddanie rzeczy na zamówienie (null: nie pasuje) i wyrzucenie kartki
	Json deliverOrder(int uid); void skipOrder();
	mutable Rng rng;                                     // offerFor() jest const, a losuje
};
} // namespace dz

// Menu główne i pięć miejsc lombardu
#include "DzEkrany.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/Text/STextBlock.h"

using namespace DzBarwa;
#define FT(x) FString(TEXT(x))

TSharedRef<SWidget> Szerokie(float W, const TSharedRef<SWidget>& Co) { return SNew(SBox).WidthOverride(W).Visibility(EVisibility::SelfHitTestInvisible)[Co]; }
TSharedRef<SWidget> Miejsce(float W, float H, const TSharedRef<SWidget>& Co, EHorizontalAlignment Ha, EVerticalAlignment Va) { return SNew(SBox).WidthOverride(W).HeightOverride(H).HAlign(Ha).VAlign(Va).Visibility(EVisibility::SelfHitTestInvisible)[Co]; }

namespace
{
	int32 IleGwiazdek(const dz::Json& I) { return FMath::Clamp(I["stars"].integer(), 0, 3); }
	FString NazwaEtapu(const std::string& Id)
	{
		return Id == "open" ? FT("rozbieranie") : Id == "parts" ? FT("części") : Id == "repair" ? FT("mechanizm") : Id == "close" ? FT("składanie") : Id == "sharp" ? FT("ostrzenie") : FT("uruchomienie");
	}
	bool Ma(const dz::Json& L, const std::string& Id) { for (const dz::Json& J : L.items()) if (J.str() == Id) return true; return false; }
	TSharedRef<SWidget> Plama(FDzStyl& S, const TCHAR* Nazwa, float W, float H, float Krycie)
	{
		return SNew(SBox).WidthOverride(W).HeightOverride(H).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(Nazwa)).ColorAndOpacity(Czern(Krycie))];
	}
	TSharedRef<SWidget> Zaslona(FDzStyl& S, float Krycie) { return SNew(SImage).Image(S.Bialy()).ColorAndOpacity(Czern(Krycie)).Visibility(EVisibility::HitTestInvisible); }
}

/* ---------- menu główne ---------- */
TSharedRef<SWidget> SDzInterfejs::Menu()
{
	const TSharedRef<SVerticalBox> L = Pion();
	const auto Pozycja = [&](const TCHAR* Napis, const FString& Obok, TFunction<void()> Zrob)
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, T(Napis, 46.f, Kosc(), EDzKroj::Naglowek)); if (!Obok.IsEmpty()) DoPoziomu(R, T(Obok, 22.f, Miekki()), 22.f);
		DoPionu(L, Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = 68.f, .Boki = 18.f, .Wyr = HAlign_Left, .Tresc = R }, MoveTemp(Zrob)));
	};
	const bool bJest = Gotowa() && Gra->bWczytano;
	if (bJest) Pozycja(TEXT("Kontynuuj"), FString::Printf(TEXT("Noc %d, "), St()["day"].integer(1)) + DzUi::Liczba(St()["coins"].num()) + TEXT(" ") + DzUi::Odmiana(St()["coins"].integer(), TEXT("moneta"), TEXT("monety"), TEXT("monet")), [this] { Idz(EDzMiejsce::Warsztat); });
	if (Gotowa())
	{
		Pozycja(TEXT("Nowa gra"), FString(), [this, bJest] { if (bJest) { Klik(); OknoNowejGry(); } else { Gra->NowaGra(); Idz(EDzMiejsce::Warsztat); } });
		Pozycja(TEXT("Ustawienia"), FString(), [this] { Klik(); OknoUstawien(); });
		Pozycja(TEXT("Przewodnik"), FString(), [this] { Klik(); OknoPrzewodnika(); });
	}
	Pozycja(TEXT("Wyjdź z gry"), FString(), [this] { if (!Gra.IsValid()) return; Gra->Zapisz(); if (UWorld* Sw = Gra->GetWorld()) UKismetSystemLibrary::QuitGame(Sw, Sw->GetFirstPlayerController(), EQuitPreference::Quit, false); });

	const TSharedRef<SOverlay> O = Warstwy();
	O->AddSlot().HAlign(HAlign_Left)[SNew(SBox).WidthOverride(1050.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("cien_lewo"))).ColorAndOpacity(Czern(.92f))]];
	O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(120.f, 170.f, 0.f, 0.f)[T(TEXT("Drugie Życie"), 168.f, Kosc(), EDzKroj::Szyld)];
	O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(106.f, 0.f, 0.f, 120.f)[Szerokie(620.f, L)];
	// Uszkodzona paczka: gracz ma się dowiedzieć, czego brakuje, zamiast patrzeć na puste menu
	if (!Gotowa() && Gra.IsValid()) O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(124.f, 0.f, 0.f, 0.f)[T(FT("Brakuje danych gry. ") + Gra->BladDanych(), 24.f, Czerwien(), EDzKroj::Tekst, 760.f)];
	return O;
}

/* ---------- górny pasek ---------- */
TSharedRef<SWidget> SDzInterfejs::Pasek()
{
	struct FZ { EDzMiejsce M; const TCHAR* Ikona; const TCHAR* Napis; };
	static const FZ Z[] = { { EDzMiejsce::Targ, TEXT("targ"), TEXT("Targ") }, { EDzMiejsce::Warsztat, TEXT("warsztat"), TEXT("Warsztat") }, { EDzMiejsce::Lombard, TEXT("lombard"), TEXT("Lombard") }, { EDzMiejsce::Zaplecze, TEXT("zaplecze"), TEXT("Zaplecze") }, { EDzMiejsce::Kartoteka, TEXT("kartoteka"), TEXT("Kartoteka") } };
	const TSharedRef<SHorizontalBox> L = Poziom(); int32 Nr = 0;
	for (const FZ& P : Z)
	{
		const EDzMiejsce M = P.M; const bool bTu = Gra->Miejsce() == M, bKtos = M == EDzMiejsce::Lombard && St()["customer"].truthy() && !bTu; const FLinearColor K = bTu ? Kosc() : Miekki();
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, DzUi::Ikona(S, P.Ikona, 30.f, K)); DoPoziomu(R, T(P.Napis, 22.f, K, bTu ? EDzKroj::Gruby : EDzKroj::Tekst), 10.f);
		if (bKtos) DoPoziomu(R, DzUi::Ikona(S, TEXT("kropka"), 16.f, Bursztyn()), 6.f);
		DoPoziomu(R, T(FString::FromInt(++Nr), 16.f, Miekki()), 8.f);
		const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot()[Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = 64.f, .Boki = 18.f, .Tresc = R }, [this, M] { Idz(M); })];
		if (bTu) O->AddSlot().VAlign(VAlign_Bottom).Padding(16.f, 0.f, 16.f, 2.f)[SNew(SBox).HeightOverride(8.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("kreska"))).ColorAndOpacity(Bursztyn())]];
		DoPoziomu(L, O, 6.f);
	}
	const TSharedRef<SHorizontalBox> P = Poziom(); DoPoziomu(P, T(FString::Printf(TEXT("Noc %d"), St()["day"].integer(1)), 22.f, Miekki())); DoPoziomu(P, DzUi::Ikona(S, TEXT("moneta"), 30.f, Kosc()), 34.f);
	DoPoziomu(P, SNew(STextBlock).Font(S.Font(EDzKroj::Naglowek, 40.f)).ColorAndOpacity(FSlateColor(Kosc())).Visibility(EVisibility::HitTestInvisible).Text_Lambda([this] { return FText::FromString(DzUi::Liczba(FMath::Max(0., Sakiewka))); }), 10.f);
	DoPoziomu(P, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Ikona = TEXT("ustawienia"), .Px = 28.f, .Wys = 56.f, .Boki = 14.f }, [this] { Klik(); OknoUstawien(); }), 26.f);
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot().Padding(0.f, 0.f, 0.f, -40.f)[SNew(SImage).Image(S.Obraz(TEXT("cien_gora"))).ColorAndOpacity(Czern(.95f)).Visibility(EVisibility::HitTestInvisible)];
	O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(22.f, 0.f)[L]; O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Center).Padding(26.f, 0.f)[P]; return O;
}

/* ---------- wspólne kawałki ---------- */
TSharedRef<SWidget> SDzInterfejs::Kartka(float Szer)
{
	const dz::Json& O = St()["order"]; const TSharedRef<SVerticalBox> V = Pion(); int32 Pasuje = -1;
	for (const char* Gdzie : { "stock", "shelf" }) for (const dz::Json& I : St()[Gdzie].items()) if (Pasuje < 0 && I.truthy() && Gr().fitsOrder(I)) Pasuje = I["id"].integer();
	DoPionu(V, T(TEXT("Kartka pod drzwiami"), 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(FT("„") + DzS(O["line"].str()) + TEXT("”"), 21.f, Miekki(), EDzKroj::Tekst, Szer - 56.f), 6.f);
	const TSharedRef<SHorizontalBox> Co = Poziom(); DoPoziomu(Co, T(Zamowione(O), 21.f, Kosc(), EDzKroj::Gruby)); const dz::Json& Kol = Tab("COLORS")[O["color"].integer(-1)];
	if (O["color"].isNumber() && Kol.isObject()) DoPoziomu(Co, DzUi::Ikona(S, TEXT("kropka"), 24.f, ZNazwy(Kol["hex"].str())), 8.f);
	DoPionu(V, Co, 10.f); const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, DzUi::Monety(S, O["pay"].num(), 34.f, Kosc()));
	if (Pasuje >= 0) DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Oddaj") }, [this, Pasuje] { Droga(TEXT("deliver"), Pasuje); }));
	else DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = TEXT("Wyrzuć") }, [this] { Gr().skipOrder(); Klik(); Zmien(); }));
	DoPionu(V, R, 12.f); return Szerokie(Szer, Panel(V));
}

// Co można zrobić z naprawioną rzeczą; pierwsza droga jest główna
TArray<SDzInterfejs::FDroga> SDzInterfejs::Drogi(const dz::Json& I) const
{
	TArray<FDroga> L;
	if (I["job"].truthy()) { L.Add({ TEXT("giveback"), TEXT("Oddaj"), I["job"]["pay"].num() }); return L; }
	if (I["night"].truthy()) { L.Add({ TEXT("givenight"), TEXT("Oddaj"), I["night"].num() }); return L; }
	if (I["hot"].integer() == 1) { L.Add({ TEXT("hot"), TEXT("Co z tym zrobić?") }); return L; }
	if (Gr().fitsOrder(I)) L.Add({ TEXT("deliver"), TEXT("Oddaj na zamówienie"), St()["order"]["pay"].num() });
	if (!I["letter"].isNull()) L.Add({ TEXT("sendback"), TEXT("Odeślij właścicielowi") });
	if (I["clue"].truthy()) L.Add({ TEXT("whose"), TEXT("Czyje to było?") });
	if (I["type"].str() == "imadlo" && !St()["vise"].truthy()) L.Add({ TEXT("vise"), TEXT("Przykręć do stołu") });
	L.Add({ TEXT("list"), TEXT("Schowaj pod ladę") }); return L;
}

void SDzInterfejs::Zaplacono(const FString& Tekst, int32 Monet, const TCHAR* Dzwiek)
{
	if (Monet > 0) Rysunek->Monety(Monet);
	Klik(Dzwiek); Tost(Tekst); Zmien();
}

void SDzInterfejs::Droga(const FString& Co, int32 Uid)
{
	const bool bStol = Gra->Miejsce() == EDzMiejsce::Stol; dz::Game& G = Gr(); const auto Wstan = [this, bStol] { if (bStol) OdStolu(); };
	if (Co == TEXT("giveback")) { const dz::Json R = G.returnJob(Uid); if (!R.truthy()) return; Wstan(); Rysunek->Monety(16); Klik(TEXT("coin")); Zmien(); OknoZlecenia(R); }
	else if (Co == TEXT("givenight")) { const dz::Json R = G.returnNight(Uid); if (!R.truthy()) return; Wstan(); Zaplacono(FT("Zlecenie nocy oddane. ") + DzUi::Liczba(R["pay"].num()) + TEXT(" monet."), 16, TEXT("coin")); }
	else if (Co == TEXT("hot")) { Wstan(); Klik(TEXT("pick")); OknoGoracego(Uid); }
	else if (Co == TEXT("deliver")) { if (!G.deliverOrder(Uid).truthy()) return; Wstan(); Zaplacono(TEXT("Koperta była pod wycieraczką."), 18, TEXT("coin")); }
	else if (Co == TEXT("sendback")) { if (!G.sendBack(Uid).truthy()) return; Wstan(); Zaplacono(TEXT("Wysłane. Jutro powinna być odpowiedź."), 0, TEXT("door")); }
	else if (Co == TEXT("whose")) { Wstan(); Klik(TEXT("pick")); OknoCzyje(Uid); }
	else if (Co == TEXT("vise"))
	{
		if (!G.keepVise(Uid)) return;
		Wstan(); Klik(TEXT("snap")); Zmien();
		Komunikat(TEXT("Imadło stoi na Twoim stole"), { TEXT("Od teraz nic nie ucieka spod ręki. Zielone pola są szersze, a śruby idą szybciej, przy każdej rzeczy.") }, TEXT("Dobrze trzyma"));
	}
	else if (Co == TEXT("list"))
	{
		const bool bWeszlo = G.toShelf(Uid); if (bWeszlo) Klik(TEXT("snap")); else Tost(TEXT("Brak wolnych skrytek. Rzecz czeka w warsztacie.")); Zmien();
		if (bStol) OdStolu(bWeszlo ? EDzMiejsce::Lombard : EDzMiejsce::Warsztat); else if (bWeszlo) Gra->IdzDo(EDzMiejsce::Lombard);
	}
}

TSharedRef<SWidget> SDzInterfejs::Gotowe(const dz::Json& I, float Szer)
{
	const int32 Uid = I["id"].integer(); const bool bPelno = NaPolce() >= Gr().shelfSize(), bCudze = I["job"].truthy() || I["night"].truthy();
	const FString Od = I["job"].truthy() ? FT("Zlecenie: ") + DzS(Klient(I["job"]["who"].str())["name"].str()) : I["night"].truthy() ? FT("Zlecenie nocy") : !I["letter"].isNull() ? FT("Od nieznajomego") : I["hot"].integer() == 1 ? FT("Numer z policyjnej listy") : I["clue"].truthy() ? FT("Ktoś to zgubił") : FString();
	const TSharedRef<SVerticalBox> V = Pion(); if (!Od.IsEmpty()) DoPionu(V, T(Od, 18.f, Bursztyn())); DoPionu(V, T(Nazwa(I), 28.f, Kosc(), EDzKroj::Naglowek, Szer - 200.f));
	const TSharedRef<SHorizontalBox> O = Poziom(); DoPoziomu(O, DzUi::Gwiazdki(S, IleGwiazdek(I), 22.f)); if (!bCudze) DoPoziomu(O, T(FT("Wycena: ") + DzUi::Liczba(Gr().estimate(I)), 20.f, Miekki()), 14.f);
	DoPionu(V, O, 6.f); int32 K = 0;
	for (const FDroga& D : Drogi(I)) // jedna pod drugą, bo napisy bywają długie
	{
		const bool bLista = D.Id == TEXT("list"); const FString Id = D.Id, Napis = !bLista ? D.Napis : bPelno ? FT("Brak skrytek") : FT("Pod ladę");
		DoPionu(V, Guzik({ .Rodzaj = K ? EDzPrzycisk::Duch : EDzPrzycisk::Pelny, .Napis = Napis, .Px = 20.f, .Wys = 46.f, .Monety = D.Monety, .bWlaczony = !bLista || !bPelno }, [this, Id, Uid] { Droga(Id, Uid); }), K ? 4.f : 12.f, HAlign_Left); ++K;
	}
	const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Mini(I, 124.f), 0.f, VAlign_Top); Rozepchnij(R, V, 18.f, VAlign_Top); return Szerokie(Szer, Panel(R, FMargin(24.f, 20.f)));
}

/* ---------- targ ---------- */
TSharedRef<SWidget> SDzInterfejs::Towar(const dz::Json& I)
{
	const dz::Json& s = St(); const int32 Uid = I["id"].integer(); const bool bPelno = Zapas() >= 6, bDlug = Gr().hasDebt(), bSprzedane = I["sold"].truthy(), bDziwne = I["odd"].truthy(); const double Cena = I["price"].num(), Mam = s["coins"].num();
	const FString Znak = bDziwne ? FT("Pod plandeką") : I["rare"].truthy() ? FT("Rzadki okaz") : I["hot"].truthy() && !bSprzedane ? FT("Podejrzanie tanio") : I["clue"].truthy() ? FT("Ktoś tego szukał") : s["album"][I["type"].str()].truthy() ? FString() : FT("Pierwszy raz");
	FString Stan; if (I["strip"].truthy()) Stan = TEXT("stara farba");
	if (I["rust"].truthy()) { if (!Stan.IsEmpty()) Stan += TEXT(" · "); Stan += I["hidden"].truthy() ? TEXT("coś jeszcze?") : I["rust"].str() == "bath" ? TEXT("gruba rdza") : TEXT("rdza"); }
	TSharedRef<SWidget> G = SNullWidget::NullWidget;
	if (bSprzedane)
	{
		bool bCzeka = false; for (const dz::Json& Q : s["stock"].items()) bCzeka = bCzeka || (Q["id"].integer() == Uid && !Q["done"].truthy());
		if (bCzeka) G = Guzik({ .Napis = TEXT("Na stół"), .Wys = 56.f }, [this, Uid] { Klik(TEXT("pick")); Gra->ZacznijPrace(Uid); }); else G = Miejsce(300.f, 56.f, T(TEXT("Twoje"), 21.f, Miekki()), HAlign_Center, VAlign_Center);
	}
	else
	{
		const bool bKreska = Mam < Cena && !bDlug;
		G = Guzik({ .Rodzaj = bKreska ? EDzPrzycisk::Obrys : EDzPrzycisk::Pelny, .Napis = bKreska ? TEXT("Na kreskę") : TEXT("Kup"), .Wys = 56.f, .Monety = bKreska ? Gr().creditPrice(I) : Cena, .bWlaczony = !bPelno && (bKreska || Mam >= Cena) }, [this, Uid, bKreska] { if (Gr().buy(Uid, bKreska).truthy()) { Klik(TEXT("buy")); Zmien(); } });
	}
	const TSharedRef<SOverlay> Ob = Warstwy(); Ob->AddSlot()[SNew(SImage).Image(S.Obraz(TEXT("deski"))).ColorAndOpacity(FLinearColor(.5f, .5f, .5f, 1.f))];
	Ob->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)[bDziwne ? Cien(I["type"].str(), 270.f) : Mini(I, 270.f, bSprzedane ? FLinearColor(1.f, 1.f, 1.f, .45f) : FLinearColor::White)];
	if (!Znak.IsEmpty()) { const TSharedRef<SOverlay> Z = Warstwy(); Z->AddSlot()[Zaslona(S, .85f)]; Z->AddSlot().Padding(10.f, 3.f)[T(Znak, 18.f, Bursztyn(), EDzKroj::Gruby)]; Ob->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(10.f)[Z]; }
	const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, Miejsce(300.f, 300.f, Ob)); DoPionu(V, Miejsce(300.f, 66.f, T(Nazwa(I), 31.f, Kosc(), EDzKroj::Naglowek, 296.f), HAlign_Left, VAlign_Bottom), 10.f); DoPionu(V, Miejsce(300.f, 28.f, T(Stan, 20.f, Miekki()), HAlign_Left, VAlign_Center), 2.f); DoPionu(V, G, 12.f);
	return Szerokie(300.f, V);
}

TSharedRef<SWidget> SDzInterfejs::Targ()
{
	const dz::Json& s = St(); const bool bPelno = Zapas() >= 6, bJutro = Gr().canNextDay(), bZaulek = Gr().canJunk(); double Najdrozej = 0.; for (const dz::Json& I : s["market"].items()) if (!I["sold"].truthy()) Najdrozej = FMath::Max(Najdrozej, I["price"].num());
	const auto Pasmo = [&](const TCHAR* Tytul, const TCHAR* Opis, const TCHAR* Napis, bool bWl, TFunction<void()> Zrob)
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(Tytul, 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(Opis, 20.f, Miekki(), EDzKroj::Tekst, 300.f), 2.f);
		const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, V); DoPoziomu(R, Guzik({ .Napis = Napis, .bWlaczony = bWl }, MoveTemp(Zrob)), 16.f); return Panel(R, FMargin(24.f, 18.f));
	};
	const TSharedRef<SVerticalBox> L = Pion(), Napisy = Pion(); DoPionu(Napisy, T(TEXT("Nocny targ"), 84.f, Kosc(), EDzKroj::Szyld)); DoPionu(Napisy, T(TEXT("Nikt nie wystawia tu paragonów."), 22.f, Miekki()));
	const TSharedRef<SOverlay> Ob = Warstwy(); Ob->AddSlot()[DzUi::Zdjecie(S, TEXT("targ"), 0.f, 0.f)]; Ob->AddSlot().VAlign(VAlign_Bottom)[Plama(S, TEXT("cien_dol"), 540.f, 300.f, .95f)]; Ob->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(24.f, 0.f, 0.f, 18.f)[Napisy];
	L->AddSlot().FillHeight(1.f)[Ob];
	DoPionu(L, Pasmo(TEXT("Zaułek za targiem"), bZaulek ? TEXT("Ktoś coś wyrzucił. Mało warte, ale za darmo.") : bPelno ? TEXT("Brak miejsca w warsztacie.") : TEXT("Najpierw napraw poprzednie znalezisko."), TEXT("Zabierz"), bZaulek, [this] { if (!Gr().takeJunk()) return; Klik(TEXT("pick")); Zmien(); Gra->IdzDo(EDzMiejsce::Warsztat); }), 16.f);
	DoPionu(L, Pasmo(TEXT("Następna noc"), bJutro ? TEXT("Jutro będzie tu zupełnie inny towar.") : TEXT("Napraw jedną rzecz, a jutro pojawi się nowy towar."), TEXT("Zamknij"), bJutro, [this] { if (!Gr().canNextDay()) return; const dz::Json Z = Gr().nextDay(); Klik(TEXT("door")); Zmien(); Wejscie = 0.f; if (Z.size()) OknoSwitu(Z); }), 12.f);

	const TSharedRef<SHorizontalBox> Karty = Poziom(); for (const dz::Json& I : s["market"].items()) DoPoziomu(Karty, Towar(I), 20.f, VAlign_Top);
	const TCHAR* Uwaga = bPelno ? TEXT("Warsztat jest pełny. Najpierw dokończ albo wystaw to, co masz.") : Gr().hasDebt() ? TEXT("Jedną rzecz masz już na kreskę. Sprzedaj ją, a dostaniesz następną.") : s["coins"].num() < Najdrozej ? TEXT("Na kreskę: bierzesz teraz, płacisz po sprzedaży, 20% drożej.") : TEXT("");
	const TSharedRef<SVerticalBox> P = Pion(); DoPionu(P, Karty); DoPionu(P, T(Uwaga, 21.f, Miekki()), 24.f);
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot()[Zaslona(S, .8f)]; O->AddSlot().HAlign(HAlign_Left).Padding(40.f, 112.f, 0.f, 40.f)[Szerokie(540.f, L)]; O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(628.f, 112.f, 0.f, 0.f)[P];
	if (s["order"].truthy()) O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(628.f, 0.f, 0.f, 40.f)[Kartka(800.f)];
	return O;
}

/* ---------- warsztat ---------- */
TSharedRef<SWidget> SDzInterfejs::Warsztat()
{
	const dz::Json& s = St(); TArray<const dz::Json*> Czeka, Zrobione; for (const dz::Json& I : s["stock"].items()) { if (I["done"].truthy()) Zrobione.Add(&I); else Czeka.Add(&I); }
	const auto Od = [&](const dz::Json& I) { return I["night"].truthy() ? FT("Zlecenie nocy") : !I["letter"].isNull() ? FT("Od nieznajomego") : I["job"].truthy() ? FT("Zlecenie: ") + DzS(Klient(I["job"]["who"].str())["name"].str()) : I["owed"].truthy() ? FT("Wzięte na kreskę") : FString(); };
	const auto Zaczete = [](const dz::Json& I) { return I["at"].integer() > 0 || I["prog"].truthy(); };
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom)[Plama(S, TEXT("cien_dol"), 1300.f, 620.f, .92f)];
	const TSharedRef<SVerticalBox> G = Pion(); FDzOpis Glowny{ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Idź na targ"), .Px = 26.f, .Wys = 68.f, .Boki = 44.f };
	if (Czeka.Num())
	{
		const dz::Json& I = *Czeka[0]; const int32 Uid = I["id"].integer(), At = I["at"].integer(), Ile = FMath::Max(1, int32(I["stages"].size())); if (!Od(I).IsEmpty()) DoPionu(G, T(Od(I), 22.f, Bursztyn())); DoPionu(G, T(Nazwa(I), 76.f, Kosc(), EDzKroj::Naglowek, 1000.f));
		const dz::Json& List = Tab("LETTERS")[I["letter"].integer(-1)];
		const FString Opis = At ? FString::Printf(TEXT("Etap %d z %d: "), FMath::Min(At + 1, Ile), Ile) + NazwaEtapu(I["stages"][At].str()) : List.isObject() ? FT("„") + DzS(List["in"].str()) + TEXT("”") : I["odd"].truthy() ? FT("Sprzedawca wzruszył ramionami. Dowiesz się, gdy to ruszy.") : Historia(I);
		DoPionu(G, T(Opis, 24.f, Miekki(), EDzKroj::Tekst, 760.f), 6.f); if (At) { const float F = float(At) / float(Ile); DoPionu(G, Szerokie(560.f, SNew(SDzPasek).Styl(&S).Ile([F] { return F; })), 18.f, HAlign_Left); }
		Glowny.Napis = Zaczete(I) ? TEXT("Wróć do pracy") : TEXT("Do roboty"); DoPionu(G, Guzik(Glowny, [this, Uid] { Klik(TEXT("pick")); Gra->ZacznijPrace(Uid); }), 24.f, HAlign_Left);
	}
	else
	{
		DoPionu(G, T(TEXT("Pusty stół"), 76.f, Kosc(), EDzKroj::Naglowek)); DoPionu(G, T(TEXT("Coś się znajdzie na targu albo w zaułku za nim."), 24.f, Miekki()), 6.f); DoPionu(G, Guzik(Glowny, [this] { Idz(EDzMiejsce::Targ); }), 24.f, HAlign_Left);
	}
	O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(64.f, 0.f, 0.f, 60.f)[G];

	constexpr float SZ = 540.f; const TSharedRef<SVerticalBox> P = Pion();
	if (s["parcel"].truthy())
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Paczka pod drzwiami"), 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(TEXT("Bez nadawcy. W środku coś brzęczy."), 20.f, Miekki(), EDzKroj::Tekst, 300.f), 2.f);
		const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, V); DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Otwórz"), .bWlaczony = Zapas() < 6 }, [this] { const dz::Json Pa = Gr().openParcel(); if (!Pa.truthy()) return; Klik(TEXT("pop")); Zmien(); OknoListu(Pa); }), 14.f); DoPionu(P, Panel(R, FMargin(24.f, 18.f)), 14.f);
	}
	const dz::Json Noc = Gr().nightJob(); const dz::ItemDef* Def = Noc.isObject() && !Noc["taken"].truthy() ? Gra->Dane.item(Noc["type"].str()) : nullptr;
	if (Def)
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Zlecenie nocy"), 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(DzS(Def->name) + TEXT(", w opłakanym stanie. Jutro będzie inne."), 20.f, Miekki(), EDzKroj::Tekst, 330.f), 2.f);
		const TSharedRef<SHorizontalBox> K = Poziom(); Rozepchnij(K, DzUi::Monety(S, Noc["pay"].num(), 32.f, Kosc()));
		DoPoziomu(K, Guzik({ .Napis = TEXT("Biorę"), .bWlaczony = Zapas() < 6 }, [this] { if (!Gr().takeNight()) return; Klik(TEXT("pick")); Tost(TEXT("Leży na stole. Wygląda gorzej niż w opisie.")); Zmien(); })); DoPionu(V, K, 10.f);
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Cien(Noc["type"].str(), 130.f)); Rozepchnij(R, V, 20.f); DoPionu(P, Panel(R, FMargin(24.f, 18.f)), 14.f);
	}
	for (const dz::Json* I : Zrobione) DoPionu(P, Gotowe(*I, SZ), 14.f);
	for (int32 K = 1; K < Czeka.Num(); ++K)
	{
		const dz::Json& I = *Czeka[K]; const int32 Uid = I["id"].integer(); if (K == 1) DoPionu(P, T(TEXT("Czeka na swoją kolej"), 24.f, Kosc(), EDzKroj::Naglowek), 22.f);
		const TSharedRef<SVerticalBox> V = Pion(); if (!Od(I).IsEmpty()) DoPionu(V, T(Od(I), 18.f, Bursztyn())); DoPionu(V, T(Nazwa(I), 26.f, Kosc(), EDzKroj::Naglowek, 230.f));
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Mini(I, 92.f)); Rozepchnij(R, V, 18.f); DoPoziomu(R, Guzik({ .Napis = Zaczete(I) ? TEXT("Wróć") : TEXT("Na stół"), .Px = 20.f, .Wys = 48.f, .Boki = 18.f }, [this, Uid] { Klik(TEXT("pick")); Gra->ZacznijPrace(Uid); }), 10.f); DoPionu(P, Panel(R, FMargin(20.f, 12.f)), 10.f);
	}
	// Następne źródło towaru
	const std::vector<dz::Json>& Kat = Tab("CATEGORIES").items(); const int32 Ile = s["stats"]["restored"].integer();
	for (size_t K = 1; K < Kat.size() && Ile > 0; ++K)
	{
		if (Ma(s["cats"], Kat[K]["id"].str())) continue;
		const int32 Prog = Kat[K]["at"].integer(), Jeszcze = FMath::Max(1, Prog - Ile), Dl = FMath::Max(1, Prog - Kat[K - 1]["at"].integer()); const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(Kat[K]["name"].str()), 26.f, Kosc(), EDzKroj::Naglowek));
		DoPionu(V, T(FString::Printf(TEXT("Nowe źródło towaru za %d "), Jeszcze) + DzUi::Odmiana(Jeszcze, TEXT("naprawę"), TEXT("naprawy"), TEXT("napraw")), 20.f, Miekki()), 2.f); DoPionu(V, DzUi::Kratki(S, FMath::Max(0, Dl - Jeszcze), Dl, 32.f), 10.f); DoPionu(P, Panel(V, FMargin(24.f, 16.f)), 22.f); break;
	}
	O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Fill).Padding(0.f, 112.f, 34.f, 34.f)[Szerokie(SZ + 14.f, Przewijane(TEXT("warsztat"), P))]; return O;
}

/* ---------- lombard ---------- */
TSharedRef<SWidget> SDzInterfejs::Oferta()
{
	const dz::Json& c = St()["customer"]; const dz::Json& d = Klient(c["type"].str()); const bool bZlecenie = c["job"].truthy(); const dz::Json* I = bZlecenie ? &c["job"] : Gr().find(c["item"].integer()); if (!I) return SNullWidget::NullWidget;
	const TSharedRef<SVerticalBox> V = Pion(), N = Pion(), Co = Pion(); const TSharedRef<SHorizontalBox> G = Poziom(), C = Poziom(), R = Poziom();
	DoPionu(N, T(DzS(d["name"].str()), 58.f, Kosc(), EDzKroj::Szyld)); DoPionu(N, T(bZlecenie ? FT("Przynosi zlecenie") : DzS(d["hint"].str()), 20.f, Miekki(), EDzKroj::Tekst, 280.f)); DoPoziomu(G, Mini(*I, 180.f)); Rozepchnij(G, N, 18.f); DoPionu(V, G);
	DoPionu(V, Cytat(DzS(c["line"].str()), 25.f, 460.f), 18.f); DoPionu(Co, T(Nazwa(*I), 24.f, Kosc(), EDzKroj::Gruby, 290.f));
	DoPionu(Co, bZlecenie ? T(TEXT("Cudza rzecz, płatne przy odbiorze"), 19.f, Miekki(), EDzKroj::Tekst, 290.f) : DzUi::Gwiazdki(S, IleGwiazdek(*I), 24.f), 6.f, HAlign_Left); Rozepchnij(C, Co); DoPoziomu(C, DzUi::Monety(S, c["offer"].num(), 54.f, Kosc()), 12.f); DoPionu(V, C, 20.f);
	FDzOpis Glowny{ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Sprzedaj"), .Px = 23.f, .Wys = 60.f };
	if (bZlecenie) { Glowny.Napis = TEXT("Biorę zlecenie"); Rozepchnij(R, Guzik(Glowny, [this] { if (!Gr().takeJob()) { Tost(TEXT("Najpierw zrób miejsce w warsztacie.")); return; } Klik(TEXT("pick")); Zmien(); Gra->IdzDo(EDzMiejsce::Warsztat); })); }
	else Rozepchnij(R, Guzik(Glowny, [this] { const dz::Json K = St()["customer"]; if (!K.truthy() || !Gr().sell(K["item"].integer(), K["offer"].integer()).truthy()) return; Rysunek->Monety(12); Klik(TEXT("coin")); Zmien(); }));
	DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = bZlecenie ? TEXT("Nie teraz") : TEXT("Nie za tyle"), .Wys = 60.f }, [this] { Gr().dismiss(); Klik(); Zmien(); }), 10.f); DoPionu(V, R, 20.f);
	return Szerokie(530.f, Panel(V, FMargin(32.f, 26.f)));
}

TSharedRef<SWidget> SDzInterfejs::Lombard()
{
	const dz::Json& s = St(); const dz::Json& c = s["customer"]; const TSharedRef<SOverlay> O = Warstwy();
	if (c.truthy())
	{
		O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom)[Plama(S, TEXT("cien_lewo"), 1350.f, 980.f, .8f)];
		O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(10.f, 0.f, 0.f, 0.f)[SNew(SBox).WidthOverride(774.f).HeightOverride(860.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(DzS(c["type"].str())))]];
		O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(740.f, 0.f, 0.f, 50.f)[Oferta()];
	}
	else
	{
		bool bPraca = false; for (const dz::Json& I : s["stock"].items()) bPraca = bPraca || !I["done"].truthy(); const bool bTowar = NaPolce() > 0; const TSharedRef<SVerticalBox> V = Pion();
		DoPionu(V, T(bTowar ? TEXT("Deszcz. Zaraz ktoś wejdzie.") : s["stats"]["sold"].truthy() ? TEXT("Pod ladą pusto. Ktoś może jeszcze przynieść zlecenie.") : TEXT("Pod ladą pusto. Wystaw coś naprawionego."), 26.f, Kosc(), EDzKroj::Tekst, 560.f));
		if (bPraca || !bTowar || !Zapas()) DoPionu(V, Guzik({ .Napis = bPraca ? TEXT("Do warsztatu") : TEXT("Po następną rzecz") }, [this, bPraca] { Idz(bPraca ? EDzMiejsce::Warsztat : EDzMiejsce::Targ); }), 18.f, HAlign_Left);
		O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(64.f, 0.f, 0.f, 60.f)[Panel(V)];
	}
	constexpr float SZ = 560.f, BOK = 119.f; const TSharedRef<SVerticalBox> P = Pion(); DoPionu(P, T(TEXT("Pod ladą"), 34.f, Kosc(), EDzKroj::Naglowek)); const int32 Skrytek = Gr().shelfSize();
	for (int32 Rz = 0; Rz < 2; ++Rz)
	{
		const TSharedRef<SHorizontalBox> R = Poziom();
		for (int32 K = Rz * 4; K < Rz * 4 + 4; ++K)
		{
			const dz::Json& I = s["shelf"][K]; const bool bJest = K < Skrytek; const float J = bJest ? .8f : .32f; const TSharedRef<SOverlay> Sk = Warstwy(); Sk->AddSlot()[SNew(SImage).Image(S.Obraz(bJest ? TEXT("slot") : TEXT("deski"))).ColorAndOpacity(FLinearColor(J, J, J, 1.f))];
			if (!I.truthy()) { DoPoziomu(R, Miejsce(BOK, BOK + 6.f, Sk), 9.f); continue; }
			const int32 Uid = I["id"].integer(); Sk->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Mini(I, BOK - 10.f)]; if (c["item"].isNumber() && c["item"].integer() == Uid) Sk->AddSlot()[SNew(SImage).Image(S.ObrysMaly()).ColorAndOpacity(Bursztyn())];
			DoPoziomu(R, Szerokie(BOK, Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = BOK + 6.f, .Boki = 0.f, .Tresc = Miejsce(BOK, BOK + 6.f, Sk) }, [this, Uid] { Klik(); OknoPolki(Uid); })), 9.f);
		}
		DoPionu(P, R, Rz ? 9.f : 12.f);
	}
	const TSharedRef<SVerticalBox> L = Pion(); DoPionu(L, Panel(P, FMargin(28.f, 20.f, 27.f, 24.f)));
	for (const dz::Json& I : s["stock"].items()) if (I["done"].truthy()) DoPionu(L, Gotowe(I, SZ), 14.f);
	if (s["order"].truthy()) DoPionu(L, Kartka(SZ), 14.f);
	O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Fill).Padding(0.f, 112.f, 34.f, 34.f)[Szerokie(SZ + 14.f, Przewijane(TEXT("lombard"), L))]; return O;
}

/* ---------- zaplecze ---------- */
TSharedRef<SWidget> SDzInterfejs::Ulepszenie(const TSharedRef<SWidget>& Obraz, const FString& Tytul, const FString& Opis, int32 Ile, int32 Z, const char* Rodzaj, const std::string& Id)
{
	const int32 Cena = Gr().upgradeCost(Rodzaj, Id); const std::string Rodz = Rodzaj; const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(Tytul, 26.f, Kosc(), EDzKroj::Naglowek, 280.f)); DoPionu(V, T(Opis, 19.f, Miekki(), EDzKroj::Tekst, 280.f), 2.f); if (Z > 0) DoPionu(V, DzUi::Kratki(S, Ile, Z), 9.f);
	const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Miejsce(76.f, 92.f, Obraz, HAlign_Center, VAlign_Center)); Rozepchnij(R, V, 18.f);
	if (Cena < 0) DoPoziomu(R, T(TEXT("Masz"), 20.f, Miekki()), 10.f);
	else DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Wys = 50.f, .Boki = 16.f, .Monety = double(Cena), .bWlaczony = St()["coins"].num() >= Cena }, [this, Rodz, Id]
	{
		if (!Gr().buyUpgrade(Rodz, Id)) return;
		Klik(TEXT("stage")); Zmien();
		// Skrytkę i ozdobę od razu widać na miejscu, reszta ma swoje okno
		if (Rodz == "shelf" || Rodz == "decor") { Gra->IdzDo(EDzMiejsce::Lombard); Tost(Rodz == "shelf" ? TEXT("Nowa skrytka jest pod ladą.") : TEXT("Stoi na swoim miejscu.")); } else OknoZakupu(Rodz, Id);
	}), 10.f);
	return R;
}

TSharedRef<SWidget> SDzInterfejs::Zaplecze()
{
	const dz::Json& s = St(); const TSharedRef<SVerticalBox> A = Pion(), B = Pion(), D = Pion(); const auto Tytul = [&](const TSharedRef<SVerticalBox>& V, const TCHAR* N) { DoPionu(V, T(N, 40.f, Kosc(), EDzKroj::Naglowek), 40.f); DoPionu(V, DzUi::Kreska(S), 4.f); };
	Tytul(A, TEXT("Narzędzia"));
	for (const dz::Json& N : Tab("TOOLS").items())
	{
		const std::string Id = N["id"].str(); const int32 Mam = FMath::Clamp(s["tools"][Id].integer(), 0, 3); const FString Ikona = Id == "repair" ? FString(Mam == 0 ? TEXT("wrench") : TEXT("screw")) : Id == "polish" ? FT("lens") : DzS(Id);
		const FString Opis = Mam >= 3 ? FT("Lepszych nie ma") : Id == "repair" ? FT("Szybsze wkręcanie i zdejmowanie części") : Id == "polish" ? FT("Szersze zielone pola przy naprawach") : FT("Teraz: ") + DzS(N["levels"][Mam].str()).ToLower();
		DoPionu(A, Ulepszenie(DzUi::Ikona(S, Ikona, 62.f, Kosc()), DzS(N["levels"][FMath::Min(3, Mam + 1)].str()), Opis, Mam, 3, "tool", Id), 10.f);
	}
	Tytul(B, TEXT("Lombard")); DoPionu(B, Ulepszenie(DzUi::Zdjecie(S, TEXT("slot"), 76.f, 76.f), TEXT("Skrytka pod ladą"), FString::Printf(TEXT("Miejsc na towar: %d"), Gr().shelfSize()), s["shelves"].integer(), int32(Tab("SHELF")["costs"].size()), "shelf", ""), 10.f);
	const TSharedRef<SVerticalBox> Pr = Pion(); const std::vector<dz::Json>& Bar = Tab("COLORS").items();
	for (int32 Rz = 0; Rz < 2; ++Rz) { const TSharedRef<SHorizontalBox> R = Poziom(); for (int32 K = 5 + Rz * 3; K < FMath::Min(int32(Bar.size()), 8 + Rz * 3); ++K) DoPoziomu(R, DzUi::Prostokat(S, ZNazwy(Bar[size_t(K)]["hex"].str()), 20.f, 20.f), 4.f); DoPionu(Pr, R, 4.f); }
	DoPionu(B, Ulepszenie(Pr, DzS(Tab("PAINTS")["name"].str()), FString::Printf(TEXT("Kolorów w szafce: %d"), Gr().colorsOpen()), s["paints"].integer(), int32(Tab("PAINTS")["costs"].size()), "paint", ""), 10.f);
	if (s["vise"].truthy())
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Imadło na stole"), 26.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(TEXT("Nic nie ucieka spod ręki: szersze zielone pola i szybsze śruby"), 19.f, Miekki(), EDzKroj::Tekst, 330.f)); DoPoziomu(R, Cien("imadlo", 76.f)); Rozepchnij(R, V, 18.f); DoPionu(B, R, 14.f);
	}
	Tytul(B, TEXT("Księgi")); const auto Licz = [&](const TCHAR* Co, const char* K) { DoPionu(B, Para(Co, T(DzUi::Liczba(s["stats"][K].num()), 22.f, Kosc(), EDzKroj::Gruby)), 10.f); };
	Licz(TEXT("Naprawione"), "restored"); Licz(TEXT("Sprzedane"), "sold"); Licz(TEXT("Oddane zlecenia"), "jobs"); Licz(TEXT("Zarobione w sumie"), "earned");
	Tytul(D, TEXT("Wystrój")); DoPionu(D, T(TEXT("Każda rzecz staje w Lombardzie i podnosi oferty klientów o 2%."), 19.f, Miekki(), EDzKroj::Tekst, 520.f), 10.f);
	for (const dz::Json& K : Tab("DECOR").items()) DoPionu(D, Ulepszenie(DzUi::Zdjecie(S, FT("o-") + DzS(K["id"].str()), 76.f, 76.f), DzS(K["name"].str()), DzS(K["text"].str()), 0, 0, "decor", K["id"].str()), 6.f);
	const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, Panel(A, FMargin(28.f, 20.f)), 0.f, VAlign_Fill); Rozepchnij(R, Panel(B, FMargin(28.f, 20.f)), 20.f, VAlign_Fill); Rozepchnij(R, Panel(D, FMargin(28.f, 20.f)), 20.f, VAlign_Fill);
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot()[Zaslona(S, .55f)]; O->AddSlot().HAlign(HAlign_Center).Padding(40.f, 108.f, 40.f, 34.f)[Szerokie(1840.f, Przewijane(TEXT("zaplecze"), R))]; return O;
}

/* ---------- kartoteka ---------- */
TSharedRef<SWidget> SDzInterfejs::Kartoteka()
{
	const dz::Json& s = St(); const dz::Json& a = s["album"]; constexpr int32 KOL = 7; constexpr float BOK = 158.f; const TSharedRef<SVerticalBox> L = Pion(), P = Pion();
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, T(TEXT("Kartoteka"), 74.f, Kosc(), EDzKroj::Szyld)); DoPoziomu(R, T(FString::Printf(TEXT("Przeszło przez Twoje ręce: %d z %d"), int32(a.size()), int32(Gra->Dane.items.size())), 22.f, Miekki()), 0.f, VAlign_Bottom); DoPionu(L, R);
	}
	for (const dz::Json& C : Tab("CATEGORIES").items())
	{
		const bool bOtwarte = Ma(s["cats"], C["id"].str()); const TSharedRef<SHorizontalBox> N = Poziom(); DoPoziomu(N, T(DzS(C["name"].str()), 32.f, bOtwarte ? Kosc() : Miekki(), EDzKroj::Naglowek));
		if (!bOtwarte) { const int32 At = C["at"].integer(); DoPoziomu(N, T(FString::Printf(TEXT("Otworzy się po %d %s. Masz %d."), At, At == 1 ? TEXT("naprawie") : TEXT("naprawach"), s["stats"]["restored"].integer()), 20.f, Miekki()), 18.f); }
		DoPionu(L, N, 28.f); DoPionu(L, DzUi::Kreska(S), 2.f); TSharedPtr<SHorizontalBox> R; int32 K = 0;
		for (const dz::ItemDef& D : Gra->Dane.items)
		{
			if (D.cat != C["id"].str()) continue;
			if (K++ % KOL == 0) { R = Poziom(); DoPionu(L, R.ToSharedRef(), 10.f); }
			const dz::Json& E = a[D.id]; const std::string Typ = D.id; if (!E.truthy()) { DoPoziomu(R.ToSharedRef(), Miejsce(BOK, BOK + 62.f, Cien(D.id, BOK - 20.f), HAlign_Center, VAlign_Center), 10.f); continue; }
			const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, Mini(E["snap"], BOK - 16.f), 0.f, HAlign_Center); DoPionu(V, DzUi::Tekst(S, DzS(D.name), 19.f, Kosc(), EDzKroj::Gruby, BOK - 12.f, ETextJustify::Center), 2.f, HAlign_Center); DoPionu(V, DzUi::Gwiazdki(S, E["best"].integer(), 18.f), 4.f, HAlign_Center);
			DoPoziomu(R.ToSharedRef(), Szerokie(BOK, Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = BOK + 62.f, .Boki = 4.f, .Tresc = V }, [this, Typ] { Klik(TEXT("pick")); OknoWpisu(Typ); })), 10.f);
		}
	}
	DoPionu(P, T(TEXT("Kolekcje"), 40.f, Kosc(), EDzKroj::Naglowek)); DoPionu(P, T(TEXT("Każda pełna podnosi oferty klientów o 2%."), 19.f, Miekki()), 2.f);
	const auto Slowo = [](const FString& Z, bool bPierwsze) { FString Przed, Po; return !Z.Split(TEXT(" "), &Przed, &Po) ? Z : bPierwsze ? Przed : Po; };
	for (const dz::Json& C : Tab("COLLECTIONS").items())
	{
		const dz::Vec2 Ile = Gr().progressOf(C); const FLinearColor K = Ma(s["sets"], C["id"].str()) ? Bursztyn() : Kosc(); TArray<FString> Slowa;
		if (const dz::ItemDef* D = C["of"].isString() ? Gra->Dane.item(C["of"].str()) : nullptr)
		{
			const std::vector<dz::Json>& War = D->def["variants"].items();
			for (int32 N = 0; N < int32(War.size()); ++N) { bool bJest = false; for (const dz::Json& Q : a[D->id]["v"].items()) bJest = bJest || Q.integer(-1) == N; Slowa.Add(bJest ? Slowo(DzS(War[size_t(N)]["name"].str()), false) : FT("?")); }
		}
		for (const dz::Json& X : C["set"].items()) { const dz::ItemDef* D = Gra->Dane.item(X.str()); Slowa.Add(D && a[X.str()].truthy() ? Slowo(DzS(D->name), true).ToLower() : FT("?")); }
		for (int32 N = 0; N < C["odd"].integer(); ++N) { const dz::ItemDef* D = Gra->Dane.item(s["odds"][N].str()); Slowa.Add(D ? DzS(D->name).ToLower() : FT("?")); }
		const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, T(DzS(C["name"].str()), 26.f, K, EDzKroj::Naglowek)); DoPoziomu(R, T(FString::Printf(TEXT("%d/%d"), FMath::RoundToInt32(Ile.x), FMath::RoundToInt32(Ile.y)), 24.f, K, EDzKroj::Gruby));
		DoPionu(P, R, 20.f); DoPionu(P, T(DzS(C["text"].str()), 19.f, Miekki(), EDzKroj::Tekst, 400.f)); DoPionu(P, T(FString::Join(Slowa, TEXT(" · ")), 19.f, Kosc(), EDzKroj::Tekst, 400.f), 4.f);
	}
	DoPionu(P, T(TEXT("Ludzie"), 40.f, Kosc(), EDzKroj::Naglowek), 36.f); bool bKtos = false;
	for (const dz::Json& C : Tab("CUSTOMERS").items())
	{
		const std::string Id = C["id"].str(); const int32 Roz = s["story"][Id].integer(); if (Roz <= 0) continue;
		bKtos = true; const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(C["name"].str()), 24.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(FString::Printf(TEXT("Rozdział %d z %d"), Roz, int32(C["story"].size())), 18.f, Miekki()));
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, DzUi::Zdjecie(S, DzS(Id), 76.f, 84.f)); DoPoziomu(R, V, 16.f); DoPionu(P, Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = 92.f, .Boki = 6.f, .Wyr = HAlign_Left, .Tresc = R }, [this, Id] { Klik(TEXT("pick")); OknoOsoby(Id); }), 8.f);
	}
	if (!bKtos) DoPionu(P, T(TEXT("Przyjmij pierwsze zlecenie, a zapiszesz tu czyjąś historię."), 20.f, Miekki(), EDzKroj::Tekst, 400.f), 6.f);
	const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, Panel(Przewijane(TEXT("kartoteka"), L)), 0.f, VAlign_Fill); DoPoziomu(R, Szerokie(500.f, Panel(Przewijane(TEXT("kolekcje"), P))), 20.f, VAlign_Fill);
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot()[Zaslona(S, .6f)]; O->AddSlot().HAlign(HAlign_Center).Padding(40.f, 108.f, 40.f, 34.f)[Szerokie(1840.f, R)]; return O;
}

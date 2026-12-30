// Okna: ustawienia, przewodnik, listy, decyzje i nowiny
#include "DzEkrany.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

using namespace DzBarwa;
#define FT(x) FString(TEXT(x))

namespace
{
	const TCHAR* const JESZCZE = TEXT("Jeszcze pomyślę");
	FString WCudzyslow(const std::string& T) { return FT("„") + DzS(T) + TEXT("”"); }
}

/* ---------- klocki ---------- */
TSharedRef<SWidget> SDzInterfejs::Rzad(const TArray<TSharedRef<SWidget>>& Guziki) { const TSharedRef<SHorizontalBox> R = Poziom(); for (const TSharedRef<SWidget>& G : Guziki) DoPoziomu(R, G, 12.f); return R; }
TSharedRef<SWidget> SDzInterfejs::GuzikZamknij(const FString& Napis) { return Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = Napis, .Wys = 56.f, .Boki = 34.f }, [this] { Klik(); Zamknij(); }); }

void SDzInterfejs::Komunikat(const FString& Tytul, const TArray<FString>& Akapity, const FString& Napis)
{
	Otworz({ .Id = TEXT("komunikat"), .Tresc = [this, Tytul, Akapity, Napis]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(Tytul, 46.f, Kosc(), EDzKroj::Naglowek, 540.f)); for (const FString& A : Akapity) DoPionu(V, T(A, 23.f, Miekki(), EDzKroj::Tekst, 540.f), 14.f);
		DoPionu(V, GuzikZamknij(Napis), 28.f, HAlign_Left); return V;
	} });
}

/* ---------- menu pauzy ---------- */
TSharedRef<SWidget> SDzInterfejs::OknoMenu()
{
	const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Przerwa"), 64.f, Kosc(), EDzKroj::Szyld), 0.f, HAlign_Center); const auto Wroc = [this] { Klik(); Gra->bMenu = false; Gra->Odswiez(); };
	const auto Dodaj = [&](const TCHAR* Napis, EDzPrzycisk R, TFunction<void()> Zrob) { DoPionu(V, Guzik({ .Rodzaj = R, .Napis = Napis, .Px = 24.f, .Wys = 60.f }, MoveTemp(Zrob)), 12.f); };
	Dodaj(TEXT("Wróć do gry"), EDzPrzycisk::Pelny, Wroc); if (Gra->Miejsce() == EDzMiejsce::Stol) Dodaj(TEXT("Odejdź od stołu"), EDzPrzycisk::Obrys, [this] { Klik(); Gra->bMenu = false; OdStolu(); });
	Dodaj(TEXT("Ustawienia"), EDzPrzycisk::Obrys, [this] { Klik(); OknoUstawien(); }); Dodaj(TEXT("Przewodnik"), EDzPrzycisk::Obrys, [this] { Klik(); OknoPrzewodnika(); });
	Dodaj(TEXT("Menu główne"), EDzPrzycisk::Obrys, [this] { Klik(); if (Gra->Miejsce() == EDzMiejsce::Stol) Gra->SkonczPrace(); Gra->Zapisz(); Gra->bWczytano = true; Gra->IdzDo(EDzMiejsce::Menu); });
	return SNew(SDzTlo).Styl(&S).OnObok(Wroc)[Szerokie(460.f, Panel(V, FMargin(44.f, 30.f, 44.f, 40.f), .98f))];
}

/* ---------- ustawienia ---------- */
TSharedRef<SWidget> SDzInterfejs::Wybor(const FString& Nazwa_, const TArray<TPair<FString, TFunction<void()>>>& Opcje, TFunction<int32()> Ktora)
{
	const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Miejsce(250.f, 48.f, T(Nazwa_, 22.f), HAlign_Left, VAlign_Center));
	for (int32 K = 0; K < Opcje.Num(); ++K) Rozepchnij(R, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = Opcje[K].Key, .Px = 20.f, .Wys = 48.f, .Boki = 8.f, .Aktywny = [Ktora, K] { return Ktora() == K; } }, [this, F = Opcje[K].Value] { Klik(); F(); }), K ? 8.f : 0.f);
	return R;
}
TSharedRef<SWidget> SDzInterfejs::Suwak(const FString& Nazwa_, double Od, double Do, TFunction<double()> Czytaj, TFunction<void(double)> Pisz, TFunction<FString(double)> Opis)
{
	const auto Ustaw = [this, Od, Do, Pisz](double V) { if (Gra.IsValid()) Pisz(FMath::Clamp(V, Od, Do)); }; const TSharedRef<SHorizontalBox> R = Poziom();
	// Nazwa jest przyciskiem tylko po to, żeby dało się na niej stanąć i zmieniać wartość strzałkami
	DoPoziomu(R, Szerokie(250.f, Guzik({ .Rodzaj = EDzPrzycisk::Pusty, .Wys = 48.f, .Boki = 0.f, .Wyr = HAlign_Left, .Tresc = T(Nazwa_, 22.f) }, [] {}, [Ustaw, Czytaj, Od, Do](int32 W_) { Ustaw(Czytaj() + W_ * (Do - Od) * .05); })));
	Rozepchnij(R, SNew(SSlider).Style(&S.Suwak).IsFocusable(false).Value_Lambda([Czytaj, Od, Do] { return float((Czytaj() - Od) / (Do - Od)); }).OnValueChanged_Lambda([Ustaw, Od, Do](float V) { Ustaw(Od + double(V) * (Do - Od)); }).OnMouseCaptureEnd_Lambda([this] { Klik(); if (Gra.IsValid()) Gra->Zapisz(); }));
	DoPoziomu(R, SNew(SBox).WidthOverride(90.f).HAlign(HAlign_Right).Visibility(EVisibility::HitTestInvisible)[SNew(STextBlock).Font(S.Font(EDzKroj::Gruby, 20.f)).ColorAndOpacity(FSlateColor(Miekki())).Text_Lambda([Czytaj, Opis] { return FText::FromString(Opis(Czytaj())); })], 14.f); return R;
}

void SDzInterfejs::OknoUstawien()
{
	Otworz({ .Id = TEXT("ustawienia"), .Szer = 940.f, .Tresc = [this]() -> TSharedRef<SWidget>
	{
		using FOpcja = TPair<FString, TFunction<void()>>; const TSharedRef<SVerticalBox> V = Pion(); const auto Procent = [](double X) { return FString::Printf(TEXT("%d%%"), FMath::RoundToInt32(X * 100.)); };
		const auto Glos = [&](const TCHAR* N, const char* Klucz, double Brak) { DoPionu(V, Suwak(N, 0., 1., [this, Klucz, Brak] { return Gra.IsValid() ? Gra->Ustawienia()[Klucz].num(Brak) : Brak; }, [this, Klucz](double X) { Gra->Ustawienia().set(Klucz, X); Gra->ZastosujUstawienia(); }, Procent), 4.f); };
		const auto Przelacz = [&](const TCHAR* N, const char* Klucz) { DoPionu(V, Wybor(N, { FOpcja(FT("Wyłączone"), [this, Klucz] { Gra->Ustawienia().set(Klucz, false); Gra->ZastosujUstawienia(); Gra->Zapisz(); }), FOpcja(FT("Włączone"), [this, Klucz] { Gra->Ustawienia().set(Klucz, true); Gra->ZastosujUstawienia(); Gra->Zapisz(); }) }, [this, Klucz] { const dz::Json& J = Gra->Ustawienia()[Klucz]; return J.isNull() || J.truthy() ? 1 : 0; }), 8.f); };
		DoPionu(V, T(TEXT("Ustawienia"), 50.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(TEXT("Obraz"), 28.f, Bursztyn(), EDzKroj::Naglowek), 10.f);
		DoPionu(V, Wybor(TEXT("Jakość"), { FOpcja(FT("Niska"), [this] { Gra->UstawJakosc(0); }), FOpcja(FT("Średnia"), [this] { Gra->UstawJakosc(1); }), FOpcja(FT("Wysoka"), [this] { Gra->UstawJakosc(2); }) }, [this] { return Gra->Jakosc(); }), 6.f);
		DoPionu(V, Suwak(TEXT("Skala rozdzielczości"), 50., 100., [this] { return double(Gra->SkalaObrazu()); }, [this](double X) { const int32 N = FMath::RoundToInt32(X); if (N != Gra->SkalaObrazu()) Gra->UstawSkaleObrazu(N); }, [this](double X) { const double H = Gra->RozmiarOkna().Y; return FString::Printf(TEXT("%dp"), FMath::RoundToInt32(H * X / 100.)); }), 4.f);
		DoPionu(V, Wybor(TEXT("Klatki na sekundę"), { FOpcja(FT("30"), [this] { Gra->UstawLimitKlatek(30); }), FOpcja(FT("60"), [this] { Gra->UstawLimitKlatek(60); }), FOpcja(FT("Bez limitu"), [this] { Gra->UstawLimitKlatek(0); }) }, [this] { const int32 L = Gra->LimitKlatek(); return L == 30 ? 0 : L == 60 ? 1 : 2; }), 4.f);
		DoPionu(V, Wybor(TEXT("Ekran"), { FOpcja(FT("W oknie"), [this] { Gra->UstawPelnyEkran(false); }), FOpcja(FT("Pełny ekran"), [this] { Gra->UstawPelnyEkran(true); }) }, [this] { return Gra->PelnyEkran() ? 1 : 0; }), 8.f);
		DoPionu(V, Suwak(TEXT("Jasność"), -1., 1., [this] { return Gra->Jasnosc(); }, [this](double X) { Gra->Ustawienia().set("jasnosc", X); Gra->ZastosujUstawienia(); }, [](double X) { return FString::Printf(TEXT("%+d"), FMath::RoundToInt32(X * 10.)); }), 4.f); Przelacz(TEXT("Ziarno obrazu"), "fx");
		const FString Karta = Gra->KartaGraficzna(); if (!Karta.IsEmpty()) DoPionu(V, T(FT("Karta graficzna: ") + Karta + TEXT(". Gdy obraz szarpie, obniż jakość albo skalę."), 18.f, Miekki(), EDzKroj::Tekst, 840.f), 8.f);
		DoPionu(V, T(TEXT("Dźwięk"), 28.f, Bursztyn(), EDzKroj::Naglowek), 16.f); Przelacz(TEXT("Dźwięk"), "sound"); Glos(TEXT("Głośność"), "glosnosc", .8); Glos(TEXT("Muzyka"), "muzyka", .5); Glos(TEXT("Deszcz"), "deszcz", .7);
		const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, Rzad({ GuzikZamknij(TEXT("Gotowe")), Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = TEXT("Przewodnik"), .Wys = 56.f }, [this] { Klik(); OknoPrzewodnika(); }) }));
		if (Gra->Miejsce() != EDzMiejsce::Menu) DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = TEXT("Zacznij od nowa"), .Wys = 56.f }, [this] { Klik(); OknoResetu(); })); DoPionu(V, R, 22.f); return V;
	}, .Po = [this] { if (Gra.IsValid()) Gra->Zapisz(); } });
}

void SDzInterfejs::OknoResetu()
{
	Otworz({ .Id = TEXT("reset"), .Tresc = [this]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Skasować cały postęp?"), 46.f, Kosc(), EDzKroj::Naglowek, 540.f)); DoPionu(V, T(TEXT("Monety, narzędzia, kartoteka i wszystkie rzeczy przepadną. Tego nie da się cofnąć."), 23.f, Miekki(), EDzKroj::Tekst, 540.f), 14.f);
		DoPionu(V, Rzad({ GuzikZamknij(TEXT("Zostaw")), Guzik({ .Wys = 56.f, .Boki = 30.f, .Tresc = T(TEXT("Skasuj wszystko"), 21.f, Czerwien(), EDzKroj::Gruby) }, [this] { ZamknijWszystko(); Zrodla.Reset(); Gra->NowaGra(); Klik(TEXT("door")); Gra->IdzDo(EDzMiejsce::Warsztat); Zmien(); }) }), 28.f); return V;
	} });
}
void SDzInterfejs::OknoNowejGry() { OknoResetu(); }

/* ---------- przewodnik ---------- */
void SDzInterfejs::OknoPrzewodnika(int32 Od)
{
	StronaPrzewodnika = Od; Otworz({ .Id = TEXT("przewodnik"), .Szer = 1100.f, .Tresc = [this]() -> TSharedRef<SWidget> { return Strona(StronaPrzewodnika); }, .Po = [this] { if (Gotowa() && !St()["seen"]["guide"].truthy()) { Gr().S.set("seen").set("guide", 1); Gra->Zapisz(); } } });
}

TSharedRef<SWidget> SDzInterfejs::Strona(int32 N)
{
	struct FW { const TCHAR* Ikona; const TCHAR* Tytul; const TCHAR* Tekst; }; struct FS { const TCHAR* Tytul; const TCHAR* Wstep; TArray<FW> W; };
	static const TArray<FS> Strony = {
		{ TEXT("Drugie Życie"), TEXT("Prowadzisz nocny lombard. Kupujesz zepsute, naprawiasz, sprzedajesz drożej. Miejsca zmieniasz u góry ekranu albo klawiszami 1–5."), {
			{ TEXT("targ"), TEXT("Targ"), TEXT("zepsuty towar i zaułek z rzeczami za darmo") }, { TEXT("warsztat"), TEXT("Warsztat"), TEXT("Twój stół i kolejka rzeczy do naprawy") }, { TEXT("lombard"), TEXT("Lombard"), TEXT("klienci, ich pieniądze i ich historie") }, { TEXT("zaplecze"), TEXT("Zaplecze"), TEXT("lepsze narzędzia, skrytki, farby, wystrój") }, { TEXT("kartoteka"), TEXT("Kartoteka"), TEXT("ślad po wszystkim, co przeszło przez ręce") } } },
		{ TEXT("Mysz i klawisze"), TEXT("Przy stole pracujesz myszą."), {
			{ TEXT("mysz_lewy"), TEXT("Lewy przycisk"), TEXT("działa: klikasz luźną część, przytrzymujesz narzędzie na śrubie, pocierasz brud") }, { TEXT("mysz_prawy"), TEXT("Prawy przycisk"), TEXT("przeciągnij, żeby obrócić rzecz; przerywa też zaczęty ruch") }, { TEXT("mysz_kolko"), TEXT("Kółko"), TEXT("przybliża, a wciśnięte przesuwa widok") }, { TEXT("dlon"), TEXT("Spacja"), TEXT("odkłada to, co trzymasz") }, { TEXT("oko"), TEXT("1–9 i H"), TEXT("cyfry biorą narzędzia z paska, H to „Pokaż”: jedyna podpowiedź, gdy utkniesz") }, { TEXT("wstecz"), TEXT("Esc"), TEXT("przerwa; postęp zapisuje się sam") } } },
		{ TEXT("Naprawa"), TEXT("Każda rzecz idzie tą samą drogą, a kreski u góry pokazują, ile jej zostało."), {
			{ TEXT("screw"), TEXT("Rozbieranie"), TEXT("śruby puszczają pod narzędziem, reszta schodzi po kliknięciu") }, { TEXT("wash"), TEXT("Części"), TEXT("bierzesz je z blatu po jednej, czyścisz i malujesz") }, { TEXT("proba"), TEXT("Mechanizm"), TEXT("próba (T) puszcza ruch i pokazuje, gdzie staje; lupa mówi, co się tam zepsuło") }, { TEXT("schemat"), TEXT("Schemat"), TEXT("Tab: części po kolei i do czego służą") }, { TEXT("wrench"), TEXT("Składanie"), TEXT("w odwrotnej kolejności; część z tacki przeciągasz albo klikasz ją, a potem jej miejsce") } } },
		{ TEXT("Narzędzia do części"), TEXT("Do mocnej rdzy trafi się wanna z prądem, a do ostrzy kamień. Same pojawią się na stole."), {
			{ TEXT("wash"), TEXT("Gąbka"), TEXT("ściera brud") }, { TEXT("strip"), TEXT("Piaskarka"), TEXT("zdmuchuje starą farbę") }, { TEXT("rust"), TEXT("Kwas"), TEXT("zjada rdzę") }, { TEXT("paint"), TEXT("Pistolet"), TEXT("kładzie nowy kolor") }, { TEXT("screw"), TEXT("Wkrętak"), TEXT("śruby") }, { TEXT("wrench"), TEXT("Klucz"), TEXT("nakrętki i cieknące rury") }, { TEXT("pliers"), TEXT("Szczypce"), TEXT("wyciągają części, wpinają przewody") }, { TEXT("hammer"), TEXT("Młotek"), TEXT("wbija kołki, prostuje") } } },
		{ TEXT("Narzędzia do środka"), TEXT(""), {
			{ TEXT("lens"), TEXT("Lupa"), TEXT("mówi, co się zepsuło") }, { TEXT("oil"), TEXT("Oliwiarka"), TEXT("na zatarte części") }, { TEXT("lut"), TEXT("Lutownica"), TEXT("skleja pęknięcia") }, { TEXT("air"), TEXT("Gruszka"), TEXT("wydmuchuje kurz") }, { TEXT("magnet"), TEXT("Magnes"), TEXT("łapie zgubione śrubki") }, { TEXT("crank"), TEXT("Korbka"), TEXT("nakręca sprężynę") }, { TEXT("meter"), TEXT("Miernik"), TEXT("stroi i ustawia") }, { TEXT("link"), TEXT("Złącze"), TEXT("łączy przerwany obwód") }, { TEXT("file"), TEXT("Pilnik"), TEXT("dorabia klucz") } } },
		{ TEXT("Interesy"), TEXT("Im czyściej naprawisz, tym więcej gwiazdek i wyższa wycena."), {
			{ TEXT("lombard"), TEXT("Oferta"), TEXT("sprzedajesz albo czekasz na kogoś hojniejszego; każdy klient dopłaca za coś innego") }, { TEXT("moneta"), TEXT("Na kreskę"), TEXT("gdy brakuje monet, bierzesz teraz, a płacisz po sprzedaży, 20% drożej") }, { TEXT("gwiazda"), TEXT("Zlecenia"), TEXT("cudze rzeczy oddajesz właścicielom, a oni opowiadają dalej") }, { TEXT("targ"), TEXT("Następna noc"), TEXT("po choć jednej naprawie możesz zamknąć targ i zobaczyć nowy towar") } } },
	};
	const int32 Ost = Strony.Num() - 1; N = FMath::Clamp(N, 0, Ost); const FS& P = Strony[N]; const TSharedRef<SVerticalBox> V = Pion(); const auto Przejdz = [this](int32 Dokad) { Klik(); StronaPrzewodnika = Dokad; bOknoBrudne = true; Wybrany = -1; };
	const TSharedRef<SHorizontalBox> G = Poziom(); Rozepchnij(G, T(P.Tytul, 60.f, Kosc(), EDzKroj::Szyld)); DoPoziomu(G, T(FString::Printf(TEXT("%d z %d"), N + 1, Ost + 1), 20.f, Miekki())); DoPionu(V, G); if (*P.Wstep) DoPionu(V, T(P.Wstep, 23.f, Miekki(), EDzKroj::Tekst, 990.f), 8.f);
	const TSharedRef<SHorizontalBox> Kol = Poziom(); const int32 Pol = P.W.Num() > 6 ? (P.W.Num() + 1) / 2 : P.W.Num(); const float Szer = P.W.Num() > 6 ? 480.f : 990.f; TSharedPtr<SVerticalBox> K;
	for (int32 I = 0; I < P.W.Num(); ++I)
	{
		if (I % Pol == 0) { K = Pion(); DoPoziomu(Kol, Szerokie(Szer, K.ToSharedRef()), 30.f, VAlign_Top); }
		const TSharedRef<SHorizontalBox> R = Poziom(); const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, T(P.W[I].Tytul, 25.f, Kosc(), EDzKroj::Naglowek)); DoPionu(X, T(P.W[I].Tekst, 21.f, Miekki(), EDzKroj::Tekst, Szer - 90.f)); DoPoziomu(R, DzUi::Ikona(S, P.W[I].Ikona, 54.f, Kosc())); DoPoziomu(R, X, 22.f); DoPionu(K.ToSharedRef(), R, 14.f);
	}
	DoPionu(V, SNew(SBox).MinDesiredHeight(480.f).VAlign(VAlign_Top).Visibility(EVisibility::HitTestInvisible)[Kol], 20.f); const TSharedRef<SHorizontalBox> D = Poziom(); if (N > 0) DoPoziomu(D, Guzik({ .Napis = TEXT("Wstecz"), .Wys = 56.f, .Boki = 30.f }, [Przejdz, N] { Przejdz(N - 1); }));
	Rozepchnij(D, N < Ost ? Rzad({ Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Dalej"), .Wys = 56.f, .Boki = 44.f }, [Przejdz, N] { Przejdz(N + 1); }) }) : Rzad({ GuzikZamknij(TEXT("Zaczynam")) }), 12.f); if (N < Ost) DoPoziomu(D, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = TEXT("Pomiń"), .Wys = 56.f }, [this] { Klik(); Zamknij(); })); DoPionu(V, D, 22.f); return V;
}

/* ---------- decyzje ---------- */
void SDzInterfejs::OknoWykonczenia()
{
	Klik(TEXT("pick")); Otworz({ .Id = TEXT("wykonczenie"), .Szer = 760.f, .bZamykalne = false, .Tresc = [this]() -> TSharedRef<SWidget>
	{
		const auto Kto = [this](bool bNowe) { TArray<FString> L; for (const dz::Json& C : Tab("CUSTOMERS").items()) if (bNowe ? C["pat"].num() < 0 : C["pat"].num() > .05) L.Add(DzS(C["name"].str())); return FString::Join(L, TEXT(", ")); };
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("Jak to odnowić?"), 46.f, Kosc(), EDzKroj::Naglowek));
		const auto Droga_ = [&](const TCHAR* Tytul, const TCHAR* Opis, const FString& Doplata, const TCHAR* Jak)
		{
			const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, T(Tytul, 32.f, Kosc(), EDzKroj::Naglowek)); DoPionu(X, T(Opis, 21.f, Miekki(), EDzKroj::Tekst, 610.f), 4.f); if (!Doplata.IsEmpty()) DoPionu(X, T(FT("Dopłacają: ") + Doplata, 19.f, Bursztyn(), EDzKroj::Tekst, 610.f), 8.f); const FString J = Jak;
			DoPionu(V, Guzik({ .Wys = 162.f, .Wyr = HAlign_Left, .Tresc = X }, [this, J] { Zamknij(); Gra->UstawWykonczenie(J); Klik(TEXT("stage")); }), 16.f);
		};
		Droga_(TEXT("Jak nowe"), TEXT("Każda część do gołego i nowy lakier. Więcej roboty, pełna wycena."), Kto(true), TEXT("nowe")); Droga_(TEXT("Z patyną"), TEXT("Myjesz części i naprawiasz mechanizm, a ślady czasu zostają. Szybciej, ale wycena niższa o 8%."), Kto(false), TEXT("patyna")); return V;
	} });
}

void SDzInterfejs::OknoGoracego(int32 Uid)
{
	Otworz({ .Id = TEXT("gorace"), .Szer = 760.f, .Tresc = [this, Uid]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); const dz::Json* I = Gr().find(Uid); if (!I) { DoPionu(V, GuzikZamknij(TEXT("Zamknij"))); return V; }
		DoPionu(V, T(Nazwa(*I), 46.f, Kosc(), EDzKroj::Naglowek, 660.f)); DoPionu(V, T(DzS(Tab("HOT").str()), 23.f, Miekki(), EDzKroj::Tekst, 660.f), 8.f);
		const auto Jak = [&](const TCHAR* Tytul, const FString& Opis, int32 Ile, const char* Co)
		{
			const std::string C = Co; const TSharedRef<SHorizontalBox> R = Poziom(); const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, T(Tytul, 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(X, T(Opis, 20.f, Miekki(), EDzKroj::Tekst, 440.f), 2.f); Rozepchnij(R, X); DoPoziomu(R, DzUi::Monety(S, Ile, 34.f, Kosc()), 14.f);
			DoPionu(V, Guzik({ .Wys = 116.f, .Wyr = HAlign_Fill, .Tresc = R }, [this, Uid, C]
			{
				if (!Gr().settleHot(Uid, C).truthy()) { Tost(TEXT("Brak wolnych skrytek pod ladą")); return; }
				Zamknij(); if (C == "cicho") { Klik(TEXT("snap")); Zmien(); Gra->IdzDo(EDzMiejsce::Lombard); return; }
				Zaplacono(C == "oddaj" ? TEXT("Właścicielka płakała. Trochę.") : TEXT("Handlarz nawet nie zdjął rękawiczek."), 14, TEXT("coin"));
			}), 14.f);
		};
		Jak(TEXT("Oddaj właścicielowi"), FT("Znaleźne. Śpisz spokojnie."), Gr().hotPay("oddaj", *I), "oddaj"); Jak(TEXT("Zapytaj Handlarza"), FT("Bierze bez pytań."), Gr().hotPay("handlarz", *I), "handlarz"); Jak(TEXT("Sprzedaj po cichu"), FT("Około pełnej ceny. Czasem po takiej sprzedaży ktoś przychodzi z odznaką."), Gr().estimate(*I), "cicho");
		DoPionu(V, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = JESZCZE }, [this] { Klik(); Zamknij(); }), 16.f, HAlign_Left); return V;
	} });
}

void SDzInterfejs::OknoCzyje(int32 Uid)
{
	Otworz({ .Id = TEXT("czyje"), .Szer = 820.f, .Tresc = [this, Uid]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); const dz::Json* I = Gr().find(Uid); if (!I || !(*I)["clue"].truthy()) { DoPionu(V, GuzikZamknij(TEXT("Zamknij"))); return V; }
		const dz::Json& Zn = Tab("MARKS"); DoPionu(V, T(TEXT("Czyje to było?"), 46.f, Kosc(), EDzKroj::Naglowek)); for (const std::string& M : Gr().marksOf(*I)) { const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, DzUi::Ikona(S, TEXT("kropka"), 14.f, Bursztyn())); DoPoziomu(R, T(DzS(Zn[M][0].str()), 22.f), 10.f); DoPionu(V, R, 6.f); }
		for (const std::string& Kto : Gr().suspects(*I))
		{
			// O każdym wiadomo tylko część, tak samo jak w wersji na telefon
			TArray<FString> Cechy; int32 K = 0; const int32 Bez = (I->operator[]("seed").integer() + int32(Kto.size())) % 3; for (const dz::Json& M : Tab("TRAITS")[Kto].items()) if (K++ != Bez) Cechy.Add(DzS(Zn[M.str()][1].str()));
			const TSharedRef<SHorizontalBox> R = Poziom(); const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, T(DzS(Klient(Kto)["name"].str()), 28.f, Kosc(), EDzKroj::Naglowek)); DoPionu(X, T(FString::Join(Cechy, TEXT(", ")), 20.f, Miekki())); DoPoziomu(R, DzUi::Zdjecie(S, DzS(Kto), 96.f, 104.f)); DoPoziomu(R, X, 20.f);
			DoPionu(V, Guzik({ .Wys = 112.f, .Boki = 14.f, .Wyr = HAlign_Left, .Tresc = R }, [this, Uid, Kto] { const dz::Json W_ = Gr().guess(Uid, Kto); if (!W_.truthy()) return; const bool bTak = W_["ok"].truthy(); if (bTak) Rysunek->Monety(18); Klik(bTak ? TEXT("coin") : TEXT("sad")); Zamknij(); Zmien(); OknoTrafienia(W_, Kto); }), 12.f);
		}
		DoPionu(V, T(FT("Trafisz: znaleźne ") + DzUi::Liczba(Gr().cluePay(*I)) + TEXT(". Pudło: rzecz zostaje u Ciebie."), 20.f, Miekki()), 14.f); DoPionu(V, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = JESZCZE }, [this] { Klik(); Zamknij(); }), 8.f, HAlign_Left); return V;
	} });
}

/* ---------- ludzie ---------- */
namespace
{
	// Portret po lewej, treść po prawej
	TSharedRef<SWidget> ZPortretem(FDzStyl& S, const std::string& Kto, const TSharedRef<SWidget>& Tresc)
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, DzUi::Zdjecie(S, DzS(Kto), 330.f, 400.f), 0.f, VAlign_Top); DoPoziomu(R, Tresc, 36.f, VAlign_Top); return R;
	}
	constexpr float OBOK = 500.f, Z_PORTRETEM = 964.f;
}
void SDzInterfejs::OknoTrafienia(const dz::Json& Wynik, const std::string& Kto)
{
	Otworz({ .Id = TEXT("trafienie"), .Szer = Z_PORTRETEM, .Tresc = [this, Wynik, Kto]() -> TSharedRef<SWidget>
	{
		const bool bTak = Wynik["ok"].truthy(); const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(Klient(Kto)["name"].str()), 58.f, Kosc(), EDzKroj::Szyld)); DoPionu(V, Cytat(bTak ? DzS(Tab("FOUND")[Kto].str()) : FT("To nie moje. Ale miło, że ktoś o mnie pomyślał."), 25.f, OBOK), 16.f);
		DoPionu(V, bTak ? Para(TEXT("Znaleźne"), DzUi::Monety(S, Wynik["pay"].num(), 42.f, Kosc())) : T(TEXT("Właściciel się nie znalazł. Rzecz możesz normalnie sprzedać."), 21.f, Miekki(), EDzKroj::Tekst, OBOK), 20.f); DoPionu(V, GuzikZamknij(TEXT("Zamknij")), 28.f, HAlign_Left); return ZPortretem(S, Kto, V);
	} });
}
void SDzInterfejs::OknoZlecenia(const dz::Json& Wynik)
{
	Otworz({ .Id = TEXT("zlecenie"), .Szer = Z_PORTRETEM, .Tresc = [this, Wynik]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(Wynik["c"]["name"].str()), 58.f, Kosc(), EDzKroj::Szyld)); DoPionu(V, Cytat(DzS(Wynik["line"].str()), 25.f, OBOK), 16.f); DoPionu(V, Para(TEXT("Zapłata"), DzUi::Monety(S, Wynik["pay"].num(), 42.f, Kosc())), 20.f); if (Wynik["tip"].truthy()) DoPionu(V, Para(TEXT("Napiwek"), DzUi::Monety(S, Wynik["tip"].num(), 28.f, Kosc())), 4.f);
		if (Wynik["last"].truthy()) DoPionu(V, T(TEXT("Ta historia dobiegła końca. Całość jest w kartotece."), 21.f, Miekki(), EDzKroj::Tekst, OBOK), 14.f); DoPionu(V, GuzikZamknij(TEXT("Zamknij")), 28.f, HAlign_Left); return ZPortretem(S, Wynik["c"]["id"].str(), V);
	} });
}
void SDzInterfejs::OknoOsoby(const std::string& Id)
{
	Otworz({ .Id = TEXT("osoba"), .Szer = Z_PORTRETEM, .Tresc = [this, Id]() -> TSharedRef<SWidget>
	{
		const dz::Json& C = Klient(Id); const int32 N = St()["story"][Id].integer(); const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(C["name"].str()), 58.f, Kosc(), EDzKroj::Szyld)); int32 K = 0;
		for (const dz::Json& H : C["story"].items()) { if (K++ >= N) break; const dz::ItemDef* D = Gra->Dane.item(H["type"].str()); DoPionu(V, T(D ? DzS(D->name) : FString(), 28.f, Kosc(), EDzKroj::Naglowek), 20.f); DoPionu(V, T(WCudzyslow(H["in"].str()), 22.f, Miekki(), EDzKroj::Tekst, OBOK), 4.f); DoPionu(V, T(WCudzyslow(H["out"].str()), 22.f, Kosc(), EDzKroj::Tekst, OBOK), 8.f); }
		if (N < int32(C["story"].size())) DoPionu(V, T(TEXT("Ciąg dalszy przyjdzie sam, z następnym zleceniem."), 20.f, Miekki(), EDzKroj::Tekst, OBOK), 20.f); DoPionu(V, GuzikZamknij(TEXT("Zamknij")), 24.f, HAlign_Left); return ZPortretem(S, Id, V);
	} });
}

/* ---------- rzeczy ---------- */
void SDzInterfejs::OknoListu(const dz::Json& Paczka)
{
	Otworz({ .Id = TEXT("list"), .Szer = 760.f, .Tresc = [this, Paczka]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(TEXT("List z paczki"), 46.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, Cytat(DzS(Tab("LETTERS")[Paczka["l"].integer()]["in"].str()), 25.f, 660.f), 14.f); DoPionu(V, Mini(Paczka["item"], 320.f), 10.f, HAlign_Center); DoPionu(V, T(Nazwa(Paczka["item"]), 30.f, Kosc(), EDzKroj::Naglowek), 4.f, HAlign_Center);
		DoPionu(V, T(TEXT("Po naprawie możesz to odesłać. Odpowiedź przyjdzie następnej nocy."), 21.f, Miekki(), EDzKroj::Tekst, 660.f), 14.f); DoPionu(V, GuzikZamknij(TEXT("Biorę się za to")), 24.f, HAlign_Left); return V;
	} });
}
void SDzInterfejs::OknoWpisu(const std::string& Typ)
{
	Otworz({ .Id = TEXT("wpis"), .Szer = 980.f, .Tresc = [this, Typ]() -> TSharedRef<SWidget>
	{
		const dz::Json& E = St()["album"][Typ]; const dz::Json& I = E["snap"]; const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(Nazwa(I), 54.f, Kosc(), EDzKroj::Szyld, 440.f)); DoPionu(V, DzUi::Gwiazdki(S, E["best"].integer(), 32.f), 8.f, HAlign_Left); DoPionu(V, T(Historia(I), 23.f, Kosc(), EDzKroj::Tekst, 440.f), 16.f);
		DoPionu(V, Para(TEXT("Odnowione"), T(DzUi::Liczba(E["n"].num()), 24.f, Kosc(), EDzKroj::Gruby)), 22.f); DoPionu(V, Para(TEXT("Najlepsza cena"), T(E["top"].truthy() ? DzUi::Liczba(E["top"].num()) : FT("jeszcze brak"), 24.f, Kosc(), EDzKroj::Gruby)), 6.f); DoPionu(V, GuzikZamknij(TEXT("Zamknij")), 28.f, HAlign_Left);
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Mini(I, 400.f)); DoPoziomu(R, Szerokie(440.f, V), 36.f); return R;
	} });
}
void SDzInterfejs::OknoPolki(int32 Uid)
{
	Otworz({ .Id = TEXT("polka"), .Szer = 980.f, .Tresc = [this, Uid]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); const dz::Json* P = Gr().find(Uid); if (!P) { DoPionu(V, GuzikZamknij(TEXT("Zamknij"))); return V; }
		const dz::Json& I = *P; DoPionu(V, T(Nazwa(I), 54.f, Kosc(), EDzKroj::Szyld, 440.f)); DoPionu(V, DzUi::Gwiazdki(S, I["stars"].integer(), 32.f), 8.f, HAlign_Left); DoPionu(V, T(Historia(I), 23.f, Kosc(), EDzKroj::Tekst, 440.f), 16.f); DoPionu(V, Para(TEXT("Wycena"), DzUi::Monety(S, Gr().estimate(I), 36.f, Kosc())), 20.f);
		if (I["owed"].truthy()) DoPionu(V, Para(TEXT("Do spłaty"), T(DzUi::Liczba(I["owed"].num()), 24.f, Kosc(), EDzKroj::Gruby)), 6.f); DoPionu(V, GuzikZamknij(TEXT("Zamknij")), 28.f, HAlign_Left); const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, Mini(I, 400.f)); DoPoziomu(R, Szerokie(440.f, V), 36.f); return R;
	} });
}
void SDzInterfejs::OknoZakupu(const std::string& Rodzaj, const std::string& Id)
{
	Otworz({ .Id = TEXT("zakup"), .Tresc = [this, Rodzaj, Id]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion();
		if (Rodzaj == "tool")
		{
			for (const dz::Json& N : Tab("TOOLS").items())
			{
				if (N["id"].str() != Id) continue;
				const int32 Lv = St()["tools"][Id].integer(); DoPionu(V, DzUi::Ikona(S, Id == "repair" ? FString(Lv == 1 ? TEXT("wrench") : TEXT("screw")) : Id == "polish" ? FT("lens") : DzS(Id), 150.f, Kosc()), 0.f, HAlign_Center); DoPionu(V, T(DzS(N["levels"][Lv].str()), 46.f, Kosc(), EDzKroj::Naglowek, 540.f), 14.f); DoPionu(V, T(FT("Zamiast: ") + DzS(N["levels"][Lv - 1].str()).ToLower() + TEXT(". Leży już przy stole."), 22.f, Miekki(), EDzKroj::Tekst, 540.f), 6.f);
			}
		}
		else
		{
			const std::vector<dz::Json>& B = Tab("COLORS").items(); const int32 Ile = FMath::Min(Gr().colorsOpen(), int32(B.size())), Od = FMath::Max(0, Ile - Tab("PAINTS")["step"].integer(2)); TArray<FString> Nowe; const TSharedRef<SHorizontalBox> R = Poziom();
			for (int32 K = 0; K < Ile; ++K) { const bool bN = K >= Od; DoPoziomu(R, DzUi::Ikona(S, TEXT("kropka"), bN ? 58.f : 36.f, ZNazwy(B[size_t(K)]["hex"].str())), 4.f); if (bN) Nowe.Add(DzS(B[size_t(K)]["name"].str()).ToLower()); }
			DoPionu(V, T(TEXT("Nowe farby"), 46.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, R, 14.f); DoPionu(V, T(FT("Czekają przy malowaniu: ") + FString::Join(Nowe, TEXT(", ")) + TEXT("."), 22.f, Miekki(), EDzKroj::Tekst, 540.f), 14.f);
		}
		DoPionu(V, GuzikZamknij(TEXT("Biorę")), 26.f, HAlign_Left); return V;
	} });
}

/* ---------- nowiny ---------- */
void SDzInterfejs::OknoSwitu(const dz::Json& Zdarzenia)
{
	Otworz({ .Id = TEXT("swit"), .Szer = 700.f, .Tresc = [this, Zdarzenia]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(FString::Printf(TEXT("Noc %d"), St()["day"].integer()), 58.f, Kosc(), EDzKroj::Szyld));
		for (const dz::Json& E : Zdarzenia.items())
		{
			const std::string& K = E["k"].str(); const TCHAR* Tytul = K == "mail" ? TEXT("Odpowiedź na paczkę") : K == "kontrola" ? TEXT("Wizyta z odznaką") : TEXT("Pod drzwiami leży paczka"); DoPionu(V, T(Tytul, 30.f, Kosc(), EDzKroj::Naglowek), 20.f);
			if (K == "mail") { DoPionu(V, Cytat(DzS(Tab("LETTERS")[E["l"].integer()]["out"].str()), 23.f, 600.f), 8.f); DoPionu(V, Para(TEXT("W kopercie"), DzUi::Monety(S, E["pay"].num(), 32.f, Kosc())), 12.f); }
			else DoPionu(V, T(K == "kontrola" ? FT("Ktoś sprawdzał, co ostatnio sprzedajesz. Kosztowało Cię to ") + DzUi::Liczba(E["fine"].num()) + TEXT(".") : FT("Bez nadawcy. Czeka w warsztacie."), 22.f, Miekki(), EDzKroj::Tekst, 600.f), 6.f);
		}
		DoPionu(V, GuzikZamknij(TEXT("Do roboty")), 28.f, HAlign_Left); return V;
	} });
}
void SDzInterfejs::OknoNieobecnosci(const dz::Json& Lista)
{
	Klik(TEXT("coin")); Otworz({ .Id = TEXT("nieobecnosc"), .Tresc = [this, Lista]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); const int32 N = int32(Lista.size()); DoPionu(V, T(TEXT("Kiedy Cię nie było"), 46.f, Kosc(), EDzKroj::Naglowek)); DoPionu(V, T(N == 1 ? FT("Zeszła jedna rzecz:") : FString::Printf(TEXT("Zeszło rzeczy: %d"), N), 22.f, Miekki()), 8.f);
		for (const dz::Json& X : Lista.items()) DoPionu(V, Para(Nazwa(X["i"]), DzUi::Monety(S, X["price"].num(), 28.f, Kosc())), 10.f); DoPionu(V, GuzikZamknij(TEXT("Dobrze")), 26.f, HAlign_Left); return V;
	} });
}
void SDzInterfejs::OknoZrodla(const dz::Json& Kat)
{
	Klik(TEXT("stage")); Otworz({ .Id = TEXT("zrodlo"), .Szer = 900.f, .Tresc = [this, Kat]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(DzS(Kat["name"].str()), 58.f, Kosc(), EDzKroj::Szyld)); DoPionu(V, T(DzS(Kat["by"].str()), 23.f, Miekki(), EDzKroj::Tekst, 800.f), 4.f); TSharedPtr<SHorizontalBox> R; int32 K = 0;
		for (const dz::ItemDef& D : Gra->Dane.items) { if (D.cat != Kat["id"].str()) continue; if (K++ % 5 == 0) { R = Poziom(); DoPionu(V, R.ToSharedRef(), 14.f); } const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, Cien(D.id, 130.f), 0.f, HAlign_Center); DoPionu(X, DzUi::Tekst(S, DzS(D.name), 19.f, Kosc(), EDzKroj::Tekst, 146.f, ETextJustify::Center), 4.f, HAlign_Center); DoPoziomu(R.ToSharedRef(), Szerokie(150.f, X), 12.f, VAlign_Top); }
		DoPionu(V, T(TEXT("Te rzeczy będą się teraz pojawiać na nocnym targu."), 21.f, Miekki()), 18.f); DoPionu(V, GuzikZamknij(TEXT("Dobrze wiedzieć")), 24.f, HAlign_Left); return V;
	} });
}
void SDzInterfejs::OknoKolekcji(const dz::Json& Lista)
{
	Klik(TEXT("done")); Rysunek->Monety(14); Otworz({ .Id = TEXT("kolekcja"), .Szer = 700.f, .Tresc = [this, Lista]() -> TSharedRef<SWidget>
	{
		const TSharedRef<SVerticalBox> V = Pion(); for (const dz::Json& C : Lista.items()) { DoPionu(V, T(FT("Kolekcja: ") + DzS(C["name"].str()), 46.f, Kosc(), EDzKroj::Naglowek, 600.f), 26.f); DoPionu(V, T(DzS(C["text"].str()), 23.f, Miekki(), EDzKroj::Tekst, 600.f), 4.f); DoPionu(V, Para(TEXT("Nagroda"), DzUi::Monety(S, C["gold"].num(), 38.f, Kosc())), 14.f); DoPionu(V, T(TEXT("Oferty klientów wyższe o 2%."), 21.f, Miekki()), 4.f); }
		DoPionu(V, GuzikZamknij(TEXT("Do gabloty")), 26.f, HAlign_Left); return V;
	} });
}

// Po jednej naraz i dopiero wtedy, gdy gracz stoi w lombardzie
void SDzInterfejs::Wiesci()
{
	if (!St()["seen"]["guide"].truthy()) { OknoPrzewodnika(); return; }
	if (Gra->Nieobecnosc.truthy() && Gra->Nieobecnosc.size()) { const dz::Json L = Gra->Nieobecnosc; Gra->Nieobecnosc = dz::Json(); OknoNieobecnosci(L); return; }
	if (Wejscie < 1.f) return;                                     // claimSets liczy kolekcje, więc nie co klatkę
	const dz::Json Zestawy = bBrudne ? Gr().claimSets() : dz::Json(); if (Zestawy.size()) { Zmien(); OknoKolekcji(Zestawy); return; }
	for (dz::Json* Z : { &Gra->Nowosci, &Gr().newCats }) if (Z->size()) { for (const dz::Json& C : Z->items()) Zrodla.Add(C); *Z = dz::Json(); }
	if (Zrodla.Num()) { const dz::Json C = Zrodla[0]; Zrodla.RemoveAt(0); OknoZrodla(C); }
}

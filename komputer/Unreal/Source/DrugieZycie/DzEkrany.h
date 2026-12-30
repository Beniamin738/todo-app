// Interfejs gry. Jeden widżet nad sceną trzyma cztery warstwy: rysunek, ekran miejsca, górny pasek i okna.
// Drzewo powstaje na nowo tylko po zmianie stanu gry; to, co zmienia się co klatkę, czytają atrybuty z pól wypełnianych w Takt.
#pragma once
#include "DzStyl.h"
#include "DzGra.h"
#include "DzRysunek.h"
#include "InputCoreTypes.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"

class SBox; class SScrollBox; class SDzInterfejs; class FDzKlawisze;

// Tło okna: łapie mysz, a kliknięcie obok zamyka
class SDzTlo : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDzTlo) : _Styl(nullptr), _Krycie(.72f) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(float, Krycie)
		SLATE_ARGUMENT(TFunction<void()>, OnObok)
		SLATE_DEFAULT_SLOT(FArguments, Content)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z) override { bDol = Z.GetEffectingButton() == EKeys::LeftMouseButton; return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Z) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
	virtual FReply OnMouseWheel(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
private:
	TFunction<void()> OnObok; bool bDol = false;
};

// Część na tacce: naciśnięcie bierze ją do ręki, puszczenie po przeciągnięciu upuszcza
class SDzCzesc : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDzCzesc) : _Styl(nullptr), _Niesiona(false) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(FString, Napis)
		SLATE_ATTRIBUTE(bool, Niesiona)
		SLATE_ARGUMENT(TFunction<void()>, OnWez)
		SLATE_ARGUMENT(TFunction<void()>, OnUpusc)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z) override;
	virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Z) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Z) override { return OnMouseButtonDown(G, Z); }
private:
	TFunction<void()> OnWez, OnUpusc; TAttribute<bool> Niesiona; FVector2D Od = FVector2D::ZeroVector;
};

// Opis przycisku dla SDzInterfejs::Guzik
struct FDzOpis
{
	EDzPrzycisk Rodzaj = EDzPrzycisk::Obrys;
	FString Napis, Ikona, Klawisz;
	float Px = 21.f, Wys = 52.f, Boki = 24.f;
	double Monety = -1.;
	bool bWlaczony = true;
	EHorizontalAlignment Wyr = HAlign_Center;
	TSharedPtr<SWidget> Tresc;                                     // zamiast napisu
	TFunction<bool()> Aktywny;                                     // wybrany
	TFunction<bool()> Dostepny;                                    // gdy dostępność zmienia się bez przebudowy ekranu
};

struct FDzOkno
{
	FString Id; float Szer = 640.f; bool bZamykalne = true;
	TFunction<TSharedRef<SWidget>()> Tresc;
	TFunction<void()> Po;                                          // po zamknięciu
};

class SDzInterfejs : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDzInterfejs) {}
	SLATE_END_ARGS()
	void Construct(const FArguments& A, UDzGra* InGra);
	virtual ~SDzInterfejs() override;
	void Takt(float Dt);                                           // z FDzKlawisze, przed liczeniem układu: nowe widżety mają od razu dobry rozmiar
	bool Klawisz(const FKeyEvent& K);                              // z FDzKlawisze, zanim klawisz dostanie gra; true: zużyty
	void UzytoMyszy() { Wybrany = -1; }

private:
	using W = TSharedRef<SWidget>;
	W Guzik(const FDzOpis& O, TFunction<void()> Zrob, TFunction<void(int32)> Bok = nullptr);
	W Mini(const dz::Json& Inst, float Bok, const FLinearColor& Barwa = FLinearColor::White);
	W Cien(const std::string& Typ, float Bok);                     // rzecz, której jeszcze nie było
	W T(const FString& Tekst, float Px, const FLinearColor& Barwa = DzBarwa::Kosc(), EDzKroj Kroj = EDzKroj::Tekst, float Szer = 0.f) { return DzUi::Tekst(S, Tekst, Px, Barwa, Kroj, Szer); }
	W Panel(const W& Tresc, FMargin Odstep = FMargin(28.f, 24.f), float Krycie = .93f);
	W Przewijane(const FString& Id, const W& Tresc);
	W Cytat(const FString& Tekst, float Px, float Szer);
	W Para(const FString& Lewy, const W& Prawy);                   // wiersz: opis i wartość
	void Zmien(bool bZapisz = true);                               // po każdej akcji gracza
	void Klik(const TCHAR* Dzwiek = TEXT("tap"));
	void Tost(const FString& Tekst);
	void Otworz(FDzOkno O); void Zamknij(); void ZamknijWszystko();
	void Idz(EDzMiejsce M);
	dz::Game& Gr() const { return *Gra->Gra; }
	const dz::Json& St() const { return Gra->Gra->S; }
	const dz::Json& Tab(const char* Nazwa) const { return Gra->Dane.gra[Nazwa]; }
	const dz::Json& Klient(const std::string& Id) const;
	FString Nazwa(const dz::Json& I) const { return DzS(Gra->Gra->nameOf(I)); }
	FString Historia(const dz::Json& I) const;
	FString Zamowione(const dz::Json& O) const;
	bool Gotowa() const { return Gra.IsValid() && Gra->Gra.IsValid(); }
	int32 NaPolce() const; int32 Zapas() const { return int32(St()["stock"].size()); }

	// Miejsca (DzEkranyMiejsca.cpp)
	W Menu(); W Pasek(); W Targ(); W Warsztat(); W Lombard(); W Zaplecze(); W Kartoteka();
	W Kartka(float Szer); W Gotowe(const dz::Json& I, float Szer); W Towar(const dz::Json& I); W Oferta(); W Ulepszenie(const W& Obraz, const FString& Tytul, const FString& Opis, int32 Ile, int32 Z, const char* Rodzaj, const std::string& Id);
	struct FDroga { FString Id, Napis; double Monety = -1.; };
	TArray<FDroga> Drogi(const dz::Json& I) const; void Droga(const FString& Co, int32 Uid);
	void Zaplacono(const FString& Tekst, int32 Monet, const TCHAR* Dzwiek);

	// Stół (DzEkranyStolu.cpp)
	W Stol(); W Odslona(); W Schemat(); W Lamiglowka(const dz::Panel& P); FString KluczStolu() const; void TaktStolu(double Teraz); void OdStolu(EDzMiejsce Dokad = EDzMiejsce::Warsztat);

	// Okna (DzEkranyOkna.cpp)
	W OknoMenu(); W Rzad(const TArray<W>& Guziki); W GuzikZamknij(const FString& Napis);
	void Komunikat(const FString& Tytul, const TArray<FString>& Akapity, const FString& Napis);
	void OknoUstawien(); void OknoPrzewodnika(int32 Od = 0); void OknoResetu(); void OknoNowejGry(); void OknoListu(const dz::Json& Paczka); void OknoGoracego(int32 Uid); void OknoCzyje(int32 Uid); void OknoTrafienia(const dz::Json& Wynik, const std::string& Kto); void OknoZlecenia(const dz::Json& Wynik); void OknoWykonczenia();
	void OknoSwitu(const dz::Json& Zdarzenia); void OknoNieobecnosci(const dz::Json& Lista); void OknoZrodla(const dz::Json& Kategoria); void OknoKolekcji(const dz::Json& Lista); void OknoWpisu(const std::string& Typ); void OknoOsoby(const std::string& Id); void OknoPolki(int32 Uid); void OknoZakupu(const std::string& Rodzaj, const std::string& Id);
	void Wiesci();                                                 // kolejka nowin, gdy nic innego nie jest otwarte
	W Strona(int32 N);
	W Wybor(const FString& Nazwa, const TArray<TPair<FString, TFunction<void()>>>& Opcje, TFunction<int32()> Ktora); W Suwak(const FString& Nazwa, double Od, double Do, TFunction<double()> Czytaj, TFunction<void(double)> Pisz, TFunction<FString(double)> Opis);

	// Budowanie (DzInterfejs.cpp)
	void Buduj(); void BudujOkno(); bool Trzymane() const; void Przesun(int32 X, int32 Y, bool bKolejny); bool JestOkno() const { return Okna.Num() > 0 || (Gotowa() && Gra->bMenu); }
	struct FNaw { TWeakPtr<SDzPrzycisk> Widzet; TFunction<void(int32)> Bok; bool bGlowny = false; };
	TArray<FNaw>& Naw() { return JestOkno() ? NawOkna : NawEkranu; }

	TWeakObjectPtr<UDzGra> Gra; FDzStyl S; TSharedPtr<FDzKlawisze> Klawisze; FDelegateHandle Uchwyt;
	TSharedPtr<SBox> HostEkranu, HostPaska, HostOkna; TSharedPtr<SDzRysunek> Rysunek; TWeakPtr<SDzObwod> Obwod; TWeakPtr<SDzZamek> Zamek; TWeakPtr<SWidget> PasekNarzedzi;
	TArray<FNaw> NawEkranu, NawOkna; TArray<FNaw>* Zbieram = nullptr; int32 Wybrany = -1;
	TMap<FString, TWeakPtr<SScrollBox>> Przewijki; TMap<FString, float> Przesuniecia;
	TArray<FDzOkno> Okna; TArray<dz::Json> Zrodla;
	float SkalaDpi = 1.f, Wejscie = 1.f, WejscieOkna = 1.f; EDzMiejsce Pokazane = EDzMiejsce::Menu; bool bBrudne = true, bNowiny = true, bOknoBrudne = true, bByloMenu = false, bBylSchemat = false; int32 StronaPrzewodnika = 0;
	double Sakiewka = -1.; FString TekstTostu; double TostDo = 0.;
	// Stół, odświeżane w TaktStolu
	FString KluczEkranu, Etap; FText Podpowiedz; float Postep = 0.f; bool bWystarczy = false, bDalej = false, bProba = false, bPomoc = false; std::vector<std::string> Potrzebne; int32 PytanoUid = -1; double DoTaktu = 0.;
};

// Dokładanie do pudełek: Odstep przed elementem, poza pierwszym
inline void DoPionu(const TSharedRef<SVerticalBox>& B, const TSharedRef<SWidget>& Co, float Odstep = 0.f, EHorizontalAlignment H = HAlign_Fill)
{
	const float P = B->GetChildren()->Num() > 0 ? Odstep : 0.f; B->AddSlot().AutoHeight().HAlign(H).Padding(0.f, P, 0.f, 0.f)[Co];
}
inline void DoPoziomu(const TSharedRef<SHorizontalBox>& B, const TSharedRef<SWidget>& Co, float Odstep = 0.f, EVerticalAlignment V = VAlign_Center)
{
	const float P = B->GetChildren()->Num() > 0 ? Odstep : 0.f; B->AddSlot().AutoWidth().VAlign(V).Padding(P, 0.f, 0.f, 0.f)[Co];
}
inline void Rozepchnij(const TSharedRef<SHorizontalBox>& B, const TSharedRef<SWidget>& Co, float Odstep = 0.f, EVerticalAlignment V = VAlign_Center)
{
	const float P = B->GetChildren()->Num() > 0 ? Odstep : 0.f; B->AddSlot().FillWidth(1.f).VAlign(V).Padding(P, 0.f, 0.f, 0.f)[Co];
}
// Puste pudełka, które nie zasłaniają sceny przed myszą
inline TSharedRef<SVerticalBox> Pion() { return SNew(SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible); }
inline TSharedRef<SHorizontalBox> Poziom() { return SNew(SHorizontalBox).Visibility(EVisibility::SelfHitTestInvisible); }
inline TSharedRef<SOverlay> Warstwy() { return SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible); }
TSharedRef<SWidget> Szerokie(float W, const TSharedRef<SWidget>& Co);
TSharedRef<SWidget> Miejsce(float W, float H, const TSharedRef<SWidget>& Co, EHorizontalAlignment Ha = HAlign_Fill, EVerticalAlignment Va = VAlign_Fill);

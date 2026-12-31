#include "DzInterfejs.h"
#include "DzEkrany.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/SlateRenderTransform.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SViewport.h"
#include "Widgets/Text/STextBlock.h"
#include "DzMiniatury.h"

using namespace DzBarwa;

TSharedRef<SWidget> DzUtworzInterfejs(UDzGra* Gra) { return SNew(SDzInterfejs, Gra); }

/* ---------- klawisze i takt ---------- */
// Fokus zostaje przy oknie gry, więc klawisze interfejsu trzeba złapać, zanim tam dotrą
class FDzKlawisze : public IInputProcessor
{
public:
	explicit FDzKlawisze(const TWeakPtr<SDzInterfejs>& In) : Interfejs(In) {}
	virtual void Tick(const float Dt, FSlateApplication& App, TSharedRef<ICursor> Kursor) override { if (const TSharedPtr<SDzInterfejs> I = Interfejs.Pin()) I->Takt(Dt); }
	virtual bool HandleKeyDownEvent(FSlateApplication& App, const FKeyEvent& K) override
	{
		const TSharedPtr<SDzInterfejs> I = Interfejs.Pin(); const TSharedPtr<SViewport> V = App.GetGameViewport();
		return I.IsValid() && V.IsValid() && (V->HasAnyUserFocus().IsSet() || V->HasFocusedDescendants()) && I->Klawisz(K);
	}
	virtual bool HandleMouseButtonDownEvent(FSlateApplication& App, const FPointerEvent& Z) override { if (const TSharedPtr<SDzInterfejs> I = Interfejs.Pin()) I->UzytoMyszy(); return false; }
private:
	TWeakPtr<SDzInterfejs> Interfejs;
};

/* ---------- budowa ---------- */
// Pusta warstwa: zwinięta, więc na pewno nie zabiera myszy scenie
static TSharedRef<SWidget> Pusto() { return SNew(SBox).Visibility(EVisibility::Collapsed); }

void SDzTlo::Construct(const FArguments& A)
{
	OnObok = A._OnObok;
	ChildSlot[SNew(SOverlay) + SOverlay::Slot()[SNew(SImage).Image(A._Styl->Bialy()).ColorAndOpacity(Czern(A._Krycie)).Visibility(EVisibility::HitTestInvisible)] + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(40.f)[A._Content.Widget]];
}
FReply SDzTlo::OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Z)
{
	const TFunction<void()> O = bDol ? OnObok : TFunction<void()>(); bDol = false; if (O) O();
	return FReply::Handled();
}

void SDzInterfejs::Construct(const FArguments& A, UDzGra* InGra)
{
	Gra = InGra; SetVisibility(EVisibility::SelfHitTestInvisible); SetCanTick(false);
	const TSharedRef<SOverlay> O = Warstwy();
	O->AddSlot()[SAssignNew(Rysunek, SDzRysunek).Styl(&S).Stol([this]() -> const dz::Bench* { return Gotowa() && Gra->Miejsce() == EDzMiejsce::Stol && !Gra->bSkonczone && !Gra->bMenu ? Gra->Stol.Get() : nullptr; })];
	O->AddSlot()[SAssignNew(HostEkranu, SBox).Visibility(EVisibility::SelfHitTestInvisible)];
	O->AddSlot().VAlign(VAlign_Top)[SAssignNew(HostPaska, SBox).HeightOverride(88.f).Visibility(EVisibility::SelfHitTestInvisible)];
	O->AddSlot()[SAssignNew(HostOkna, SBox).Visibility(EVisibility::SelfHitTestInvisible)];
	// Krótki komunikat u góry, nad wszystkim
	auto Widac = [this] { return FSlateApplication::Get().GetCurrentTime() < TostDo ? EVisibility::HitTestInvisible : EVisibility::Collapsed; };
	const TSharedRef<SOverlay> To = SNew(SOverlay).Visibility_Lambda(Widac); To->AddSlot()[SNew(SImage).Image(S.Blok()).ColorAndOpacity(FSlateColor(FLinearColor::White))];
	To->AddSlot().Padding(30.f, 14.f)[SNew(STextBlock).Font(S.Font(EDzKroj::Gruby, 23.f)).ColorAndOpacity(FSlateColor(Czern())).Text_Lambda([this] { return FText::FromString(TekstTostu); })];
	O->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0.f, 112.f, 0.f, 0.f)[To];
	O->AddSlot()[SNew(SDzWskaznik).Cel([this]() -> TSharedPtr<SWidget> { const TArray<FNaw>& L = Naw(); return L.IsValidIndex(Wybrany) ? TSharedPtr<SWidget>(L[Wybrany].Widzet.Pin()) : nullptr; })];
	ChildSlot[SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { return SkalaDpi; })[O]];

	if (InGra) Uchwyt = InGra->Zmiana.AddLambda([this] { bBrudne = bNowiny = true; });
	Klawisze = MakeShared<FDzKlawisze>(TWeakPtr<SDzInterfejs>(SharedThis(this)));
	if (FSlateApplication::IsInitialized()) FSlateApplication::Get().RegisterInputPreProcessor(Klawisze);
}

SDzInterfejs::~SDzInterfejs()
{
	if (Gra.IsValid()) Gra->Zmiana.Remove(Uchwyt);
	if (Klawisze.IsValid() && FSlateApplication::IsInitialized()) FSlateApplication::Get().UnregisterInputPreProcessor(Klawisze);
}

bool SDzInterfejs::Trzymane() const
{
	for (const TArray<FNaw>* L : { &NawEkranu, &NawOkna }) for (const FNaw& N : *L) if (const TSharedPtr<SDzPrzycisk> P = N.Widzet.Pin()) if (P->Trzymany()) return true;
	return false;
}

void SDzInterfejs::Takt(float Dt)
{
	if (!Gra.IsValid()) return;
	const double Teraz = FSlateApplication::Get().GetCurrentTime(); Dt = FMath::Clamp(Dt, 0.f, .1f);
	// Projekt ma 1080 jednostek wysokości i co najmniej 1920 szerokości, niezależnie od skali, którą narzuca okno gry
	const FGeometry& G = GetTickSpaceGeometry(); const FVector2D R(G.GetAbsoluteSize());
	if (R.X > 1. && R.Y > 1. && G.Scale > 0.f) SkalaDpi = FMath::Max(.2f, float(FMath::Min(R.Y / 1080., R.X / 1920.)) / G.Scale);

	const bool bStol = Gra->Miejsce() == EDzMiejsce::Stol;
	if (Pokazane != Gra->Miejsce())
	{
		Pokazane = Gra->Miejsce(); Wejscie = 0.f; Wybrany = -1; bBrudne = true; KluczEkranu.Empty(); Przesuniecia.Empty(); Podpowiedz = FText::GetEmpty();
		if (bStol) { Etap.Empty(); PytanoUid = -1; }
	}
	if (Gotowa() && bStol && Gra->Stol) TaktStolu(Teraz);
	if (Gra->bMenu != bByloMenu || Gra->bSchemat != bBylSchemat) { bByloMenu = Gra->bMenu; bBylSchemat = Gra->bSchemat; bOknoBrudne = true; }
	if (Gotowa() && !Okna.Num() && !Gra->bMenu && !bStol && Pokazane != EDzMiejsce::Menu) Wiesci();
	if ((bBrudne || bOknoBrudne) && !Trzymane())
	{
		// Suwaki zgłaszają zmianę przy każdym ruchu, więc ekran pod ustawieniami czeka na ich zamknięcie
		if (bBrudne && !(Okna.Num() && Okna.Last().Id == TEXT("ustawienia"))) { bBrudne = false; Buduj(); }
		if (bOknoBrudne) { bOknoBrudne = false; BudujOkno(); }
	}

	if (Wejscie < 1.f) { Wejscie = FMath::Min(1.f, Wejscie + Dt / .28f); HostEkranu->SetRenderOpacity(Wejscie); }
	if (WejscieOkna < 1.f)
	{
		WejscieOkna = FMath::Min(1.f, WejscieOkna + Dt / .18f); HostOkna->SetRenderOpacity(WejscieOkna); const float Y = (1.f - WejscieOkna) * 18.f;
		HostOkna->SetRenderTransform(FSlateRenderTransform(FVector2D(0., Y)));
	}
	if (Gotowa()) { const double Cel = St()["coins"].num(); Sakiewka = Sakiewka < 0. || FMath::Abs(Cel - Sakiewka) < .6 ? Cel : FMath::Lerp(Sakiewka, Cel, 1. - FMath::Exp(-double(Dt) * 5.)); }
	if (const TSharedPtr<SWidget> P = PasekNarzedzi.Pin())
	{
		const double Od = FPlatformTime::Seconds() - Gra->ZlyRuch; const float X = Od < .24 ? float(FMath::Sin(Od * 52.) * 7. * (1. - Od / .24)) : 0.f; // złe narzędzie wzdryga się na pasku
		P->SetRenderTransform(FSlateRenderTransform(FVector2D(X, 0.)));
	}
}

void SDzInterfejs::Buduj()
{
	const EDzMiejsce M = Gra->Miejsce();
	if (M == EDzMiejsce::Stol)
	{
		// Bench zgłasza zmiany często, a układ ekranu zmienia się rzadko
		const FString K = KluczStolu(); if (K == KluczEkranu) return; KluczEkranu = K;
	}
	for (const TPair<FString, TWeakPtr<SScrollBox>>& P : Przewijki) if (const TSharedPtr<SScrollBox> B = P.Value.Pin()) Przesuniecia.Add(P.Key, B->GetScrollOffset());
	NawEkranu.Reset(); Zbieram = &NawEkranu; W Ekran = Pusto();
	if (!Gotowa() || M == EDzMiejsce::Menu) Ekran = Menu();
	else switch (M)
	{
	case EDzMiejsce::Targ: Ekran = Targ(); break;
	case EDzMiejsce::Warsztat: Ekran = Warsztat(); break;
	case EDzMiejsce::Lombard: Ekran = Lombard(); break;
	case EDzMiejsce::Zaplecze: Ekran = Zaplecze(); break;
	case EDzMiejsce::Kartoteka: Ekran = Kartoteka(); break;
	default: Ekran = !Gra->Stol ? Ekran : Gra->bSkonczone ? Odslona() : Stol(); break;
	}
	const bool bPasek = Gotowa() && M != EDzMiejsce::Menu && M != EDzMiejsce::Stol; HostPaska->SetContent(bPasek ? Pasek() : Pusto());
	HostEkranu->SetContent(Ekran); Zbieram = nullptr; if (!JestOkno() && !NawEkranu.IsValidIndex(Wybrany)) Wybrany = -1;
}

void SDzInterfejs::BudujOkno()
{
	NawOkna.Reset(); Zbieram = &NawOkna; W Co = Pusto();
	if (Okna.Num())
	{
		const FDzOkno O = Okna.Last(); Co = SNew(SDzTlo).Styl(&S).OnObok(O.bZamykalne ? TFunction<void()>([this] { Klik(); Zamknij(); }) : TFunction<void()>())
			[SNew(SBox).WidthOverride(O.Szer).MaxDesiredHeight(980.f)[Panel(Przewijane(FString(TEXT("okno-")) + O.Id, O.Tresc()), FMargin(44.f, 34.f), .98f)]];
	}
	else if (Gotowa() && Gra->bMenu) Co = OknoMenu();
	else if (Gotowa() && Gra->bSchemat && Gra->Stol) Co = Schemat();
	HostOkna->SetContent(Co); Zbieram = nullptr;
}

/* ---------- okna ---------- */
void SDzInterfejs::Otworz(FDzOkno O) { Przewijki.Remove(FString(TEXT("okno-")) + O.Id); Przesuniecia.Remove(FString(TEXT("okno-")) + O.Id); Okna.Add(MoveTemp(O)); bOknoBrudne = true; WejscieOkna = 0.f; Wybrany = -1; }
void SDzInterfejs::Zamknij()
{
	if (!Okna.Num()) return;
	const TFunction<void()> Po = Okna.Last().Po; Okna.Pop(); bOknoBrudne = true; Wybrany = -1; if (Po) Po();
}
void SDzInterfejs::ZamknijWszystko() { Okna.Reset(); bOknoBrudne = true; Wybrany = -1; if (Gra.IsValid()) Gra->bMenu = false; }

/* ---------- klawiatura ---------- */
bool SDzInterfejs::Klawisz(const FKeyEvent& K)
{
	if (!Gra.IsValid() || K.IsAltDown() || K.IsControlDown() || K.IsCommandDown()) return false;
	const FKey Kl = K.GetKey(); const EDzMiejsce M = Gra->Miejsce(); const bool bOkno = JestOkno(), bPrzyStole = M == EDzMiejsce::Stol && !bOkno, bPraca = bPrzyStole && !Gra->bSkonczone;
	const int32 X = Kl == EKeys::Right ? 1 : Kl == EKeys::Left ? -1 : 0, Y = Kl == EKeys::Down ? 1 : Kl == EKeys::Up ? -1 : 0; const bool bEnter = Kl == EKeys::Enter || Kl == EKeys::SpaceBar, bTab = Kl == EKeys::Tab;
	if (Kl == EKeys::Escape)
	{
		if (Okna.Num()) { if (Okna.Last().bZamykalne && !K.IsRepeat()) { Klik(); Zamknij(); } return true; }
		if (bPrzyStole && Gra->bSkonczone) { Klik(); OdStolu(); return true; }
		return K.IsRepeat();                                       // resztę robi kontroler: menu pauzy, schemat, gest
	}
	if (bPraca)
	{
		if (Gra->bSchemat && (X || Y || bEnter)) return true;
		if (const TSharedPtr<SDzObwod> O = Obwod.Pin()) return (X || Y || bEnter) && O->Klawisz(Kl);
		if (const TSharedPtr<SDzZamek> Z = Zamek.Pin()) return (X || bEnter) && Z->Klawisz(Kl);
		return false;
	}
	if (X || Y || bTab) { Przesun(bTab && K.IsShiftDown() ? -1 : X, Y, bTab); return true; }
	if (bEnter)
	{
		if (K.IsRepeat()) return true;
		const TArray<FNaw>& L = Naw(); int32 I = Wybrany;
		if (!L.IsValidIndex(I) && bOkno && Kl == EKeys::Enter) I = L.IndexOfByPredicate([](const FNaw& N) { return N.bGlowny; }); // w oknie Enter potwierdza
		if (L.IsValidIndex(I)) if (const TSharedPtr<SDzPrzycisk> P = L[I].Widzet.Pin()) P->Nacisnij();
		return true;
	}
	static const FKey Cyfry[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five }; static const EDzMiejsce Dokad[] = { EDzMiejsce::Targ, EDzMiejsce::Warsztat, EDzMiejsce::Lombard, EDzMiejsce::Zaplecze, EDzMiejsce::Kartoteka };
	if (!bOkno && Gotowa() && M != EDzMiejsce::Menu && M != EDzMiejsce::Stol) for (int32 I = 0; I < 5; ++I) if (Kl == Cyfry[I]) { Idz(Dokad[I]); return true; }
	return bOkno && (Kl == EKeys::H || Kl == EKeys::T || Kl == EKeys::One || Kl == EKeys::Two || Kl == EKeys::Three || Kl == EKeys::Four || Kl == EKeys::Five || Kl == EKeys::Six || Kl == EKeys::Seven || Kl == EKeys::Eight || Kl == EKeys::Nine || Kl == EKeys::Zero);
}

// Strzałki idą do najbliższego przycisku w danym kierunku, Tab po kolei
void SDzInterfejs::Przesun(int32 X, int32 Y, bool bKolejny)
{
	TArray<FNaw>& L = Naw(); const int32 N = L.Num(); if (!N) return;
	const auto Dobry = [&](int32 I) { const TSharedPtr<SDzPrzycisk> P = L[I].Widzet.Pin(); return P.IsValid() && P->IsEnabled() && P->GetVisibility().IsVisible() && P->GetTickSpaceGeometry().GetLocalSize().X > 1.; };
	const auto Srodek = [&](int32 I) { const FGeometry& G = L[I].Widzet.Pin()->GetTickSpaceGeometry(); return FVector2D(G.LocalToAbsolute(FVector2D(G.GetLocalSize()) * .5)); };
	const bool bByl = L.IsValidIndex(Wybrany) && Dobry(Wybrany); if (bByl && X && L[Wybrany].Bok) { L[Wybrany].Bok(X); return; }
	int32 Nowy = -1;
	if (bKolejny) { const int32 Krok = X < 0 ? -1 : 1; for (int32 K = 1; K <= N && Nowy < 0; ++K) { const int32 I = ((bByl ? Wybrany : Krok > 0 ? -1 : 0) + Krok * K + N * 2) % N; if (Dobry(I)) Nowy = I; } }
	else if (!bByl) { for (int32 I = 0; I < N && Nowy < 0; ++I) if (L[I].bGlowny && Dobry(I)) Nowy = I; for (int32 I = 0; I < N && Nowy < 0; ++I) if (Dobry(I)) Nowy = I; }
	else
	{
		const FVector2D C = Srodek(Wybrany); double Naj = 1e12;
		for (int32 I = 0; I < N; ++I)
		{
			if (I == Wybrany || !Dobry(I)) continue;
			const FVector2D D = Srodek(I) - C; const double Wzdluz = D.X * X + D.Y * Y, Obok = FMath::Abs(X ? D.Y : D.X), Ile = Wzdluz + Obok * 2.2; if (Wzdluz > 4. && Ile < Naj) { Naj = Ile; Nowy = I; }
		}
	}
	if (Nowy < 0) return;
	Wybrany = Nowy; const TSharedPtr<SWidget> Cel = L[Nowy].Widzet.Pin();
	for (const TPair<FString, TWeakPtr<SScrollBox>>& P : Przewijki) if (const TSharedPtr<SScrollBox> B = P.Value.Pin())
	{
		// Dosuwamy tylko listę, w której przycisk naprawdę leży
		TSharedPtr<SWidget> R = Cel->GetParentWidget(); while (R.IsValid() && R != B) R = R->GetParentWidget();
		if (R.IsValid()) B->ScrollDescendantIntoView(Cel, true);
	}
}

/* ---------- wspólne ---------- */
TSharedRef<SWidget> SDzInterfejs::Guzik(const FDzOpis& O, TFunction<void()> Zrob, TFunction<void(int32)> Bok)
{
	TAttribute<bool> Akt(false), Wl(O.bWlaczony); if (O.Aktywny) Akt = TAttribute<bool>::CreateLambda([F = O.Aktywny] { return F(); }); if (O.Dostepny) Wl = TAttribute<bool>::CreateLambda([F = O.Dostepny] { return F(); });
	const TSharedRef<SDzPrzycisk> P = SNew(SDzPrzycisk).Styl(&S).Rodzaj(O.Rodzaj).Napis(O.Napis).Ikona(O.Ikona).Klawisz(O.Klawisz).Rozmiar(O.Px).Wysokosc(O.Wys).Boki(O.Boki).Monety(O.Monety).Wyrownaj(O.Wyr).Aktywny(Akt).IsEnabled(Wl).OnKlik(MoveTemp(Zrob))
		[O.Tresc.IsValid() ? O.Tresc.ToSharedRef() : SNullWidget::NullWidget];
	if (Zbieram) { FNaw N; N.Widzet = P; N.Bok = MoveTemp(Bok); N.bGlowny = O.Rodzaj == EDzPrzycisk::Pelny && O.bWlaczony; Zbieram->Add(MoveTemp(N)); }
	return P;
}
TSharedRef<SWidget> SDzInterfejs::Mini(const dz::Json& Inst, float Bok, const FLinearColor& Barwa)
{
	const TSharedRef<SDzObraz> O = SNew(SDzObraz); O->Ustaw(UDzMiniatury::Daj(Inst, Gra->GetWorld()), Bok); O->SetColorAndOpacity(FSlateColor(Barwa)); O->SetVisibility(EVisibility::HitTestInvisible); return Miejsce(Bok, Bok, O);
}
TSharedRef<SWidget> SDzInterfejs::Cien(const std::string& Typ, float Bok)
{
	dz::Json I = dz::Json::object(); I.set("id", 0); I.set("type", Typ); I.set("v", 0); I.set("seed", 1); I.set("at", 0); I.set("stages", dz::Json::array()); return Mini(I, Bok, Hex(0x2e2a28));
}
TSharedRef<SWidget> SDzInterfejs::Panel(const TSharedRef<SWidget>& Tresc, FMargin Odstep, float Krycie) { return SNew(SDzPanel).Styl(&S).Odstep(Odstep).Krycie(Krycie)[Tresc]; }
TSharedRef<SWidget> SDzInterfejs::Przewijane(const FString& Id, const TSharedRef<SWidget>& Tresc)
{
	const TSharedRef<SScrollBox> B = SNew(SScrollBox).Style(&S.Przewijanie).ScrollBarStyle(&S.PasekPrzewijania).ScrollBarThickness(FVector2D(6., 6.)).AnimateWheelScrolling(true).WheelScrollMultiplier(3.f) + SScrollBox::Slot().Padding(0.f, 0.f, 8.f, 0.f)[Tresc];
	if (const float* Y = Przesuniecia.Find(Id)) B->SetScrollOffset(*Y);
	Przewijki.Add(Id, B); return B;
}
TSharedRef<SWidget> SDzInterfejs::Cytat(const FString& Tekst, float Px, float Szer)
{
	const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, DzUi::Prostokat(S, Bursztyn(), 4.f, 0.f), 0.f, VAlign_Fill); DoPoziomu(R, T(Tekst, Px, Kosc(), EDzKroj::Tekst, Szer - 22.f), 18.f); return R;
}
TSharedRef<SWidget> SDzInterfejs::Para(const FString& Lewy, const TSharedRef<SWidget>& Prawy) { const TSharedRef<SHorizontalBox> R = Poziom(); Rozepchnij(R, T(Lewy, 21.f, Miekki())); DoPoziomu(R, Prawy, 16.f); return R; }

void SDzInterfejs::Zmien(bool bZapisz) { if (bZapisz) Gra->Zapisz(); bBrudne = true; Gra->Odswiez(); }
void SDzInterfejs::Klik(const TCHAR* Dzwiek) { if (Gra.IsValid()) Gra->Dzwiek(Dzwiek); }
void SDzInterfejs::Tost(const FString& Tekst) { TekstTostu = Tekst; TostDo = FSlateApplication::Get().GetCurrentTime() + 2.6; }
void SDzInterfejs::Idz(EDzMiejsce M) { if (Gra->Miejsce() == M) return; Klik(); Gra->IdzDo(M); }

const dz::Json& SDzInterfejs::Klient(const std::string& Id) const
{
	static const dz::Json Nic; for (const dz::Json& C : Tab("CUSTOMERS").items()) if (C["id"].str() == Id) return C;
	return Nic;
}
FString SDzInterfejs::Historia(const dz::Json& I) const
{
	const dz::ItemDef* D = Gra->Dane.item(I["type"].str()); if (!D) return FString();
	return DzS(I["rare"].truthy() ? D->def["rareStory"].str() : D->def["stories"][I["story"].integer()].str());
}
FString SDzInterfejs::Zamowione(const dz::Json& O) const
{
	const dz::ItemDef* D = Gra->Dane.item(O["type"].str()); FString N = D ? DzS(D->name) : FString();
	if (O["color"].isNumber()) N += TEXT(", kolor: ") + DzS(Tab("COLORS")[O["color"].integer()]["name"].str());
	return N;
}
int32 SDzInterfejs::NaPolce() const { int32 N = 0; for (const dz::Json& I : St()["shelf"].items()) N += I.truthy() ? 1 : 0; return N; }

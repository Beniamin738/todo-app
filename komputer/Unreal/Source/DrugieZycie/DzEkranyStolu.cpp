// Ekran pracy: narzędzia, tacka, paleta, łamigłówki, schemat i odsłona naprawionej rzeczy
#include "DzEkrany.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

using namespace DzBarwa;
#define FT(x) FString(TEXT(x))

namespace
{
	const TCHAR* NazwaNarzedzia(const std::string& Id)
	{
		struct F { const char* Id; const TCHAR* Nazwa; };
		static const F L[] = { { "wash", TEXT("Gąbka") }, { "strip", TEXT("Piaskarka") }, { "rust", TEXT("Kwas") }, { "bath", TEXT("Wanna") }, { "paint", TEXT("Pistolet") }, { "lens", TEXT("Lupa") }, { "screw", TEXT("Wkrętak") }, { "wrench", TEXT("Klucz") }, { "pliers", TEXT("Szczypce") }, { "hammer", TEXT("Młotek") },
			{ "oil", TEXT("Oliwiarka") }, { "lut", TEXT("Lutownica") }, { "air", TEXT("Gruszka") }, { "magnet", TEXT("Magnes") }, { "crank", TEXT("Korbka") }, { "meter", TEXT("Miernik") }, { "link", TEXT("Złącze") }, { "file", TEXT("Pilnik") } };
		for (const F& N : L) if (Id == N.Id) return N.Nazwa;
		return TEXT("");
	}
	const TCHAR* NazwaEtapu(const std::string& Id) { return Id == "open" ? TEXT("Rozbieranie") : Id == "parts" ? TEXT("Części") : Id == "repair" ? TEXT("Mechanizm") : Id == "close" ? TEXT("Składanie") : Id == "sharp" ? TEXT("Ostrzenie") : TEXT(""); }
	bool Zawiera(const std::vector<std::string>& L, const std::string& Id) { for (const std::string& X : L) if (X == Id) return true; return false; }
}

/* ---------- część na tacce ---------- */
void SDzCzesc::Construct(const FArguments& A)
{
	OnWez = A._OnWez; OnUpusc = A._OnUpusc; Niesiona = A._Niesiona; FDzStyl& S = *A._Styl; SetCursor(EMouseCursor::GrabHand);
	const TSharedRef<SOverlay> O = Warstwy(); O->AddSlot()[SNew(SImage).Image(S.BlokMaly()).ColorAndOpacity_Lambda([this] { return FSlateColor(Niesiona.Get() ? Hex(0x4a3410, .96f) : IsHovered() ? Hex(0x35302d, .96f) : Czern(.9f)); })];
	O->AddSlot()[SNew(SImage).Image(S.ObrysMaly()).ColorAndOpacity_Lambda([this] { return FSlateColor(Niesiona.Get() ? Bursztyn() : FLinearColor(1.f, 1.f, 1.f, IsHovered() ? .85f : .32f)); })];
	O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(18.f, 4.f)[DzUi::Tekst(S, A._Napis, 20.f, Kosc(), EDzKroj::Gruby, 176.f)];
	ChildSlot[SNew(SBox).WidthOverride(212.f).HeightOverride(62.f)[O]];
}
FReply SDzCzesc::OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z)
{
	if (Z.GetEffectingButton() != EKeys::LeftMouseButton) return FReply::Unhandled(); // prawy odkłada niesioną część, robi to kontroler
	Od = Z.GetScreenSpacePosition(); if (OnWez) OnWez(); return FReply::Handled().CaptureMouse(SharedThis(this));
}
FReply SDzCzesc::OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Z)
{
	if (Z.GetEffectingButton() != EKeys::LeftMouseButton || !HasMouseCapture()) return FReply::Unhandled();
	// Krótkie kliknięcie zostawia część w dłoni, przeciągnięcie upuszcza ją pod kursorem
	if (FVector2D::Distance(FVector2D(Z.GetScreenSpacePosition()), Od) > 24. && OnUpusc) OnUpusc();
	return FReply::Handled().ReleaseMouseCapture();
}

/* ---------- stan ---------- */
// Wszystko, od czego zależy układ ekranu; reszta zmienia się przez atrybuty
FString SDzInterfejs::KluczStolu() const
{
	if (!Gra->Stol) return FT("pusto");
	const dz::Bench& B = *Gra->Stol; if (Gra->bSkonczone) return FString::Printf(TEXT("koniec %d"), Gra->NaStole());
	std::string K = B.stage() + "|" + std::to_string(B.stageIndex()) + "|" + std::to_string(B.fixedCount()) + "|" + (B.station() ? B.station()->kind : "") + "|" + (B.panel() ? B.panel()->kind : "") + "|" + (B.tool() == "paint" ? "p" : "") + "|" + std::to_string(Gr().colorsOpen()) + "|";
	for (const std::string& N : B.tools()) K += N + ",";
	for (const dz::TrayItem& T_ : B.tray()) K += T_.key + ":" + T_.label + ",";
	return DzS(K) + FString::Printf(TEXT("|%d|%.2f"), Gra->NaStole(), Gra->InfoCzas) + Gra->Info;
}

void SDzInterfejs::TaktStolu(double Teraz)
{
	const dz::Bench& B = *Gra->Stol; if (Gra->bSkonczone) return;
	Postep = float(B.stage() == "parts" && B.canFinish() ? B.opProgress() : B.stage() == "parts" && !B.held().empty() ? B.opProgress() : B.progress()); bWystarczy = B.canFinish(); bDalej = !bWystarczy && B.allPartsDone(); bProba = B.canStartTrial(); bPomoc = B.helping();
	const FString E = DzS(B.stage());
	if (E != Etap)
	{
		// Po rozebraniu widać, z czym ma się do czynienia: wtedy pada pytanie o wykończenie
		const dz::Json& I = Gra->Rzecz(); const bool bPytac = Etap == TEXT("open") && E == TEXT("parts") && PytanoUid != Gra->NaStole() && !I["job"].truthy() && !I["night"].truthy() && !I["finish"].truthy() && !I["pre"].truthy() && St()["stats"]["restored"].integer() >= 2 && (I["strip"].truthy() || I["rust"].truthy());
		if (!B.busy() || E.IsEmpty()) { Etap = E; if (bPytac) { PytanoUid = Gra->NaStole(); OknoWykonczenia(); } }
	}
	if (Teraz < DoTaktu) return;
	DoTaktu = Teraz + .12; const FString Tip = DzS(B.tip()); if (!Podpowiedz.ToString().Equals(Tip, ESearchCase::CaseSensitive)) Podpowiedz = FText::FromString(Tip);
	if (bPomoc) Potrzebne = B.needed(); else Potrzebne.clear();
}

void SDzInterfejs::OdStolu(EDzMiejsce Dokad)
{
	Gra->SkonczPrace(); if (Dokad != EDzMiejsce::Warsztat) Gra->IdzDo(Dokad);
	bBrudne = true;
}

/* ---------- ekran ---------- */
TSharedRef<SWidget> SDzInterfejs::Stol()
{
	const dz::Bench& B = *Gra->Stol; const dz::Json& I = Gra->Rzecz(); const TSharedRef<SOverlay> O = Warstwy(); const std::string Et = B.stage(); const dz::Bench::Station* St_ = B.station(); const dz::Panel* Pa = B.panel();
	O->AddSlot().VAlign(VAlign_Top)[SNew(SBox).HeightOverride(130.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("cien_gora"))).ColorAndOpacity(Czern(.85f))]];
	O->AddSlot().VAlign(VAlign_Bottom)[SNew(SBox).HeightOverride(250.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("cien_dol"))).ColorAndOpacity(Czern(.9f))]];

	// Góra: wyjście i etap po lewej, pomoc i mechanizm po prawej
	const TSharedRef<SHorizontalBox> L = Poziom(), P = Poziom(), Paski = Poziom(); const TSharedRef<SVerticalBox> N = Pion(); const int32 Ile = B.stageCount(), Kt = B.stageIndex();
	DoPoziomu(L, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = TEXT("Odejdź"), .Ikona = TEXT("wstecz"), .Wys = 54.f, .Boki = 20.f }, [this] { Klik(); OdStolu(); })); DoPionu(N, T(NazwaEtapu(Et), 36.f, Kosc(), EDzKroj::Naglowek));
	for (int32 K = 0; K < Ile; ++K) DoPoziomu(Paski, DzUi::Prostokat(S, K < Kt ? Kosc(.6f) : K == Kt ? Bursztyn() : Kosc(.24f), 44.f, 5.f), 6.f);
	DoPionu(N, Paski, 4.f); DoPoziomu(L, N, 26.f); O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(30.f, 18.f)[L];
	if (Et == "repair") DoPoziomu(P, T(FString::Printf(TEXT("Naprawione: %d"), B.fixedCount()), 21.f, Kosc()));
	DoPoziomu(P, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = TEXT("Pokaż"), .Klawisz = TEXT("H"), .Wys = 54.f, .Boki = 20.f, .Aktywny = [this] { return bPomoc; } }, [this] { if (!Gra->Stol) return; Klik(); Gra->Stol->showHelp(); Gra->Odswiez(); }), 20.f);
	if (Et == "repair")
	{
		DoPoziomu(P, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = TEXT("Schemat"), .Ikona = TEXT("schemat"), .Klawisz = TEXT("Tab"), .Wys = 54.f, .Boki = 20.f }, [this] { Klik(); Gra->bSchemat = !Gra->bSchemat; Gra->Odswiez(); }), 10.f);
		DoPoziomu(P, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = TEXT("Próba"), .Ikona = TEXT("proba"), .Klawisz = TEXT("T"), .Wys = 54.f, .Boki = 20.f, .Dostepny = [this] { return bProba; } }, [this] { if (!Gra->Stol) return; Klik(); Gra->Stol->startTrial(); Gra->Odswiez(); }), 10.f);
	}
	O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(30.f, 18.f)[P];

	// Notatka: co pokazała lupa albo co się znalazło
	if (!Gra->Info.IsEmpty())
	{
		TArray<FString> W_; Gra->Info.ParseIntoArray(W_, TEXT("\n"), true); const bool bUsterka = W_.Num() > 2 && W_[2].StartsWith(TEXT("Usterka")); const double Do = Gra->InfoCzas + (bUsterka ? 9. : 6.5); const TSharedRef<SVerticalBox> V = Pion();
		for (int32 K = 0; K < W_.Num(); ++K) DoPionu(V, K == 0 && W_.Num() > 1 ? T(W_[K], 28.f, Kosc(), EDzKroj::Naglowek, 380.f) : T(W_[K], 21.f, K == 2 ? bUsterka ? Czerwien() : Zielen() : K ? Miekki() : Kosc(), K == 2 ? EDzKroj::Gruby : EDzKroj::Tekst, 380.f), 6.f);
		const TSharedRef<SWidget> Nota = SNew(SBox).WidthOverride(440.f).Visibility_Lambda([Do] { return FPlatformTime::Seconds() < Do ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })[Panel(V, FMargin(26.f, 20.f), .88f)]; O->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(30.f, 128.f, 0.f, 0.f)[Nota];
	}

	// Tacka: części do założenia
	const std::vector<dz::TrayItem> Tacka = B.tray(); constexpr int32 W_KOLUMNIE = 10;
	if (!Tacka.empty())
	{
		const TSharedRef<SHorizontalBox> Kol = Poziom(); TSharedPtr<SVerticalBox> V; int32 K = 0;
		for (const dz::TrayItem& X : Tacka)
		{
			if (K++ % W_KOLUMNIE == 0) { V = Pion(); DoPoziomu(Kol, V.ToSharedRef(), 8.f, VAlign_Top); }
			const FString Kl = DzS(X.key); DoPionu(V.ToSharedRef(), SNew(SDzCzesc).Styl(&S).Napis(DzS(X.label)).Niesiona_Lambda([this, Kl] { return Gra.IsValid() && Gra->Niesione == Kl; }).OnWez([this, Kl] { Gra->WezZTacki(Kl); }).OnUpusc([this] { Gra->UpuscZTacki(); }), 6.f);
		}
		O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Center).Padding(0.f, 90.f, 30.f, 220.f)[Kol];
	}

	// Dół
	const TSharedRef<SVerticalBox> D = Pion();
	const TSharedRef<SWidget> Tip = SNew(SBox).HeightOverride(36.f).VAlign(VAlign_Center).Visibility(EVisibility::HitTestInvisible)[SNew(STextBlock).Font(S.Font(EDzKroj::Tekst, 24.f)).ColorAndOpacity(FSlateColor(Kosc())).ShadowOffset(FVector2D(0., 2.)).ShadowColorAndOpacity(Czern(.9f)).Text_Lambda([this] { return Podpowiedz; })];
	DoPionu(D, Tip, 0.f, HAlign_Center);
	const std::vector<dz::Json>& Barwy = Tab("COLORS").items();
	if (Et == "parts" && B.tool() == "paint" && !St_)
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); const dz::Json& Zam = St()["order"]; const int32 Chciany = Zam.truthy() && Zam["type"].str() == I["type"].str() ? Zam["color"].integer(-1) : -1;
		for (int32 K = 0; K < FMath::Min(Gr().colorsOpen(), int32(Barwy.size())); ++K)
		{
			const TSharedRef<SOverlay> Kr = Warstwy(); Kr->AddSlot()[DzUi::Ikona(S, TEXT("kropka"), 48.f, ZNazwy(Barwy[size_t(K)]["hex"].str()))]; Kr->AddSlot()[DzUi::Ikona(S, TEXT("pierscien"), 48.f, K == Chciany ? Bursztyn() : Kosc(.45f))];
			DoPoziomu(R, Szerokie(56.f, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Wys = 56.f, .Boki = 0.f, .Tresc = Kr, .Aktywny = [this, K] { if (!Gra.IsValid() || !Gra->Stol) return false; const dz::Json& Rz = Gra->Rzecz(); const dz::Json& C = Rz["colors"][Gra->Stol->held()]; return (C.isNumber() ? C : Rz["brush"]).integer(-1) == K; } }, [this, K] { if (!Gra->Stol) return; Klik(); Gra->Stol->chooseColor(K); Gra->Odswiez(); })), 6.f);
		}
		if (Chciany >= 0 && Chciany < Gr().colorsOpen()) DoPoziomu(R, T(FT("Zamówienie: ") + DzS(Barwy[size_t(Chciany)]["name"].str()), 20.f, Bursztyn()), 16.f);
		DoPionu(D, R, 4.f, HAlign_Center);
	}
	const TSharedRef<SOverlay> Rz = Warstwy(); Rz->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Szerokie(620.f, SNew(SDzPasek).Styl(&S).Ile([this] { return Postep; }))];
	if (Et == "parts" && !St_)
	{
		const auto Koniec = [this] { if (!Gra->Stol) return; Klik(); Gra->Stol->finishParts(); Gra->Odswiez(); };
		const TSharedRef<SWidget> A = Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Napis = TEXT("Wystarczy"), .Wys = 46.f }, Koniec), C = Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Dalej"), .Wys = 46.f }, Koniec);
		A->SetVisibility(TAttribute<EVisibility>::CreateLambda([this] { return bWystarczy ? EVisibility::Visible : EVisibility::Collapsed; })); C->SetVisibility(TAttribute<EVisibility>::CreateLambda([this] { return bDalej ? EVisibility::Visible : EVisibility::Collapsed; }));
		const TSharedRef<SHorizontalBox> R = Poziom(); DoPoziomu(R, A); DoPoziomu(R, C); Rz->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(830.f, 0.f, 0.f, 0.f)[R];
	}
	DoPionu(D, SNew(SBox).HeightOverride(46.f).Visibility(EVisibility::SelfHitTestInvisible)[Rz], 2.f);
	const std::vector<std::string> Narz = B.tools(); PasekNarzedzi.Reset();
	if (!Narz.empty() && (!St_ || Et == "parts"))
	{
		const TSharedRef<SHorizontalBox> R = Poziom(); int32 Nr = 0;
		for (const std::string& Id : Narz)
		{
			++Nr; const auto Wziete = [this, Id] { return Gra.IsValid() && Gra->Stol && Gra->Stol->tool() == Id; }; const auto Kolor = [this, Id, Wziete] { return FSlateColor(Wziete() ? Czern() : Zawiera(Potrzebne, Id) ? Bursztyn() : Kosc()); };
			const TSharedRef<SVerticalBox> V = Pion(); V->AddSlot().AutoHeight().HAlign(HAlign_Center)[SNew(SBox).WidthOverride(50.f).HeightOverride(50.f)[SNew(SImage).Image(S.Obraz(FT("i_") + DzS(Id))).ColorAndOpacity_Lambda(Kolor)]];
			V->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 6.f, 0.f, 0.f)[SNew(STextBlock).Text(FText::FromString(NazwaNarzedzia(Id))).Font(S.Font(EDzKroj::Gruby, 18.f)).ColorAndOpacity_Lambda(Kolor)];
			const TSharedRef<SOverlay> K = Warstwy(); K->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0.f, 8.f, 0.f, 0.f)[V];
			if (Nr <= 10) K->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(9.f, 5.f)[SNew(STextBlock).Text(FText::AsNumber(Nr % 10)).Font(S.Font(EDzKroj::Tekst, 16.f)).ColorAndOpacity_Lambda([Wziete] { return FSlateColor(Wziete() ? Hex(0x5c5348) : Miekki()); })];
			DoPoziomu(R, Szerokie(104.f, Guzik({ .Rodzaj = EDzPrzycisk::Ciemny, .Wys = 108.f, .Boki = 0.f, .Tresc = Miejsce(104.f, 108.f, K), .Aktywny = Wziete }, [this, Id] { if (!Gra->Stol) return; dz::Bench& Q = *Gra->Stol; Klik(TEXT("pick")); Q.setTool(Q.tool() == Id && !Q.gesture() ? std::string() : Id); Gra->Odswiez(); })), 6.f);
		}
		PasekNarzedzi = R; DoPionu(D, R, 6.f, HAlign_Center);
	}
	O->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, 20.f)[D];
	Obwod.Reset(); Zamek.Reset(); if (Pa) O->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Lamiglowka(*Pa)];
	return O;
}

TSharedRef<SWidget> SDzInterfejs::Lamiglowka(const dz::Panel& P)
{
	const std::string Rodzaj = P.kind; const auto Dane = [this, Rodzaj]() -> const dz::Json* { const dz::Panel* Q = Gra.IsValid() && Gra->Stol ? Gra->Stol->panel() : nullptr; return Q && Q->kind == Rodzaj ? &Q->data : nullptr; };
	const auto Wyslij = [this](const char* Klucz, dz::Json V) { if (!Gra->Stol || !Gra->Stol->panel()) return; dz::Json J = dz::Json::object(); J.set(Klucz, MoveTemp(V)); Gra->Stol->panelInput(J); Gra->Odswiez(); };
	const TSharedRef<SVerticalBox> V = Pion(); DoPionu(V, T(Rodzaj == "key" ? TEXT("Zamek bez klucza") : TEXT("Przerwany obwód"), 40.f, Kosc(), EDzKroj::Naglowek), 0.f, HAlign_Center);
	if (Rodzaj == "key")
	{
		TSharedPtr<SDzZamek> Z; SAssignNew(Z, SDzZamek).Styl(&S).Dane(Dane).OnZab([Wyslij](int32 I) { Wyslij("tooth", dz::Json(I)); }); Zamek = Z; DoPionu(V, Z.ToSharedRef(), 14.f, HAlign_Center); const TSharedRef<SHorizontalBox> R = Poziom();
		DoPoziomu(R, Guzik({ .Napis = TEXT("Zajrzyj"), .Ikona = TEXT("oko"), .Wys = 58.f }, [Wyslij] { Wyslij("peek", dz::Json(true)); })); DoPoziomu(R, Guzik({ .Rodzaj = EDzPrzycisk::Pelny, .Napis = TEXT("Przekręć"), .Wys = 58.f, .Boki = 40.f }, [Wyslij] { Wyslij("turn", dz::Json(true)); }), 14.f); DoPionu(V, R, 20.f, HAlign_Center);
	}
	else { TSharedPtr<SDzObwod> Q; SAssignNew(Q, SDzObwod).Styl(&S).Dane(Dane).OnKafelek([Wyslij](int32 I) { Wyslij("tile", dz::Json(I)); }); Obwod = Q; DoPionu(V, Q.ToSharedRef(), 18.f, HAlign_Center); }
	return Panel(V, FMargin(40.f, 26.f, 40.f, 34.f), .97f);
}

/* ---------- schemat: droga energii, część po części ---------- */
TSharedRef<SWidget> SDzInterfejs::Schemat()
{
	const dz::Bench& B = *Gra->Stol; const dz::ItemDef* D = Gra->DefNaStole(); const TSharedRef<SVerticalBox> V = Pion(); constexpr int32 KOL = 4; constexpr float SZ = 330.f; if (!D) return V;
	const TSharedRef<SHorizontalBox> Gl = Poziom(); Rozepchnij(Gl, T(TEXT("Schemat"), 52.f, Kosc(), EDzKroj::Naglowek)); DoPoziomu(Gl, Guzik({ .Napis = TEXT("Zamknij"), .Klawisz = TEXT("Tab") }, [this] { Klik(); Gra->bSchemat = false; Gra->Odswiez(); })); DoPionu(V, Gl); TSharedPtr<SHorizontalBox> R; int32 K = 0;
	for (const std::string& Id : B.schematicOrder())
	{
		const dz::PartDef* P = D->part(Id); if (!P) continue;
		if (K % KOL == 0) { R = Poziom(); DoPionu(V, R.ToSharedRef(), 14.f); }
		++K; const std::string St_ = B.schematicState(Id); std::string Usterka; for (const dz::Json& F : Gra->Rzecz()["faults"].items()) if (F["id"].str() == Id || F["p"].str() == Id || F["part"].str() == Id) Usterka = F["k"].str();
		const FString Stan = St_ == "fix" ? FT("naprawione") : St_ == "sus" ? FT("tu staje") : St_ == "ok" ? FT("działa") : St_ == "bad" ? (Usterka.empty() ? FT("usterka") : DzS(dz::faultText(Gra->Dane, Usterka, P->kind))) : FString();
		const FLinearColor Kol = St_ == "bad" ? Czerwien() : St_ == "sus" ? Bursztyn() : Zielen(); FString Skad; for (const std::string& F : P->from) if (const dz::PartDef* Q = D->part(F)) Skad += (Skad.IsEmpty() ? TEXT("napęd: ") : TEXT(", ")) + DzS(Q->name).ToLower();
		const TSharedRef<SVerticalBox> X = Pion(); DoPionu(X, T(FString::Printf(TEXT("%d. "), K) + DzS(P->name), 23.f, Kosc(), EDzKroj::Naglowek, SZ - 44.f)); DoPionu(X, T(DzS(P->does), 19.f, Miekki(), EDzKroj::Tekst, SZ - 44.f), 2.f); DoPionu(X, T(Skad.IsEmpty() ? FT("źródło energii") : Skad, 18.f, Miekki(), EDzKroj::Tekst, SZ - 44.f), 6.f); if (!Stan.IsEmpty()) DoPionu(X, T(Stan, 19.f, Kol, EDzKroj::Gruby, SZ - 44.f), 6.f);
		const TSharedRef<SOverlay> Kaf = Warstwy(); if (!Stan.IsEmpty()) Kaf->AddSlot()[SNew(SImage).Image(S.Bialy()).ColorAndOpacity(FLinearColor(Kol.R, Kol.G, Kol.B, .09f))]; Kaf->AddSlot()[SNew(SImage).Image(S.ObrysMaly()).ColorAndOpacity(FSlateColor(FLinearColor(1.f, 1.f, 1.f, .4f)))]; Kaf->AddSlot().Padding(22.f, 14.f)[X];
		DoPoziomu(R.ToSharedRef(), Szerokie(SZ, Kaf), 14.f, VAlign_Fill);
	}
	return SNew(SDzTlo).Styl(&S).Krycie(.6f).OnObok([this] { Klik(); Gra->bSchemat = false; Gra->Odswiez(); })[SNew(SBox).WidthOverride(SZ * KOL + 14.f * (KOL - 1) + 100.f).MaxDesiredHeight(960.f)[Panel(Przewijane(TEXT("schemat"), V), FMargin(44.f, 30.f), .97f)]];
}

/* ---------- odsłona ---------- */
TSharedRef<SWidget> SDzInterfejs::Odslona()
{
	const dz::Json* P = Gr().find(Gra->NaStole()); const TSharedRef<SOverlay> O = Warstwy(); if (!P) return O;
	const dz::Json& I = *P; const int32 Uid = I["id"].integer(), Gw = FMath::Clamp(I["stars"].integer(), 0, 3); constexpr float SZ = 480.f; const TSharedRef<SVerticalBox> V = Pion();
	if (I["odd"].truthy()) DoPionu(V, T(TEXT("A więc to jest"), 22.f, Bursztyn()));
	DoPionu(V, T(Nazwa(I), 60.f, Kosc(), EDzKroj::Szyld, SZ)); DoPionu(V, DzUi::Gwiazdki(S, Gw, 44.f), 12.f, HAlign_Left); DoPionu(V, T(Historia(I), 23.f, Kosc(), EDzKroj::Tekst, SZ), 20.f); DoPionu(V, DzUi::Kreska(S), 20.f);
	const bool bZlec = I["job"].truthy(), bNoc = I["night"].truthy(); DoPionu(V, Para(bZlec ? DzS(Klient(I["job"]["who"].str())["name"].str()) + TEXT(" płaci") : bNoc ? FT("Zapłata") : FT("Wycena"), DzUi::Monety(S, bZlec ? I["job"]["pay"].num() : bNoc ? I["night"].num() : double(Gr().estimate(I)), 44.f, Kosc())), 12.f);
	if (bZlec || bNoc) { if (Gw == 3) DoPionu(V, T(bZlec ? TEXT("Dorzuci napiwek.") : TEXT("Do tego premia."), 20.f, Miekki()), 4.f); }
	else if (I["owed"].truthy()) DoPionu(V, Para(TEXT("Do spłaty"), T(DzUi::Liczba(I["owed"].num()), 22.f, Kosc(), EDzKroj::Gruby)), 6.f); else if (I["price"].truthy()) DoPionu(V, Para(TEXT("Kupione za"), T(DzUi::Liczba(I["price"].num()), 22.f, Kosc(), EDzKroj::Gruby)), 6.f);
	int32 K = 0; const bool bPelno = NaPolce() >= Gr().shelfSize();
	for (const FDroga& Dr : Drogi(I))
	{
		const FString Id = Dr.Id; const bool bLista = Id == TEXT("list"); DoPionu(V, Guzik({ .Rodzaj = K ? EDzPrzycisk::Obrys : EDzPrzycisk::Pelny, .Napis = bLista && bPelno ? FT("Brak skrytek") : Dr.Napis, .Px = 23.f, .Wys = 58.f, .Monety = Dr.Monety, .bWlaczony = !bLista || !bPelno }, [this, Id, Uid] { Droga(Id, Uid); }), K ? 10.f : 26.f); ++K;
	}
	DoPionu(V, Guzik({ .Rodzaj = EDzPrzycisk::Duch, .Napis = TEXT("Później"), .Klawisz = TEXT("Esc") }, [this] { Klik(); OdStolu(); }), 8.f);
	O->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Center).Padding(0.f, 0.f, 60.f, 0.f)[Szerokie(SZ + 80.f, Panel(V, FMargin(40.f, 34.f)))]; return O;
}

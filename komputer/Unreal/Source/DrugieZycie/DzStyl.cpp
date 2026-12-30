#include "DzStyl.h"
#include "Brushes/SlateColorBrush.h"
#include "Engine/Texture2D.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

FLinearColor DzBarwa::ZNazwy(const std::string& N)
{
	if (N == "green") return Zielen();
	if (N == "red") return Czerwien();
	if (N == "amber") return Bursztyn();
	if (N == "blue") return Blekit();
	if (N == "ink" || N == "paper") return Czern();
	if (N.size() == 7 && N[0] == '#') return Hex(uint32(std::strtoul(N.c_str() + 1, nullptr, 16)));
	return Kosc();
}

/* ---------- styl ---------- */
FDzStyl::FDzStyl()
{
	Katalog = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir()) / TEXT("Slate");
	PedzelBialy = FSlateColorBrush(FLinearColor::White);
	PedzelPusty = FSlateBrush(); PedzelPusty.DrawAs = ESlateBrushDrawType::NoDrawType;
	PedzelRamka = Pedzel(TEXT("ramka"), 24.f, DzBarwa::Kosc()); PedzelBlok = Pedzel(TEXT("blok"), 16.f, DzBarwa::Kosc());
	PedzelObrysMaly = Pedzel(TEXT("obrys_maly"), 16.f, DzBarwa::Kosc()); PedzelBlokMaly = Pedzel(TEXT("blok_maly"), 16.f, DzBarwa::Kosc());

	const FMargin Zero(0.f), Wcisk(0.f, 2.f, 0.f, -2.f);
	const auto Zloz = [&](EDzPrzycisk R, const FSlateBrush& Zwykly, const FSlateBrush& Nad, const FSlateBrush& Wcisniety, const FSlateBrush& Martwy)
	{
		FButtonStyle& B = Przyciski[int32(R)]; B.SetNormal(Zwykly); B.SetHovered(Nad); B.SetPressed(Wcisniety); B.SetDisabled(Martwy); B.SetNormalPadding(Zero); B.SetPressedPadding(Wcisk);
	};
	using namespace DzBarwa;
	const FSlateBrush Martwy = Pedzel(TEXT("obrys"), 16.f, Kosc(.16f));
	Zloz(EDzPrzycisk::Pelny, Pedzel(TEXT("blok"), 16.f, Kosc()), Pedzel(TEXT("blok"), 16.f, Hex(0xfffaec)), Pedzel(TEXT("blok"), 16.f, Hex(0xc9bfa9)), Martwy);
	Zloz(EDzPrzycisk::Obrys, Pedzel(TEXT("obrys"), 16.f, Kosc(.75f)), Pedzel(TEXT("blok"), 16.f, Kosc(.2f)), Pedzel(TEXT("blok"), 16.f, Kosc(.34f)), Martwy);
	Zloz(EDzPrzycisk::Ciemny, PedzelPusty, PedzelPusty, PedzelPusty, PedzelPusty);
	Zloz(EDzPrzycisk::Duch, PedzelPusty, Pedzel(TEXT("blok"), 16.f, Kosc(.1f)), Pedzel(TEXT("blok"), 16.f, Kosc(.2f)), PedzelPusty);
	Zloz(EDzPrzycisk::Pusty, PedzelPusty, Pedzel(TEXT("blok_maly"), 16.f, Kosc(.08f)), Pedzel(TEXT("blok_maly"), 16.f, Kosc(.16f)), PedzelPusty);

	FSlateBrush Tor = FSlateColorBrush(Kosc(.28f)); Tor.SetImageSize(FVector2f(8.f, 4.f));
	FSlateBrush TorNad = FSlateColorBrush(Kosc(.5f)); TorNad.SetImageSize(FVector2f(8.f, 4.f));
	const auto Galka = [this](const FLinearColor& Barwa) { FSlateBrush B = Pedzel(TEXT("i_kropka"), 0.f, Barwa); B.SetImageSize(FVector2f(24.f, 24.f)); return B; };
	Suwak = FSliderStyle(); Suwak.SetNormalBarImage(Tor); Suwak.SetHoveredBarImage(TorNad); Suwak.SetDisabledBarImage(Tor); Suwak.SetNormalThumbImage(Galka(Kosc())); Suwak.SetHoveredThumbImage(Galka(Bursztyn())); Suwak.SetDisabledThumbImage(Galka(Linia())); Suwak.SetBarThickness(4.f);

	const FSlateBrush Uchwyt = FSlateColorBrush(Kosc(.3f)), UchwytNad = FSlateColorBrush(Kosc(.6f));
	PasekPrzewijania = FScrollBarStyle(); PasekPrzewijania.SetVerticalBackgroundImage(PedzelPusty); PasekPrzewijania.SetHorizontalBackgroundImage(PedzelPusty); PasekPrzewijania.SetVerticalTopSlotImage(PedzelPusty); PasekPrzewijania.SetVerticalBottomSlotImage(PedzelPusty);
	PasekPrzewijania.SetHorizontalTopSlotImage(PedzelPusty); PasekPrzewijania.SetHorizontalBottomSlotImage(PedzelPusty); PasekPrzewijania.SetNormalThumbImage(Uchwyt); PasekPrzewijania.SetHoveredThumbImage(UchwytNad); PasekPrzewijania.SetDraggedThumbImage(UchwytNad);
	Przewijanie = FScrollBoxStyle(); Przewijanie.SetTopShadowBrush(PedzelPusty); Przewijanie.SetBottomShadowBrush(PedzelPusty); Przewijanie.SetLeftShadowBrush(PedzelPusty); Przewijanie.SetRightShadowBrush(PedzelPusty);
}

FSlateFontInfo FDzStyl::Font(EDzKroj Kroj, float Piksele) const
{
	static const TCHAR* const Pliki[] = { TEXT("AlegreyaSans-Regular.ttf"), TEXT("AlegreyaSans-Bold.ttf"), TEXT("Grenze-SemiBold.ttf"), TEXT("GrenzeGotisch-SemiBold.ttf") };
	// Slate liczy rozmiar w punktach przy 96 dpi, stąd 3/4
	return FSlateFontInfo(Katalog / TEXT("Fonty") / Pliki[int32(Kroj)], Piksele * .75f);
}

UTexture2D* FDzStyl::Tekstura(const FString& Nazwa)
{
	if (const TStrongObjectPtr<UTexture2D>* T = Tekstury.Find(Nazwa)) return T->Get();
	UTexture2D* T = FImageUtils::ImportFileAsTexture2D(Katalog / TEXT("Obrazy") / (Nazwa + TEXT(".png")));
	if (!T) UE_LOG(LogTemp, Warning, TEXT("Interfejs: brak obrazu %s"), *Nazwa);
	Tekstury.Add(Nazwa, TStrongObjectPtr<UTexture2D>(T)); return T;
}

FSlateBrush FDzStyl::Pedzel(const FString& Nazwa, float RogPx, const FLinearColor& Barwa)
{
	FSlateBrush B; UTexture2D* T = Tekstura(Nazwa);
	if (!T) { if (Nazwa.StartsWith(TEXT("blok"))) return FSlateColorBrush(Barwa); B.DrawAs = ESlateBrushDrawType::NoDrawType; return B; }
	const float W = float(FMath::Max(1, T->GetSizeX())), H = float(FMath::Max(1, T->GetSizeY()));
	B.SetResourceObject(T); B.SetImageSize(FVector2f(W, H)); B.TintColor = FSlateColor(Barwa);
	if (RogPx > 0.f) { B.DrawAs = ESlateBrushDrawType::Box; B.Margin = FMargin(RogPx / W, RogPx / H); } else B.DrawAs = ESlateBrushDrawType::Image;
	return B;
}

const FSlateBrush* FDzStyl::Obraz(const FString& Nazwa)
{
	if (const TSharedPtr<FSlateBrush>* B = Obrazy.Find(Nazwa)) return B->Get();
	return Obrazy.Add(Nazwa, MakeShared<FSlateBrush>(Pedzel(Nazwa, 0.f, FLinearColor::White))).Get();
}

/* ---------- widżety ---------- */
void SDzObraz::Ustaw(UTexture* Tekstura, float Bok)
{
	Trzyma.Reset(Tekstura); Pedzel = FSlateBrush();
	if (Tekstura) { Pedzel.SetResourceObject(Tekstura); Pedzel.DrawAs = ESlateBrushDrawType::Image; } else Pedzel.DrawAs = ESlateBrushDrawType::NoDrawType;
	Pedzel.SetImageSize(FVector2f(Bok, Bok)); SetImage(static_cast<const FSlateBrush*>(&Pedzel));
}

void SDzPanel::Construct(const FArguments& A)
{
	ChildSlot
	[
		SNew(SOverlay)
		+ SOverlay::Slot().Padding(2.f) [ SNew(SImage).Image(A._Styl->Bialy()).ColorAndOpacity(DzBarwa::Czern(A._Krycie)) ]
		+ SOverlay::Slot() [ SNew(SImage).Image(A._Styl->Ramka()).ColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, A._Krawedz)) ]
		+ SOverlay::Slot().Padding(A._Odstep) [ A._Content.Widget ]
	];
}

const FSlateBrush* SDzGuzik::GetFocusBrush() const { return FCoreStyle::Get().GetBrush(TEXT("NoBrush")); }

void SDzPrzycisk::Construct(const FArguments& A)
{
	Zrob = A._OnKlik; Rodzaj = A._Rodzaj; Aktywny = A._Aktywny; FDzStyl& S = *A._Styl;
	TSharedRef<SWidget> Tresc = A._Content.Widget;
	if (Tresc == SNullWidget::NullWidget)
	{
		const TSharedRef<SHorizontalBox> R = SNew(SHorizontalBox); const float Px = A._Rozmiar; bool bPierwszy = true;
		const auto Dodaj = [&](const TSharedRef<SWidget>& W, float Odstep) { R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(bPierwszy ? 0.f : Odstep, 0.f, 0.f, 0.f)[W]; bPierwszy = false; };
		const TAttribute<FSlateColor> Kolor = TAttribute<FSlateColor>::CreateLambda([this] { return Barwa(false); }), Slaby = TAttribute<FSlateColor>::CreateLambda([this] { return Barwa(true); });
		if (!A._Ikona.IsEmpty()) Dodaj(SNew(SBox).WidthOverride(Px * 1.15f).HeightOverride(Px * 1.15f)[SNew(SImage).Image(S.Obraz(TEXT("i_") + A._Ikona)).ColorAndOpacity(Kolor)], 0.f);
		if (!A._Napis.IsEmpty()) Dodaj(SNew(STextBlock).Text(FText::FromString(A._Napis)).Font(S.Font(EDzKroj::Gruby, Px)).ColorAndOpacity(Kolor), 10.f);
		if (A._Monety >= 0.)
		{
			if (!A._Napis.IsEmpty()) R->AddSlot().FillWidth(1.f)[SNew(SSpacer).Size(FVector2D(14., 1.))];
			Dodaj(SNew(SBox).WidthOverride(Px * .9f).HeightOverride(Px * .9f)[SNew(SImage).Image(S.Obraz(TEXT("i_moneta"))).ColorAndOpacity(Kolor)], 0.f);
			Dodaj(SNew(STextBlock).Text(FText::FromString(DzUi::Liczba(A._Monety))).Font(S.Font(EDzKroj::Gruby, Px)).ColorAndOpacity(Kolor), 7.f);
		}
		if (!A._Klawisz.IsEmpty()) Dodaj(SNew(STextBlock).Text(FText::FromString(A._Klawisz)).Font(S.Font(EDzKroj::Tekst, 16.f)).ColorAndOpacity(Slaby), 10.f);
		Tresc = R;
	}
	Tresc->SetVisibility(EVisibility::HitTestInvisible);
	const TSharedRef<SOverlay> O = SNew(SOverlay);
	// Ciemny sam rysuje tło, bo zależy ono od wyboru, a SButton nie zmienia stylu w locie
	if (Rodzaj == EDzPrzycisk::Ciemny)
	{
		O->AddSlot()[SNew(SImage).Image(S.BlokMaly()).Visibility(EVisibility::HitTestInvisible).ColorAndOpacity_Lambda([this]
		{
			using namespace DzBarwa;
			if (!IsEnabled()) return FSlateColor(Czern(.5f));
			if (Aktywny.Get()) return FSlateColor(Najechany() ? Hex(0xfffaec) : Kosc());
			return FSlateColor(Guzik->IsPressed() ? Hex(0x57504a, .96f) : Najechany() ? Hex(0x35302d, .96f) : Czern(.88f));
		})];
		O->AddSlot()[SNew(SImage).Image(S.ObrysMaly()).Visibility(EVisibility::HitTestInvisible).ColorAndOpacity_Lambda([this] { return FSlateColor(FLinearColor(1.f, 1.f, 1.f, Aktywny.Get() ? 0.f : Najechany() ? .85f : .32f)); })];
	}
	O->AddSlot()
	[
		SAssignNew(Guzik, SDzGuzik).ButtonStyle(S.Przycisk(Rodzaj)).ContentPadding(FMargin(A._Boki, 0.f)).HAlign(A._Wyrownaj).VAlign(VAlign_Center).IsFocusable(A._Fokus).OnClicked(this, &SDzPrzycisk::Klik)
		[ Tresc ]
	];
	O->AddSlot().Padding(-5.f)
	[
		SNew(SImage).Image(S.ObrysMaly()).ColorAndOpacity(DzBarwa::Bursztyn())
			.Visibility_Lambda([this] { const TOptional<EFocusCause> F = Guzik->HasAnyUserFocus(); return F.IsSet() && F.GetValue() == EFocusCause::Navigation ? EVisibility::HitTestInvisible : EVisibility::Hidden; })
	];
	if (A._Wysokosc > 0.f) ChildSlot[SNew(SBox).HeightOverride(A._Wysokosc)[O]]; else ChildSlot[O];
}

FSlateColor SDzPrzycisk::Barwa(bool bSlaba) const
{
	using namespace DzBarwa;
	if (!IsEnabled() || !Guzik.IsValid()) return FSlateColor(Hex(0x8d8576));
	if (Rodzaj == EDzPrzycisk::Pelny || Aktywny.Get()) return FSlateColor(bSlaba ? Hex(0x5c5348) : Czern());
	if (Rodzaj == EDzPrzycisk::Duch) return FSlateColor(Najechany() ? Kosc() : Miekki());
	return FSlateColor(bSlaba ? Miekki() : Kosc());
}

FReply SDzPrzycisk::Klik()
{
	// Kopia: akcja może przebudować ekran i zniszczyć ten przycisk
	const TFunction<void()> Kopia = Zrob; const TSharedRef<SWidget> Trzymaj = AsShared();
	if (Kopia) Kopia();
	return FReply::Handled();
}

/* ---------- klocki ---------- */
TSharedRef<SWidget> DzUi::Tekst(FDzStyl& S, const FString& T, float Px, const FLinearColor& Barwa, EDzKroj Kroj, float Szer, ETextJustify::Type Uklad)
{
	return SNew(STextBlock).Text(FText::FromString(T)).Font(S.Font(Kroj, Px)).ColorAndOpacity(FSlateColor(Barwa)).WrapTextAt(Szer).Justification(Uklad).LineHeightPercentage(Kroj == EDzKroj::Tekst || Kroj == EDzKroj::Gruby ? 1.05f : .92f).Visibility(EVisibility::HitTestInvisible);
}
TSharedRef<SWidget> DzUi::Ikona(FDzStyl& S, const FString& Nazwa, float Bok, const FLinearColor& Barwa)
{
	return SNew(SBox).WidthOverride(Bok).HeightOverride(Bok).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("i_") + Nazwa)).ColorAndOpacity(Barwa)];
}
TSharedRef<SWidget> DzUi::Zdjecie(FDzStyl& S, const FString& Nazwa, float W, float H, const FLinearColor& Barwa)
{
	const TSharedRef<SBox> B = SNew(SBox).Clipping(EWidgetClipping::ClipToBounds).Visibility(EVisibility::HitTestInvisible)
		[ SNew(SScaleBox).Stretch(EStretch::ScaleToFill)[SNew(SImage).Image(S.Obraz(Nazwa)).ColorAndOpacity(Barwa)] ];
	if (W > 0.f) B->SetWidthOverride(W);
	if (H > 0.f) B->SetHeightOverride(H);
	return B;
}
TSharedRef<SWidget> DzUi::Kreska(FDzStyl& S)
{
	return SNew(SBox).HeightOverride(8.f).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Obraz(TEXT("kreska"))).ColorAndOpacity(DzBarwa::Linia())];
}
TSharedRef<SWidget> DzUi::Monety(FDzStyl& S, double Ile, float Px, const FLinearColor& Barwa)
{
	const EDzKroj K = Px >= 26.f ? EDzKroj::Naglowek : EDzKroj::Gruby;
	return SNew(SHorizontalBox).Visibility(EVisibility::HitTestInvisible)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Ikona(S, TEXT("moneta"), Px * .72f, Barwa)]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(Px * .22f, 0.f, 0.f, 0.f)[Tekst(S, Liczba(Ile), Px, Barwa, K)];
}
TSharedRef<SWidget> DzUi::Gwiazdki(FDzStyl& S, int32 Ile, float Bok)
{
	const TSharedRef<SHorizontalBox> R = SNew(SHorizontalBox).Visibility(EVisibility::HitTestInvisible);
	for (int32 I = 0; I < 3; ++I) R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, Bok * .15f, 0.f)[Ikona(S, I < Ile ? TEXT("gwiazda") : TEXT("gwiazda_pusta"), Bok, I < Ile ? DzBarwa::Kosc() : DzBarwa::Linia())];
	return R;
}
TSharedRef<SWidget> DzUi::Kratki(FDzStyl& S, int32 Ile, int32 Z, float Szer)
{
	const TSharedRef<SHorizontalBox> R = SNew(SHorizontalBox).Visibility(EVisibility::HitTestInvisible);
	for (int32 I = 0; I < Z; ++I) R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 5.f, 0.f)[Prostokat(S, I < Ile ? DzBarwa::Kosc() : DzBarwa::Hex(0x4a4541), Szer, 5.f)];
	return R;
}
TSharedRef<SWidget> DzUi::Prostokat(FDzStyl& S, const FLinearColor& Barwa, float W, float H)
{
	const TSharedRef<SBox> B = SNew(SBox).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(S.Bialy()).ColorAndOpacity(Barwa)];
	if (W > 0.f) B->SetWidthOverride(W);
	if (H > 0.f) B->SetHeightOverride(H);
	return B;
}
FString DzUi::Liczba(double N)
{
	const int64 L = FMath::RoundToInt64(N); FString T = LexToString(FMath::Abs(L));
	if (T.Len() > 4) for (int32 I = T.Len() - 3; I > 0; I -= 3) T.InsertAt(I, TCHAR(0x00A0)); // po polsku odstęp dopiero od pięciu cyfr
	return L < 0 ? TEXT("-") + T : T;
}
FString DzUi::Odmiana(int32 N, const TCHAR* Jeden, const TCHAR* Dwa, const TCHAR* Piec)
{
	return N == 1 ? Jeden : N % 10 > 1 && N % 10 < 5 && (N % 100 < 10 || N % 100 > 20) ? Dwa : Piec;
}

// Wygląd interfejsu: kolory, fonty i obrazy z Content/Slate oraz małe klocki, z których składają się ekrany.
#pragma once
#include "CoreMinimal.h"
#include "DzPrzelicz.h"
#include "Engine/Texture2D.h" // TStrongObjectPtr musi znać pełny typ
#include "Fonts/SlateFontInfo.h"
#include "Framework/Text/TextLayout.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SCompoundWidget.h"

namespace DzBarwa
{
	inline FLinearColor Hex(uint32 Rgb, float Alfa = 1.f)
	{
		FLinearColor K = FLinearColor::FromSRGBColor(FColor(uint8(Rgb >> 16), uint8(Rgb >> 8), uint8(Rgb))); K.A = Alfa; return K;
	}
	inline FLinearColor Czern(float A = 1.f) { return Hex(0x0d0c0d, A); }
	inline FLinearColor Kosc(float A = 1.f) { return Hex(0xe9e0cd, A); }
	inline FLinearColor Miekki() { return Hex(0xb0a897); }        // tekst drugiego planu
	inline FLinearColor Linia() { return Hex(0x6a635a); }
	inline FLinearColor Bursztyn(float A = 1.f) { return Hex(0xffb231, A); }
	inline FLinearColor Zielen(float A = 1.f) { return Hex(0x6fdc8c, A); }
	inline FLinearColor Czerwien(float A = 1.f) { return Hex(0xff6a57, A); }
	inline FLinearColor Blekit(float A = 1.f) { return Hex(0x74b2ff, A); }
	// green, red, amber, blue, bone, ink albo #rrggbb
	FLinearColor ZNazwy(const std::string& Nazwa);
}

enum class EDzKroj : uint8 { Tekst, Gruby, Naglowek, Szyld };
enum class EDzPrzycisk : uint8 { Pelny, Obrys, Ciemny, Duch, Pusty }; // Ciemny: obrys z czarnym tłem, na scenę 3D; Pusty: sama treść

// Jeden na cały interfejs. Trzyma tekstury i pędzle; widżety biorą z niego wskaźniki.
class FDzStyl
{
public:
	FDzStyl();
	FSlateFontInfo Font(EDzKroj Kroj, float Piksele) const;       // piksele przy oknie 1080p
	const FSlateBrush* Obraz(const FString& Nazwa);               // Content/Slate/Obrazy/<nazwa>.png, brak pliku: pusty pędzel
	const FSlateBrush* Bialy() const { return &PedzelBialy; }
	const FSlateBrush* Pusty() const { return &PedzelPusty; }
	const FSlateBrush* Ramka() const { return &PedzelRamka; }     // surowa krawędź panelu
	const FSlateBrush* Blok() const { return &PedzelBlok; }
	const FSlateBrush* ObrysMaly() const { return &PedzelObrysMaly; }
	const FSlateBrush* BlokMaly() const { return &PedzelBlokMaly; }
	const FButtonStyle* Przycisk(EDzPrzycisk R) const { return &Przyciski[int32(R)]; }

	FSliderStyle Suwak; FScrollBarStyle PasekPrzewijania; FScrollBoxStyle Przewijanie;

private:
	UTexture2D* Tekstura(const FString& Nazwa);
	FSlateBrush Pedzel(const FString& Nazwa, float RogPx, const FLinearColor& Barwa);

	FString Katalog;
	TMap<FString, TStrongObjectPtr<UTexture2D>> Tekstury;
	TMap<FString, TSharedPtr<FSlateBrush>> Obrazy;
	FSlateBrush PedzelBialy, PedzelPusty, PedzelRamka, PedzelBlok, PedzelObrysMaly, PedzelBlokMaly;
	FButtonStyle Przyciski[5];
};

// Obraz z tekstury silnika (miniatury rzeczy). Trzyma teksturę i własny pędzel.
class SDzObraz : public SImage
{
public:
	void Ustaw(UTexture* Tekstura, float Bok);
private:
	FSlateBrush Pedzel; TStrongObjectPtr<UTexture> Trzyma;
};

// Panel: czarne tło z ciętą krawędzią; kliknięcia nie przechodzą do sceny
class SDzPanel : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDzPanel) : _Styl(nullptr), _Odstep(FMargin(28.f, 24.f)), _Krycie(.93f), _Krawedz(.33f) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(FMargin, Odstep)
		SLATE_ARGUMENT(float, Krycie)
		SLATE_ARGUMENT(float, Krawedz)
		SLATE_DEFAULT_SLOT(FArguments, Content)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
	virtual FReply OnMouseWheel(const FGeometry& G, const FPointerEvent& Z) override { return FReply::Handled(); }
};

// Przycisk gry: ikona, napis, cena, klawisz albo własna treść. Fokusu Slate nie bierze, bo ma go okno gry; klawiaturą porusza SDzInterfejs.
class SDzPrzycisk : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SDzPrzycisk) : _Styl(nullptr), _Rodzaj(EDzPrzycisk::Obrys), _Rozmiar(21.f), _Wysokosc(52.f), _Boki(24.f), _Monety(-1.), _Aktywny(false), _Wyrownaj(HAlign_Center) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(EDzPrzycisk, Rodzaj)
		SLATE_ARGUMENT(FString, Napis)
		SLATE_ARGUMENT(FString, Ikona)
		SLATE_ARGUMENT(FString, Klawisz)
		SLATE_ARGUMENT(float, Rozmiar)
		SLATE_ARGUMENT(float, Wysokosc)
		SLATE_ARGUMENT(float, Boki)
		SLATE_ARGUMENT(double, Monety)
		SLATE_ATTRIBUTE(bool, Aktywny)                            // wybrany: wygląda jak pełny
		SLATE_ARGUMENT(EHorizontalAlignment, Wyrownaj)
		SLATE_ARGUMENT(TFunction<void()>, OnKlik)
		SLATE_DEFAULT_SLOT(FArguments, Content)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	bool Trzymany() const { return Guzik.IsValid() && Guzik->IsPressed(); }
	void Nacisnij() { if (IsEnabled()) Klik(); }                  // z klawiatury
	bool Najechany() const { return Guzik.IsValid() && Guzik->IsHovered(); }

private:
	FSlateColor Barwa(bool bSlaba) const;
	FReply Klik();
	TSharedPtr<SButton> Guzik; TFunction<void()> Zrob; TAttribute<bool> Aktywny; EDzPrzycisk Rodzaj = EDzPrzycisk::Obrys;
};

// Skróty do składania ekranów
namespace DzUi
{
	// Szerokosc > 0 zawija tekst w tylu pikselach
	TSharedRef<SWidget> Tekst(FDzStyl& S, const FString& T, float Px, const FLinearColor& Barwa, EDzKroj Kroj = EDzKroj::Tekst, float Szerokosc = 0.f, ETextJustify::Type Uklad = ETextJustify::Left);
	TSharedRef<SWidget> Ikona(FDzStyl& S, const FString& Nazwa, float Bok, const FLinearColor& Barwa);
	TSharedRef<SWidget> Zdjecie(FDzStyl& S, const FString& Nazwa, float W, float H, const FLinearColor& Barwa = FLinearColor::White); // wypełnia pole, nadmiar obcina
	TSharedRef<SWidget> Kreska(FDzStyl& S);
	TSharedRef<SWidget> Monety(FDzStyl& S, double Ile, float Px, const FLinearColor& Barwa);
	TSharedRef<SWidget> Gwiazdki(FDzStyl& S, int32 Ile, float Bok);
	TSharedRef<SWidget> Kratki(FDzStyl& S, int32 Ile, int32 Wszystkich, float Szer = 24.f); // poziomy ulepszeń, postęp do progu
	TSharedRef<SWidget> Prostokat(FDzStyl& S, const FLinearColor& Barwa, float W, float H); // 0: rozciąga się
	FString Liczba(double N);
	FString Odmiana(int32 N, const TCHAR* Jeden, const TCHAR* Dwa, const TCHAR* Piec);
}

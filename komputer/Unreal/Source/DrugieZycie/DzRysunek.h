// Rysowanie wprost w OnPaint: podpowiedzi i mierniki z rdzenia (dz::Mark, stanowiska), łamigłówka obwodu i zamek bez klucza.
#pragma once
#include "DzStyl.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

// Ołówek. Miary w jednostkach widżetu albo w pikselach okna (bPiksele); grubości i tekst zawsze jak przy oknie 1080p.
class FDzPisak
{
public:
	FDzPisak(FDzStyl& InStyl, const FGeometry& InGeo, FSlateWindowElementList& InLista, int32 InWarstwa, bool bPiksele, float InSkala);
	void Linia(const TArray<FVector2f>& P, const FLinearColor& K, float Gr, bool bCien = true, float Przerwa = 0.f);
	void Luk(FVector2f C, float R, float A0, float A1, const FLinearColor& K, float Gr, bool bCien = true, float Przerwa = 0.f);
	void Kolo(FVector2f C, float R, const FLinearColor& K);
	void Prostokat(FVector2f Od, FVector2f Rozmiar, const FLinearColor& K);
	void Tekst(FVector2f C, const FString& T, float Px, const FLinearColor& K, EDzKroj Kroj = EDzKroj::Naglowek, bool bCien = true); // środek w C
	void Obraz(FVector2f Od, FVector2f Rozmiar, const FSlateBrush* B, const FLinearColor& K);
	void Strzalka(FVector2f Koniec, FVector2f Kierunek, const FLinearColor& K, float Gr);
	void Slupek(FVector2f C, FVector2f Rozmiar, float V, float Lo, float Hi, const FLinearColor& K); // pionowy miernik z zielonym polem
	void Znak(const dz::Mark& M);
	int32 Warstwa;

private:
	FPaintGeometry Geo(FVector2f Od, FVector2f Rozmiar) const;     // w pikselach
	void Kreski(TArray<FVector2f> P, const FLinearColor& K, float Gr);
	FDzStyl& Styl; const FGeometry& G; FSlateWindowElementList& Lista;
	float Do;                                                      // jednostki wejścia -> piksele
	float Skala;                                                   // piksele na jednostkę projektu
};

// Warstwa nad sceną: znaki gestu, miernik wanny i kąt na kamieniu, lecące monety
class SDzRysunek : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDzRysunek) : _Styl(nullptr) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(TFunction<const dz::Bench*()>, Stol)       // nullptr, gdy nie pracujemy
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	void Monety(int32 Ile);                                        // sypią się do sakiewki
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1., 1.); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const override;

private:
	void Stanowisko(FDzPisak& P, const dz::Bench::Station& S, FVector2f Okno, float Skala) const;
	struct FMoneta { FVector2f Od; double Start; };
	FDzStyl* Styl = nullptr; TFunction<const dz::Bench*()> Stol; TArray<FMoneta> Lecace;
};

// Przerwany obwód: kafelki 4 na 4. Mysz albo strzałki i Enter.
class SDzObwod : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDzObwod) : _Styl(nullptr) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(TFunction<const dz::Json*()>, Dane)        // Panel::data albo nullptr
		SLATE_ARGUMENT(TFunction<void(int32)>, OnKafelek)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(BOK * 4. + BRZEG * 2., BOK * 4.); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const override;
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Z) override { return OnMouseButtonDown(G, Z); }
	virtual FReply OnMouseMove(const FGeometry& G, const FPointerEvent& Z) override;
	virtual void OnMouseLeave(const FPointerEvent& Z) override;
	bool Klawisz(const FKey& Kl);                                  // strzałki i Enter, woła SDzInterfejs
	virtual void Tick(const FGeometry& G, const double Teraz, const float Dt) override;

private:
	static constexpr float BOK = 108.f, BRZEG = 40.f;
	int32 Pod(const FGeometry& G, const FVector2D& Ekran) const;
	FDzStyl* Styl = nullptr; TFunction<const dz::Json*()> Dane; TFunction<void(int32)> OnKafelek;
	float Obrot[16] = {}; int32 Wybrany = -1; bool bGotowe = false, bKlawisze = false;
};

// Zamek: zapadki widać tylko przez chwilę, ząbki piłuje się kliknięciem
class SDzZamek : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDzZamek) : _Styl(nullptr) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(TFunction<const dz::Json*()>, Dane)
		SLATE_ARGUMENT(TFunction<void(int32)>, OnZab)
	SLATE_END_ARGS()
	void Construct(const FArguments& A);
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(300. * U, 236. * U); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const override;
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Z) override { return OnMouseButtonDown(G, Z); }
	virtual FReply OnMouseMove(const FGeometry& G, const FPointerEvent& Z) override;
	virtual void OnMouseLeave(const FPointerEvent& Z) override;
	bool Klawisz(const FKey& Kl);                                  // strzałki i Enter, woła SDzInterfejs
	virtual void Tick(const FGeometry& G, const double Teraz, const float Dt) override;

private:
	static constexpr float U = 2.f;                                // rysunek ma miary z telefonu, tu dwa razy większy
	int32 Pod(const FGeometry& G, const FVector2D& Ekran) const;
	FDzStyl* Styl = nullptr; TFunction<const dz::Json*()> Dane; TFunction<void(int32)> OnZab;
	float Podglad = 0.f, Ciecie[5] = {}; dz::Json Zapadki; int32 Wybrany = -1; bool bKlawisze = false;
};

// Bursztynowa ramka wokół tego, co wybrano klawiaturą
class SDzWskaznik : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDzWskaznik) {}
		SLATE_ARGUMENT(TFunction<TSharedPtr<SWidget>()>, Cel)
	SLATE_END_ARGS()
	void Construct(const FArguments& A) { Cel = A._Cel; SetVisibility(EVisibility::HitTestInvisible); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1., 1.); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const override;
private:
	TFunction<TSharedPtr<SWidget>()> Cel;
};

// Pasek postępu
class SDzPasek : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDzPasek) : _Styl(nullptr), _Wys(6.f) {}
		SLATE_ARGUMENT(FDzStyl*, Styl)
		SLATE_ARGUMENT(float, Wys)
		SLATE_ARGUMENT(TFunction<float()>, Ile)
	SLATE_END_ARGS()
	void Construct(const FArguments& A) { Styl = A._Styl; Wys = A._Wys; Ile = A._Ile; SetVisibility(EVisibility::HitTestInvisible); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(40., Wys); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const override;
private:
	FDzStyl* Styl = nullptr; float Wys = 6.f; TFunction<float()> Ile;
};

#include "DzRysunek.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Rendering/SlateLayoutTransform.h"
#include "Rendering/SlateRenderer.h"

/* ---------- ołówek ---------- */
FDzPisak::FDzPisak(FDzStyl& InStyl, const FGeometry& InGeo, FSlateWindowElementList& InLista, int32 InWarstwa, bool bPiksele, float InSkala)
	: Warstwa(InWarstwa), Styl(InStyl), G(InGeo), Lista(InLista), Do(1.f), Skala(InSkala)
{
	const float S = G.GetAccumulatedLayoutTransform().GetScale(); if (!bPiksele) { Do = S; Skala = S; }
}

// Układ o skali 1, żeby punkty i grubości linii były w pikselach ekranu, niezależnie od skali interfejsu
FPaintGeometry FDzPisak::Geo(FVector2f Od, FVector2f Rozmiar) const
{
	const float S = FMath::Max(.001f, G.GetAccumulatedLayoutTransform().GetScale());
	return G.ToPaintGeometry(FVector2D(Rozmiar), FSlateLayoutTransform(1.f / S, FVector2D(Od / S)));
}

void FDzPisak::Kreski(TArray<FVector2f> P, const FLinearColor& K, float Gr)
{
	if (P.Num() < 2) return;
	FSlateDrawElement::MakeLines(Lista, Warstwa, Geo(FVector2f(0.f, 0.f), FVector2f(1.f, 1.f)), MoveTemp(P), ESlateDrawEffect::None, K, true, Gr * Skala);
}

void FDzPisak::Linia(const TArray<FVector2f>& P, const FLinearColor& K, float Gr, bool bCien, float Przerwa)
{
	TArray<FVector2f> Q; Q.Reserve(P.Num()); for (const FVector2f& V : P) Q.Add(V * Do);
	if (bCien) { Kreski(Q, DzBarwa::Czern(.75f * K.A), Gr + 3.4f); ++Warstwa; }
	if (Przerwa <= 0.f) { Kreski(MoveTemp(Q), K, Gr); ++Warstwa; return; }
	// Linia przerywana: odcinki długości Przerwa z takimi samymi odstępami
	const float Krok = Przerwa * Skala; TArray<FVector2f> Kawalek; float Reszta = Krok; bool bRysuj = true; if (Q.Num()) Kawalek.Add(Q[0]);
	for (int32 I = 1; I < Q.Num(); ++I)
	{
		FVector2f A = Q[I - 1]; const FVector2f B = Q[I]; float D = float((B - A).Size());
		while (D > Reszta && D > 0.f)
		{
			A += (B - A) * (Reszta / D); D -= Reszta; Reszta = Krok;
			if (bRysuj) { Kawalek.Add(A); Kreski(Kawalek, K, Gr); Kawalek.Reset(); } else { Kawalek.Reset(); Kawalek.Add(A); }
			bRysuj = !bRysuj;
		}
		Reszta -= D; if (bRysuj) Kawalek.Add(B);
	}
	if (bRysuj && Kawalek.Num() > 1) Kreski(Kawalek, K, Gr);
	++Warstwa;
}

void FDzPisak::Luk(FVector2f C, float R, float A0, float A1, const FLinearColor& K, float Gr, bool bCien, float Przerwa)
{
	const int32 N = FMath::Clamp(FMath::CeilToInt(FMath::Abs(A1 - A0) * FMath::Max(6.f, FMath::Sqrt(FMath::Max(1.f, R * Do)) * 1.6f)), 3, 160); TArray<FVector2f> P; P.Reserve(N + 1);
	for (int32 I = 0; I <= N; ++I) { const float A = A0 + (A1 - A0) * float(I) / float(N); P.Add(C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R); }
	Linia(P, K, Gr, bCien, Przerwa);
}

void FDzPisak::Obraz(FVector2f Od, FVector2f Rozmiar, const FSlateBrush* B, const FLinearColor& K)
{
	const int32 Na = Warstwa++; if (!B || B->DrawAs == ESlateBrushDrawType::NoDrawType) return; // brak pliku obrazu
	FSlateDrawElement::MakeBox(Lista, Na, Geo(Od * Do, Rozmiar * Do), B, ESlateDrawEffect::None, K);
}
void FDzPisak::Kolo(FVector2f C, float R, const FLinearColor& K)
{
	const float D = R * 64.f / 28.f; Obraz(C - FVector2f(D * .5f, D * .5f), FVector2f(D, D), Styl.Obraz(TEXT("i_kropka")), K); // kropka zajmuje 56 z 64 pól ikony
}
void FDzPisak::Prostokat(FVector2f Od, FVector2f Rozmiar, const FLinearColor& K) { Obraz(Od, Rozmiar, Styl.Bialy(), K); }

void FDzPisak::Tekst(FVector2f C, const FString& T, float Px, const FLinearColor& K, EDzKroj Kroj, bool bCien)
{
	const FSlateFontInfo F = Styl.Font(Kroj, Px * Skala); const FVector2D Miara(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F));
	const FVector2f R(float(Miara.X), float(Miara.Y)), Od = C * Do - R * .5f;
	if (bCien) { const float O = 2.f * Skala; for (const FVector2f& D : { FVector2f(-O, 0.f), FVector2f(O, 0.f), FVector2f(0.f, -O), FVector2f(0.f, O) }) FSlateDrawElement::MakeText(Lista, Warstwa, Geo(Od + D, R), T, F, ESlateDrawEffect::None, DzBarwa::Czern(.8f)); ++Warstwa; }
	FSlateDrawElement::MakeText(Lista, Warstwa++, Geo(Od, R), T, F, ESlateDrawEffect::None, K);
}

void FDzPisak::Strzalka(FVector2f E, FVector2f Kier, const FLinearColor& K, float Gr)
{
	const float L = float(Kier.Size()); if (L < 1e-4f) return;
	const FVector2f D = Kier / L, N(-D.Y, D.X); const float B = 15.f * Skala / Do; Linia({ E - D * B + N * (B * .62f), E, E - D * B - N * (B * .62f) }, K, Gr);
}

void FDzPisak::Slupek(FVector2f C, FVector2f R, float V, float Lo, float Hi, const FLinearColor& K)
{
	const FVector2f O = C - R * .5f; const float P = 2.6f * Skala / Do; const auto Y = [&](float T) { return O.Y + R.Y * (1.f - FMath::Clamp(T, 0.f, 1.f)); };
	Prostokat(O - FVector2f(P * 2.f, P * 2.f), R + FVector2f(P * 4.f, P * 4.f), DzBarwa::Czern(.8f)); Prostokat(FVector2f(O.X, Y(Hi)), FVector2f(R.X, Y(Lo) - Y(Hi)), DzBarwa::Zielen(.55f));
	Prostokat(FVector2f(O.X + R.X * .2f, Y(V)), FVector2f(R.X * .6f, O.Y + R.Y - Y(V)), DzBarwa::Bursztyn(.75f));
	Linia({ O, O + FVector2f(R.X, 0.f), O + R, O + FVector2f(0.f, R.Y), O }, DzBarwa::Kosc(), 2.6f, false); const float W = 9.f * Skala / Do; Linia({ FVector2f(O.X - W, Y(V)), FVector2f(O.X + R.X + W, Y(V)) }, K, 4.f);
}

void FDzPisak::Znak(const dz::Mark& M)
{
	if (M.pts.empty()) return;
	const auto V = [](const dz::Vec2& P) { return FVector2f(float(P.x), float(P.y)); };
	const FLinearColor K = DzBarwa::ZNazwy(M.color); const FVector2f C = V(M.pts[0]);
	// Rdzeń podaje grubości w pikselach okna, a ołówek liczy je dla okna 1080p
	const float R = float(M.r), A0 = float(M.a0), A1 = float(M.a1), Gr = FMath::Max(2.f, float(M.w) / FMath::Max(.1f, Skala));
	switch (M.kind)
	{
	case dz::Mark::Line:
	{
		TArray<FVector2f> P; P.Reserve(int32(M.pts.size())); for (const dz::Vec2& Q : M.pts) P.Add(V(Q));
		const bool bCiemna = M.color == "#1d1c20" || M.color == "#e9eef2"; Linia(P, K, Gr, !bCiemna, R > 0.f ? R / FMath::Max(.1f, Skala) : 0.f);
		if (M.v > 0 && P.Num() > 1) Strzalka(P.Last(), P.Last() - P[P.Num() - 2], K, Gr);
		break;
	}
	case dz::Mark::Arc:
		Luk(C, R, A0, A1, K, Gr, true, M.v > 0 ? 10.f : 0.f);
		if (M.v > 0) { const float Zn = A1 < A0 ? -1.f : 1.f; Strzalka(C + FVector2f(FMath::Cos(A1), FMath::Sin(A1)) * R, FVector2f(-FMath::Sin(A1), FMath::Cos(A1)) * Zn, K, Gr); }
		break;
	case dz::Mark::Ring: Luk(C, FMath::Max(1.f, R), 0.f, UE_TWO_PI, K, Gr); break;
	case dz::Mark::Dot: Kolo(C, R + 2.f * Skala, DzBarwa::Czern(.8f * K.A)); Kolo(C, R, K); break;
	case dz::Mark::Text: Tekst(C, DzS(M.text), R > 0.f ? R / FMath::Max(.1f, Skala) : 24.f, K); break;
	case dz::Mark::Gauge:
		if (M.a0 != M.a1)
		{
			const auto Kat = [&](double T) { return A0 + (A1 - A0) * float(FMath::Clamp(T, 0., 1.)); };
			Luk(C, R, A0, A1, DzBarwa::Czern(.8f), Gr + 5.f, false); Luk(C, R, A0, A1, DzBarwa::Hex(0x5b5347), Gr, false); Luk(C, R, Kat(M.lo), Kat(M.hi), DzBarwa::Zielen(), Gr, false); if (M.hi < .999) Luk(C, R, Kat(M.hi), A1, DzBarwa::Czerwien(.7f), Gr, false);
			Luk(C, R, A0, Kat(FMath::Max(.02, M.v)), DzBarwa::Kosc(), FMath::Max(3.f, Gr * .35f), false); const float A = Kat(M.v), T = Gr * Skala * .9f; const FVector2f D(FMath::Cos(A), FMath::Sin(A)); Linia({ C + D * (R - T), C + D * (R + T) }, K, 5.f);
		}
		else if (M.pts.size() > 1) Slupek(C, V(M.pts[1]), float(M.v), float(M.lo), float(M.hi), K);
		break;
	}
}

/* ---------- warstwa nad sceną ---------- */
void SDzRysunek::Construct(const FArguments& A) { Styl = A._Styl; Stol = A._Stol; SetVisibility(EVisibility::HitTestInvisible); }

void SDzRysunek::Monety(int32 Ile)
{
	const double T = FSlateApplication::Get().GetCurrentTime(); Lecace.RemoveAll([T](const FMoneta& M) { return T - M.Start > 2.; });
	for (int32 I = 0; I < Ile; ++I) Lecace.Add({ FVector2f(FMath::FRandRange(-140.f, 140.f), FMath::FRandRange(-70.f, 70.f)), T + I * .045 });
}

int32 SDzRysunek::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const
{
	const float S = G.GetAccumulatedLayoutTransform().GetScale(); const FVector2D L(G.GetLocalSize()); const FVector2f Okno(float(L.X) * S, float(L.Y) * S);
	if (const dz::Bench* B = Stol ? Stol() : nullptr)
	{
		// Rdzeń mierzy gesty wysokością okna, a interfejs w wąskich oknach skaluje się szerokością
		FDzPisak P(*Styl, G, Lista, Warstwa + 1, true, FMath::Max(.3f, Okno.Y / 1080.f));
		if (const dz::Gesture* Gest = B->gesture()) { std::vector<dz::Mark> M; Gest->marks(M, B->helping()); for (const dz::Mark& Z : M) P.Znak(Z); }
		if (const dz::Bench::Station* St = B->station()) Stanowisko(P, *St, Okno, Okno.Y / 1080.f);
		Warstwa = P.Warstwa;
	}
	if (Lecace.Num())
	{
		FDzPisak P(*Styl, G, Lista, Warstwa + 1, false, S); const double T = FSlateApplication::Get().GetCurrentTime(); const FVector2f Cel(float(L.X) - 236.f, 44.f), Srodek(float(L.X) * .5f, float(L.Y) * .62f);
		for (const FMoneta& M : Lecace)
		{
			const float K = float((T - M.Start) / .8); if (K <= 0.f || K >= 1.f) continue;
			const FVector2f A = Srodek + M.Od; const float Lot = FMath::Clamp((K - .25f) / .75f, 0.f, 1.f), E = Lot * Lot * (3.f - 2.f * Lot), Skok = FMath::Sin(FMath::Min(1.f, K / .3f) * UE_HALF_PI) * 44.f, D = 26.f * (.6f + .5f * FMath::Min(1.f, K / .2f)) * (1.f - .3f * E);
			const FVector2f C = A + (Cel - A) * E - FVector2f(0.f, Skok * (1.f - E)); P.Obraz(C - FVector2f(D * .5f, D * .5f), FVector2f(D, D), Styl->Obraz(TEXT("i_moneta")), DzBarwa::Kosc(FMath::Min(1.f, K * 8.f)));
		}
		Warstwa = P.Warstwa;
	}
	return Warstwa;
}

void SDzRysunek::Stanowisko(FDzPisak& P, const dz::Bench::Station& S, FVector2f Okno, float Sk) const
{
	using namespace DzBarwa; const float A = float(S.a), B = float(S.b), Lo = float(S.lo), Hi = float(S.hi);
	if (S.kind == "bath")
	{
		if (A < 1.f) return;                                      // jeszcze się nie zanurzyło, prąd nie płynie
		const FVector2f C(Okno.X * .5f + 520.f * Sk, Okno.Y * .5f - 30.f * Sk); P.Slupek(C, FVector2f(40.f, 340.f) * Sk, B, Lo, Hi, B >= Lo && B <= Hi ? Zielen() : Kosc());
		P.Tekst(C - FVector2f(0.f, 200.f * Sk), TEXT("Prąd"), 24.f, Kosc());
	}
	else if (S.kind == "sharp" && S.b < 2)
	{
		// Kąt ostrza: skala od 4 do 40 stopni na półkolu
		const FVector2f C(Okno.X * .5f, 238.f * Sk); const float R = 108.f * Sk; const bool bOk = A >= Lo && A <= Hi; const auto Kat = [](float V) { return UE_PI + (FMath::Clamp(V, 4.f, 40.f) - 4.f) / 36.f * UE_PI; };
		P.Prostokat(C - FVector2f(R + 24.f * Sk, R + 22.f * Sk), FVector2f((R + 24.f * Sk) * 2.f, R + 40.f * Sk), Czern(.74f)); P.Luk(C, R, UE_PI, UE_TWO_PI, Hex(0x5b5347), 15.f, false); P.Luk(C, R, Kat(Lo), Kat(Hi), Zielen(), 15.f, false);
		const FVector2f D(FMath::Cos(Kat(A)), FMath::Sin(Kat(A))); P.Linia({ C, C + D * (R + 9.f * Sk) }, bOk ? Zielen() : Kosc(), 5.f); P.Tekst(C - FVector2f(0.f, 38.f * Sk), FString::Printf(TEXT("%d°"), FMath::RoundToInt(A)), 34.f, bOk ? Zielen() : Kosc());
		// Postęp obu stron ostrza
		for (int32 I = 0; I < 2; ++I)
		{
			const float V = FMath::Clamp(float(I ? S.p2 : S.p1), 0.f, 1.f), X = C.X + (I ? 1.f : -1.f) * (R + 54.f * Sk), H = 130.f * Sk, W = 18.f * Sk, Y = C.Y + 14.f * Sk - H; P.Prostokat(FVector2f(X - W * .5f, Y), FVector2f(W, H), Czern(.8f));
			P.Prostokat(FVector2f(X - W * .5f + 3.f * Sk, Y + (H - 3.f * Sk) * (1.f - V)), FVector2f(W - 6.f * Sk, (H - 3.f * Sk) * V), V >= 1.f ? Zielen() : Bursztyn()); P.Linia({ FVector2f(X - W * .5f, Y), FVector2f(X + W * .5f, Y), FVector2f(X + W * .5f, Y + H), FVector2f(X - W * .5f, Y + H), FVector2f(X - W * .5f, Y) }, Kosc(I == (B >= 1.f ? 1 : 0) ? 1.f : .4f), 2.4f, false);
		}
	}
}

/* ---------- przerwany obwód ---------- */
void SDzObwod::Construct(const FArguments& A)
{
	Styl = A._Styl; Dane = A._Dane; OnKafelek = A._OnKafelek; SetCursor(EMouseCursor::Hand);
	if (const dz::Json* D = Dane()) for (int32 I = 0; I < 16; ++I) Obrot[I] = float((*D)["turns"][I].num());
}
int32 SDzObwod::Pod(const FGeometry& G, const FVector2D& Ekran) const
{
	const FVector2D P(G.AbsoluteToLocal(Ekran)); const int32 X = int32(FMath::FloorToInt((P.X - BRZEG) / BOK)), Y = int32(FMath::FloorToInt(P.Y / BOK)); return X >= 0 && X < 4 && Y >= 0 && Y < 4 ? Y * 4 + X : -1;
}
FReply SDzObwod::OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z)
{
	if (Z.GetEffectingButton() != EKeys::LeftMouseButton) return FReply::Handled();
	bKlawisze = false; const int32 I = Pod(G, FVector2D(Z.GetScreenSpacePosition())); if (I >= 0 && OnKafelek) OnKafelek(I); return FReply::Handled();
}
FReply SDzObwod::OnMouseMove(const FGeometry& G, const FPointerEvent& Z) { bKlawisze = false; Wybrany = Pod(G, FVector2D(Z.GetScreenSpacePosition())); return FReply::Unhandled(); }
void SDzObwod::OnMouseLeave(const FPointerEvent& Z) { SLeafWidget::OnMouseLeave(Z); if (!bKlawisze) Wybrany = -1; }
bool SDzObwod::Klawisz(const FKey& Kl)
{
	const int32 I = FMath::Max(0, Wybrany); int32 X = I % 4, Y = I / 4;
	if (Kl == EKeys::Enter || Kl == EKeys::SpaceBar) { if (Wybrany >= 0 && OnKafelek) OnKafelek(Wybrany); return true; }
	if (Kl == EKeys::Left) --X; else if (Kl == EKeys::Right) ++X; else if (Kl == EKeys::Up) --Y; else if (Kl == EKeys::Down) ++Y; else return false;
	if (Wybrany >= 0) Wybrany = FMath::Clamp(Y, 0, 3) * 4 + FMath::Clamp(X, 0, 3); else Wybrany = 0;
	bKlawisze = true; return true;
}
void SDzObwod::Tick(const FGeometry& G, const double Teraz, const float Dt)
{
	if (const dz::Json* D = Dane()) for (int32 I = 0; I < 16; ++I) Obrot[I] = FMath::FInterpTo(Obrot[I], float((*D)["turns"][I].num()), Dt, 16.f);
}
int32 SDzObwod::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const
{
	const dz::Json* D = Dane(); if (!D) return Warstwa;
	using namespace DzBarwa; FDzPisak P(*Styl, G, Lista, Warstwa + 1, false, 1.f); const auto Ma = [&](const char* K, int32 I) { for (const dz::Json& J : (*D)[K].items()) if (J.integer(-1) == I) return true; return false; };
	const bool bKoniec = (*D)["solved"].truthy(); const float YA = (float((*D)["r0"].num()) + .5f) * BOK, YB = (float((*D)["r1"].num()) + .5f) * BOK, B = BRZEG + BOK * 4.f;
	P.Linia({ FVector2f(0.f, YA), FVector2f(BRZEG, YA) }, Bursztyn(), 9.f, false); P.Linia({ FVector2f(B, YB), FVector2f(B + BRZEG, YB) }, bKoniec ? Bursztyn() : Hex(0x6d665b), 9.f, false);
	for (int32 I = 0; I < 16; ++I)
	{
		const FVector2f O(BRZEG + float(I % 4) * BOK, float(I / 4) * BOK), C = O + FVector2f(BOK * .5f, BOK * .5f); const bool bStaly = Ma("fixed", I), bZyje = Ma("live", I); const FLinearColor K = bZyje ? Bursztyn() : Hex(0x8d8575);
		P.Prostokat(O + FVector2f(1.f, 1.f), FVector2f(BOK - 2.f, BOK - 2.f), bStaly ? Hex(0x2a2726) : I == Wybrany ? Hex(0x2b2725) : Hex(0x171516)); P.Warstwa--;
		// tiles to układ po obrotach, więc rysunek cofa się o tyle, ile jeszcze brakuje do końca ruchu
		const int32 T = (*D)["tiles"][I].integer(); const float Kat = (Obrot[I] - float((*D)["turns"][I].num())) * UE_HALF_PI;
		P.Warstwa++; for (int32 Q = 0; Q < 4; ++Q) if (T & (1 << Q)) { const float A = Kat + (float(Q) - 1.f) * UE_HALF_PI; P.Linia({ C, C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (BOK * .5f - 1.f) }, K, 11.f, false); P.Warstwa--; }
		P.Warstwa++; P.Kolo(C, 10.f, K); P.Warstwa -= 3;
	}
	P.Warstwa += 4; for (int32 I = 0; I <= 4; ++I) { const float V = float(I) * BOK; P.Linia({ FVector2f(BRZEG, V), FVector2f(B, V) }, Hex(0x4a4541), 1.6f, false); P.Linia({ FVector2f(BRZEG + V, 0.f), FVector2f(BRZEG + V, BOK * 4.f) }, Hex(0x4a4541), 1.6f, false); }
	if (Wybrany >= 0 && bKlawisze) { const FVector2f O(BRZEG + float(Wybrany % 4) * BOK, float(Wybrany / 4) * BOK); P.Linia({ O, O + FVector2f(BOK, 0.f), O + FVector2f(BOK, BOK), O + FVector2f(0.f, BOK), O }, Bursztyn(), 3.f, false); }
	return P.Warstwa;
}

/* ---------- zamek bez klucza ---------- */
void SDzZamek::Construct(const FArguments& A) { Styl = A._Styl; Dane = A._Dane; OnZab = A._OnZab; SetCursor(EMouseCursor::Hand); }
int32 SDzZamek::Pod(const FGeometry& G, const FVector2D& Ekran) const
{
	const FVector2D P = FVector2D(G.AbsoluteToLocal(Ekran)) / double(U); if (P.Y < 126.) return -1;
	const int32 I = int32(FMath::FloorToInt((P.X - 55.) / 46.)); return I >= 0 && I < 5 ? I : -1;
}
FReply SDzZamek::OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Z)
{
	if (Z.GetEffectingButton() != EKeys::LeftMouseButton) return FReply::Handled();
	bKlawisze = false; const int32 I = Pod(G, FVector2D(Z.GetScreenSpacePosition())); if (I >= 0 && OnZab) OnZab(I); return FReply::Handled();
}
FReply SDzZamek::OnMouseMove(const FGeometry& G, const FPointerEvent& Z) { bKlawisze = false; Wybrany = Pod(G, FVector2D(Z.GetScreenSpacePosition())); return FReply::Unhandled(); }
void SDzZamek::OnMouseLeave(const FPointerEvent& Z) { SLeafWidget::OnMouseLeave(Z); if (!bKlawisze) Wybrany = -1; }
bool SDzZamek::Klawisz(const FKey& Kl)
{
	if (Kl == EKeys::Enter || Kl == EKeys::SpaceBar) { if (Wybrany >= 0 && OnZab) OnZab(Wybrany); return true; }
	if (Kl != EKeys::Left && Kl != EKeys::Right) return false;
	Wybrany = Wybrany < 0 ? 0 : FMath::Clamp(Wybrany + (Kl == EKeys::Left ? -1 : 1), 0, 4); bKlawisze = true; return true;
}
void SDzZamek::Tick(const FGeometry& G, const double Teraz, const float Dt)
{
	const dz::Json* D = Dane(); if (!D) return;
	const bool bPatrzy = (*D)["peek"].truthy(); if (bPatrzy && (*D)["need"].isArray()) Zapadki = (*D)["need"];
	Podglad = FMath::FInterpConstantTo(Podglad, bPatrzy ? 1.f : 0.f, Dt, 4.5f); for (int32 I = 0; I < 5; ++I) Ciecie[I] = FMath::FInterpTo(Ciecie[I], float((*D)["cut"][I].num()), Dt, 14.f);
}
int32 SDzZamek::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const
{
	const dz::Json* D = Dane(); if (!D) return Warstwa;
	using namespace DzBarwa; FDzPisak P(*Styl, G, Lista, Warstwa + 1, false, 1.f); const auto V = [](float X, float Y) { return FVector2f(X * U, Y * U); }; const auto X = [](int32 I) { return 78.f + float(I) * 46.f; }; constexpr float KROK = 11.f, Y0 = 150.f;
	// Obudowa i zapadki
	P.Prostokat(V(36.f, 12.f), V(246.f, 116.f), Hex(0x3a332a)); P.Linia({ V(36.f, 12.f), V(282.f, 12.f), V(282.f, 128.f), V(36.f, 128.f), V(36.f, 12.f) }, Kosc(), 3.f, false);
	if (Podglad > 0.f) for (int32 I = 0; I < 5 && Zapadki.isArray(); ++I)
	{
		const float Dl = 22.f + float(Zapadki[I].num()) * KROK; TArray<FVector2f> S; for (int32 K = 0; K <= 10; ++K) S.Add(V(X(I) + (K % 2 ? 9.f : -9.f), 18.f + float(K) * 2.4f));
		P.Linia(S, Kosc(Podglad), 2.4f, false); const FLinearColor Z = Hex(0xc99a3c, Podglad); P.Prostokat(V(X(I) - 13.f, 42.f), V(26.f, Dl), Z);
		// Czubek zapadki: trójkąt z coraz krótszych pasków
		for (int32 K = 0; K < 9; ++K) { const float Sz = 13.f * (1.f - float(K) / 9.f); P.Prostokat(V(X(I) - Sz, 42.f + Dl + float(K)), V(Sz * 2.f, 1.05f), Z); P.Warstwa--; }
		P.Warstwa++;
	}
	if (Podglad < 1.f)
	{
		const float A = 1.f - Podglad; P.Prostokat(V(42.f, 18.f), V(234.f, 104.f), Hex(0x171516, A)); P.Linia({ V(42.f, 18.f), V(276.f, 18.f), V(276.f, 122.f), V(42.f, 122.f), V(42.f, 18.f) }, Hex(0x4a4541, A), 2.4f, false);
		P.Kolo(V(159.f, 62.f), 13.f * U, FLinearColor(0.f, 0.f, 0.f, A)); P.Prostokat(V(154.f, 66.f), V(10.f, 32.f), FLinearColor(0.f, 0.f, 0.f, A));
	}
	// Klucz: pióro z wąskich pasków, bo wysokość ząbków zmienia się w poziomie
	const bool bKoniec = (*D)["solved"].truthy(); const FLinearColor Metal = bKoniec ? Zielen() : Hex(0x8d959b); TArray<FVector2f> Gora; Gora.Add(V(36.f, 222.f)); Gora.Add(V(36.f, 188.f)); Gora.Add(V(52.f, 188.f));
	for (int32 I = 0; I < 5; ++I) { const float Y = Y0 + Ciecie[I] * KROK; Gora.Add(V(X(I) - 15.f, Y + 7.f)); Gora.Add(V(X(I) - 7.f, Y)); Gora.Add(V(X(I) + 7.f, Y)); Gora.Add(V(X(I) + 15.f, Y + 7.f)); Gora.Add(V(X(I) + 15.f, I < 4 ? FMath::Max(Y + 7.f, Y0 + 24.f + Ciecie[I] * 4.f) : 200.f)); }
	Gora.Add(V(288.f, 210.f)); Gora.Add(V(288.f, 222.f));
	const auto Wys = [&](float Px) { for (int32 I = 2; I < Gora.Num(); ++I) if (Px <= Gora[I].X && Gora[I].X > Gora[I - 1].X + .01f) return FMath::Lerp(Gora[I - 1].Y, Gora[I].Y, FMath::Clamp((Px - Gora[I - 1].X) / (Gora[I].X - Gora[I - 1].X), 0.f, 1.f)); return 222.f * U; };
	for (float Px = 36.f * U; Px < 288.f * U; Px += 3.f) { const float Y = Wys(Px + 1.5f); P.Prostokat(FVector2f(Px, Y), FVector2f(3.4f, 222.f * U - Y), Metal); P.Warstwa--; }
	P.Warstwa++; Gora.Add(Gora[0]); P.Linia(Gora, Kosc(), 3.f, false); P.Kolo(V(24.f, 208.f), 20.f * U, Kosc()); P.Kolo(V(24.f, 208.f), 18.6f * U, Metal); P.Kolo(V(24.f, 208.f), 8.f * U, Czern());
	for (int32 I = 0; I < 5; ++I)
	{
		if (Wybrany == I && Podglad < .5f) P.Obraz(V(X(I) - 21.f, 132.f), V(42.f, 98.f), Styl->ObrysMaly(), FLinearColor(1.f, 1.f, 1.f, bKlawisze ? 1.f : .45f));
		const bool bOk = (*D)["ok"][I].truthy(); const int32 Ile = (*D)["cut"][I].integer(); const std::string& St = (*D)["state"][I].str();
		if (bOk) P.Obraz(V(X(I) - 9.f, 200.f), V(18.f, 18.f), Styl->Obraz(TEXT("i_ptaszek")), Hex(0x0d3a1c)); else if (Ile > 0 || !St.empty()) P.Tekst(V(X(I), 209.f), St == "high" ? FString::Printf(TEXT("%d +"), Ile) : FString::FromInt(Ile), 32.f, St == "low" ? Hex(0x7a1712) : Czern(), EDzKroj::Gruby, false);
	}
	return P.Warstwa;
}

/* ---------- wskaźnik klawiatury i pasek ---------- */
int32 SDzWskaznik::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const
{
	const TSharedPtr<SWidget> C = Cel ? Cel() : nullptr; if (!C.IsValid()) return Warstwa;
	const FGeometry& P = C->GetPaintSpaceGeometry(); const FVector2D Od(G.AbsoluteToLocal(FVector2D(P.LocalToAbsolute(FVector2D(-5., -5.))))), Do(G.AbsoluteToLocal(FVector2D(P.LocalToAbsolute(FVector2D(P.GetLocalSize()) + FVector2D(5., 5.)))));
	const FVector2f A(float(Od.X), float(Od.Y)), B(float(Do.X), float(Do.Y)); if (B.X - A.X < 12.f) return Warstwa;
	const FLinearColor K = DzBarwa::Bursztyn(); TArray<FVector2f> L = { A, FVector2f(B.X, A.Y), B, FVector2f(A.X, B.Y), A };
	FSlateDrawElement::MakeLines(Lista, Warstwa + 1, G.ToPaintGeometry(), MoveTemp(L), ESlateDrawEffect::None, K, true, 3.f); return Warstwa + 1;
}
int32 SDzPasek::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Obszar, FSlateWindowElementList& Lista, int32 Warstwa, const FWidgetStyle& W, bool bWlaczony) const
{
	const FVector2D L(G.GetLocalSize()); const float V = FMath::Clamp(Ile ? Ile() : 0.f, 0.f, 1.f);
	FDzPisak P(*Styl, G, Lista, Warstwa + 1, false, 1.f); P.Prostokat(FVector2f(0.f, 0.f), FVector2f(float(L.X), float(L.Y)), DzBarwa::Hex(0x4a4541, .9f)); if (V > 0.f) P.Prostokat(FVector2f(0.f, 0.f), FVector2f(float(L.X) * V, float(L.Y)), V >= 1.f ? DzBarwa::Zielen() : DzBarwa::Bursztyn());
	return P.Warstwa;
}

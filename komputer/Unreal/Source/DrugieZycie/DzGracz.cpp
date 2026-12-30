#include "DzGracz.h"
#include "DzInterfejs.h"
#include "DzNarzedzie.h"
#include "DzPrzedmiot.h"
#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "Components/InputComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Widgets/SViewport.h"

namespace
{
	const char* const NAZWY_MIEJSC[] = {"Menu", "Warsztat", "Targ", "Lombard", "Zaplecze", "Kartoteka", "Stol"};
	double Skala(const FVector2D& Okno) { return FMath::Clamp(Okno.Y / 1080.0, .4, 4.0); }
	double Plynnie(double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * T * (T * (T * 6 - 15) + 10); }
	double Zblizaj(double Dt, double Szybkosc) { return 1 - FMath::Exp(-Dt * Szybkosc); }
	bool Powierzchniowe(const std::string& N) { return N == "wash" || N == "strip" || N == "rust" || N == "paint"; }
	// Brakujące miejsce nie zatrzymuje gry: kamera staje przed stołem
	const dz::Json& ZnajdzMiejsce(const dz::Json& Miejsca, EDzMiejsce M)
	{
		static const dz::Json Nic; const FString N = UTF8_TO_TCHAR(NAZWY_MIEJSC[static_cast<int32>(M)]);
		for (const auto& P : Miejsca.members()) if (DzAscii(DzS(P.first)).Equals(N, ESearchCase::IgnoreCase)) return P.second;
		return Nic;
	}
}

/* ---------- oko ---------- */
ADzOko::ADzOko()
{
	PrimaryActorTick.bCanEverTick = false; // porusza nim ADzGracz, zaraz po obliczeniu stołu
	bUseControllerRotationPitch = bUseControllerRotationYaw = bUseControllerRotationRoll = false;
	Kamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Kamera")); RootComponent = Kamera;
	Kamera->bUsePawnControlRotation = false; Kamera->bConstrainAspectRatio = false;
	Jakosc(true);
}

void ADzOko::Jakosc(bool bPelnaNowa)
{
	bPelna = bPelnaNowa; if (!Kamera) return; FPostProcessSettings& P = Kamera->PostProcessSettings; Kamera->PostProcessBlendWeight = 1.f;
	// Ekspozycja sama się dostraja w wąskim zakresie, więc noc zostaje nocą, a stół nie ginie w ciemności
	P.bOverride_AutoExposureMethod = true; P.AutoExposureMethod = AEM_Histogram;
	P.bOverride_AutoExposureMinBrightness = true; P.AutoExposureMinBrightness = -1.f;
	P.bOverride_AutoExposureMaxBrightness = true; P.AutoExposureMaxBrightness = 5.f;
	P.bOverride_AutoExposureBias = true; P.AutoExposureBias = -.35f;
	P.bOverride_AutoExposureSpeedUp = true; P.AutoExposureSpeedUp = 2.5f;
	P.bOverride_AutoExposureSpeedDown = true; P.AutoExposureSpeedDown = 1.5f;
	P.bOverride_VignetteIntensity = true; P.VignetteIntensity = .5f;
	P.bOverride_BloomIntensity = true; P.BloomIntensity = .5f;
	P.bOverride_MotionBlurAmount = true; P.MotionBlurAmount = 0.f;
	P.bOverride_FilmGrainIntensity = true; P.FilmGrainIntensity = bPelna ? .16f : 0.f;
	P.bOverride_SceneFringeIntensity = true; P.SceneFringeIntensity = bPelna ? .15f : 0.f;
	P.bOverride_DepthOfFieldFstop = true; P.DepthOfFieldFstop = 4.f;
	P.bOverride_DepthOfFieldSensorWidth = true; P.DepthOfFieldSensorWidth = 24.576f;
	P.bOverride_DepthOfFieldFocalDistance = true; P.DepthOfFieldFocalDistance = bPelna ? static_cast<float>(Ostrosc) : 0.f; // 0 wyłącza głębię
}

double ADzOko::Pochylenie() const { return Pochyl; }

ADzOko::FUjecie ADzOko::Miejsce(EDzMiejsce M, const UDzGra& Gra) const
{
	const dz::Json& J = ZnajdzMiejsce(Gra.Swiat["miejsca"], M); const FVector Stol = Gra.PunktStolu();
	FUjecie U; U.Poz = J["pos"].isArray() ? DzToUE(DzVec(J["pos"])) : Stol + FVector(0, 75, 48);
	const FVector Na = J["cel"].isArray() ? DzToUE(DzVec(J["cel"])) : Stol;
	FVector Kier = (Na - U.Poz).GetSafeNormal(); if (Kier.IsNearlyZero()) Kier = FVector(0, -1, 0);
	U.Obrot = FRotationMatrix::MakeFromXZ(Kier, FVector::UpVector).ToQuat();
	U.Fov = FMath::Clamp(J["fov"].num(50), 10.0, 110.0);
	if (M != EDzMiejsce::Stol) { U.Ostrosc = FVector::Dist(Na, U.Poz); return U; }

	// Przy stole kamera zostaje na swojej osi, a odległość wynika z wielkości rzeczy, miejsca między paskami interfejsu i przybliżenia
	const FVector2D Okno = Gra.RozmiarOkna(); const double S = Skala(Okno), Gora = 90 * S, Dol = 220 * S;
	const double TanV = FMath::Tan(FMath::DegreesToRadians(U.Fov / 2)) / FMath::Max(Okno.X / Okno.Y, 16.0 / 9.0);
	const double Pole = FMath::Min(Okno.X - 40 * S, FMath::Max(200 * S, Okno.Y - Gora - Dol));
	const double Dal = PromienRzeczy * .95 / FMath::Sin(FMath::Atan(TanV * Pole / Okno.Y)) / FMath::Max(.2, Zoom);
	const double NaPiksel = 2 * Dal * TanV / Okno.Y;
	U.Poz = Srodek - Kier * Dal - U.Obrot.GetUpVector() * ((Dol - Gora) / 2 * NaPiksel) - U.Obrot.GetRightVector() * (Pan.X * NaPiksel) + U.Obrot.GetUpVector() * (Pan.Y * NaPiksel);
	U.Ostrosc = Dal; return U;
}

void ADzOko::Ustaw(EDzMiejsce Nowe, bool bOdRazu)
{
	Cel = Nowe; Od = Biezace; T = bOdRazu ? 1 : 0; if (bOdRazu) bPierwszy = true;
	Czas = Nowe == EDzMiejsce::Stol ? 1.1 : 1.6; Wyzeruj();
}

void ADzOko::Wyzeruj() { Uz = 1; Pan = CelPan = FVector2D::ZeroVector; }
void ADzOko::Przybliz(float Kroki) { Uz = FMath::Clamp(Uz * FMath::Pow(1.13, static_cast<double>(Kroki)), .7, 4.0); }
void ADzOko::Przesun(const FVector2D& Piksele) { CelPan += Piksele; CelPan.X = FMath::Clamp(CelPan.X, -900.0, 900.0); CelPan.Y = FMath::Clamp(CelPan.Y, -600.0, 600.0); }

// Przy mechanizmie kamera podjeżdża bliżej: najpierw do całości, potem do części, którą się naprawia
void ADzOko::Kadruj(float Dt, const UDzGra& Gra)
{
	const FVector Stol = Gra.PunktStolu(); FVector Na = Stol; double Fz = 1; const dz::ItemDef* D = Gra.DefNaStole();
	if (IsValid(Gra.Przedmiot)) PromienRzeczy = FMath::Max(2.0, static_cast<double>(Gra.Przedmiot->PromienCm()));
	if (D && Gra.Stol && !Gra.bSkonczone && Gra.Stol->stage() == "repair" && IsValid(Gra.Przedmiot))
	{
		for (const dz::Task& Z : Gra.Stol->tasks())
		{
			FVector P; float R = 0;
			if (!Z.main || !Gra.Przedmiot->SrodekCzesci(DzS(Z.id), P, R)) continue;
			Na = P; Fz = FMath::Clamp(.46 * PromienRzeczy / FMath::Max(.3, static_cast<double>(R)), 1.1, 2.8); break;
		}
		if (Fz <= 1 && D->mechO) { Na = Gra.ZPrzedmiotu(*D->mechO); Fz = FMath::Clamp(.94 * PromienRzeczy / FMath::Max(.5, D->mechR * DZ_CM), 1.0, 2.2); }
	}
	const double K = Zblizaj(Dt, 6);
	Zoom += (Fz * Uz - Zoom) * K; Srodek += (Na - Srodek) * K; Pan += (CelPan - Pan) * Zblizaj(Dt, 14);
}

void ADzOko::Takt(float Dt, const UDzGra& Gra)
{
	if (bPierwszy || Cel != EDzMiejsce::Stol) { Srodek = Gra.PunktStolu(); Zoom = 1; }
	{
		const FQuat Q = Miejsce(EDzMiejsce::Stol, Gra).Obrot; const FVector F = Q.GetForwardVector();
		Pochyl = FMath::Atan2(-F.Z, FVector2D(F.X, F.Y).Size());
	}
	if (Cel == EDzMiejsce::Stol) Kadruj(Dt, Gra);
	const FUjecie C = Miejsce(Cel, Gra); Chwila += Dt;
	if (bPierwszy) { bPierwszy = false; T = 1; Biezace = Od = C; }
	else if (T < 1)
	{
		T = FMath::Min(1.0, T + Dt / Czas); const double S = Plynnie(T);
		Biezace.Poz = FMath::Lerp(Od.Poz, C.Poz, S); Biezace.Obrot = FQuat::Slerp(Od.Obrot, C.Obrot, S); Biezace.Fov = FMath::Lerp(Od.Fov, C.Fov, S); Biezace.Ostrosc = FMath::Lerp(Od.Ostrosc, C.Ostrosc, S);
	}
	else Biezace = C;
	// Oddech: poza stołem kadr nie stoi zupełnie nieruchomo
	const double Oddech = Cel == EDzMiejsce::Stol ? 1 - Plynnie(T) : 1;
	const FVector Ruch = Biezace.Obrot.RotateVector(FVector(0, FMath::Sin(Chwila * .43) * .35, FMath::Sin(Chwila * .71) * .25)) * Oddech;
	SetActorLocationAndRotation(Biezace.Poz + Ruch, Biezace.Obrot);
	Kamera->SetFieldOfView(static_cast<float>(Biezace.Fov));
	Ostrosc = Biezace.Ostrosc;
	Kamera->PostProcessSettings.DepthOfFieldFocalDistance = bPelna ? static_cast<float>(FMath::Max(5.0, Ostrosc)) : 0.f;
	Kamera->PostProcessSettings.DepthOfFieldFstop = Cel == EDzMiejsce::Stol ? static_cast<float>(8 * FMath::Max(1.0, Zoom)) : 4.f; // przy zbliżeniu cały mechanizm ma być czytelny
}

/* ---------- gracz: początek i koniec ---------- */
ADzGracz::ADzGracz()
{
	bShowMouseCursor = true; DefaultMouseCursor = EMouseCursor::Default;
	bEnableClickEvents = false; bEnableMouseOverEvents = false;
}

UDzGra* ADzGracz::Gra() const { const UGameInstance* G = GetGameInstance(); return G ? G->GetSubsystem<UDzGra>() : nullptr; }
ADzOko* ADzGracz::Oko() const { return Cast<ADzOko>(GetPawn()); }

void ADzGracz::BeginPlay()
{
	Super::BeginPlay();
	UDzGra* G = Gra(); UWorld* W = GetWorld(); if (!G || !W) return;
	FInputModeGameAndUI M; M.SetHideCursorDuringCapture(false); M.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); SetInputMode(M);
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Narzedzie = W->SpawnActor<ADzNarzedzie>(ADzNarzedzie::StaticClass(), FTransform::Identity, P);
	if (Narzedzie) Narzedzie->Schowaj(true);
	G->Zamelduj(this);
	if (UGameViewportClient* V = W->GetGameViewport())
	{
		Interfejs = DzUtworzInterfejs(G);
		V->AddViewportWidgetContent(Interfejs.ToSharedRef(), 10);
	}
}

void ADzGracz::EndPlay(const EEndPlayReason::Type Powod)
{
	if (Interfejs.IsValid())
	{
		if (UWorld* W = GetWorld()) if (UGameViewportClient* V = W->GetGameViewport()) V->RemoveViewportWidgetContent(Interfejs.ToSharedRef());
		Interfejs.Reset();
	}
	if (UDzGra* G = Gra()) G->Zamelduj(nullptr);
	Super::EndPlay(Powod);
}

void ADzGracz::SetupInputComponent()
{
	Super::SetupInputComponent(); if (!InputComponent) return;
	UInputComponent* I = InputComponent;
	I->BindKey(EKeys::LeftMouseButton, IE_Pressed, this, &ADzGracz::LewyDol); I->BindKey(EKeys::LeftMouseButton, IE_Released, this, &ADzGracz::LewyGora);
	I->BindKey(EKeys::RightMouseButton, IE_Pressed, this, &ADzGracz::PrawyDol); I->BindKey(EKeys::RightMouseButton, IE_Released, this, &ADzGracz::PrawyGora);
	I->BindKey(EKeys::MiddleMouseButton, IE_Pressed, this, &ADzGracz::SrodkowyDol); I->BindKey(EKeys::MiddleMouseButton, IE_Released, this, &ADzGracz::SrodkowyGora);
	I->BindKey(EKeys::MouseScrollUp, IE_Pressed, this, &ADzGracz::KoloGora); I->BindKey(EKeys::MouseScrollDown, IE_Pressed, this, &ADzGracz::KoloDol);
	I->BindKey(EKeys::SpaceBar, IE_Pressed, this, &ADzGracz::Odloz); I->BindKey(EKeys::H, IE_Pressed, this, &ADzGracz::Pokaz); I->BindKey(EKeys::T, IE_Pressed, this, &ADzGracz::Proba);
	I->BindKey(EKeys::Tab, IE_Pressed, this, &ADzGracz::Schemat); I->BindKey(EKeys::Escape, IE_Pressed, this, &ADzGracz::Menu);
	I->BindKey(EKeys::One, IE_Pressed, this, &ADzGracz::Cyfra<0>); I->BindKey(EKeys::Two, IE_Pressed, this, &ADzGracz::Cyfra<1>); I->BindKey(EKeys::Three, IE_Pressed, this, &ADzGracz::Cyfra<2>);
	I->BindKey(EKeys::Four, IE_Pressed, this, &ADzGracz::Cyfra<3>); I->BindKey(EKeys::Five, IE_Pressed, this, &ADzGracz::Cyfra<4>); I->BindKey(EKeys::Six, IE_Pressed, this, &ADzGracz::Cyfra<5>);
	I->BindKey(EKeys::Seven, IE_Pressed, this, &ADzGracz::Cyfra<6>); I->BindKey(EKeys::Eight, IE_Pressed, this, &ADzGracz::Cyfra<7>); I->BindKey(EKeys::Nine, IE_Pressed, this, &ADzGracz::Cyfra<8>);
	I->BindKey(EKeys::Zero, IE_Pressed, this, &ADzGracz::Cyfra<9>);
}

bool ADzGracz::PrzyStole() const { const UDzGra* G = Gra(); return G && G->Stol && G->Miejsce() == EDzMiejsce::Stol && !G->bMenu; }

/* ---------- kursor i trafianie ---------- */
// Położenie liczymy od kursora systemu, bo kontroler nie dostaje ruchów, gdy mysz trzyma interfejs
FVector2D ADzGracz::Mysz() const
{
	if (FSlateApplication::IsInitialized())
	{
		const TSharedPtr<SViewport> V = FSlateApplication::Get().GetGameViewport(); int32 X = 0, Y = 0; GetViewportSize(X, Y);
		if (V.IsValid() && X > 0 && Y > 0)
		{
			const FGeometry& Geo = V->GetTickSpaceGeometry(); const FVector2D Rozmiar = Geo.GetLocalSize();
			if (Rozmiar.X > 1 && Rozmiar.Y > 1) { const FVector2D L = Geo.AbsoluteToLocal(FSlateApplication::Get().GetCursorPos()); return FVector2D(L.X / Rozmiar.X * X, L.Y / Rozmiar.Y * Y); }
		}
	}
	float MX = 0, MY = 0; return GetMousePosition(MX, MY) ? FVector2D(MX, MY) : Ostatnia;
}

bool ADzGracz::Pod(const FVector2D& P, FHitResult& H, FString& Id) const
{
	const UDzGra* G = Gra(); UWorld* W = GetWorld(); FVector A, K; Id.Empty();
	if (!G || !W || !IsValid(G->Przedmiot) || !DeprojectScreenPositionToWorld(static_cast<float>(P.X), static_cast<float>(P.Y), A, K)) return false;
	FCollisionQueryParams Q(FName(TEXT("DzPod")), true, this); if (Narzedzie) Q.AddIgnoredActor(Narzedzie.Get());
	for (int32 I = 0; I < 12; ++I) // pomijamy to, czego nie widać, i to, co nie należy do przedmiotu
	{
		if (!W->LineTraceSingleByChannel(H, A, A + K * 3000, ECC_Visibility, Q)) return false;
		if (H.GetActor() == G->Przedmiot && G->Przedmiot->CzescPod(H, Id) && G->Stol && G->Stol->part(DzS(Id)).visible) return true;
		Id.Empty(); if (H.GetActor() != G->Przedmiot) return false; // blat albo ściana zasłania resztę
		UPrimitiveComponent* C = H.GetComponent(); if (!C) return false; Q.AddIgnoredComponent(C);
	}
	return false;
}

// Mocowania są małe, więc wystarczy trafić w pobliże. Zadania po drugiej stronie rzeczy się nie liczą
FString ADzGracz::NajblizszeZadanie(const FVector2D& P, bool bMocowania, double Zasieg) const
{
	const UDzGra* G = Gra(); const ADzOko* O = Oko(); FString Wynik; if (!G || !G->Stol || !O || !IsValid(G->Przedmiot)) return Wynik;
	double Najlepsze = Zasieg * Skala(G->RozmiarOkna()); const FVector Poczatek = G->ZPrzedmiotu(dz::Vec3());
	for (const dz::Task& Z : G->Stol->tasks())
	{
		const bool bMoc = Z.kind == "fix" || Z.kind == "unfix"; if (bMocowania != bMoc || (!bMoc && Z.kind != "pull")) continue;
		FVector S; float R = 0; FVector2D E; const FString Id = DzS(Z.id); if (!G->Przedmiot->SrodekCzesci(Id, S, R) || !G->NaEkran(S, E)) continue;
		if (dz::length(Z.dir) > .01 && FVector::DotProduct(G->ZPrzedmiotu(Z.dir) - Poczatek, O->Kamera->GetForwardVector()) > -.5) continue; // 10 cm = długość 1
		const double D = FVector2D::Distance(E, P); if (D < Najlepsze) { Najlepsze = D; Wynik = Id; }
	}
	return Wynik;
}

/* ---------- mysz ---------- */
void ADzGracz::LewyDol()
{
	UDzGra* G = Gra(); if (!PrzyStole() || G->bSkonczone) return;
	const FVector2D P = Mysz(); Ostatnia = Start = P; Droga = Wysilek = 0; Cel.Empty(); Ped = FVector2D::ZeroVector;
	if (!G->Niesione.IsEmpty()) { Upusc(); return; }
	dz::Bench& S = *G->Stol;
	if (S.station()) { Ruch = ERuch::Stanowisko; S.stationInput("press", 1); return; }
	if (S.panel()) return; // układanka na panelu interfejsu
	if (dz::Gesture* Ge = S.gesture()) { Ruch = ERuch::Gest; Ge->down(dz::Vec2{P.X, P.Y}); return; }

	FHitResult H; FString Id; const bool bJest = Pod(P, H, Id);
	if (S.stage() == "parts")
	{
		if (bJest && !S.held().empty() && Powierzchniowe(S.tool())) { Ruch = ERuch::Maluje; Cel = Id; Maluj(P, P, .016f); return; }
	}
	else
	{
		FString Z = NajblizszeZadanie(P, true, 46);
		if (Z.IsEmpty() && bJest) for (const dz::Task& T : S.tasks()) if (T.kind == "pull" && DzS(T.id) == Id) Z = Id;
		if (Z.IsEmpty()) Z = NajblizszeZadanie(P, false, 56);
		if (!Z.IsEmpty()) { Ruch = ERuch::Pracuje; Cel = Z; S.clickPart(DzS(Z)); return; }
	}
	Ruch = ERuch::Klik; Cel = Id; // kliknięcie liczy się przy puszczeniu, bo przeciągnięcie po pustym obraca rzecz
}

void ADzGracz::LewyGora()
{
	UDzGra* G = Gra(); const ERuch Byl = Ruch; const FString Na = Cel; Pusc();
	if (Byl != ERuch::Klik || !PrzyStole() || G->bSkonczone || Droga > 10 * Skala(G->RozmiarOkna())) return;
	G->Stol->clickPart(DzS(Na)); // puste: kliknięcie w blat, odkłada kawałek
}

// Koniec bieżącej czynności lewego przycisku
void ADzGracz::Pusc()
{
	UDzGra* G = Gra(); const ERuch Byl = Ruch; Ruch = ERuch::Nic; Cel.Empty(); Wysilek = 0; if (!G || !G->Stol) return;
	if (Byl == ERuch::Gest) { if (dz::Gesture* Ge = G->Stol->gesture()) Ge->up(); }
	if (Byl == ERuch::Stanowisko) G->Stol->stationInput("press", 0);
}

void ADzGracz::PrawyDol()
{
	if (!PrzyStole()) return; UDzGra* G = Gra(); Ostatnia = Mysz();
	if (!G->Niesione.IsEmpty()) { G->Niesione.Empty(); G->Odswiez(); return; }
	if (dz::Gesture* Ge = G->Stol->gesture()) if (Ge->cancel()) { Ruch = ERuch::Nic; return; }
	bObraca = true; Ped = FVector2D::ZeroVector;
}
void ADzGracz::PrawyGora() { bObraca = false; }
void ADzGracz::SrodkowyDol() { if (PrzyStole()) { bPrzesuwa = true; Ostatnia = Mysz(); } }
void ADzGracz::SrodkowyGora() { bPrzesuwa = false; }
void ADzGracz::KoloGora() { if (PrzyStole()) if (ADzOko* O = Oko()) O->Przybliz(1); }
void ADzGracz::KoloDol() { if (PrzyStole()) if (ADzOko* O = Oko()) O->Przybliz(-1); }

// Przeciągnięcie jest dzielone na krótkie odcinki, żeby szybki ruch nie zostawiał przerw
void ADzGracz::Maluj(const FVector2D& Od, const FVector2D& Do, float Dt)
{
	UDzGra* G = Gra(); if (!G || !G->Stol || !IsValid(G->Przedmiot)) return;
	const double S = Skala(G->RozmiarOkna()); const int32 N = FMath::Clamp(FMath::CeilToInt32(FVector2D::Distance(Od, Do) / (16 * S)), 1, 10);
	static const FVector2D Obok[] = {FVector2D(0, 0), FVector2D(13, 0), FVector2D(-13, 0), FVector2D(0, 13), FVector2D(0, -13)};
	bTrafia = false;
	for (int32 I = 1; I <= N && G->Stol; ++I)
	{
		const FVector2D P = FMath::Lerp(Od, Do, static_cast<double>(I) / N); FHitResult H; FString Id; bool bJest = false;
		for (const FVector2D& O : Obok) if ((bJest = Pod(P + O * S, H, Id)) == true) break;
		dz::Vec3 W, Norm; if (!bJest || !G->Przedmiot->PunktNaCzesci(H, W, Norm)) continue;
		bTrafia = true; PunktNarzedzia = H.ImpactPoint; NormalnaNarzedzia = H.ImpactNormal;
		G->Stol->brush(DzS(Id), W, Norm, Dt / N, 1);
	}
}

/* ---------- część z tacki ---------- */
void ADzGracz::Upusc()
{
	UDzGra* G = Gra(); if (!G || !G->Stol) return; const FString Klucz = G->Niesione; G->Niesione.Empty(); G->Odswiez();
	if (Klucz.IsEmpty()) return; const FVector2D P = Mysz(); const double S = Skala(G->RozmiarOkna());
	std::string Id; for (const dz::TrayItem& T : G->Stol->tray()) if (T.key == DzS(Klucz)) Id = T.id;
	// Szukamy miejsca, które czeka na część, w pobliżu kursora; zła część w dobrym miejscu to też próba
	std::string Na; double Najlepsze = 110 * S;
	for (const dz::Task& Z : G->Stol->tasks())
	{
		if (Z.kind != "put" && Z.kind != "lay") continue; FVector W; float R = 0; FVector2D E;
		if (!G->Przedmiot->SrodekCzesci(DzS(Z.id), W, R) || !G->NaEkran(W, E)) continue;
		const double D = FVector2D::Distance(E, P) - (Z.id == Id ? 25 * S : 0); if (D < Najlepsze) { Najlepsze = D; Na = Z.id; }
	}
	if (!Na.empty()) G->Stol->dropTray(DzS(Klucz), Na);
}

/* ---------- klawisze ---------- */
void ADzGracz::Odloz() { UDzGra* G = Gra(); if (!PrzyStole() || G->bSkonczone) return; Pusc(); if (!G->Niesione.IsEmpty()) { G->Niesione.Empty(); G->Odswiez(); } else G->Stol->putDown(); }
void ADzGracz::Pokaz() { if (PrzyStole() && !Gra()->bSkonczone) { Gra()->Stol->showHelp(); Gra()->Odswiez(); } }
void ADzGracz::Proba() { if (PrzyStole() && !Gra()->bSkonczone) { Pusc(); Gra()->Stol->startTrial(); Gra()->Odswiez(); } }
void ADzGracz::Schemat() { if (PrzyStole() && !Gra()->bSkonczone) { Gra()->bSchemat = !Gra()->bSchemat; Gra()->Dzwiek(TEXT("tap")); Gra()->Odswiez(); } }

void ADzGracz::Menu()
{
	UDzGra* G = Gra(); if (!G || G->Miejsce() == EDzMiejsce::Menu) return;
	if (PrzyStole())
	{
		if (!G->Niesione.IsEmpty()) { G->Niesione.Empty(); G->Odswiez(); return; }
		if (dz::Gesture* Ge = G->Stol->gesture()) if (Ge->cancel()) { Ruch = ERuch::Nic; return; }
		if (G->bSchemat) { G->bSchemat = false; G->Odswiez(); return; }
	}
	Pusc(); bObraca = bPrzesuwa = false; G->bMenu = !G->bMenu; G->Dzwiek(TEXT("tap")); G->Odswiez();
}

void ADzGracz::WybierzNr(int32 N)
{
	if (!PrzyStole() || Gra()->bSkonczone) return; dz::Bench& S = *Gra()->Stol; const std::vector<std::string> L = S.tools();
	if (N >= static_cast<int32>(L.size())) return; Pusc();
	const std::string& T = L[static_cast<size_t>(N)]; S.setTool(S.tool() == T ? std::string() : T); Gra()->Dzwiek(TEXT("pick")); Gra()->Odswiez();
}

/* ---------- praca ---------- */
void ADzGracz::PoczatekPracy()
{
	Ruch = ERuch::Nic; bObraca = bPrzesuwa = false; KluczKoloru.Empty(); Ped = FVector2D::ZeroVector; UDzGra* G = Gra(); if (!G || !G->Stol) return;
	const dz::Vec2 V = G->Stol->wantedView(); G->Stol->viewRequested(); CelObrotu = FVector2D(V.x, V.y);
	Obrot = CelObrotu + FVector2D(.9, .2); G->UstawObrotStolu(Obrot); // rzecz obraca się na powitanie
}

void ADzGracz::KoniecPracy()
{
	Ruch = ERuch::Nic; Cel.Empty(); bObraca = bPrzesuwa = bTrafia = false;
	if (IsValid(Narzedzie)) { Narzedzie->Wybierz(FString()); Narzedzie->Schowaj(true); } NarzedzieId.Empty();
}

void ADzGracz::Czastki(const FString& Rodzaj, const FVector& Gdzie, int32 Ile) { if (IsValid(Narzedzie)) Narzedzie->Czastki(Rodzaj, Gdzie, Ile); }

void ADzGracz::TaktStolu(float Dt)
{
	UDzGra* G = Gra(); ADzOko* O = Oko(); const FVector2D P = Mysz(), D = P - Ostatnia; Ostatnia = P;
	const double S = Skala(G->RozmiarOkna()), Bieg = D.Size() / S / FMath::Max(.004, static_cast<double>(Dt)); // px na sekundę przy 1080
	// Puszczenie przycisku nad interfejsem nie zawsze do nas dociera
	if (Ruch != ERuch::Nic && !IsInputKeyDown(EKeys::LeftMouseButton)) LewyGora();
	if (bObraca && !IsInputKeyDown(EKeys::RightMouseButton)) bObraca = false;
	if (bPrzesuwa && !IsInputKeyDown(EKeys::MiddleMouseButton)) bPrzesuwa = false;
	if (Ruch != ERuch::Nic) Droga += D.Size();

	bool bKreci = bObraca || (Ruch == ERuch::Klik && Cel.IsEmpty() && Droga > 10 * S) || (G->bSkonczone && IsInputKeyDown(EKeys::LeftMouseButton));
	if (bPrzesuwa && O) O->Przesun(D);
	if (!G->bSkonczone)
	{
		dz::Bench& B = *G->Stol;
		switch (Ruch)
		{
		case ERuch::Stanowisko: if (!D.IsNearlyZero()) { B.stationInput("dx", D.X); B.stationInput("dy", D.Y); } break;
		case ERuch::Gest: if (dz::Gesture* Ge = B.gesture()) { if (!D.IsNearlyZero()) Ge->move(dz::Vec2{P.X, P.Y}); } else Ruch = ERuch::Nic; break;
		case ERuch::Maluje: if (B.held().empty()) Pusc(); else Maluj(P - D, P, Dt); break;
		case ERuch::Pracuje:
			// Samo trzymanie wystarcza, a kręcenie myszą przyspiesza
			Wysilek += (FMath::Clamp(Bieg / 900, 0.0, 1.0) - Wysilek) * Zblizaj(Dt, 10);
			if (B.workOn(DzS(Cel), Dt, Wysilek))
			{
				const FString Nastepne = NajblizszeZadanie(P, true, 46); // kursor już stoi na kolejnej śrubie
				if (!Nastepne.IsEmpty() && Nastepne != Cel) { Cel = Nastepne; B.clickPart(DzS(Cel)); } else Ruch = ERuch::Nic;
			}
			break;
		default: break;
		}
	}
	if (!G->Stol) return;

	// Obrót z bezwładnością: Ped to prędkość kątowa, która po puszczeniu gaśnie
	const double Zoom = O ? FMath::Sqrt(FMath::Max(.3, O->Zblizenie())) : 1;
	if (bKreci)
	{
		const FVector2D R(D.X * .0062 / S / Zoom, D.Y * .0056 / S / Zoom); CelObrotu += R;
		if (Dt > 0) Ped += (R / Dt - Ped) * Zblizaj(Dt, 18);
	}
	else { CelObrotu += Ped * Dt; Ped *= FMath::Exp(-Dt * 4.5); if (Ped.Size() < .01) Ped = FVector2D::ZeroVector; }
	if (CelObrotu.Y > 1.4 || CelObrotu.Y < -1.4) { CelObrotu.Y = FMath::Clamp(CelObrotu.Y, -1.4, 1.4); Ped.Y = 0; }
	if (G->Stol->viewRequested() && !bKreci)
	{
		// Najkrótszą drogą: ten sam kąt w najbliższym obrocie
		const dz::Vec2 V = G->Stol->wantedView(); Ped = FVector2D::ZeroVector;
		CelObrotu = FVector2D(Obrot.X + FMath::UnwindRadians(V.x - Obrot.X), V.y);
	}
	Obrot += (CelObrotu - Obrot) * Zblizaj(Dt, bKreci ? 24 : 8); G->UstawObrotStolu(Obrot);
}

void ADzGracz::TaktNarzedzia(float Dt)
{
	UDzGra* G = Gra(); if (!IsValid(Narzedzie)) return; const ADzOko* O = Oko();
	const bool bStol = PrzyStole() && !G->bSkonczone && !G->Stol->panel() && !G->Stol->station();
	Narzedzie->Schowaj(!bStol || !O || O->WDrodze()); if (!bStol) return;
	const std::string& T = G->Stol->tool(); if (DzS(T) != NarzedzieId) { NarzedzieId = DzS(T); Narzedzie->Wybierz(NarzedzieId); }

	// Kolor trzymanego kawałka: Bench zapisuje go w rzeczy, tu trafia do materiałów i do mgły z pistoletu
	const dz::Json& R = G->Rzecz(); const std::string& W = G->Stol->held();
	if (T == "paint" && !W.empty())
	{
		const dz::Json& K = R["colors"][W].isNumber() ? R["colors"][W] : R["brush"]; const FString Klucz = FString::Printf(TEXT("%s:%d"), *DzS(W), K.integer(-1));
		if (K.isNumber() && Klucz != KluczKoloru)
		{
			KluczKoloru = Klucz; if (IsValid(G->Przedmiot)) G->Przedmiot->UstawKolor(K.integer());
			const std::string& Hex = G->Dane.gra["COLORS"][K.integer()]["hex"].str(); if (!Hex.empty()) Narzedzie->KolorFarby(FLinearColor(FColor::FromHex(DzS(Hex))));
		}
	}
	if (NarzedzieId.IsEmpty() || bObraca) return;
	if (Ruch != ERuch::Maluje)
	{
		// Nad rzeczą narzędzie idzie za kursorem; przy pracy trzyma się wkręta
		FHitResult H; FString Id; bTrafia = Pod(Mysz(), H, Id); if (bTrafia) { PunktNarzedzia = H.ImpactPoint; NormalnaNarzedzia = H.ImpactNormal; }
		FVector C; float Promien = 0;
		if (Ruch == ERuch::Pracuje && IsValid(G->Przedmiot) && G->Przedmiot->SrodekCzesci(Cel, C, Promien))
		{
			PunktNarzedzia = C; bTrafia = true;
			for (const dz::Task& Z : G->Stol->tasks()) if (DzS(Z.id) == Cel && dz::length(Z.dir) > .01) NormalnaNarzedzia = (G->ZPrzedmiotu(Z.dir) - G->ZPrzedmiotu(dz::Vec3())).GetSafeNormal();
		}
	}
	if (bTrafia) Narzedzie->Prowadz(PunktNarzedzia, NormalnaNarzedzia, Ruch == ERuch::Maluje || Ruch == ERuch::Pracuje || Ruch == ERuch::Gest, Dt);
}

void ADzGracz::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt); UDzGra* G = Gra(); if (!G) return; Dt = FMath::Clamp(Dt, .0001f, .05f);
	if (!Oko())
	{
		// Mapa bez punktu startu albo z innym trybem gry: robimy sobie oko sami
		FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (ADzOko* Nowe = GetWorld()->SpawnActor<ADzOko>(ADzOko::StaticClass(), FTransform::Identity, P)) { Possess(Nowe); Nowe->Ustaw(G->Miejsce(), true); G->ZastosujUstawienia(); }
	}
	// Klawisze mają działać także po kliknięciu przycisku interfejsu
	if (FSlateApplication::IsInitialized() && FSlateApplication::Get().IsActive() && FSlateApplication::Get().GetPressedMouseButtons().Num() == 0)
	{
		const TSharedPtr<SViewport> V = FSlateApplication::Get().GetGameViewport();
		if (V.IsValid() && !V->HasAnyUserFocus().IsSet()) FSlateApplication::Get().SetAllUserFocusToGameViewport();
	}
	if (PrzyStole()) TaktStolu(Dt); else { Pusc(); bObraca = bPrzesuwa = false; }
	G->Takt(Dt);
	if (ADzOko* O = Oko()) O->Takt(Dt, *G);
	TaktNarzedzia(Dt);
}

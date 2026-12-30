#include "DzNarzedzie.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DzGra.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr int32 RODZAJE = int32(EDzCzastka::Ile);
	// Rozmiar i odległości w cm, prędkości w cm/s. Pule są małe, a najdrobniejsze cząstki to kostki po 12 trójkątów: liczy się słaba karta
	struct FWzor { const TCHAR* Nazwa; int32 Ile; bool bKostka, bSwieci, bMgla; FLinearColor Kolor; float Rozmiar, Zycie, Wzdluz, Wszerz, Wgore, Spadek, Rosnie; };
	const FWzor WZORY[RODZAJE] = {
		{TEXT("Iskry"), 40, true, true, false, FLinearColor(1.f, .55f, .18f), .10f, .34f, 55.f, 75.f, 20.f, 420.f, 0.f},
		{TEXT("Pyl"), 24, true, false, false, FLinearColor(.16f, .13f, .10f), .14f, .55f, 14.f, 14.f, 4.f, 70.f, 0.f},
		{TEXT("Krople"), 20, false, false, false, FLinearColor(.32f, .40f, .44f), .22f, .42f, 22.f, 20.f, 8.f, 420.f, 0.f},
		{TEXT("Mgla"), 18, false, false, true, FLinearColor(.3f, .3f, .3f), .9f, .28f, -10.f, 6.f, 0.f, 0.f, 1.6f},
		{TEXT("Dym"), 8, false, false, true, FLinearColor(.10f, .10f, .11f), 1.1f, 1.3f, 2.f, 2.f, 9.f, -4.f, 2.4f},
		{TEXT("Para"), 8, false, false, true, FLinearColor(.72f, .76f, .80f), 1.3f, 1.1f, 4.f, 3.f, 13.f, -6.f, 2.8f},
		{TEXT("Platki"), 24, true, false, false, FLinearColor(.24f, .07f, .025f), .22f, .55f, 18.f, 22.f, 12.f, 420.f, 0.f},
		{TEXT("Blaski"), 8, false, true, false, FLinearColor(1.f, .86f, .62f), .26f, .38f, 0.f, 0.f, 0.f, 0.f, 0.f},
	};

	int32 KtoraCzastka(const FString& R)
	{
		static const TCHAR* const Nazwy[RODZAJE] = {TEXT("spark"), TEXT("dust"), TEXT("water"), TEXT("paint"), TEXT("smoke"), TEXT("steam"), TEXT("rust"), TEXT("glint")};
		for (int32 I = 0; I < RODZAJE; ++I) if (R.Equals(Nazwy[I], ESearchCase::IgnoreCase)) return I;
		return INDEX_NONE;
	}

	enum class ERuchReki : uint8 { Drgania, Obrot, Kolko, Dysza, Mlotek, Pilnik };
	ERuchReki RuchReki(const FString& Id)
	{
		if (Id == TEXT("screw") || Id == TEXT("wrench") || Id == TEXT("crank")) return ERuchReki::Obrot;
		if (Id == TEXT("wash")) return ERuchReki::Kolko;
		if (Id == TEXT("strip") || Id == TEXT("paint") || Id == TEXT("air")) return ERuchReki::Dysza;
		if (Id == TEXT("hammer")) return ERuchReki::Mlotek;
		if (Id == TEXT("file")) return ERuchReki::Pilnik;
		return ERuchReki::Drgania;
	}
	// Dokąd zbliża się wartość w czasie Dt przy szybkości K na sekundę
	double Ku(double K, double Dt) { return 1. - FMath::Exp(-K * Dt); }
	// Prawie zerowa skala; funkcja, bo stałe silnika mogą jeszcze nie istnieć przy starcie programu
	FTransform Niewidoczna(const FVector& Gdzie) { return FTransform(FQuat::Identity, Gdzie, FVector(1e-4)); }
}

ADzNarzedzie::ADzNarzedzie()
{
	PrimaryActorTick.bCanEverTick = true;
	Korzen = CreateDefaultSubobject<USceneComponent>(TEXT("Korzen")); SetRootComponent(Korzen);
	Dlon = CreateDefaultSubobject<USceneComponent>(TEXT("Dlon")); Dlon->SetupAttachment(Korzen);
	Model = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Model")); Model->SetupAttachment(Dlon);
	Korzen->SetMobility(EComponentMobility::Movable); Dlon->SetMobility(EComponentMobility::Movable); Model->SetMobility(EComponentMobility::Movable);
	Model->SetCollisionEnabled(ECollisionEnabled::NoCollision); Model->SetVisibility(false);

	// Odwołania z konstruktora wciągają zasoby silnika do paczki
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Kula(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Kostka(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Zwykly(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	Pule.SetNum(RODZAJE);
	for (int32 I = 0; I < RODZAJE; ++I)
	{
		UInstancedStaticMeshComponent* S = CreateDefaultSubobject<UInstancedStaticMeshComponent>(WZORY[I].Nazwa); S->SetupAttachment(Korzen);
		S->SetMobility(EComponentMobility::Movable);
		S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true); // układ egzemplarzy = świat
		S->SetCollisionEnabled(ECollisionEnabled::NoCollision); S->SetCastShadow(false); S->SetCanEverAffectNavigation(false); S->SetVisibility(false);
		if (WZORY[I].bKostka ? Kostka.Succeeded() : Kula.Succeeded()) S->SetStaticMesh(WZORY[I].bKostka ? Kostka.Object : Kula.Object);
		if (Zwykly.Succeeded()) S->SetMaterial(0, Zwykly.Object);
		Pule[I].Siatki = S;
	}
}

void ADzNarzedzie::BeginPlay()
{
	Super::BeginPlay();
	Los.Initialize(int32(FPlatformTime::Cycles()));
	const auto Material = [](const TCHAR* S) { return LoadObject<UMaterialInterface>(nullptr, S, nullptr, LOAD_NoWarn | LOAD_Quiet); };
	// M_Czastka: przezroczysty, parametry Kolor, Krycie i Moc. Materiał musi mieć włączone „Used with Instanced Static Meshes”
	UMaterialInterface* Swiecacy = Material(TEXT("/Game/Materialy/M_Swiecacy.M_Swiecacy")); UMaterialInterface* Mglisty = Material(TEXT("/Game/Materialy/M_Czastka.M_Czastka"));
	for (int32 I = 0; I < Pule.Num() && I < RODZAJE; ++I)
	{
		FDzPula& P = Pule[I]; const FWzor& W = WZORY[I]; if (!P.Siatki) continue;
		UMaterialInterface* M = Mglisty ? Mglisty : W.bSwieci && Swiecacy ? Swiecacy : P.Siatki->GetMaterial(0);
		if (M)
		{
			P.Mat = UMaterialInstanceDynamic::Create(M, this); P.Siatki->SetMaterial(0, P.Mat);
			P.Mat->SetVectorParameterValue(TEXT("Kolor"), W.Kolor); P.Mat->SetVectorParameterValue(TEXT("Color"), W.Kolor);
			P.Mat->SetScalarParameterValue(TEXT("Krycie"), W.bMgla ? .16f : 1.f); P.Mat->SetScalarParameterValue(TEXT("Moc"), W.bSwieci ? 12.f : 0.f);
		}
		P.Drobiny.SetNum(W.Ile); P.Uklady.Init(Niewidoczna(FVector::ZeroVector), W.Ile);
		P.Siatki->SetWorldTransform(FTransform::Identity);
		P.Siatki->ClearInstances(); P.Siatki->AddInstances(P.Uklady, false, false);
		P.Skala = W.bMgla && !Mglisty ? .2f : 1.f;                // bez przezroczystego materiału chmura kul wyglądałaby jak groch
	}
}

void ADzNarzedzie::EndPlay(const EEndPlayReason::Type Powod)
{
	for (FDzPula& P : Pule) { if (IsValid(P.Siatki)) P.Siatki->ClearInstances(); P.Drobiny.Reset(); P.Uklady.Reset(); P.Zywe = 0; }
	Super::EndPlay(Powod);
}

void ADzNarzedzie::Wybierz(const FString& Id)
{
	if (Id == Id_) return;
	Id_ = Id; Praca = 0.f; Kat = 0.f;
	UStaticMesh* M = nullptr;
	if (!Id.IsEmpty() && Id != TEXT("bath"))                      // wanna stoi na stole, nie w dłoni
	{
		const FString N = TEXT("SM_narzedzie_") + DzAscii(Id);
		M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Swiat/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) UE_LOG(LogDz, Warning, TEXT("Brak siatki narzędzia %s"), *N);
	}
	Model->SetStaticMesh(M); Model->SetVisibility(M != nullptr && !bSchowane_);
}

void ADzNarzedzie::Schowaj(bool bSchowane)
{
	if (bSchowane == bSchowane_) return;
	bSchowane_ = bSchowane; Model->SetVisibility(!bSchowane_ && Model->GetStaticMesh() != nullptr);
	if (bSchowane_) bUstawione = false;
}

void ADzNarzedzie::KolorFarby(FLinearColor Kolor)
{
	const int32 I = int32(EDzCzastka::Mgla);
	if (Pule.IsValidIndex(I) && Pule[I].Mat) { Pule[I].Mat->SetVectorParameterValue(TEXT("Kolor"), Kolor); Pule[I].Mat->SetVectorParameterValue(TEXT("Color"), Kolor); }
}

void ADzNarzedzie::Ustaw(const FVector& Punkt, const FVector& Os, float Szybkosc, float Dt)
{
	if (!bUstawione) { Gdzie_ = Punkt; Os_ = Os; bUstawione = true; }
	Gdzie_ = FMath::Lerp(Gdzie_, Punkt, Ku(Szybkosc, Dt));
	Os_ = FMath::Lerp(Os_, Os, Ku(Szybkosc * .7, Dt)).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
}

void ADzNarzedzie::Prowadz(const FVector& Punkt, const FVector& Normalna, bool bPracuje, float Dt)
{
	OdProwadzenia = 0.f; Normalna_ = Normalna.GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector);
	Praca += ((bPracuje ? 1.f : 0.f) - Praca) * float(Ku(14., Dt));

	const APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	FVector Oko = Punkt + Normalna_ * 60.; FRotator Patrzy = (-Normalna_).Rotation(); if (PC) PC->GetPlayerViewPoint(Oko, Patrzy);
	const FRotationMatrix Kam(Patrzy); const FVector Prawo = Kam.GetUnitAxis(EAxis::Y), Gora = Kam.GetUnitAxis(EAxis::Z), DoOka = (Oko - Punkt).GetSafeNormal();

	const ERuchReki R = RuchReki(Id_); FVector Os, Cel = Punkt + Normalna_ * .05;
	const double F = Zegar;
	switch (R)
	{
	case ERuchReki::Obrot: Os = Normalna_; Kat += Praca * Dt * 9.f; break;
	case ERuchReki::Dysza: Os = (Prawo * .62 - Gora * .5 + DoOka * .72 + Normalna_ * .5).GetSafeNormal(); Cel = Punkt + Os * 7.; break;
	case ERuchReki::Mlotek: Os = (Normalna_ + Prawo * .15).GetSafeNormal(); Cel += Os * (1.2 + Praca * 4. * FMath::Abs(FMath::Cos(F * 11.))); break;
	default: Os = (Normalna_ * .55 + Prawo * .18 - Gora * .1 + DoOka * .62).GetSafeNormal(); break;
	}
	const FVector Bok = FVector::CrossProduct(Normalna_, Prawo).GetSafeNormal(UE_SMALL_NUMBER, Gora);
	if (R == ERuchReki::Kolko) Cel += (Prawo * FMath::Cos(F * 19.) + Bok * FMath::Sin(F * 19.)) * .5 * Praca;
	else if (R == ERuchReki::Pilnik) Cel += Prawo * FMath::Sin(F * 16.) * 1.6 * Praca;
	else if (R != ERuchReki::Mlotek) Cel += (Prawo * FMath::Sin(F * 71.) + Bok * FMath::Cos(F * 83.)) * .05 * Praca;
	Ustaw(Cel, Os, FMath::Lerp(18.f, 60.f, Praca), Dt);
}

void ADzNarzedzie::Tick(float Dt)
{
	Super::Tick(Dt);
	Zegar = FMath::Fmod(Zegar + Dt, 1000.f); OdProwadzenia += Dt;
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (PC && Model->GetStaticMesh() && !bSchowane_)
	{
		FVector Oko; FRotator Patrzy; PC->GetPlayerViewPoint(Oko, Patrzy);
		const FRotationMatrix Kam(Patrzy); const FVector Przod = Kam.GetUnitAxis(EAxis::X), Prawo = Kam.GetUnitAxis(EAxis::Y), Gora = Kam.GetUnitAxis(EAxis::Z);
		if (OdProwadzenia > .06f)
		{
			// Spoczynek w prawym dolnym rogu, lekki oddech
			Praca = 0.f; const FVector P = Oko + Przod * 52. + Prawo * 21. - Gora * (15. + .15 * FMath::Sin(Zegar * 1.7f));
			Ustaw(P, (Prawo * .35 + Gora - Przod * .25).GetSafeNormal(), 12.f, Dt);
		}
		const FQuat Q = FRotationMatrix::MakeFromZX(Os_, Prawo).ToQuat() * FQuat(FVector::UpVector, Kat);
		Dlon->SetWorldLocationAndRotation(Gdzie_, Q);
	}
	for (int32 I = 0; I < Pule.Num() && I < RODZAJE; ++I) Rusz(Pule[I], EDzCzastka(I), Dt);
}

void ADzNarzedzie::Czastki(const FString& Rodzaj, const FVector& Gdzie, int32 Ile)
{
	const int32 I = KtoraCzastka(Rodzaj);
	if (!Pule.IsValidIndex(I) || Pule[I].Drobiny.Num() == 0) return;
	FDzPula& P = Pule[I]; const FWzor& W = WZORY[I];
	const FVector N = OdProwadzenia < .2f ? Normalna_ : FVector::UpVector;
	for (int32 K = 0; K < FMath::Clamp(Ile, 1, 8); ++K)
	{
		FDzDrobina& D = P.Drobiny[P.Nastepna]; P.Nastepna = (P.Nastepna + 1) % P.Drobiny.Num();
		const auto Od = [this](float A, float B) { return Los.FRandRange(A, B); };
		D.P = Gdzie + N * .3 + Los.VRand() * (W.bMgla ? 1. : .25);
		if (W.bMgla && W.Wzdluz < 0) D.P += N * 2.5;                  // farba leci od dyszy do powierzchni
		D.V = N * W.Wzdluz * Od(.4f, 1.2f) + Los.VRand() * W.Wszerz * Od(.3f, 1.f) + FVector::UpVector * W.Wgore * Od(.5f, 1.f);
		D.Pelne = D.Zycie = W.Zycie * Od(.6f, 1.2f); D.Rozmiar = W.Rozmiar * P.Skala * Od(.6f, 1.4f);
		D.Obrot = FRotator(Od(0.f, 360.f), Od(0.f, 360.f), Od(0.f, 360.f)); D.Wir = FRotator(Od(-500.f, 500.f), Od(-500.f, 500.f), Od(-500.f, 500.f));
		++P.Zywe;
	}
}

void ADzNarzedzie::Rusz(FDzPula& P, EDzCzastka Rodzaj, float Dt)
{
	if (P.Zywe <= 0 || !IsValid(P.Siatki) || P.Drobiny.Num() != P.Uklady.Num()) return;
	const FWzor& W = WZORY[int32(Rodzaj)]; int32 Zywe = 0; FVector Kotwica = FVector::ZeroVector;
	for (const FDzDrobina& D : P.Drobiny) if (D.Zycie > 0.f) { Kotwica = D.P; break; }
	for (int32 I = 0; I < P.Drobiny.Num(); ++I)
	{
		FDzDrobina& D = P.Drobiny[I];
		// Martwe chowają się przy żywej, żeby obrys całości był mały
		if (D.Zycie <= 0.f || (D.Zycie -= Dt) <= 0.f) { P.Uklady[I] = Niewidoczna(Kotwica); continue; }
		++Zywe;
		D.V.Z -= W.Spadek * Dt; if (W.bMgla || Rodzaj == EDzCzastka::Pyl) D.V *= FMath::Exp(-3.f * Dt);
		D.P += D.V * Dt; D.Obrot += D.Wir * Dt;
		const float T = D.Zycie / D.Pelne, S = D.Rozmiar * FMath::Min(1.f, T * 2.2f) * (1.f + W.Rosnie * (1.f - T)) / 100.f; // bryły silnika mają 100 cm
		FQuat Q = D.Obrot.Quaternion(); FVector Skala(S);
		if (Rodzaj == EDzCzastka::Iskra) { Q = FRotationMatrix::MakeFromX(D.V.GetSafeNormal(UE_SMALL_NUMBER, FVector::ForwardVector)).ToQuat(); Skala = FVector(S * FMath::Clamp(D.V.Size() * .08, 1., 9.), S, S); }
		else if (Rodzaj == EDzCzastka::Platek) Skala = FVector(S * 1.4, S, S * .18);
		else if (Rodzaj == EDzCzastka::Blask) Skala = FVector(S * FMath::Sin(UE_PI * T));
		P.Uklady[I] = FTransform(Q, D.P, Skala);
	}
	P.Zywe = Zywe;
	P.Siatki->SetVisibility(Zywe > 0);
	P.Siatki->BatchUpdateInstancesTransforms(0, P.Uklady, true, true, true);
}

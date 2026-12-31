#include "DzMiniatury.h"
#include "Components/RectLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DzGra.h"
#include "DzPrzedmiot.h"
#include "Engine/GameInstance.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "Math/Float16Color.h"
#include "Scalability.h"
#include "Stats/Stats.h"
#include "TextureResource.h"

namespace
{
	constexpr int32 BOK = 192, KLISZA = BOK * 2;                 // zdjęcie dwa razy większe: zmniejszenie wygładza krawędzie
	constexpr int32 LIMIT = 140;                                 // 140 * 144 KB = 20 MB
	constexpr int32 KLATKI = 4;                                  // czas na wczytanie tekstur i materiałów
	constexpr int32 PRZERWA = 6;                                 // klatki oddechu po zdjęciu, dla słabej karty
	constexpr double SWIEZA = 90.;                               // tyle sekund od ostatniego pytania obraz jest bezpieczny
	const FVector MIEJSCE(0., 0., -60000.);                      // pod lombardem
	constexpr double POLKAT = 13.;                               // połowa kąta widzenia, jak w wersji na telefon

	// Zaokrąglone światła, głębokie cienie
	float Ton(float X) { X = FMath::Max(0.f, X); return FMath::Clamp(X * (2.51f * X + .03f) / (X * (2.43f * X + .59f) + .14f), 0.f, 1.f); }
}

ADzStudio::ADzStudio()
{
	PrimaryActorTick.bCanEverTick = false;
	USceneComponent* K = CreateDefaultSubobject<USceneComponent>(TEXT("Korzen")); SetRootComponent(K);
	Aparat = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("Aparat")); Aparat->SetupAttachment(K);
	Aparat->bCaptureEveryFrame = false; Aparat->bCaptureOnMovement = false;
	Aparat->FOVAngle = float(POLKAT * 2.);
	Aparat->CaptureSource = ESceneCaptureSource::SCS_SceneColorSceneDepth; // głębia w A: pewniejsza niż krycie, które bywało wyłączone (5.1, 5.8)
	Aparat->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
	static const TCHAR* const Nazwy[] = {TEXT("Okno"), TEXT("Lampa"), TEXT("Zimne"), TEXT("Przod")};
	static const FColor Barwy[] = {FColor(255, 228, 189), FColor(255, 236, 208), FColor(190, 212, 255), FColor(255, 240, 221)};
	for (int32 I = 0; I < 4; ++I)
	{
		URectLightComponent* L = CreateDefaultSubobject<URectLightComponent>(Nazwy[I]); L->SetupAttachment(K);
		L->SetMobility(EComponentMobility::Movable); L->SetLightColor(FLinearColor(Barwy[I])); L->SetCastShadows(false); L->SetVisibility(false);
		Lampy.Add(L);
	}
}

void ADzStudio::BeginPlay()
{
	Super::BeginPlay();
	// Bez mgły i poświaty ze sceny, ze stałą ekspozycją
	Aparat->ShowFlags.SetFog(false); Aparat->ShowFlags.SetAtmosphere(false); Aparat->ShowFlags.SetMotionBlur(false);
	Aparat->PostProcessSettings.bOverride_AutoExposureMethod = true; Aparat->PostProcessSettings.AutoExposureMethod = EAutoExposureMethod::AEM_Manual;
}

void ADzStudio::Zapal(bool bSwieci)
{
	const bool bCien = Scalability::GetQualityLevels().ShadowQuality > 0;
	for (int32 I = 0; I < Lampy.Num(); ++I) if (IsValid(Lampy[I])) { Lampy[I]->SetCastShadows(bCien && I == 0); Lampy[I]->SetVisibility(bSwieci); }
}

void ADzStudio::Ustaw(const FVector& Srodek, float PromienCm)
{
	// Patrzący stoi po stronie +Y (oś z przepisu)
	const double R = FMath::Max(1.f, PromienCm), D = R / FMath::Sin(FMath::DegreesToRadians(POLKAT)) * 1.02;
	Aparat->SetWorldLocationAndRotation(Srodek + FVector(0., D, 0.), FRotationMatrix::MakeFromX(FVector(0., -1., 0.)).Rotator());
	struct FLampa { FVector Kier; double Odl, W, H, Lux; };
	static const FLampa L[] = {{FVector(-.76, .5, .42), 3.2, 1.3, 2.6, 5.5}, {FVector(-.1, .25, 1.), 3., 2.6, 1.2, 3.}, {FVector(.8, -.5, .32), 3.4, .9, 3., 5.}, {FVector(.3, 1., .1), 4., 2.4, 2.4, .7}};
	for (int32 I = 0; I < Lampy.Num() && I < int32(UE_ARRAY_COUNT(L)); ++I)
	{
		const FVector K = L[I].Kier.GetSafeNormal(); const double Metry = L[I].Odl * R / 100.;
		Lampy[I]->SetWorldLocationAndRotation(Srodek + K * L[I].Odl * R, FRotationMatrix::MakeFromX(-K).Rotator());
		Lampy[I]->SetIntensityUnits(ELightUnits::Candelas); Lampy[I]->SetIntensity(float(L[I].Lux * Metry * Metry));
		Lampy[I]->SetSourceWidth(float(L[I].W * R)); Lampy[I]->SetSourceHeight(float(L[I].H * R));
		Lampy[I]->SetAttenuationRadius(float(L[I].Odl * R * 2.5));
	}
}

bool UDzMiniatury::DoesSupportWorldType(const EWorldType::Type Rodzaj) const { return Rodzaj == EWorldType::Game || Rodzaj == EWorldType::PIE; }

TStatId UDzMiniatury::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UDzMiniatury, STATGROUP_Tickables); }

void UDzMiniatury::Deinitialize()
{
	Kolejka.Reset(); Pamiec.Reset(); Teraz.Reset(); Studio = nullptr; Model = nullptr; Klisza = nullptr;
	Super::Deinitialize();
}

UTexture* UDzMiniatury::Daj(const dz::Json& Inst, UWorld* Swiat)
{
	UDzMiniatury* M = Swiat ? Swiat->GetSubsystem<UDzMiniatury>() : nullptr;
	return M ? M->Znajdz(Inst) : nullptr;
}

FString UDzMiniatury::Klucz(const dz::Json& I)
{
	// Tylko to, co zmienia wygląd. Gwiazdki rysuje interfejs, na obraz nie wpływają
	const int32 Etap = I["at"].integer(), Ile = int32(I["stages"].size()); int32 Parts = -1;
	for (int32 K = 0; K < Ile; ++K) if (I["stages"][K].str() == "parts") { Parts = K; break; }
	const std::string S = I["type"].str() + "|" + I["seed"].dump() + "|" + I["old"].dump() + "|" + I["color"].dump() + "|" + I["colors"].dump() + "|" + (I["strip"].truthy() ? "1" : "0") + "|" + I["rust"].dump() + "|" + I["pre"].dump() + "|"
		+ (Etap <= Parts ? "0" : Etap < Ile ? "1" : "2") + "|" + I["v"].dump() + "|" + I["finish"].str() + "|" + (I["chip"].truthy() ? "1" : "0");
	return DzS(S);
}

UTexture* UDzMiniatury::Znajdz(const dz::Json& Inst)
{
	if (!Inst["type"].isString()) return nullptr;
	const FString K = Klucz(Inst); const double Chwila = FPlatformTime::Seconds();
	if (FDzMiniatura* M = Pamiec.Find(K); M && M->Obraz)
	{
		// Pytane ostatnio idzie na początek
		if (!M->bGotowa && Kolejka.Remove(K) > 0) Kolejka.Insert(K, 0);
		M->Uzyta = Chwila; return M->Obraz;
	}
	Porzadek();
	FDzMiniatura& N = Pamiec.FindOrAdd(K);
	N.Obraz = DzTekstura::Utworz(BOK, BOK, true, nullptr); N.Uzyta = Chwila; N.bGotowa = false; N.Inst = MakeShared<dz::Json>(Inst);
	Kolejka.Add(K);
	return N.Obraz;
}

void UDzMiniatury::Porzadek()
{
	while (Pamiec.Num() >= LIMIT)
	{
		FString Najstarsza; double Kiedy = FPlatformTime::Seconds() - SWIEZA;
		for (const TPair<FString, FDzMiniatura>& P : Pamiec) if (P.Value.Uzyta < Kiedy && P.Key != Teraz) { Kiedy = P.Value.Uzyta; Najstarsza = P.Key; }
		if (Najstarsza.IsEmpty()) return;                        // wszystko w użyciu: lepiej przekroczyć limit
		Kolejka.Remove(Najstarsza); Pamiec.Remove(Najstarsza);
	}
}

bool UDzMiniatury::Rozstaw(const dz::Json& Inst)
{
	UWorld* W = GetWorld(); const UGameInstance* GI = W ? W->GetGameInstance() : nullptr; const UDzGra* Gra = GI ? GI->GetSubsystem<UDzGra>() : nullptr;
	const dz::ItemDef* Def = Gra ? Gra->Dane.item(Inst["type"].str()) : nullptr;
	if (!Def) return false;
	FActorSpawnParameters S; S.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; S.ObjectFlags |= RF_Transient;
	if (!IsValid(Studio)) Studio = W->SpawnActor<ADzStudio>(ADzStudio::StaticClass(), MIEJSCE, FRotator::ZeroRotator, S);
	if (!IsValid(Model)) Model = W->SpawnActor<ADzPrzedmiot>(ADzPrzedmiot::StaticClass(), MIEJSCE, FRotator::ZeroRotator, S);
	if (!Klisza)
	{
		Klisza = NewObject<UTextureRenderTarget2D>(this);
		Klisza->RenderTargetFormat = RTF_RGBA16f; Klisza->ClearColor = FLinearColor(0.f, 0.f, 0.f, 1.f); Klisza->bAutoGenerateMips = false;
		Klisza->InitAutoFormat(KLISZA, KLISZA); Klisza->UpdateResourceImmediate(true);
	}
	if (!Studio || !Model) return false;
	Model->Naswietlenie = 1.5f;                                  // studio ma kilka luksów, nie jasność lampy
	Model->Zbuduj(*Def, Inst, false);
	Model->UstawObrot(FVector2D(Def->view.x, Def->view.y));
	Model->SetActorHiddenInGame(false);
	TInlineComponentArray<UStaticMeshComponent*> Siatki(Model);
	for (UStaticMeshComponent* K : Siatki) { K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->PrestreamTextures(5.f, true); }
	Studio->Ustaw(MIEJSCE, Model->PromienCm()); Studio->Zapal(true);
	Studio->Aparat->TextureTarget = Klisza; Studio->Aparat->ShowOnlyActors.Reset(); Studio->Aparat->ShowOnlyActors.Add(Model);
	return true;
}

void UDzMiniatury::Zdjecie(UTexture2D* Cel)
{
	Studio->Aparat->CaptureScene();
	FTextureRenderTargetResource* Zasob = Klisza->GameThread_GetRenderTargetResource();
	TArray<FFloat16Color> Surowe;
	if (!Zasob || !Zasob->ReadFloat16Pixels(Surowe) || Surowe.Num() != KLISZA * KLISZA) return;

	// Zmniejszenie z uśrednieniem; kolor na czarnym tle jest już pomnożony przez krycie
	TArray<FLinearColor> Piksele; Piksele.SetNumUninitialized(BOK * BOK); TArray<float> Jasnosci; Jasnosci.Reserve(BOK * BOK); double SumaKrycia = 0;
	const float Tlo = FMath::Min(60000.f, float((Studio->Aparat->GetComponentLocation() - MIEJSCE).Size() * 2.)); // dalej jest już tylko tło
	const auto Jasnosc = [](const FLinearColor& C) { return .2126f * C.R + .7152f * C.G + .0722f * C.B; };
	for (int32 Y = 0; Y < BOK; ++Y) for (int32 X = 0; X < BOK; ++X)
	{
		FLinearColor S(0.f, 0.f, 0.f, 0.f);
		for (int32 I = 0; I < 4; ++I)
		{
			const FFloat16Color& F = Surowe[(Y * 2 + I / 2) * KLISZA + X * 2 + I % 2]; const float R = F.R.GetFloat(), G = F.G.GetFloat(), B = F.B.GetFloat(), A = F.A.GetFloat();
			if (!FMath::IsFinite(R) || !FMath::IsFinite(G) || !FMath::IsFinite(B)) continue;
			S += FLinearColor(FMath::Max(0.f, R), FMath::Max(0.f, G), FMath::Max(0.f, B), A > 1.f && A < Tlo ? 1.f : 0.f) * .25f;
		}
		SumaKrycia += S.A; Piksele[Y * BOK + X] = S;
	}
	// Gdyby silnik nie zapisał głębi: widać to, co świeci
	const double Udzial = SumaKrycia / (BOK * BOK); const bool bBezKrycia = Udzial < .002 || Udzial > .998;
	for (FLinearColor& P : Piksele)
	{
		const float L = Jasnosc(P); if (bBezKrycia) P.A = L > 1e-5f ? 1.f : 0.f;
		P.A = FMath::Clamp(FMath::Max(P.A, FMath::Min(1.f, L * .8f)), 0.f, 1.f);   // blask neonów i szkła
		if (P.A > .004f) { const float A = P.A; P = P * (1.f / A); P.A = A; } else P = FLinearColor(0.f, 0.f, 0.f, 0.f);
		if (P.A > .5f) Jasnosci.Add(Jasnosc(P));
	}
	float Wzmocnienie = 1.f;
	if (Jasnosci.Num() > 16) { Jasnosci.Sort(); Wzmocnienie = FMath::Clamp(1.1f / FMath::Max(1e-4f, Jasnosci[Jasnosci.Num() * 96 / 100]), .3f, 3.f); }
	TArray<uint8> Bgra; Bgra.SetNumUninitialized(BOK * BOK * 4);
	for (int32 I = 0; I < Piksele.Num(); ++I)
	{
		const FLinearColor& P = Piksele[I]; const FColor C = FLinearColor(Ton(P.R * Wzmocnienie), Ton(P.G * Wzmocnienie), Ton(P.B * Wzmocnienie), P.A).ToFColor(true);
		Bgra[I * 4] = C.B; Bgra[I * 4 + 1] = C.G; Bgra[I * 4 + 2] = C.R; Bgra[I * 4 + 3] = C.A;
	}
	DzTekstura::Wyslij(Cel, Bgra);
}

void UDzMiniatury::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Teraz.IsEmpty())
	{
		if (--Czekaj > 0) return;
		if (FDzMiniatura* M = Pamiec.Find(Teraz); M && M->Obraz && IsValid(Studio) && IsValid(Model) && Klisza) { Zdjecie(M->Obraz); M->bGotowa = true; M->Inst.Reset(); }
		Teraz.Reset(); Czekaj = PRZERWA;
		if (IsValid(Model)) Model->SetActorHiddenInGame(true);
		if (IsValid(Studio)) Studio->Zapal(false);
		return;
	}
	if (Czekaj > 0) { --Czekaj; return; }
	while (Kolejka.Num() > 0)
	{
		const FString K = Kolejka[0]; Kolejka.RemoveAt(0);
		FDzMiniatura* M = Pamiec.Find(K);
		if (!M || !M->Inst.IsValid()) continue;
		const TSharedPtr<dz::Json> Inst = M->Inst;               // Rozstaw może dodać wpisy pośrednio, więc M potem nie używamy
		if (Rozstaw(*Inst)) { Teraz = K; Czekaj = KLATKI; return; }
		if (FDzMiniatura* Zla = Pamiec.Find(K)) { Zla->bGotowa = true; Zla->Inst.Reset(); }
	}
}

#include "DzPrzedmiot.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DzGra.h"
#include "Engine/GameInstance.h"
#include "Engine/HitResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "PhysicsEngine/BodySetup.h"
#include "Scalability.h"
#include "RHI.h"
#include "TextureResource.h"
#include "UObject/ConstructorHelpers.h"
#include <algorithm>

namespace
{
	// Parametry M_Przedmiot z PLAN.md
	const FName P_Maska(TEXT("Maska")), P_Wymiar(TEXT("MaskaWymiar")), P_Lo(TEXT("MaskaLo")), P_Komorka(TEXT("MaskaKomorka"));
	const FName P_Stara(TEXT("StaraFarba")), P_Nowa(TEXT("NowaFarba")), P_Podswietlenie(TEXT("Podswietlenie"));
	const FName P_Kurz(TEXT("Kurz")), P_Rdza(TEXT("Rdza")), P_Mat(TEXT("Mat")), P_Blysk(TEXT("Blysk"));
	// Nieobowiązkowe: brak parametru w materiale nic nie psuje
	const FName P_Podklad(TEXT("Podklad")), P_PodkladMetal(TEXT("PodkladMetal")), P_Wylom(TEXT("Wylom")), P_Moc(TEXT("Moc")), P_Zakres(TEXT("Zakres")), P_Napis(TEXT("Napis")), P_Naswietlenie(TEXT("Naswietlenie"));

	template <class T> T* Wczytaj(const FString& Katalog, const FString& Nazwa)
	{
		const FString Sciezka = FString::Printf(TEXT("%s/%s.%s"), *Katalog, *Nazwa, *Nazwa);
		return LoadObject<T>(nullptr, *Sciezka, nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	FLinearColor ZHex(const std::string& Hex) { return FLinearColor(FColor::FromHex(DzS(Hex))); }

	double Losowa(double A, double B, double C) { const double S = FMath::Sin(A * 127.1 + B * 311.7 + C * 74.7) * 43758.5453; return S - FMath::FloorToDouble(S); }
	double Szum(double X, double Y, double Z)
	{
		const double I = FMath::FloorToDouble(X), J = FMath::FloorToDouble(Y), K = FMath::FloorToDouble(Z);
		const auto Gladko = [](double T) { return T * T * (3. - 2. * T); };
		const double U = Gladko(X - I), V = Gladko(Y - J), W = Gladko(Z - K);
		const auto Rzad = [&](double B, double C) { return FMath::Lerp(Losowa(I, B, C), Losowa(I + 1., B, C), U); };
		return FMath::Lerp(FMath::Lerp(Rzad(J, K), Rzad(J + 1., K), V), FMath::Lerp(Rzad(J, K + 1.), Rzad(J + 1., K + 1.), V), W);
	}
	// Zacieki rdzy, ten sam wzór co w wersji na telefon
	double Zaciek(double X, double Y, double Z)
	{
		return .5 + ((Szum(X * 1.5 + Y * .5, Y * 1.5 - X * .4, Z * 1.6 + Y * .3) - .5) * .7 + (Szum(X * 4.1, Y * 4.1 + Z, Z * 4.1) - .5) * .42) * 1.25;
	}

	// Ruch tylko wtedy, gdy coś się zmieniło
	void Poloz(USceneComponent* K, const FTransform& T) { if (!K->GetRelativeTransform().Equals(T, 1e-3)) K->SetRelativeTransform(T); }

	// Płaty prawie w kwadrat
	int32 PlatyWRzedzie(const FIntVector& N) { return FMath::Clamp(FMath::CeilToInt32(FMath::Sqrt(double(N.Z) * N.Y / FMath::Max(1, N.X))), 1, FMath::Max(1, N.Z)); }

	// Pamiec(i, j, k) zwraca wskaźnik na RGBA woksela w osiach Unreala
	template <class F> void UlozAtlas(const FIntVector& N, int32 K, int32 W, int32 H, TArray<uint8>& Cel, F&& Pamiec)
	{
		Cel.SetNumZeroed(W * H * 4);
		for (int32 Z = 0; Z < N.Z; ++Z)
			for (int32 Y = 0; Y < N.Y; ++Y)
			{
				uint8* D = Cel.GetData() + ((Z / K * N.Y + Y) * W + Z % K * N.X) * 4;
				for (int32 X = 0; X < N.X; ++X, D += 4) { const uint8* S = Pamiec(X, Y, Z); D[0] = S[2]; D[1] = S[1]; D[2] = S[0]; D[3] = S[3]; }
			}
	}
}

UTexture2D* DzTekstura::Utworz(int32 W, int32 H, bool bSRGB, const uint8* Bgra)
{
	UTexture2D* T = UTexture2D::CreateTransient(W, H, PF_B8G8R8A8);
	if (!T) return nullptr;
	T->SRGB = bSRGB; T->Filter = TF_Bilinear; T->AddressX = TA_Clamp; T->AddressY = TA_Clamp; T->NeverStream = true;
	if (FTexturePlatformData* Dane = T->GetPlatformData(); Dane && Dane->Mips.Num() > 0)
	{
		FTexture2DMipMap& Mip = Dane->Mips[0];
		if (void* Cel = Mip.BulkData.Lock(LOCK_READ_WRITE))
		{
			if (Bgra) FMemory::Memcpy(Cel, Bgra, SIZE_T(W) * H * 4); else FMemory::Memzero(Cel, SIZE_T(W) * H * 4);
		}
		Mip.BulkData.Unlock();
	}
	T->UpdateResource();
	return T;
}

void DzTekstura::Wyslij(UTexture2D* Tekstura, const TArray<uint8>& Bgra)
{
	if (!Tekstura || !Tekstura->GetResource()) return;
	const int32 W = Tekstura->GetSizeX(), H = Tekstura->GetSizeY();
	if (Bgra.Num() != W * H * 4) return;
	uint8* Kopia = static_cast<uint8*>(FMemory::Malloc(Bgra.Num()));
	FMemory::Memcpy(Kopia, Bgra.GetData(), Bgra.Num());
	const FUpdateTextureRegion2D* Obszar = new FUpdateTextureRegion2D(0, 0, 0, 0, W, H);
	Tekstura->UpdateTextureRegions(0, 1, Obszar, W * 4, 4, Kopia, [](uint8* Dane, const FUpdateTextureRegion2D* Obszary) { FMemory::Free(Dane); delete Obszary; });
}

ADzPrzedmiot::ADzPrzedmiot()
{
	PrimaryActorTick.bCanEverTick = false;
	Korzen = CreateDefaultSubobject<USceneComponent>(TEXT("Korzen")); SetRootComponent(Korzen);
	Obrot = CreateDefaultSubobject<USceneComponent>(TEXT("Obrot")); Obrot->SetupAttachment(Korzen);
	Uklad = CreateDefaultSubobject<USceneComponent>(TEXT("Uklad")); Uklad->SetupAttachment(Obrot);
	Zarowka = CreateDefaultSubobject<UPointLightComponent>(TEXT("Zarowka")); Zarowka->SetupAttachment(Uklad);
	Korzen->SetMobility(EComponentMobility::Movable); Obrot->SetMobility(EComponentMobility::Movable); Uklad->SetMobility(EComponentMobility::Movable); Zarowka->SetMobility(EComponentMobility::Movable);
	Zarowka->SetCastShadows(false); Zarowka->SetVisibility(false);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Szescian(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Szescian.Succeeded()) Kostka = Szescian.Object;
}

void ADzPrzedmiot::EndPlay(const EEndPlayReason::Type Powod)
{
	Stol = nullptr; Wyczysc();
	Super::EndPlay(Powod);
}

void ADzPrzedmiot::Wyczysc()
{
	for (FDzCzesc& C : Czesci) if (IsValid(C.Siatka)) C.Siatka->DestroyComponent();
	for (FDzKawalek& K : Kawalki) if (IsValid(K.Wezel)) K.Wezel->DestroyComponent();
	for (UStaticMeshComponent* K : {Wanna.Get(), Oselka.Get(), KartkaL.Get(), KartkaP.Get()}) if (IsValid(K)) K->DestroyComponent();
	Wanna = Oselka = KartkaL = KartkaP = nullptr;
	Czesci.Reset(); Kawalki.Reset(); Def.Reset(); Swiecenie = -1.f;
	if (IsValid(Zarowka)) Zarowka->SetVisibility(false);
}

FLinearColor ADzPrzedmiot::Kolor(int32 Farba) const { return Farby.IsValidIndex(Farba) ? Farby[Farba] : Farby.Num() ? Farby[0] : FLinearColor(.2f, .2f, .2f); }

int32 ADzPrzedmiot::KolorCzesci(const FDzCzesc& C) const
{
	const dz::Json& Kolory = Stan["colors"];
	if (const dz::Json* V = Kolory.find(C.Id); V && V->isNumber()) return V->integer();
	if (Kawalki.IsValidIndex(C.Kawalek)) if (const dz::Json* V = Kolory.find(Kawalki[C.Kawalek].Id); V && V->isNumber()) return V->integer();
	return FMath::Max(0, Stan["color"].integer(0));
}

void ADzPrzedmiot::Zbuduj(const dz::ItemDef& Opis, const dz::Json& Inst, bool bZMechanizmem)
{
	// Kopie najpierw: argumenty mogą wskazywać na nasze własne pola
	TUniquePtr<dz::ItemDef> NowyOpis = MakeUnique<dz::ItemDef>(Opis); dz::Json NowyStan = Inst;
	Wyczysc(); Stol = nullptr;
	Def = MoveTemp(NowyOpis); Stan = std::move(NowyStan);

	Farby.Reset();
	const UGameInstance* GI = GetGameInstance();
	if (const UDzGra* Gra = GI ? GI->GetSubsystem<UDzGra>() : nullptr) for (const dz::Json& K : Gra->Dane.gra["COLORS"].items()) Farby.Add(ZHex(K["hex"].str()));

	bStaraWszedzie = !Stan["strip"].truthy() && !Stan["chip"].truthy();
	Promien = float(Def->radius * DZ_CM);
	Uklad->SetRelativeLocation(-DzToUE(Def->center));
	Blat = Promien * 1.02f + 1.f;
	for (const dz::PieceDef& K : Def->pieces) DodajKawalek(&K);
	if (Kawalki.Num() == 0) DodajKawalek(nullptr);
	UstawObrot(ObrotYX);
	Czesci.Reserve(int32(Def->parts.size()));
	for (const dz::PartDef& P : Def->parts) DodajCzesc(P, bZMechanizmem);

	if (const dz::Json& L = Def->def["lamp"]; L.size() >= 4)
	{
		Zarowka->SetRelativeLocation(DzToUE(DzVec(L)));
		Zarowka->SetLightColor(ZHex(L[3].str()));
		Zarowka->SetIntensityUnits(ELightUnits::Candelas);
		Zarowka->SetAttenuationRadius(Promien * 3.f); Zarowka->SetSourceRadius(1.f);
	}
	UstawCienie();
	const bool bGotowa = Stan["at"].integer() >= int32(Stan["stages"].size());
	UstawSwiecenie(bGotowa ? 1.f : 0.f);
}

void ADzPrzedmiot::DodajKawalek(const dz::PieceDef* K)
{
	USceneComponent* W = NewObject<USceneComponent>(this);
	W->SetMobility(EComponentMobility::Movable); W->SetupAttachment(Korzen); W->RegisterComponent();
	FDzKawalek& N = Kawalki.AddDefaulted_GetRef();
	N.Wezel = W; N.R = Promien; N.bKorpus = !K; N.Srodek = Def->center;
	if (K) { N.Id = K->id; N.Srodek = K->center; N.R = float(FMath::Max(.05, K->r) * DZ_CM); N.bKorpus = K->base; }
}

void ADzPrzedmiot::PrzypiszKawalek(FDzCzesc& C, int32 K)
{
	if (!Kawalki.IsValidIndex(K) || C.Kawalek == K) return;
	C.Kawalek = K; C.Siatka->AttachToComponent(Kawalki[K].Wezel, FAttachmentTransformRules::KeepRelativeTransform);
}

void ADzPrzedmiot::DodajCzesc(const dz::PartDef& P, bool bZMechanizmem)
{
	const bool bMocowanie = !P.fix.empty(); const dz::PartDef* Czego = bMocowanie ? Def->part(P.of) : nullptr;
	const bool bWnetrze = P.in || (Czego && Czego->in);
	if (bWnetrze && !P.peek && !bZMechanizmem) return;

	const FString Typ = DzAscii(DzS(Def->id)), Nazwa = DzS(P.id);
	const FString Katalog = bMocowanie ? FString(TEXT("/Game/Przedmioty/Wspolne")) : TEXT("/Game/Przedmioty/") + Typ;
	const FString Zasob = bMocowanie ? TEXT("SM_mocowanie_") + DzS(P.fix) : TEXT("SM_") + Typ + TEXT("_") + DzAscii(Nazwa);
	UStaticMesh* Mesh = Wczytaj<UStaticMesh>(Katalog, Zasob);
	if (!Mesh) { UE_LOG(LogDz, Warning, TEXT("Brak siatki %s/%s"), *Katalog, *Zasob); return; }
	if (UBodySetup* B = Mesh->GetBodySetup()) B->CollisionTraceFlag = CTF_UseComplexAsSimple;

	UStaticMeshComponent* K = NewObject<UStaticMeshComponent>(this);
	K->SetMobility(EComponentMobility::Movable);
	K->SetStaticMesh(Mesh);
	K->ComponentTags.Add(FName(*Nazwa));
	K->SetCollisionObjectType(ECC_WorldDynamic);
	K->SetCollisionResponseToAllChannels(ECR_Ignore); K->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	K->SetCollisionEnabled(P.ghost ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryOnly);
	K->SetGenerateOverlapEvents(false); K->SetCanEverAffectNavigation(false);
	// Kawałek obudowy, a wnętrze i cała reszta jadą z korpusem
	int32 Ktory = 0; for (int32 I = 0; I < Kawalki.Num(); ++I) if (Kawalki[I].bKorpus) { Ktory = I; break; }
	for (size_t I = 0; I < Def->pieces.size(); ++I)
	{
		const dz::PieceDef& Q = Def->pieces[I];
		if (std::find(Q.ids.begin(), Q.ids.end(), P.id) != Q.ids.end() || std::find(Q.fixes.begin(), Q.fixes.end(), P.id) != Q.fixes.end()) { Ktory = int32(I); break; }
	}
	K->SetupAttachment(Kawalki[Ktory].Wezel);

	dz::Xform X; X.pos = P.at - Kawalki[Ktory].Srodek; X.rot = P.q;
	if (bMocowanie)
	{
		// Siatka mocowania stoi wzdłuż osi y przepisu, czyli Z Unreala
		FTransform T(FQuat::FindBetweenVectors(FVector::UpVector, DzKierunek(P.dir)), DzToUE(X.pos), FVector(P.s)); K->SetRelativeTransform(T);
	}
	else K->SetRelativeTransform(DzToUE(X));
	K->RegisterComponent();

	FDzCzesc& C = Czesci.AddDefaulted_GetRef();
	C.Siatka = K; C.Nazwa = Nazwa; C.Id = P.id; C.bWnetrze = bWnetrze; C.bDuch = P.ghost; C.bDrobna = bMocowanie || Mesh->GetBounds().SphereRadius < (bWnetrze ? 5. : 1.5); C.Kawalek = Ktory;
	UstawMaterialy(C);
	const bool bGotowa = Stan["at"].integer() >= int32(Stan["stages"].size());
	if (P.ghost && !bGotowa) K->SetVisibility(false);
	MaskaZeStanu(C);
}

void ADzPrzedmiot::UstawMaterialy(FDzCzesc& C)
{
	const FString Typ = DzAscii(DzS(Def->id)), Baza = TEXT("/Game/Materialy");
	const dz::Json& Podmiany = Def->def["variants"][Stan["v"].integer(0)]["mats"];
	UStaticMesh* Mesh = C.Siatka->GetStaticMesh(); const TArray<FStaticMaterial>& Miejsca = Mesh->GetStaticMaterials();
	const FLinearColor Stara = Kolor(Stan["old"].integer(0)), Nowa = Kolor(KolorCzesci(C)); const bool bDrewno = Def->raw == "wood";
	for (int32 I = 0; I < Miejsca.Num(); ++I)
	{
		FString Klucz = Miejsca[I].MaterialSlotName.ToString(); Klucz.RemoveFromStart(TEXT("MI_"));
		const bool bNapis = Klucz.StartsWith(TEXT("decal"));
		UMaterialInterface* M = C.Siatka->GetMaterial(I);
		for (const auto& P : Podmiany.members())
			if (DzAscii(DzS(P.first)).Equals(DzAscii(Klucz), ESearchCase::IgnoreCase))
			{
				if (UMaterialInterface* Inny = Wczytaj<UMaterialInterface>(Baza, TEXT("MI_") + DzAscii(DzS(P.second.str())))) { M = Inny; Klucz = DzS(P.second.str()); }
				break;
			}
		// Import mógł nie przypisać materiału
		const bool bPusty = !M || M->GetPathName().StartsWith(TEXT("/Engine/"));
		if (bPusty) if (UMaterialInterface* Z = Wczytaj<UMaterialInterface>(Baza, bNapis ? FString(TEXT("M_Napis")) : TEXT("MI_") + DzAscii(Klucz))) M = Z;
		if (!M) continue;
		UMaterialInstanceDynamic* D = C.Siatka->CreateDynamicMaterialInstance(I, M);
		if (!D) continue;
		if (bNapis) { if (bPusty) if (UTexture2D* T = Wczytaj<UTexture2D>(TEXT("/Game/Tekstury"), TEXT("T_napis_") + Typ + TEXT("_") + DzAscii(Klucz))) D->SetTextureParameterValue(P_Napis, T); }
		if (Naswietlenie > 0.f) D->SetScalarParameterValue(P_Naswietlenie, Naswietlenie);
		C.Mat.Add(D); // także napisy: brud kładzie się i na nich
		if (Klucz.StartsWith(TEXT("glow")) || Klucz == TEXT("holo")) C.Swiatla.Add(D);
		D->SetVectorParameterValue(P_Stara, Stara); D->SetVectorParameterValue(P_Nowa, Nowa); D->SetVectorParameterValue(P_Podswietlenie, FLinearColor::Black);
		if (Klucz == TEXT("paint"))
		{
			C.bFarba = true;
			// Goły materiał pod farbą
			D->SetVectorParameterValue(P_Podklad, ZHex(bDrewno ? "#8d6541" : "#a9afb2")); D->SetScalarParameterValue(P_PodkladMetal, bDrewno ? 0.f : .85f);
		}
	}
}

void ADzPrzedmiot::WyslijMaske(FDzCzesc& C, const FIntVector& N, const FVector& LoCm, float KomorkaCm, const TArray<uint8>& Bgra, int32 WRzedzie, int32 W, int32 H)
{
	const bool bNowa = !C.Atlas || C.Wymiar != N || C.Atlas->GetSizeX() != W || C.Atlas->GetSizeY() != H;
	if (!bNowa) { DzTekstura::Wyslij(C.Atlas, Bgra); return; }
	C.Atlas = DzTekstura::Utworz(W, H, false, Bgra.GetData()); C.Wymiar = N;
	for (UMaterialInstanceDynamic* M : C.Mat)
	{
		if (!M) continue;
		M->SetTextureParameterValue(P_Maska, C.Atlas);
		M->SetVectorParameterValue(P_Wymiar, FLinearColor(float(N.X), float(N.Y), float(N.Z), float(WRzedzie)));
		M->SetVectorParameterValue(P_Lo, FLinearColor(float(LoCm.X), float(LoCm.Y), float(LoCm.Z), 0.f));
		M->SetScalarParameterValue(P_Komorka, KomorkaCm);
	}
}

void ADzPrzedmiot::MaskaZeStolu(FDzCzesc& C, const dz::Mask& M)
{
	const FIntVector N(M.nx, M.nz, M.ny);
	if (N.X <= 0 || N.Y <= 0 || N.Z <= 0 || M.rgba.size() < size_t(M.nx) * M.ny * M.nz * 4) return;
	const int32 K = PlatyWRzedzie(N), W = K * N.X, H = FMath::DivideAndRoundUp(N.Z, K) * N.Y;
	const uint8* Zrodlo = M.rgba.data(); const int64 NX = M.nx, NY = M.ny;
	TArray<uint8> Atlas; UlozAtlas(N, K, W, H, Atlas, [&](int32 X, int32 Y, int32 Z) { return Zrodlo + (X + NX * (Z + NY * Y)) * 4; });
	if (bStaraWszedzie && C.bFarba) for (int32 I = 0; I < Atlas.Num(); I += 4) Atlas[I] = 255;
	WyslijMaske(C, N, DzToUE(M.lo), float(M.cell * DZ_CM), Atlas, K, W, H);
}

void ADzPrzedmiot::MaskaZeStanu(FDzCzesc& C)
{
	const auto Tak = [](bool b) { return b ? uint8(255) : uint8(0); };
	int32 Etap = Stan["at"].integer(); const dz::Json& Etapy = Stan["stages"]; const int32 Ile = int32(Etapy.size());
	int32 Parts = -1; for (int32 I = 0; I < Ile; ++I) if (Etapy[I].str() == "parts") { Parts = I; break; }
	const dz::Json& Przed = Stan["pre"]; const bool bSurowa = Etap <= Parts, bPatyna = Stan["finish"].str() == "patyna", bStrip = Stan["strip"].truthy();
	uint8 Rgba[4] = {0, 0, 0, 0}; double Prog = 0; float Matowosc = 0.f;
	if (!C.bWnetrze && !C.bDuch)
	{
		Rgba[0] = Tak(bSurowa && !Przed["wash"].truthy());
		if (bPatyna) Prog = .57; else if (bSurowa && !Przed["rust"].truthy() && Stan["rust"].truthy()) Prog = Stan["rust"].str() == "bath" ? .22 : .34;
		Rgba[2] = Tak(C.bFarba && (bStaraWszedzie || (bSurowa && !Przed["strip"].truthy() && bStrip) || (bPatyna && Stan["chip"].truthy())));
		Rgba[3] = Tak(C.bFarba && bStrip && (!bSurowa || Przed["paint"].truthy()));
		Matowosc = bPatyna ? .62f : Etap < Ile ? 1.f : 0.f;
	}
	const FBox Pudlo = C.Siatka->GetStaticMesh()->GetBoundingBox(); const FVector Rozmiar = Pudlo.GetSize().ComponentMax(FVector(.1)), Lo = Pudlo.Min;
	FIntVector N(1, 1, 1); double Komorka = Rozmiar.GetMax();
	if (Prog > 0) { Komorka /= 24.; N = FIntVector(FMath::Max(1, FMath::CeilToInt32(Rozmiar.X / Komorka)), FMath::Max(1, FMath::CeilToInt32(Rozmiar.Y / Komorka)), FMath::Max(1, FMath::CeilToInt32(Rozmiar.Z / Komorka))); }
	const int32 K = PlatyWRzedzie(N), W = K * N.X, H = FMath::DivideAndRoundUp(N.Z, K) * N.Y;
	const dz::PartDef* P = Def->part(C.Id); const dz::Vec3 O = P ? P->at : dz::Vec3(); const double Ziarno = double(int64(Stan["seed"].num(1)) % 97);
	TArray<uint8> Atlas; UlozAtlas(N, K, W, H, Atlas, [&](int32 X, int32 Y, int32 Z)
	{
		if (Prog > 0)
		{
			const dz::Vec3 Q = DzFromUE(Lo + FVector(X + .5, Y + .5, Z + .5) * Komorka);
			Rgba[1] = uint8(FMath::Clamp((Zaciek(Q.x + O.x + Ziarno, Q.y + O.y, Q.z + O.z) - Prog) * 12. + .5, 0., 1.) * 255.);
		}
		return static_cast<const uint8*>(Rgba);
	});
	WyslijMaske(C, N, Lo, float(Komorka), Atlas, K, W, H);
	Zuzycie(C, 0.f, 0.f, Matowosc, 0.f);
}

void ADzPrzedmiot::Zuzycie(FDzCzesc& C, float Kurz, float Rdza, float Matowosc, float Wylom)
{
	const auto Zmiana = [](float A, float B) { return FMath::Abs(A - B) > .004f; };
	if (!Zmiana(C.Kurz, Kurz) && !Zmiana(C.Rdza, Rdza) && !Zmiana(C.Mat01, Matowosc) && !Zmiana(C.Wylom, Wylom)) return;
	C.Kurz = Kurz; C.Rdza = Rdza; C.Mat01 = Matowosc; C.Wylom = Wylom;
	// Wyrobione zęby bez osobnej siatki: przebarwienie i zadziory widoczne jako rdza i zmatowienie
	const float R = FMath::Max(Rdza, Wylom * .55f), M = FMath::Max(Matowosc, Wylom * .7f), B = (1.f - M) * (1.f - R) * (1.f - Kurz) * (C.bWnetrze ? .4f : 1.f);
	for (UMaterialInstanceDynamic* D : C.Mat)
	{
		if (!D) continue;
		D->SetScalarParameterValue(P_Kurz, Kurz); D->SetScalarParameterValue(P_Rdza, R); D->SetScalarParameterValue(P_Mat, M);
		D->SetScalarParameterValue(P_Blysk, FMath::Clamp(B, 0.f, 1.f)); D->SetScalarParameterValue(P_Wylom, Wylom);
	}
}

void ADzPrzedmiot::Podlacz(dz::Bench* NowyStol, const dz::SurfaceData*)
{
	Stol = NowyStol;
	UstawCienie();
	if (!Stol || !Def) return;
	ZnajdzBlat();
	for (FDzCzesc& C : Czesci)
	{
		const std::string Q = Stol->pieceOf(C.Id);
		if (!Q.empty()) PrzypiszKawalek(C, Kawalki.IndexOfByPredicate([&Q](const FDzKawalek& K) { return K.Id == Q; }));
		if (const dz::Mask* M = Stol->mask(C.Id)) { MaskaZeStolu(C, *M); Stol->maskSent(C.Id); }
	}
	for (FDzKawalek& K : Kawalki) if (!K.Id.empty()) { K.Stan = Stol->piece(K.Id); K.T = 1.f; }
	UstawWezly(0.f);
}

void ADzPrzedmiot::UstawCienie()
{
	const bool bNiska = Scalability::GetQualityLevels().ShadowQuality <= 0;
	for (FDzCzesc& C : Czesci) if (IsValid(C.Siatka))
	{
		const bool bCien = !C.bDuch && !(bNiska && C.bDrobna);
		if (bool(C.Siatka->CastShadow) != bCien) C.Siatka->SetCastShadow(bCien);
	}
}

void ADzPrzedmiot::ZnajdzBlat()
{
	// Siatki lombardu nie mają kolizji, więc wysokość blatu podają dane świata; bez nich zostaje odległość z promienia przedmiotu
	Blat = Promien * 1.02f + 1.f;
	const UGameInstance* GI = GetGameInstance();
	if (const UDzGra* Gra = GI ? GI->GetSubsystem<UDzGra>() : nullptr) Blat = float(Gra->BlatPodStolem(Blat));
}

FTransform ADzPrzedmiot::CelWezla(const FDzKawalek& K) const
{
	const FQuat Q = Obrot->GetRelativeRotation().Quaternion();
	if (Stol && K.Stan == dz::PieceState::Table)
	{
		FTransform T = DzToUE(Stol->tableSpot(K.Id)); T.AddToTranslation(FVector(0., 0., -Blat)); return T;
	}
	if (Stol && K.Stan == dz::PieceState::Held)
	{
		// W dłoni: bliżej oka i powiększone, żeby drobna część zajęła tyle miejsca co cały przedmiot
		FVector P(0., 6., 6.); const APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
		if (PC) { FVector Oko; FRotator Patrzy; PC->GetPlayerViewPoint(Oko, Patrzy); const FVector L = Korzen->GetComponentTransform().InverseTransformPosition(Oko); const double D = L.Size(); if (D > 30. && D < 300.) P = L / D * FMath::Min(16., D * .2); }
		const double S = FMath::Clamp(Promien * .8 / K.R, .6, 3.4);
		const dz::Bench::Station* St = Stol->station();
		if (St && St->kind == "bath") P.Z += St->c * K.R * S * 1.15;
		return FTransform(Q, P, FVector(S));
	}
	return FTransform(Q, Q.RotateVector(DzToUE(K.Srodek - Def->center)));
}

void ADzPrzedmiot::UstawWezly(float Dt)
{
	if (!Def) return;
	for (FDzKawalek& K : Kawalki)
	{
		if (!IsValid(K.Wezel) || K.bNaStanowisku) continue;
		const FTransform C = CelWezla(K);
		if (K.T >= 1.f) { Poloz(K.Wezel, C); continue; }
		K.T = FMath::Min(1.f, K.T + Dt / .55f);
		const double E = K.T < .5f ? 4. * K.T * K.T * K.T : 1. - FMath::Pow(-2. * K.T + 2., 3.) * .5;
		K.Wezel->SetRelativeTransform(FTransform(FQuat::Slerp(K.Od.GetRotation(), C.GetRotation(), E),
			FMath::Lerp(K.Od.GetTranslation(), C.GetTranslation(), E) + FVector(0., 0., 7. * FMath::Sin(E * UE_DOUBLE_PI)), FMath::Lerp(K.Od.GetScale3D(), C.GetScale3D(), E)));
	}
}

UStaticMeshComponent* ADzPrzedmiot::Rekwizyt(TObjectPtr<UStaticMeshComponent>& Pole, UStaticMesh* Mesh, const TCHAR* Material)
{
	if (IsValid(Pole) || !Mesh) return Pole;
	UStaticMeshComponent* K = NewObject<UStaticMeshComponent>(this);
	K->SetMobility(EComponentMobility::Movable); K->SetStaticMesh(Mesh); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetupAttachment(Korzen);
	if (Material) if (UMaterialInterface* M = Wczytaj<UMaterialInterface>(TEXT("/Game/Materialy"), Material)) K->SetMaterial(0, M);
	K->RegisterComponent(); Pole = K; return K;
}

void ADzPrzedmiot::Stanowisko(const dz::Bench::Station* S)
{
	const bool bWanna = S && S->kind == "bath", bOstrze = S && S->kind == "sharp", bKartka = bOstrze && S->b > 1.5;
	const auto Widac = [](UStaticMeshComponent* K, bool b) { if (IsValid(K) && K->GetVisibleFlag() != b) K->SetVisibility(b); };
	if (bWanna)
	{
		if (!Wanna) Rekwizyt(Wanna, Wczytaj<UStaticMesh>(TEXT("/Game/Swiat"), TEXT("SM_narzedzie_bath")), nullptr);
		const FDzKawalek* K = Kawalki.FindByPredicate([](const FDzKawalek& Q) { return Q.Stan == dz::PieceState::Held; });
		if (Wanna && K)
		{
			const FTransform T = CelWezla(*K); const double R = K->R * T.GetScale3D().X; const FBox B = Wanna->GetStaticMesh()->GetBoundingBox();
			const double Skala = 2.5 * R / FMath::Max(1., B.GetSize().X); FVector P = T.GetTranslation(); P.Z -= S->c * R * 1.15;
			Poloz(Wanna, FTransform(FQuat::Identity, P - B.GetCenter() * Skala, FVector(Skala)));
		}
	}
	Widac(Wanna, bWanna);
	if (bOstrze && Kostka)
	{
		Rekwizyt(Oselka, Kostka, TEXT("MI_stone")); Rekwizyt(KartkaL, Kostka, TEXT("MI_papier")); Rekwizyt(KartkaP, Kostka, TEXT("MI_papier"));
		const FDzCzesc* C = Czesci.FindByPredicate([S](const FDzCzesc& Q) { return Q.Id == S->part; });
		const auto ObrotX = [](double A) { return FTransform(DzToUE(dz::Quat::axisAngle({1, 0, 0}, A))); };
		const auto ObrotY = [](double A) { return FTransform(DzToUE(dz::Quat::axisAngle({0, 1, 0}, A))); };
		const auto ObrotZ = [](double A) { return FTransform(DzToUE(dz::Quat::axisAngle({0, 0, 1}, A))); };
		const auto Przesun = [](double X, double Y, double Z) { return FTransform(DzToUE(dz::Vec3{X, Y, Z})); };
		const double Skala = Promien / 24.; const FTransform Rozmiar(FQuat::Identity, FVector::ZeroVector, FVector(Skala));
		const FTransform Stolik = Rozmiar * ObrotX(bKartka ? -.56 : .39);
		if (Oselka) Poloz(Oselka, FTransform(FQuat::Identity, FVector(0., 0., -2.5), FVector(.17, .35, .05)) * Stolik);
		if (bKartka) for (const double Znak : {-1., 1.})
		{
			UStaticMeshComponent* K = Znak < 0 ? KartkaL : KartkaP; const double U = FMath::Clamp(S->c, 0., 1.);
			if (K) Poloz(K, FTransform(FQuat::Identity, FVector::ZeroVector, FVector(.115, .0004, .30)) * ObrotZ(-Znak * .22 * U) * Przesun(Znak * (.575 + .28 * U), 0, 0) * Stolik);
		}
		if (C && IsValid(C->Siatka) && Kawalki.IsValidIndex(C->Kawalek))
		{
			// Ostrze poziomo, krawędzią do siebie, położone na kamieniu
			const FTransform Poziomo = ObrotZ(S->rot); const FBox B = C->Siatka->GetStaticMesh()->GetBoundingBox().TransformBy(Poziomo);
			const FVector Sr = B.GetCenter(), Ro = B.GetSize(); const double F = 31. / FMath::Max(1., Ro.X);
			const FTransform Plasko = Poziomo * FTransform(FVector(-Sr.X, 0., -Sr.Z + Ro.Z * .5)) * FTransform(FQuat::Identity, FVector::ZeroVector, FVector(F)) * ObrotX(UE_DOUBLE_HALF_PI);
			const FTransform W = bKartka ? Plasko * ObrotZ(.35) * ObrotX(-UE_DOUBLE_HALF_PI - .5) * Przesun(.6, 1.42 - 3. * FMath::Clamp(S->c, 0., 1.), .5) * Stolik
				: Plasko * ObrotX(-FMath::DegreesToRadians(S->a)) * ObrotY(S->flip * UE_DOUBLE_PI) * Przesun(0, .03 + .6 * S->lift, S->c * 1.35) * Stolik;
			FDzKawalek& K = Kawalki[C->Kawalek]; K.bNaStanowisku = true;
			Poloz(K.Wezel, C->Siatka->GetRelativeTransform().Inverse() * W);
		}
	}
	if (!bOstrze) for (FDzKawalek& K : Kawalki) if (K.bNaStanowisku) { K.bNaStanowisku = false; K.Od = K.Wezel->GetRelativeTransform(); K.T = 0.f; }
	Widac(Oselka, bOstrze && !bKartka); Widac(KartkaL, bKartka); Widac(KartkaP, bKartka);
}

bool ADzPrzedmiot::StolZyje() const
{
	const UGameInstance* GI = GetGameInstance(); const UDzGra* Gra = GI ? GI->GetSubsystem<UDzGra>() : nullptr;
	return Stol && Gra && Gra->Stol.Get() == Stol;
}

void ADzPrzedmiot::Odswiez(float Dt)
{
	Czas += Dt;
	if (Stol && !StolZyje()) Stol = nullptr;
	if (!Stol || !Def) return;
	const bool bGotowa = Stan["stages"].size() > 0 && Stol->stageIndex() >= Stol->stageCount();
	for (FDzKawalek& K : Kawalki)
	{
		if (K.Id.empty()) continue;
		const dz::PieceState Nowy = Stol->piece(K.Id);
		if (Nowy != K.Stan) { K.Stan = Nowy; K.Od = K.Wezel->GetRelativeTransform(); K.T = 0.f; }
	}
	UstawWezly(Dt);
	// Kolory zmienia rdzeń (wybór farby, pierwsze pociągnięcie pistoletu)
	const UGameInstance* GI = GetGameInstance();
	if (const UDzGra* Gra = GI ? GI->GetSubsystem<UDzGra>() : nullptr) if (Gra->Rzecz()["colors"] != Stan["colors"] || Gra->Rzecz()["color"] != Stan["color"])
	{
		Stan.set("colors", Gra->Rzecz()["colors"]); Stan.set("color", Gra->Rzecz()["color"]);
		for (FDzCzesc& C : Czesci) if (C.bFarba) for (UMaterialInstanceDynamic* D : C.Mat) if (D) D->SetVectorParameterValue(P_Nowa, Kolor(KolorCzesci(C)));
	}
	const dz::Bench::Station* Postoj = Stol->station(); const std::string Ostrze = Postoj && Postoj->kind == "sharp" ? Postoj->part : std::string();
	for (FDzCzesc& C : Czesci)
	{
		if (!IsValid(C.Siatka) || !Kawalki.IsValidIndex(C.Kawalek)) continue;
		const dz::PartView V = Stol->part(C.Id);
		const bool bWidac = Ostrze.empty() ? V.visible : C.Id == Ostrze; // przy ostrzeniu leży samo ostrze
		if (C.Siatka->GetVisibleFlag() != bWidac)
		{
			C.Siatka->SetVisibility(bWidac);
			if (!C.bDuch) C.Siatka->SetCollisionEnabled(bWidac ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
		}
		if (!bWidac) continue;
		// Na swoim miejscu część podaje położenie w układzie przedmiotu, na blacie i w dłoni w układzie kawałka
		const FDzKawalek& Kaw = Kawalki[C.Kawalek]; dz::Xform X = V.x; if (Kaw.Stan == dz::PieceState::On) X.pos = X.pos - Kaw.Srodek;
		const FTransform T = DzToUE(X);
		Poloz(C.Siatka, T);
		if (const dz::Mask* M = Stol->mask(C.Id); M && M->dirty) { MaskaZeStolu(C, *M); Stol->maskSent(C.Id); }
		Zuzycie(C, float(V.dust), float(V.rust), float(V.dull), float(V.broken));

		if (V.flash != C.Blysk || V.flash)
		{
			if (V.flash != C.Blysk)
			{
				C.BlyskCzas = 0.f;
				// Podpowiedź przy pracy na powierzchni: świeci tylko to, czego jeszcze nie ruszono
				const float Zakres = V.flash == 3 && Kaw.Stan == dz::PieceState::Held && !Stol->tool().empty() ? (Stol->tool() == "paint" ? 2.f : 1.f) : 0.f;
				for (UMaterialInstanceDynamic* D : C.Mat) if (D) D->SetScalarParameterValue(P_Zakres, Zakres);
			}
			C.Blysk = V.flash; C.BlyskCzas += Dt;
			FLinearColor B = FLinearColor::Black;
			if (V.flash == 1) B = FLinearColor(1.f, .48f, .07f) * (.35f + .25f * FMath::Cos(C.BlyskCzas * 14.f));          // działa
			else if (V.flash == 2) B = FLinearColor(1.f, .04f, .02f) * (.45f + .3f * FMath::Cos(C.BlyskCzas * 14.f));      // tu stanęło
			else if (V.flash == 3) B = FLinearColor(1.f, .68f, .28f) * (.22f - .22f * FMath::Cos(C.BlyskCzas * 6.f));      // podpowiedź
			for (UMaterialInstanceDynamic* D : C.Mat) if (D) D->SetVectorParameterValue(P_Podswietlenie, B);
		}
	}
	Stanowisko(Postoj);
	UstawSwiecenie(bGotowa ? 1.f : Stol->trialRunning() ? .7f + .1f * FMath::Sin(Czas * 31.f) * FMath::Sin(Czas * 7.f) : 0.f);
}

int32 ADzPrzedmiot::Indeks(const UPrimitiveComponent* Komponent) const
{
	return Komponent ? Czesci.IndexOfByPredicate([Komponent](const FDzCzesc& C) { return C.Siatka.Get() == Komponent; }) : INDEX_NONE;
}

bool ADzPrzedmiot::CzescPod(const FHitResult& Trafienie, FString& Id) const
{
	const int32 I = Indeks(Trafienie.GetComponent());
	if (I == INDEX_NONE) return false;
	Id = Czesci[I].Nazwa; return true;
}

bool ADzPrzedmiot::PunktNaCzesci(const FHitResult& Trafienie, dz::Vec3& P, dz::Vec3& N) const
{
	const int32 I = Indeks(Trafienie.GetComponent());
	if (I == INDEX_NONE) return false;
	const FTransform& T = Czesci[I].Siatka->GetComponentTransform();
	FVector Nw = Trafienie.ImpactNormal; if (FVector::DotProduct(Nw, Trafienie.TraceEnd - Trafienie.TraceStart) > 0) Nw = -Nw; // blaszki trafione od spodu
	P = DzFromUE(T.InverseTransformPosition(Trafienie.ImpactPoint));
	N = dz::normalize(DzKierunekZUE(T.InverseTransformVectorNoScale(Nw)));
	return true;
}

void ADzPrzedmiot::UstawObrot(FVector2D YX)
{
	ObrotYX = YX;
	Obrot->SetRelativeRotation(DzToUE(dz::Quat::axisAngle({1, 0, 0}, YX.Y) * dz::Quat::axisAngle({0, 1, 0}, YX.X)));
	if (!Stol) UstawWezly(0.f);
}

void ADzPrzedmiot::UstawKolor(int32 Farba)
{
	const std::string Kawalek = Stol && StolZyje() ? Stol->held() : std::string();
	const FLinearColor K = Kolor(Farba); dz::Json& Kolory = Stan.set("colors");
	for (FDzCzesc& C : Czesci)
	{
		if (!C.bFarba || (!Kawalek.empty() && (!Kawalki.IsValidIndex(C.Kawalek) || Kawalki[C.Kawalek].Id != Kawalek))) continue;
		Kolory.set(C.Id, dz::Json(Farba));
		for (UMaterialInstanceDynamic* D : C.Mat) if (D) D->SetVectorParameterValue(P_Nowa, K);
	}
}

void ADzPrzedmiot::UstawSwiecenie(float Moc)
{
	if (FMath::Abs(Moc - Swiecenie) < .02f) return;
	Swiecenie = Moc;
	for (FDzCzesc& C : Czesci) for (UMaterialInstanceDynamic* D : C.Swiatla) if (D) D->SetScalarParameterValue(P_Moc, .15f + 1.4f * Moc);
	const bool bLampa = Def && Def->def["lamp"].size() >= 4 && Moc > .01f;
	Zarowka->SetVisibility(bLampa); if (bLampa) Zarowka->SetIntensity(1.2f * Moc);
}

FVector ADzPrzedmiot::SrodekSwiata() const { return Obrot->GetComponentLocation(); }

FVector ADzPrzedmiot::PunktWSwiecie(dz::Vec3 P) const
{
	for (const FDzKawalek& K : Kawalki) if (K.Stan == dz::PieceState::Held && IsValid(K.Wezel)) return K.Wezel->GetComponentTransform().TransformPosition(DzToUE(P));
	return Uklad->GetComponentTransform().TransformPosition(DzToUE(P));
}

bool ADzPrzedmiot::SrodekCzesci(const FString& Id, FVector& Swiat, float& PromienCzesci) const
{
	const FDzCzesc* C = Czesci.FindByPredicate([&Id](const FDzCzesc& Q) { return Q.Nazwa == Id; });
	if (!C || !IsValid(C->Siatka)) return false;
	Swiat = C->Siatka->Bounds.Origin; PromienCzesci = float(C->Siatka->Bounds.SphereRadius); return true;
}

#include "DzLombard.h"
#include "DzPrzedmiot.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// Obrót w JSON: kwaternion [x, y, z, w] albo kąty [x, y, z] w radianach, składane jak w przepisach (najpierw z, potem y, potem x)
	FQuat Obrot(const dz::Json& J)
	{
		if (J.size() == 4) return DzToUE(dz::Quat{J[0].num(), J[1].num(), J[2].num(), J[3].num(1)}).GetNormalized();
		if (J.size() == 3) return DzToUE(dz::Quat::axisAngle({1, 0, 0}, J[0].num()) * dz::Quat::axisAngle({0, 1, 0}, J[1].num()) * dz::Quat::axisAngle({0, 0, 1}, J[2].num()));
		if (J.isNumber()) return DzToUE(dz::Quat::axisAngle({0, 1, 0}, J.num())); // sam obrót wokół pionu
		return FQuat::Identity;
	}
	FVector Rozmiar(const dz::Json& J, double Brak = 1) { return J.isNumber() ? FVector(J.num()) : J.isArray() ? DzKierunek(DzVec(J, dz::Vec3{Brak, Brak, Brak})) : FVector(Brak); }
	FLinearColor Barwa(const dz::Json& J, const FLinearColor& Brak)
	{
		if (J.isString()) return FLinearColor(FColor::FromHex(DzS(J.str())));
		return J.size() >= 3 ? FLinearColor(static_cast<float>(J[0].num()), static_cast<float>(J[1].num()), static_cast<float>(J[2].num())) : Brak;
	}
	// Pierwsze istniejące pole z listy nazw
	const dz::Json& Pole(const dz::Json& J, std::initializer_list<const char*> Nazwy)
	{
		static const dz::Json Nic; for (const char* N : Nazwy) if (const dz::Json* P = J.find(N)) return *P; return Nic;
	}
	FTransform Uklad(const dz::Json& O) { return FTransform(Obrot(O["rot"]), DzToUE(DzVec(O["pos"])), Rozmiar(O["skala"])); }
	constexpr int32 KROPLE = 90, WARSTWY = 2; // deszcz to dwa wywołania rysowania
}

ADzLombard::ADzLombard()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Korzen"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> K(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (K.Succeeded()) Kostka = K.Object;
	// Zamiast Lumen: ruchome niebo, które fotografuje pokój i oddaje go jako odbicia w metalu i miękkie światło
	Niebo = CreateDefaultSubobject<USkyLightComponent>(TEXT("Niebo")); Niebo->SetupAttachment(RootComponent); Niebo->SetMobility(EComponentMobility::Movable);
	Niebo->SourceType = SLS_CapturedScene; Niebo->SkyDistanceThreshold = 1.f; Niebo->bLowerHemisphereIsBlack = false; Niebo->CastShadows = false; Niebo->Intensity = 1.f;
}

UDzGra* ADzLombard::Gra() const { const UGameInstance* G = GetGameInstance(); return G ? G->GetSubsystem<UDzGra>() : nullptr; }

void ADzLombard::BeginPlay()
{
	Super::BeginPlay();
	UDzGra* G = Gra(); if (!G) return;
	Ustaw(G->Swiat); Uchwyt = G->Zmiana.AddUObject(this, &ADzLombard::OdswiezStan); OdswiezStan();
}

void ADzLombard::EndPlay(const EEndPlayReason::Type Powod)
{
	if (UDzGra* G = Gra()) G->Zmiana.Remove(Uchwyt);
	for (ADzPrzedmiot* P : NaPolkach) if (IsValid(P)) P->Destroy();
	NaPolkach.Empty(); KluczePolek.Empty(); Swiatla.Empty(); Ozdoby.Empty();
	Super::EndPlay(Powod);
}

/* ---------- budowa sceny ---------- */
void ADzLombard::Ustaw(const dz::Json& Swiat)
{
	TMap<FString, UStaticMesh*> Wczytane; int32 Brakuje = 0;
	const dz::Json& Lista = Swiat.isArray() ? Swiat : Pole(Swiat, {"siatki", "obiekty", "rzeczy", "lista"});
	for (const dz::Json& O : Lista.items())
	{
		FString N = DzAscii(DzS(O["siatka"].str())); if (N.IsEmpty()) continue; N.RemoveFromStart(TEXT("SM_"));
		UStaticMesh** Jest = Wczytane.Find(N);
		if (!Jest)
		{
			UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Swiat/SM_%s.SM_%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!M) { ++Brakuje; UE_LOG(LogDz, Warning, TEXT("Brak siatki /Game/Swiat/SM_%s"), *N); }
			Jest = &Wczytane.Add(N, M);
		}
		if (!*Jest) continue;
		UStaticMeshComponent* K = NewObject<UStaticMeshComponent>(this);
		K->SetStaticMesh(*Jest); K->SetMobility(EComponentMobility::Movable); K->SetupAttachment(RootComponent); K->SetRelativeTransform(Uklad(O));
		K->SetCollisionEnabled(ECollisionEnabled::NoCollision); // promień szuka tylko przedmiotu
		if (O["cien"].isNull() ? false : !O["cien"].truthy()) K->SetCastShadow(false);
		K->RegisterComponent(); Siatki.Add(K);
		if (O["ozdoba"].isString()) { FOzdoba Oz; Oz.Id = DzS(O["ozdoba"].str()); Oz.K = K; Ozdoby.Add(Oz); K->SetVisibility(false); }
	}
	for (const dz::Json& O : Swiat["swiatla"].items()) DodajSwiatlo(O);
	if (Swiatla.Num() == 0) DomyslneSwiatla();
	DodajWypelnienie(); UstalEkspozycje(); UstalCienie();
	// Zdjęcie dopiero, gdy siatki i tekstury są na miejscu; drugie dokłada kolejne odbicie światła
	if (Niebo) { const UDzGra* G = Gra(); Niebo->SetWorldLocation((G ? G->PunktStolu() : FVector::ZeroVector) + FVector(0, 25, 45)); Zdjecia = {.4, 2.5}; }
	const dz::Json& D = Swiat["deszcz"];
	if (D.isArray() && D.size() > 0 && D[0].isObject()) { for (const dz::Json& O : D.items()) DodajDeszcz(O); }
	else if (D.isObject()) DodajDeszcz(D);
	UE_LOG(LogDz, Log, TEXT("Lombard: %d siatek, %d świateł, brakuje %d"), Siatki.Num(), Swiatla.Num(), Brakuje);
}

void ADzLombard::DodajSwiatlo(const dz::Json& O)
{
	// Prostokątne lampy są drogie, więc udaje je szeroki stożek z dużym źródłem
	const std::string& Typ = Pole(O, {"typ", "rodzaj"}).str();
	const bool bProst = Typ == "rect" || Typ == "prostokat" || Typ == "area", bStozek = bProst || Typ == "spot" || Typ == "stozek" || Typ == "reflektor";
	UPointLightComponent* L = nullptr;
	if (bStozek)
	{
		USpotLightComponent* S = NewObject<USpotLightComponent>(this); L = S;
		S->OuterConeAngle = static_cast<float>(bProst ? 75 : FMath::Clamp(Pole(O, {"kat", "stozek"}).num(40), 1.0, 80.0)); S->InnerConeAngle = S->OuterConeAngle * (bProst ? .1f : .5f);
	}
	else L = NewObject<UPointLightComponent>(this);
	const dz::Json& W = Pole(O, {"rozmiar", "wymiar"});
	L->SourceRadius = static_cast<float>(FMath::Clamp(bProst ? FMath::Max(W[0].num(2), W[1].num(2)) * .4 : O["promien"].num(.2), 0.0, 6.0) * DZ_CM);

	const float Sila = static_cast<float>(FMath::Max(0.0, Pole(O, {"sila", "lumeny", "moc"}).num(400)));
	L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent);
	L->IntensityUnits = ELightUnits::Lumens; L->Intensity = Sila;
	FVector Poz = DzToUE(DzVec(O["pos"])); FQuat Q = Obrot(O["rot"]);
	const dz::Json& Na = Pole(O, {"cel", "na"}); if (Na.isArray()) { const FVector K = (DzToUE(DzVec(Na)) - Poz).GetSafeNormal(); if (!K.IsNearlyZero()) Q = FRotationMatrix::MakeFromX(K).ToQuat(); }
	else if (O["kierunek"].isArray()) { const FVector K = DzKierunek(DzVec(O["kierunek"])).GetSafeNormal(); if (!K.IsNearlyZero()) Q = FRotationMatrix::MakeFromX(K).ToQuat(); }
	L->SetRelativeLocationAndRotation(Poz, Q);
	L->AttenuationRadius = static_cast<float>(FMath::Max(20.0, FMath::Min(80.0, Pole(O, {"zasieg"}).num(28)) * DZ_CM)); // mały promień: mniej pikseli do policzenia
	L->LightColor = Barwa(O["kolor"], FLinearColor(1.f, .72f, .42f)).ToFColor(true);
	L->CastShadows = false; // rozdziela UstalCienie
	L->RegisterComponent();
	FSwiatlo S; S.L = L; S.Sila = Sila; S.Miga = static_cast<float>(O["miga"].num(0)); S.Faza = FMath::FRand() * 20.f; S.Ozdoba = DzS(O["ozdoba"].str());
	// Waga: ile światła daje na stole. Światło z „cien”: false nigdy nie rzuca cienia
	const UDzGra* G = Gra(); const FVector DoStolu = (G ? G->PunktStolu() : FVector::ZeroVector) - Poz; const double D2 = FMath::Max(.01, DoStolu.SizeSquared() / 10000.0); // metry
	double Kandele = Sila / (4 * UE_DOUBLE_PI);
	if (bStozek)
	{
		const double Kat = FMath::DegreesToRadians(static_cast<double>(CastChecked<USpotLightComponent>(L)->OuterConeAngle)); Kandele = Sila / (2 * UE_DOUBLE_PI * (1 - FMath::Cos(Kat)));
		if (FVector::DotProduct(Q.GetForwardVector(), DoStolu.GetSafeNormal()) < FMath::Cos(Kat)) Kandele = 0; // świeci gdzie indziej
	}
	S.Waga = Kandele / D2; S.bCien = O["cien"].isNull() || O["cien"].truthy(); if (S.Ozdoba.IsEmpty()) Natezenie += S.Waga; Swiatla.Add(S);
}

// Jedno blade światło bez połysku i bez cienia, żeby tam, gdzie lampa nie sięga, nie było smoły
void ADzLombard::DodajWypelnienie()
{
	const UDzGra* G = Gra(); UPointLightComponent* L = NewObject<UPointLightComponent>(this);
	L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetRelativeLocation((G ? G->PunktStolu() : FVector::ZeroVector) + FVector(0, 120, 110));
	const float Sila = static_cast<float>(FMath::Max(40.0, Natezenie * .04 * 4 * UE_DOUBLE_PI * 2.6)); // na stole ok. 4% głównego światła
	L->IntensityUnits = ELightUnits::Lumens; L->Intensity = Sila; L->LightColor = FColor(150, 170, 205); L->AttenuationRadius = 700.f; L->SpecularScale = 0.f; L->SourceRadius = 30.f; L->CastShadows = false;
	L->RegisterComponent(); FSwiatlo S; S.L = L; S.Sila = Sila; S.bWypelnia = true; Swiatla.Add(S);
}

// Niska: cień tylko od lampy na stole. Średnia: lampa i dwa światła. Wysoka: wszystkie, które mogą go rzucać
void ADzLombard::UstalCienie()
{
	const UDzGra* G = Gra(); const int32 Q = G ? G->Jakosc() : 0; if (Q == CienieDla) return; CienieDla = Q;
	TArray<int32> Kolejnosc; for (int32 I = 0; I < Swiatla.Num(); ++I) if (Swiatla[I].bCien && !Swiatla[I].bWypelnia) Kolejnosc.Add(I);
	Kolejnosc.Sort([this](int32 A, int32 B) { return Swiatla[A].Waga > Swiatla[B].Waga; });
	const int32 Ile = Q == 0 ? 1 : Q == 1 ? 3 : Kolejnosc.Num();
	for (int32 I = 0; I < Kolejnosc.Num(); ++I) if (ULocalLightComponent* L = Swiatla[Kolejnosc[I]].L.Get()) L->SetCastShadows(I < Ile);
}

// Ręczna ekspozycja z natężenia na stole: przedmiot o średniej jasności ma wyjść średnio jasny, jakiekolwiek są lampy
void ADzLombard::UstalEkspozycje()
{
	UDzGra* G = Gra(); if (!G) return; const dz::Json& Reczna = G->Swiat["ekspozycja"];
	// Luminancja (cd/m2) szarej rzeczy na stole; jasność na ekranie = luminancja * 2^ekspozycja, a biel zaczyna się w okolicach 2
	const double Luminancja = FMath::Max(.05, Natezenie * .3 / UE_DOUBLE_PI);
	G->Ekspozycja = Reczna.isNumber() ? Reczna.num() : FMath::Clamp(FMath::Log2(2.4 / Luminancja), -10.0, 4.0);
	G->EkspozycjaStolu = FMath::Clamp(FMath::Log2(.45 / Luminancja), G->Ekspozycja - 4.0, G->Ekspozycja);
	G->ZastosujUstawienia();
}

// Bez danych o światłach też ma być coś widać: ciepła lampa nad stołem i niebieska poświata od okna
void ADzLombard::DomyslneSwiatla()
{
	const UDzGra* G = Gra(); const dz::Vec3 S = G ? DzFromUE(G->PunktStolu()) : dz::Vec3{0, 11, 0};
	auto Lampa = [this](dz::Vec3 P, const char* Kolor, double Sila)
	{
		dz::Json O = dz::Json::object(), Poz = dz::Json::array(); Poz.push(P.x); Poz.push(P.y); Poz.push(P.z);
		O.set("pos", Poz); O.set("kolor", Kolor); O.set("sila", Sila); DodajSwiatlo(O);
	};
	Lampa({S.x - 3, S.y + 6, S.z + 2}, "#ffc27a", 900); Lampa({S.x + 12, S.y + 8, S.z - 14}, "#5a86ff", 500);
}

// Deszcz: dwie warstwy cienkich smug. Każda powtarza się w pionie, więc wystarczy przesuwać całą warstwę i zawijać ją co wysokość
void ADzLombard::DodajDeszcz(const dz::Json& O)
{
	if (!Kostka) return;
	const FVector Sr = DzToUE(DzVec(O["pos"])); FVector R = Rozmiar(O["rozmiar"], 20) * DZ_CM; R = R.ComponentMax(FVector(10));
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materialy/MI_deszcz.MI_deszcz"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materialy/M_Szklo.M_Szklo"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FRandomStream Los(1947);
	for (int32 W = 0; W < WARSTWY; ++W)
	{
		UInstancedStaticMeshComponent* K = NewObject<UInstancedStaticMeshComponent>(this);
		K->SetStaticMesh(Kostka); if (M) K->SetMaterial(0, M);
		K->SetMobility(EComponentMobility::Movable); K->SetupAttachment(RootComponent); K->SetRelativeLocation(Sr);
		K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetCastShadow(false); K->RegisterComponent();
		const double Dl = 9 + W * 5; TArray<FTransform> T; T.Reserve(KROPLE * 2);
		for (int32 I = 0; I < KROPLE; ++I)
		{
			const FVector P(Los.FRandRange(-.5f, .5f) * R.X, Los.FRandRange(-.5f, .5f) * R.Y, Los.FRandRange(-.5f, .5f) * R.Z);
			const FVector Sk(.0012 + W * .0004, .0012 + W * .0004, Dl / 100 * Los.FRandRange(.6f, 1.3f)); // kostka ma 100 cm
			T.Add(FTransform(FQuat::Identity, P, Sk)); T.Add(FTransform(FQuat::Identity, P + FVector(0, 0, R.Z), Sk));
		}
		K->AddInstances(T, false);
		Deszcz.Add(K); BazaDeszczu.Add(Sr); PredkoscDeszczu.Add(FVector(0, 0, 620 + W * 160)); WysokosciDeszczu.Add(R.Z);
	}
}

/* ---------- stan gry ---------- */
bool ADzLombard::Kupiona(const FString& Id) const
{
	const UDzGra* G = Gra(); if (!G || !G->Gra) return false; const std::string N = DzS(Id);
	if (N == "imadlo" || N == "vise") return G->Gra->S["vise"].truthy();
	for (const dz::Json& D : G->Gra->S["decor"].items()) if (D.str() == N) return true;
	return false;
}

void ADzLombard::OdswiezStan()
{
	int32 Ile = 0; for (const FOzdoba& O : Ozdoby) if (Kupiona(O.Id)) ++Ile;
	if (Ile != IleOzdob) { if (IleOzdob >= 0) Zdjecia.Add(Czas + .5); IleOzdob = Ile; } // nowa ozdoba ma być w odbiciach
	UstalCienie();
	for (const FOzdoba& O : Ozdoby) if (UStaticMeshComponent* K = O.K.Get()) K->SetVisibility(Kupiona(O.Id));
	for (const FSwiatlo& S : Swiatla) if (ULocalLightComponent* L = S.L.Get()) if (!S.Ozdoba.IsEmpty()) L->SetVisibility(Kupiona(S.Ozdoba));
	OdswiezPolki();
}

// Rzeczy wystawione na sprzedaż stoją na półkach. Budujemy je tylko wtedy, gdy półka zmieni zawartość
void ADzLombard::OdswiezPolki()
{
	UDzGra* G = Gra(); UWorld* W = GetWorld(); if (!G || !G->Gra || !W) return;
	const std::vector<dz::Json>& Miejsca = G->Swiat["polki"].items(); const std::vector<dz::Json>& Rzeczy = G->Gra->S["shelf"].items();
	const int32 N = static_cast<int32>(Miejsca.size()); NaPolkach.SetNum(N); KluczePolek.SetNum(N);
	for (int32 I = 0; I < N; ++I)
	{
		const dz::Json* R = I < static_cast<int32>(Rzeczy.size()) && Rzeczy[static_cast<size_t>(I)].isObject() ? &Rzeczy[static_cast<size_t>(I)] : nullptr;
		const dz::ItemDef* D = R ? G->Dane.item((*R)["type"].str()) : nullptr;
		const FString Klucz = D ? FString::Printf(TEXT("%s:%d"), *DzS(D->id), (*R)["id"].integer()) : FString();
		if (Klucz == KluczePolek[I]) continue;
		KluczePolek[I] = Klucz; if (IsValid(NaPolkach[I])) NaPolkach[I]->Destroy(); NaPolkach[I] = nullptr; if (!D) continue;

		const dz::Json& M = Miejsca[static_cast<size_t>(I)]; const FVector Poz = DzToUE(DzVec(M.isArray() ? M : M["pos"]));
		FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ADzPrzedmiot* A = W->SpawnActor<ADzPrzedmiot>(ADzPrzedmiot::StaticClass(), FTransform(Obrot(M["rot"]), Poz), P); if (!A) continue;
		A->Zbuduj(*D, *R, false); A->UstawObrot(FVector2D(D->view.x, 0)); A->Odswiez(0.f);
		// Duże rzeczy zmniejszamy do miejsca na półce i stawiamy spodem na desce
		const double Miesci = M["promien"].num(1.6) * DZ_CM, Sk = FMath::Min(1.0, Miesci / FMath::Max(1.0, static_cast<double>(A->PromienCm())));
		A->SetActorScale3D(FVector(Sk)); A->SetActorEnableCollision(false);
		// Na półce wystarczy grubszy poziom szczegółów i brak cienia
		TArray<UStaticMeshComponent*> Czesci; A->GetComponents(Czesci);
		for (UStaticMeshComponent* K : Czesci) { K->SetForcedLodModel(2); K->SetCastShadow(false); }
		const FBox B = A->GetComponentsBoundingBox(true); if (B.IsValid) A->AddActorWorldOffset(FVector(0, 0, Poz.Z - B.Min.Z));
		NaPolkach[I] = A;
	}
}

void ADzLombard::Tick(float Dt)
{
	Super::Tick(Dt); Czas += Dt;
	for (int32 I = Zdjecia.Num() - 1; I >= 0; --I) if (Czas >= Zdjecia[I]) { Zdjecia.RemoveAt(I); if (Niebo) Niebo->RecaptureSky(); }
	for (int32 I = 0; I < Deszcz.Num(); ++I) if (IsValid(Deszcz[I]))
		Deszcz[I]->SetRelativeLocation(BazaDeszczu[I] - FVector(0, 0, FMath::Fmod(Czas * PredkoscDeszczu[I].Z, WysokosciDeszczu[I])));
	// Neony i stare żarówki: rzadkie, krótkie przygasanie
	for (const FSwiatlo& S : Swiatla) if (S.Miga > 0) if (ULocalLightComponent* L = S.L.Get())
	{
		const double F = Czas * 1.7 + S.Faza, Trzask = FMath::Sin(F) * FMath::Sin(F * 2.31) * FMath::Sin(F * .37) > .55 ? .5 + .5 * FMath::Sin(Czas * 71) : 1;
		L->SetIntensity(S.Sila * static_cast<float>(1 - FMath::Clamp(S.Miga, 0.f, 1.f) * (1 - Trzask) - .03 * S.Miga * FMath::Sin(Czas * 13 + S.Faza)));
	}
}

#include "DzGra.h"
#include "DzGracz.h"
#include "DzPrzedmiot.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/GameUserSettings.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/DateTime.h"
#include "Misc/EngineVersionComparison.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RHI.h"
#if __has_include("RHIGlobals.h")
#include "RHIGlobals.h"
#endif
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY(LogDz);

namespace
{
	// Pliki w paczce leżą w archiwum pak, a FFileHelper czyta je tak samo jak z dysku. Bajty bez zmiany kodowania
	bool Czytaj(const FString& Sciezka, std::string& Tresc)
	{
		TArray<uint8> B;
		if (!FFileHelper::LoadFileToArray(B, *Sciezka, FILEREAD_Silent)) return false;
		Tresc.assign(reinterpret_cast<const char*>(B.GetData()), static_cast<size_t>(B.Num()));
		return true;
	}
	int64 Milisekundy() { return (FDateTime::UtcNow().GetTicks() - FDateTime(1970, 1, 1).GetTicks()) / ETimespan::TicksPerMillisecond; }

	// Dźwięki, które trwają tak długo, jak długo narzędzie pracuje
	bool CzyPetlaNarzedzia(const FString& N)
	{
		static const TSet<FString> P = { TEXT("wash"), TEXT("rust"), TEXT("strip"), TEXT("spray"), TEXT("air"), TEXT("lut"), TEXT("paint"), TEXT("polish"), TEXT("screw"), TEXT("power"), TEXT("hum") };
		return P.Contains(N);
	}
	// Nazwa karty z RHI. Nowszy silnik trzyma ją w GRHIGlobals, a stara nazwa bywa tylko makrem
	FString KartaRHI()
	{
#if defined(GRHIAdapterName) || UE_VERSION_OLDER_THAN(5, 4, 0)
		return GRHIAdapterName;
#else
		return GRHIGlobals.GpuInfo.AdapterName;
#endif
	}
	int32 SkalaDla(int32 Jakosc) { return Jakosc == 0 ? 67 : Jakosc == 1 ? 80 : 100; }
	constexpr double AUTOZAPIS = 60, PO_ZMIANIE = 1.0, NIEOBECNY_MS = 20 * 60 * 1000;
}

/* ---------- życie subsystemu ---------- */
void UDzGra::Initialize(FSubsystemCollectionBase& Kolekcja)
{
	Super::Initialize(Kolekcja);
	if (!WczytajDane()) { UE_LOG(LogDz, Error, TEXT("Dane gry: %s"), *Blad); return; }
	const uint64 Ziarno = static_cast<uint64>(FDateTime::UtcNow().GetTicks()) ^ static_cast<uint64>(FPlatformTime::Cycles64());
	Gra = MakeUnique<dz::Game>(Dane, Ziarno);
	Gra->now = [] { return static_cast<int64_t>(Milisekundy()); };
	Gra->today = [] { return DzS(FDateTime::Now().ToString(TEXT("%Y-%m-%d"))); };
	WczytajStan();
	OstatniaChwila = Milisekundy();
}

void UDzGra::Deinitialize()
{
	if (Gra) { OddajKopie(true); Zapisz(); }
	ZwolnijStol();
	for (const TPair<FString, TObjectPtr<UAudioComponent>>& P : Petle) if (IsValid(P.Value)) P.Value->Stop();
	Petle.Empty(); Dzwieki.Empty(); Zmiana.Clear(); Gracz = nullptr;
	Gra.Reset(); // trzyma referencję do Dane, więc znika pierwsza
	Super::Deinitialize();
}

bool UDzGra::Gotowe() const { return Gra.IsValid(); }
FString UDzGra::BladDanych() const { return Blad; }

/* ---------- dane ---------- */
bool UDzGra::WczytajDane()
{
	const FString Kat = FPaths::ProjectContentDir() / TEXT("Dane");
	std::string T, B;
	if (!Czytaj(Kat / TEXT("gra.json"), T)) { Blad = TEXT("Brak pliku Content/Dane/gra.json"); return false; }
	dz::Json G;
	if (!dz::Json::parse(T, G, &B)) { Blad = FString(TEXT("gra.json: ")) + DzS(B); return false; }
	std::vector<std::string> Przepisy;
	for (const dz::Json& Id : G["PRZEDMIOTY"].items())
	{
		std::string P; const FString Sciezka = Kat / TEXT("przepisy") / (DzS(Id.str()) + TEXT(".json"));
		if (!Czytaj(Sciezka, P)) { Blad = FString(TEXT("Brak pliku ")) + Sciezka; return false; }
		Przepisy.push_back(std::move(P));
	}
	if (!dz::loadGameData(T, Przepisy, Dane, B)) { Blad = DzS(B); return false; }

	// Miejsce rezerwujemy z góry i wypełniamy na miejscu, bo Bench trzyma referencję do wartości tej mapy
	Powierzchnie.Reserve(static_cast<int32>(Dane.items.size()) + 1);
	for (const dz::ItemDef& D : Dane.items)
	{
		dz::SurfaceData& S = Powierzchnie.FindOrAdd(DzS(D.id));
		TArray<uint8> Bajty; const FString Sciezka = Kat / TEXT("powierzchnie") / (DzS(D.id) + TEXT(".dzs"));
		if (!FFileHelper::LoadFileToArray(Bajty, *Sciezka, FILEREAD_Silent)) { UE_LOG(LogDz, Warning, TEXT("Brak powierzchni: %s"), *Sciezka); continue; }
		std::string E;
		if (!dz::loadSurface(Bajty.GetData(), static_cast<size_t>(Bajty.Num()), S, E)) UE_LOG(LogDz, Warning, TEXT("%s: %s"), *Sciezka, *DzS(E));
	}

	if (!Czytaj(Kat / TEXT("swiat.json"), T) || !dz::Json::parse(T, Swiat, &B)) { Swiat = dz::Json::object(); UE_LOG(LogDz, Warning, TEXT("Brak albo błąd w Content/Dane/swiat.json, scena będzie pusta")); }
	return true;
}

/* ---------- zapis ---------- */
FString UDzGra::Plik() const { return FPaths::ProjectSavedDir() / TEXT("drugie-zycie.json"); }
FString UDzGra::PlikKopii() const { return FPaths::ProjectSavedDir() / TEXT("drugie-zycie.kopia.json"); }
bool UDzGra::JestZapis() const { return FPaths::FileExists(Plik()) || FPaths::FileExists(PlikKopii()); }

void UDzGra::WczytajStan()
{
	const FString Kandydaci[] = { Plik(), PlikKopii() };
	for (const FString& P : Kandydaci)
	{
		std::string T; dz::Json Proba;
		if (!Czytaj(P, T)) continue;
		// Najpierw sama składnia: uszkodzony plik odkładamy na bok i próbujemy kopii
		if (dz::Json::parse(T, Proba) && Proba.isObject() && Gra->load(T, &Nieobecnosc))
		{
			bWczytano = true;
			if (Gra->newCats.size() > 0) Nowosci = Gra->newCats;
			return;
		}
		UE_LOG(LogDz, Warning, TEXT("Uszkodzony zapis: %s"), *P);
		IFileManager::Get().Move(*(P + TEXT(".uszkodzony")), *P, true, true);
	}
	Nieobecnosc = dz::Json(); Gra->fresh(); bWczytano = false;
}

void UDzGra::Zapisz()
{
	if (!Gra) return;
	if (bWStole) { DoZapisu = PO_ZMIANIE; return; } // wołane ze środka Bench: zapis po powrocie
	OddajKopie(true); DoZapisu = -1; OdZapisu = 0;
	const std::string T = Gra->save();
	const FString Tmp = Plik() + TEXT(".tmp");
	TArray<uint8> B; B.Append(reinterpret_cast<const uint8*>(T.data()), static_cast<int32>(T.size()));
	IFileManager& F = IFileManager::Get();
	if (!FFileHelper::SaveArrayToFile(B, *Tmp) || F.FileSize(*Tmp) != B.Num()) { UE_LOG(LogDz, Error, TEXT("Nie udało się zapisać %s"), *Tmp); return; }
	// Stary zapis staje się kopią dopiero, gdy nowy leży cały na dysku
	if (FPaths::FileExists(Plik())) F.Move(*PlikKopii(), *Plik(), true, true);
	if (!F.Move(*Plik(), *Tmp, true, true)) UE_LOG(LogDz, Error, TEXT("Nie udało się podmienić zapisu %s"), *Plik());
}

void UDzGra::NowaGra()
{
	if (!Gra) return;
	if (Teraz == EDzMiejsce::Stol) IdzDo(EDzMiejsce::Warsztat);
	ZwolnijStol(); Gra->reset(); // zostawia ustawienia
	bWczytano = true; Nowosci = Nieobecnosc = dz::Json(); Info.Empty(); DoKlienta = 5;
	Zapisz(); bZmiana = true;
}

dz::Json& UDzGra::Ustawienia() { return Gra ? Gra->S.set("set") : PusteUstawienia; }

double UDzGra::Suwak(const char* Klucz, double Brak) const
{
	if (!Gra) return Brak;
	const dz::Json& S = Gra->S["set"];
	return FMath::Clamp(S[Klucz].num(Brak), 0.0, 1.0);
}
double UDzGra::Glowna() const { return Suwak("sound", 1) > 0 ? Suwak("glosnosc", .8) : 0; }

void UDzGra::ZastosujUstawienia()
{
	DobierzJakosc(); UstawObraz();
	if (ADzGracz* G = Gracz.Get()) if (ADzOko* O = G->Oko()) O->Jakosc(Jakosc(), Suwak("fx", 1) > 0, Jasnosc());
	bZmiana = true;
}

/* ---------- obraz ---------- */
double UDzGra::Liczba(const char* Klucz, double Brak) const { return Gra ? Gra->S["set"][Klucz].num(Brak) : Brak; }
int32 UDzGra::Jakosc() const { return FMath::Clamp(static_cast<int32>(Liczba("jakosc", 0)), 0, 2); }
int32 UDzGra::SkalaObrazu() const { return FMath::Clamp(static_cast<int32>(Liczba("skala", 67)), 50, 100); }
int32 UDzGra::LimitKlatek() const { return FMath::Clamp(static_cast<int32>(Liczba("klatki", 30)), 0, 240); }
double UDzGra::Jasnosc() const { return FMath::Clamp(Liczba("jasnosc", 0), -1.0, 1.0); }

// Laptop z dwiema kartami: o tym, na której gra działa, mówi RHI, a nie karta podłączona do ekranu
FString UDzGra::KartaGraficzna() const { const FString K = KartaRHI(); return K.IsEmpty() ? FPlatformMisc::GetPrimaryGPUBrand() : K; }

// Pierwsze uruchomienie i każda zmiana karty. Tylko karta na pewno osobna dostaje więcej niż Niską.
// Samą kartę wybiera silnik: przy dwóch pomija zintegrowaną, a plik gry prosi sterownik o szybszą
void UDzGra::DobierzJakosc()
{
	if (!Gra) return; const FString K = KartaGraficzna(); dz::Json& S = Ustawienia();
	if (S.has("jakosc") && S["karta"].str() == DzS(K)) return;
	const bool bNvidia = K.Contains(TEXT("NVIDIA")) || K.Contains(TEXT("GeForce"));
	const bool bAmd = K.Contains(TEXT(" RX ")) && !K.Contains(TEXT("Vega")); // „RX Vega 10 Graphics” to układ w procesorze
	const bool bIntel = K.Contains(TEXT("Arc")) && (K.Contains(TEXT(" A5")) || K.Contains(TEXT(" A7")) || K.Contains(TEXT(" B5")));
	int32 Q = bNvidia || bAmd || bIntel ? 1 : 0;
	if (K.Contains(TEXT("RTX")) || (bAmd && (K.Contains(TEXT("RX 6")) || K.Contains(TEXT("RX 7")) || K.Contains(TEXT("RX 9"))))) Q = 2;
	UE_LOG(LogDz, Log, TEXT("Karta graficzna: %s, jakość %d"), *K, Q);
	S.set("karta", dz::Json(DzS(K))); S.set("jakosc", dz::Json(Q)); S.set("skala", dz::Json(SkalaDla(Q))); S.set("klatki", dz::Json(Q == 0 ? 30 : 60));
	DoZapisu = PO_ZMIANIE;
}

void UDzGra::UstawJakosc(int32 Nowa)
{
	if (!Gra) return; const int32 Q = FMath::Clamp(Nowa, 0, 2); dz::Json& S = Ustawienia();
	S.set("jakosc", dz::Json(Q)); S.set("skala", dz::Json(SkalaDla(Q))); DoZapisu = PO_ZMIANIE; ZastosujUstawienia();
}
void UDzGra::UstawSkaleObrazu(int32 Procent) { if (!Gra) return; Ustawienia().set("skala", dz::Json(FMath::Clamp(Procent, 50, 100))); DoZapisu = PO_ZMIANIE; ZastosujUstawienia(); }
void UDzGra::UstawLimitKlatek(int32 NaSekunde) { if (!Gra) return; Ustawienia().set("klatki", dz::Json(FMath::Clamp(NaSekunde, 0, 240))); DoZapisu = PO_ZMIANIE; ZastosujUstawienia(); }

bool UDzGra::PelnyEkran() const { const UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr; return U && U->GetFullscreenMode() != EWindowMode::Windowed; }
void UDzGra::UstawPelnyEkran(bool bPelny)
{
	UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr; if (!U || GIsEditor) return;
	const FIntPoint Pulpit = U->GetDesktopResolution();
	U->SetFullscreenMode(bPelny ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed);
	U->SetScreenResolution(bPelny ? Pulpit : FIntPoint(Pulpit.X * 3 / 4, Pulpit.Y * 3 / 4));
	U->ApplyResolutionSettings(false); U->SaveSettings(); bZmiana = true;
}

// Tylko przy zmianie: stosowanie ustawień silnika przycina na chwilę obraz
void UDzGra::UstawObraz()
{
	const int32 Q = Jakosc(), Sk = SkalaObrazu(), Kl = LimitKlatek();
	if (Q == ObrazJakosc && Sk == ObrazSkala && Kl == ObrazKlatki) return;
	UGameUserSettings* U = GEngine ? GEngine->GetGameUserSettings() : nullptr; if (!U || GIsEditor) return; // w edytorze rządzą ustawienia edytora
	ObrazJakosc = Q; ObrazSkala = Sk; ObrazKlatki = Kl;
	// Poziomy 0..2 są opisane w DefaultScalability.ini, więc numer jakości to wprost numer poziomu
	U->SetShadowQuality(Q); U->SetReflectionQuality(Q); U->SetPostProcessingQuality(Q); U->SetTextureQuality(Q); U->SetViewDistanceQuality(Q);
	U->SetGlobalIlluminationQuality(Q); U->SetVisualEffectQuality(Q); U->SetFoliageQuality(Q); U->SetShadingQuality(Q);
	U->SetAntiAliasingQuality(Q == 0 ? 1 : 2); // silnikowe 0 oszczędza na TAA, a ono podnosi nam rozdzielczość
	U->SetResolutionScaleValueEx(static_cast<float>(Sk)); U->SetFrameRateLimit(static_cast<float>(Kl)); // 0: bez limitu
	U->ApplyNonResolutionSettings(); U->SaveSettings();
	// TSR tylko w najwyższej jakości, poza tym TAA; oba podnoszą rozdzielczość
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.AntiAliasingMethod"))) V->Set(Q == 2 ? 4 : 2, ECVF_SetByCode);
}

/* ---------- miejsca ---------- */
void UDzGra::Zamelduj(ADzGracz* G)
{
	if (!G) { if (Gra) Zapisz(); ZwolnijStol(); for (const TPair<FString, TObjectPtr<UAudioComponent>>& P : Petle) if (IsValid(P.Value)) P.Value->Stop(); Petle.Empty(); PoziomPetli.Empty(); Gracz = nullptr; Teraz = EDzMiejsce::Menu; return; }
	Gracz = G; ZastosujUstawienia();
	if (ADzOko* O = G->Oko()) O->Ustaw(Teraz, true);
}

void UDzGra::IdzDo(EDzMiejsce Nowe)
{
	if (Nowe == EDzMiejsce::Stol && !Stol) { UE_LOG(LogDz, Warning, TEXT("Przy stole nic nie leży: użyj ZacznijPrace")); return; }
	bMenu = bSchemat = false; bZmiana = true;
	if (Nowe == Teraz) return;
	if (Nowe == EDzMiejsce::Stol) bKoniecPracy = false; // wrócił, zanim stół został sprzątnięty
	const bool bOdStolu = Teraz == EDzMiejsce::Stol; Teraz = Nowe;
	if (bOdStolu) bKoniecPracy = true; // stół zwalniamy w Takt, bo wołać nas może interfejs, który właśnie czyta Bench
	if (ADzGracz* G = Gracz.Get()) if (ADzOko* O = G->Oko()) O->Ustaw(Nowe);
}

/* ---------- praca przy stole ---------- */
const dz::ItemDef* UDzGra::DefNaStole() const { return StolUid >= 0 ? Dane.item(Robocza["type"].str()) : nullptr; }

void UDzGra::ZacznijPrace(int32 Uid)
{
	UWorld* W = GetWorld(); ADzGracz* G = Gracz.Get();
	if (!Gra || !W || !G) return;
	if (Stol) { OddajKopie(true); ZwolnijStol(); } bKoniecPracy = false;
	const dz::Json* I = Gra->find(Uid);
	const dz::ItemDef* D = I ? Dane.item((*I)["type"].str()) : nullptr;
	if (!D || (*I)["done"].truthy()) { UE_LOG(LogDz, Warning, TEXT("Nie można pracować nad rzeczą %d"), Uid); return; }
	Robocza = *I; StolUid = Uid; bSkonczone = bUkonczono = false; Info.Empty(); Niesione.Empty();
	if (Robocza["brush"].isNull())
	{
		// Domyślny kolor: z zamówienia, a bez niego przypadkowy
		const dz::Json& O = Gra->S["order"];
		const bool bZamowiony = O.truthy() && O["type"].str() == D->id && O["color"].isNumber();
		Robocza.set("brush", dz::Json(bZamowiony ? O["color"].integer() : FMath::RandRange(0, FMath::Max(0, Gra->colorsOpen() - 1))));
	}
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; P.ObjectFlags |= RF_Transient;
	Przedmiot = W->SpawnActor<ADzPrzedmiot>(ADzPrzedmiot::StaticClass(), FTransform(PunktStolu()), P);
	if (!Przedmiot) { StolUid = -1; UE_LOG(LogDz, Error, TEXT("Nie udało się postawić przedmiotu na stole")); return; }
	Przedmiot->Naswietlenie = static_cast<float>(FMath::Pow(2.0, -EkspozycjaStolu)); // przy stole ekspozycja jest niższa niż w pokoju
	Przedmiot->Zbuduj(*D, Robocza, true);
	UtworzStol();
	if (!Stol) { ZwolnijStol(); return; }
	G->PoczatekPracy(); IdzDo(EDzMiejsce::Stol);
}

void UDzGra::UtworzStol()
{
	const dz::ItemDef* D = DefNaStole(); if (!Gra || !D) return;
	const dz::Json& T = Gra->S["tools"];
	dz::BenchLevels L;
	L.wash = T["wash"].integer(); L.rust = T["rust"].integer(); L.strip = T["strip"].integer(); L.repair = T["repair"].integer(); L.paint = T["paint"].integer(); L.polish = T["polish"].integer();
	L.vise = Gra->S["vise"].truthy();

	// Zdarzenia tylko ustawiają znaczniki: nikt nie może usunąć Bench, dopóki trwa jego własna funkcja
	dz::BenchEvents E;
	E.sound = [this](const std::string& N, double V) { DzwiekStolu(N, V); };
	E.particles = [this](const std::string& Rodzaj, dz::Vec3 Gdzie, int Ile) { if (ADzGracz* G = Gracz.Get()) G->Czastki(DzS(Rodzaj), ZPrzedmiotu(Gdzie), Ile); };
	E.changed = [this] { bZmiana = bStolZmieniony = true; };
	E.saved = [this] { bStolZmieniony = true; if (DoZapisu < 0) DoZapisu = PO_ZMIANIE; };
	E.stage = [this](const std::string&) { Info.Empty(); bZmiana = bStolZmieniony = true; };
	E.done = [this] { bUkonczono = bZmiana = true; };
	E.info = [this](const std::string& Czesc, const std::string& Usterka)
	{
		const dz::ItemDef* Def = DefNaStole(); const dz::PartDef* P = Def ? Def->part(Czesc) : nullptr; if (!P) return;
		UstawInfo(DzS(P->name) + TEXT("\n") + DzS(P->does) + TEXT("\n") + (Usterka.empty() ? FString(TEXT("Na oko w porz\u0105dku")) : FString(TEXT("Usterka: ")) + DzS(dz::faultText(Dane, Usterka, P->kind))));
	};
	E.found = [this](const std::string&) { UstawInfo(TEXT("Pod farb\u0105 jest rdza.")); };
	E.wrong = [this] { ZlyRuch = FPlatformTime::Seconds(); };
	E.clue = [this](int N)
	{
		const std::vector<std::string> M = Gra ? Gra->marksOf(Robocza) : std::vector<std::string>();
		if (M.empty()) return;
		const std::string& K = M[static_cast<size_t>(FMath::Clamp(N - 1, 0, static_cast<int32>(M.size()) - 1))];
		UstawInfo(DzS(Dane.gra["MARKS"][K][0].str()));
	};
	E.toast = [this](const std::string& Tekst) { UstawInfo(DzS(Tekst)); };

	dz::Projector R;
	RozmiarStolu = RozmiarOkna(); ZmianaOkna = 0;
	R.size = dz::Vec2{RozmiarStolu.X, RozmiarStolu.Y};
	const double Skala = RozmiarStolu.Y / 1080.0; R.top = 90 * Skala; R.bottom = 220 * Skala;
	R.toScreen = [this](dz::Vec3 P)
	{
		FVector2D S; if (!NaEkran(ZPrzedmiotu(P), S)) return dz::Vec2{-1e4, -1e4};
		return dz::Vec2{S.X, S.Y};
	};
	R.radius = [this, Skala](const std::string& Id)
	{
		const double Od = 34 * Skala, Do = 260 * Skala;
		FVector Srodek; float Promien = 3.f; ADzGracz* G = Gracz.Get(); const ADzOko* O = G ? G->Oko() : nullptr;
		if (!O || !IsValid(Przedmiot) || !Przedmiot->SrodekCzesci(DzS(Id), Srodek, Promien)) return Od;
		FVector2D A, B; if (!NaEkran(Srodek, A) || !NaEkran(Srodek + O->Kamera->GetRightVector() * Promien, B)) return Od;
		return FMath::Clamp(FVector2D::Distance(A, B), Od, Do);
	};

	const dz::SurfaceData& S = Powierzchnie.FindOrAdd(DzS(D->id));
	bWStole = true;
	Stol = MakeUnique<dz::Bench>(Dane, *D, S, Robocza, L, Gra->rng.next(), MoveTemp(E), MoveTemp(R));
	bWStole = false;
	if (IsValid(Przedmiot)) Przedmiot->Podlacz(Stol.Get(), &S);
}

void UDzGra::OddajKopie(bool bSpakuj)
{
	if (!Gra || StolUid < 0 || bSkonczone) return;
	if (bSpakuj && Stol && !bWStole && !bUkonczono) { bWStole = true; Stol->pack(); bWStole = false; }
	if (dz::Json* C = Gra->find(StolUid)) *C = Robocza;
	bStolZmieniony = false; OdKopii = 0;
}

// Kolejność: najpierw aktor traci wskaźnik, potem znika Bench, na końcu kopia, do której się odwoływał
void UDzGra::ZwolnijStol()
{
	if (IsValid(Przedmiot)) { Przedmiot->Podlacz(nullptr, nullptr); Przedmiot->Destroy(); }
	Przedmiot = nullptr; Stol.Reset(); StolUid = -1; Robocza = dz::Json(); Niesione.Empty();
	bSkonczone = bUkonczono = bKoniecPracy = bStolZmieniony = bSchemat = false;
	for (const FString& P : PetleNarzedzi) CelPetli.Add(P, 0.f);
	if (ADzGracz* G = Gracz.Get()) G->KoniecPracy();
}

void UDzGra::SkonczPrace()
{
	if (Teraz == EDzMiejsce::Stol) IdzDo(EDzMiejsce::Warsztat); else if (Stol) bKoniecPracy = true;
}

void UDzGra::UstawWykonczenie(const FString& Jak)
{
	if (!Gra || !Stol || bWStole || bSkonczone) return;
	const dz::ItemDef* D = DefNaStole(); if (!D) return;
	Gra->setFinish(Robocza, DzS(Jak));
	bWStole = true; Stol->restage(); bWStole = false;
	if (IsValid(Przedmiot)) { Przedmiot->Zbuduj(*D, Robocza, true); Przedmiot->Podlacz(Stol.Get(), Powierzchnie.Find(DzS(D->id))); }
	if (ADzGracz* G = Gracz.Get()) G->PoczatekPracy();
	Zapisz(); bZmiana = true;
}

void UDzGra::Ukoncz()
{
	bUkonczono = false; if (bSkonczone || !Gra) return;
	OddajKopie(false); bSkonczone = true; // od tej chwili kopia już nie nadpisuje stanu
	if (dz::Json* I = Gra->find(StolUid)) if (!(*I)["done"].truthy()) Nowosci = Gra->finishItem(*I);
	Dzwiek(TEXT("done")); Zapisz(); bZmiana = true;
}

void UDzGra::TaktStolu(float Dt)
{
	if (bKoniecPracy) { OddajKopie(true); ZwolnijStol(); Zapisz(); bZmiana = true; return; }
	if (!Stol) return;
	if (!bMenu) { bWStole = true; Stol->tick(Dt); bWStole = false; } // menu wstrzymuje pracę
	if (IsValid(Przedmiot)) Przedmiot->Odswiez(Dt);
	if (bUkonczono) Ukoncz();
	OdKopii += Dt; if (bStolZmieniony && OdKopii > .25) OddajKopie(false);

	// Bench zna rozmiar okna tylko z chwili utworzenia: po zmianie okna powstaje na nowo z zapisanego postępu
	const FVector2D R = RozmiarOkna();
	if (!bSkonczone && R.X > 1 && !R.Equals(RozmiarStolu, 1.0))
	{
		ZmianaOkna += Dt;
		if (ZmianaOkna > .4)
		{
			OddajKopie(true); if (IsValid(Przedmiot)) Przedmiot->Podlacz(nullptr, nullptr);
			Stol.Reset(); UtworzStol(); bZmiana = true;
		}
	}
	else ZmianaOkna = 0;
}

/* ---------- widok ---------- */
// Duża rzecz wisi wyżej, żeby przy obracaniu nie wchodziła w blat
FVector UDzGra::PunktStolu() const
{
	dz::Vec3 P = DzVec(Swiat["stol"].isObject() ? Swiat["stol"]["pos"] : Swiat["stol"], dz::Vec3{0, 11, 0});
	const dz::Json& B = Swiat["stol"]["blat"]; const dz::ItemDef* D = DefNaStole();
	if (D && B.isNumber()) P.y = FMath::Max(P.y, B.num() + D->radius * 1.02 + .1);
	return DzToUE(P);
}
double UDzGra::BlatPodStolem(double Brak) const { const dz::Json& B = Swiat["stol"]["blat"]; return B.isNumber() ? FMath::Max(1.0, PunktStolu().Z - B.num() * DZ_CM) : Brak; }

FVector UDzGra::ZPrzedmiotu(const dz::Vec3& P) const { return IsValid(Przedmiot) ? Przedmiot->PunktWSwiecie(P) : PunktStolu() + DzToUE(P); }

bool UDzGra::NaEkran(const FVector& Punkt, FVector2D& Piksele) const
{
	const ADzGracz* G = Gracz.Get();
	return G && G->ProjectWorldLocationToScreen(Punkt, Piksele, false);
}

FVector2D UDzGra::RozmiarOkna() const
{
	int32 X = 0, Y = 0; if (const ADzGracz* G = Gracz.Get()) G->GetViewportSize(X, Y);
	if (X > 0 && Y > 0) Okno = FVector2D(X, Y); // zwinięte okno ma zero: zostaje ostatni rozmiar
	return Okno;
}

// W przepisach kamera patrzy poziomo, tu patrzy na stół z góry, więc jej pochylenie odejmujemy od obrotu wokół osi x
void UDzGra::UstawObrotStolu(const FVector2D& YX)
{
	ObrotKamery = YX; const ADzGracz* G = Gracz.Get(); const ADzOko* O = G ? G->Oko() : nullptr;
	if (IsValid(Przedmiot)) Przedmiot->UstawObrot(FVector2D(YX.X, YX.Y - (O ? O->Pochylenie() : 0)));
}

void UDzGra::WezZTacki(const FString& Klucz) { Niesione = Klucz; Dzwiek(TEXT("pick")); bZmiana = true; }
void UDzGra::UpuscZTacki() { if (ADzGracz* G = Gracz.Get()) if (!Niesione.IsEmpty()) G->Upusc(); }
void UDzGra::UstawInfo(const FString& Tekst) { Info = Tekst; InfoCzas = FPlatformTime::Seconds(); bZmiana = true; }

/* ---------- klatka ---------- */
void UDzGra::Takt(float Dt)
{
	if (!Gra) return;
	TaktStolu(Dt); TaktKlientow(Dt); TaktDzwieku();

	// Uśpiony komputer liczy się jak nieobecność w lombardzie
	const int64 Chwila = Milisekundy();
	if (OstatniaChwila > 0 && Chwila - OstatniaChwila > NIEOBECNY_MS) { dz::Json R = Gra->away(static_cast<int64_t>(Chwila - OstatniaChwila)); if (R.truthy() && R.size() > 0) Nieobecnosc = MoveTemp(R); bZmiana = true; DoZapisu = 0; }
	OstatniaChwila = Chwila;

	OdZapisu += Dt;
	if (DoZapisu >= 0 && (DoZapisu -= Dt) <= 0) Zapisz();
	else if (OdZapisu > AUTOZAPIS && Teraz != EDzMiejsce::Menu) Zapisz();
	if (bZmiana) { bZmiana = false; Zmiana.Broadcast(); }
}

// Klienci zaglądają sami, szybciej, gdy stoisz za ladą
void UDzGra::TaktKlientow(float Dt)
{
	if (Teraz == EDzMiejsce::Menu || bMenu) return;
	const dz::Json& S = Gra->S;
	if (S["customer"].truthy()) { DoKlienta = 3 + FMath::FRand() * 4; return; }
	if (!Gra->canSpawn()) return;
	DoKlienta -= Dt * (Teraz == EDzMiejsce::Lombard ? 1.0 : .3); if (DoKlienta > 0) return;
	DoKlienta = 5; if (Gra->spawnCustomer().truthy()) { Dzwiek(TEXT("door")); DoZapisu = 0; bZmiana = true; }
}

/* ---------- dźwięk ---------- */
USoundBase* UDzGra::DajDzwiek(const FString& Nazwa)
{
	if (Nazwa.IsEmpty() || BrakDzwieku.Contains(Nazwa)) return nullptr;
	if (const TObjectPtr<USoundBase>* Z = Dzwieki.Find(Nazwa)) return *Z;
	const FString N = TEXT("S_") + DzAscii(Nazwa);
	USoundBase* D = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Dzwiek/%s.%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!D) { BrakDzwieku.Add(Nazwa); UE_LOG(LogDz, Verbose, TEXT("Brak dźwięku %s"), *N); return nullptr; }
	Dzwieki.Add(Nazwa, D); return D;
}

// Część nagrań ma warianty S_<nazwa>_1, _2…: zwykle losowe, a przy skalach po kolei
void UDzGra::Dzwiek(const FString& Nazwa, float Glosnosc, float Wysokosc)
{
	const double G = Glowna() * Glosnosc; const ADzGracz* Kto = Gracz.Get();
	if (G <= .001 || !Kto) return;
	int32* Ile = Warianty.Find(Nazwa);
	if (!Ile) { int32 N = 0; while (N < 12 && DajDzwiek(FString::Printf(TEXT("%s_%d"), *Nazwa, N + 1))) ++N; Ile = &Warianty.Add(Nazwa, N); }
	FString N = Nazwa;
	if (*Ile > 1)
	{
		static const TSet<FString> PoKolei = { TEXT("star"), TEXT("hammer_ok") };
		int32& K = KtoryWariant.FindOrAdd(Nazwa); K = PoKolei.Contains(Nazwa) ? K % *Ile + 1 : 1 + (K + FMath::RandRange(0, *Ile - 2)) % *Ile; // losowo, ale nigdy dwa razy to samo
		N = FString::Printf(TEXT("%s_%d"), *Nazwa, K);
	}
	if (USoundBase* D = DajDzwiek(N)) UGameplayStatics::PlaySound2D(Kto, D, static_cast<float>(G), FMath::Clamp(Wysokosc, .2f, 4.f));
}

void UDzGra::Petla(const FString& Nazwa, float Glosnosc) { CelPetli.Add(Nazwa, FMath::Max(0.f, Glosnosc)); }

// Dźwięk z Bench: narzędzia to pętle (0 kończy), reszta to pojedyncze odgłosy, czasem o zmiennej wysokości
void UDzGra::DzwiekStolu(const std::string& Nazwa, double V)
{
	const FString N = DzS(Nazwa);
	if (CzyPetlaNarzedzia(N)) { const FString P = N == TEXT("hum") ? FString(TEXT("bath")) : N; PetleNarzedzi.Add(P); CelPetli.Add(P, static_cast<float>(FMath::Clamp(V, 0.0, 1.0))); return; }
	// Nazwy z rdzenia, które w nagraniach nazywają się inaczej
	if (N == TEXT("bell")) Dzwiek(TEXT("tuned"), .8f, V > 0 ? static_cast<float>(V / 880.0) : 1.f); // v: częstotliwość
	else if (N == TEXT("trial")) Dzwiek(TEXT("tuned"), .6f, static_cast<float>(.5 * FMath::Pow(2.0, V / 9.0)));
	else if (N == TEXT("tick")) Dzwiek(TEXT("ratchet"), .8f, static_cast<float>(.85 + .4 * FMath::Clamp(V, 0.0, 1.0)));
	else if (N == TEXT("part")) { const FString K = FString::Printf(TEXT("part_%d"), 1 + FMath::Abs(static_cast<int32>(V)) % 8); Dzwiek(DajDzwiek(K) ? K : N); } // kolejne części dzwonią coraz wyżej
	else if (N == TEXT("file")) Dzwiek(TEXT("key_file"), 1.f, static_cast<float>(.95 + .2 * V));
	else if (N == TEXT("fail")) Dzwiek(TEXT("say"));
	else if (N == TEXT("splash")) Dzwiek(TEXT("oil_drop"), 1.f, .6f);
	else if (N == TEXT("leak")) { SyczyDo = FPlatformTime::Seconds() + .35; PetleNarzedzi.Add(N); CelPetli.Add(N, .7f); } // rdzeń ponawia, póki syczy
	else if (N == TEXT("run")) { if (const dz::ItemDef* D = DefNaStole()) Dzwiek(DzS(D->sound)); }
	else Dzwiek(N);
}

void UDzGra::TaktDzwieku()
{
	if (SyczyDo > 0 && FPlatformTime::Seconds() > SyczyDo) { SyczyDo = 0; CelPetli.Add(TEXT("leak"), 0.f); }
	const bool bStol = Teraz == EDzMiejsce::Stol;
	CelPetli.Add(TEXT("deszcz"), static_cast<float>(Suwak("deszcz", .7) * (bStol ? .35 : Teraz == EDzMiejsce::Targ ? 1.0 : .7)));
	CelPetli.Add(TEXT("ulica"), static_cast<float>(Suwak("deszcz", .7) * (Teraz == EDzMiejsce::Targ ? 1.0 : bStol ? .15 : .4)));
	CelPetli.Add(TEXT("pomieszczenie"), static_cast<float>(Suwak("deszcz", .7) * (Teraz == EDzMiejsce::Targ ? .2 : 1.0)));
	// Co noc inny utwór, w menu zawsze ten bez perkusji
	static const TCHAR* const Utwory[] = {TEXT("muzyka_neony"), TEXT("muzyka_nocna_zmiana"), TEXT("muzyka_ostatni_tramwaj")};
	const int32 Ten = Teraz == EDzMiejsce::Menu || !Gra ? 0 : FMath::Abs(Gra->S["day"].integer(1)) % 3;
	for (int32 I = 0; I < 3; ++I) CelPetli.Add(Utwory[I], I == Ten ? static_cast<float>(Suwak("muzyka", .5) * (bStol ? .6 : 1.0)) : 0.f);
	const float G = static_cast<float>(Glowna());
	for (const TPair<FString, float>& P : CelPetli) PetlaTeraz(P.Key, bMenu && PetleNarzedzi.Contains(P.Key) ? 0.f : P.Value * G);
}

void UDzGra::PetlaTeraz(const FString& Nazwa, float Glosnosc)
{
	const TObjectPtr<UAudioComponent>* Jest = Petle.Find(Nazwa);
	UAudioComponent* K = Jest ? Jest->Get() : nullptr;
	if (Glosnosc <= .002f)
	{
		if (IsValid(K)) K->FadeOut(PetleNarzedzi.Contains(Nazwa) ? .15f : 1.5f, 0.f); // sam się usuwa po wyciszeniu
		if (Jest) { Petle.Remove(Nazwa); PoziomPetli.Remove(Nazwa); } return;
	}
	if (!IsValid(K))
	{
		const ADzGracz* Kto = Gracz.Get(); USoundBase* D = Kto ? DajDzwiek(Nazwa) : nullptr; if (!D) return;
		if (USoundWave* W = Cast<USoundWave>(D)) W->bLooping = true;
		K = UGameplayStatics::CreateSound2D(Kto, D, 1.f, 1.f, 0.f, nullptr, false, true); if (!K) return;
		K->FadeIn(PetleNarzedzi.Contains(Nazwa) ? .08f : 1.8f, Glosnosc);
		Petle.Add(Nazwa, K); PoziomPetli.Add(Nazwa, Glosnosc); return;
	}
	float& Poziom = PoziomPetli.FindOrAdd(Nazwa);
	if (FMath::Abs(Poziom - Glosnosc) > .03f) { Poziom = Glosnosc; K->AdjustVolume(.12f, Glosnosc); }
}

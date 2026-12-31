// Serce warstwy Unreala: dane, stan gry, zapis, praca przy stole, przejścia między miejscami i dźwięk.
#pragma once
#include "DzPrzelicz.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "DzGra.generated.h"

class ADzPrzedmiot; class ADzNarzedzie; class ADzOko; class ADzGracz; class UAudioComponent; class USoundBase;

UENUM()
enum class EDzMiejsce : uint8 { Menu, Warsztat, Targ, Lombard, Zaplecze, Kartoteka, Stol };

DECLARE_MULTICAST_DELEGATE(FDzZmiana);

DECLARE_LOG_CATEGORY_EXTERN(LogDz, Log, All);

UCLASS()
class UDzGra : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Kolekcja) override;
	virtual void Deinitialize() override;

	// ---- umowa ----
	dz::GameData Dane;
	TUniquePtr<dz::Game> Gra;
	TUniquePtr<dz::Bench> Stol;
	TMap<FString, dz::SurfaceData> Powierzchnie;      // wypełnione raz przy starcie, adresy są stałe
	UPROPERTY() TObjectPtr<ADzPrzedmiot> Przedmiot;   // rzecz na stole; początek aktora = środek przedmiotu (ItemDef::center) w punkcie „stol”
	FDzZmiana Zmiana;                                 // rozgłaszana raz na klatkę, nigdy ze środka Bench
	bool Gotowe() const;
	FString BladDanych() const;
	EDzMiejsce Miejsce() const { return Teraz; }
	void IdzDo(EDzMiejsce Nowe);
	void ZacznijPrace(int32 Uid);                     // sama przechodzi do EDzMiejsce::Stol
	void SkonczPrace();                               // zapisuje postęp i wraca do warsztatu
	void Zapisz();
	bool JestZapis() const;
	void NowaGra();
	void Dzwiek(const FString& Nazwa, float Glosnosc = 1.f, float Wysokosc = 1.f);
	void Petla(const FString& Nazwa, float Glosnosc); // 0 wycisza
	dz::Json& Ustawienia();                           // S.set; na komputerze także: glosnosc, muzyka, deszcz (0..1), fx (bool: ziarno, głębia), sound (bool)
	FString Info;                                     // ostatni komunikat (lupa, znalezisko); wiersze rozdziela \n: nazwa, opis, stan
	double InfoCzas = 0;                              // FPlatformTime::Seconds() chwili ustawienia Info

	// ---- ponad umowę: do użytku interfejsu i reszty warstwy ----
	bool bMenu = false;                               // Esc: menu pauzy na wierzchu
	bool bSchemat = false;                            // Tab: schemat mechanizmu przy stole
	bool bSkonczone = false;                          // rzecz na stole została właśnie ukończona (finishItem już wywołane): czas na odsłonę
	dz::Json Nowosci;                                 // wynik finishItem: nowe źródła towaru; interfejs po pokazaniu ustawia Null
	dz::Json Nieobecnosc;                             // co zeszło pod nieobecność (Game::away); interfejs po pokazaniu ustawia Null
	bool bWczytano = false;                           // stan pochodzi z zapisu („Kontynuuj” ma sens)
	int32 NaStole() const { return StolUid; }         // uid rzeczy na stole albo -1
	// Stół pracuje na własnej kopii rzeczy, więc zmiany w S nie psują Bench. Kopia wraca do S przy zapisie i po każdej zmianie.
	const dz::Json& Rzecz() const { return Robocza; } // aktualna rzecz na stole
	void UstawWykonczenie(const FString& Jak);        // „nowe” albo „patyna” dla rzeczy na stole; używaj tego zamiast Game::setFinish
	FString Niesione;                                 // klucz części niesionej z tacki, puste: nic
	void WezZTacki(const FString& Klucz);             // naciśnięcie części na tacce: jedzie za kursorem; kolejne kliknięcie w scenie ją wkłada
	void UpuscZTacki();                               // puszczenie po przeciągnięciu: wkłada w to, co jest pod kursorem, albo oddaje na tackę
	void UstawInfo(const FString& Tekst);
	void Odswiez() { bZmiana = true; }                // poproś o rozgłoszenie Zmiana w tej klatce
	void ZastosujUstawienia();                        // po bezpośredniej zmianie Ustawienia(): głośności i obraz
	double ZlyRuch = 0;                               // FPlatformTime::Seconds() ostatniej próby złym narzędziem

	// ---- obraz; każde Ustaw… od razu działa i zapisuje się w Ustawienia() ----
	int32 Jakosc() const;                             // 0 Niska, 1 Średnia, 2 Wysoka („jakosc”)
	void UstawJakosc(int32 Nowa);                     // ustawia też skalę obrazu właściwą dla jakości
	int32 SkalaObrazu() const;                        // 50..100 procent rozdzielczości okna („skala”)
	void UstawSkaleObrazu(int32 Procent);
	int32 LimitKlatek() const;                        // 30, 60 albo 0: bez limitu („klatki”)
	void UstawLimitKlatek(int32 NaSekunde);
	bool PelnyEkran() const; void UstawPelnyEkran(bool bPelny);
	double Jasnosc() const;                           // -1..1 działki przysłony („jasnosc”); po zmianie ZastosujUstawienia()
	FString KartaGraficzna() const;                   // karta, na której gra naprawdę działa
	double Ekspozycja = -5;                           // w pokoju, z Dane/swiat.json albo z natężenia światła; ustawia ADzLombard
	double EkspozycjaStolu = -7;                      // z bliska pod lampą; ustawia ADzLombard

	dz::Json Swiat;                                   // Dane/swiat.json
	FVector PunktStolu() const;                       // środek przedmiotu na stole, świat
	double BlatPodStolem(double Brak) const;          // ile cm pod tym punktem leży blat
	FVector ZPrzedmiotu(const dz::Vec3& P) const;     // punkt w układzie przedmiotu -> świat (z bieżącym obrotem)
	bool NaEkran(const FVector& Punkt, FVector2D& Piksele) const; // piksele okna gry; false: za kamerą
	FVector2D RozmiarOkna() const;
	void UstawObrotStolu(const FVector2D& YX);        // obrót w układzie kamery, jak w przepisach (y, x)
	const dz::ItemDef* DefNaStole() const;

	void Takt(float Dt);                              // wywołuje ADzGracz co klatkę
	void Zamelduj(ADzGracz* G);                       // kontroler gotowy; nullptr: świat się zamyka, praca zostaje zapisana

private:
	bool WczytajDane(); void WczytajStan(); void UtworzStol(); void ZwolnijStol(); void OddajKopie(bool bSpakuj);
	void TaktStolu(float Dt); void TaktKlientow(float Dt); void TaktDzwieku(); void Ukoncz(); void PetlaTeraz(const FString& Nazwa, float Glosnosc);
	void DobierzJakosc(); void UstawObraz(); double Liczba(const char* Klucz, double Brak) const;
	void DzwiekStolu(const std::string& Nazwa, double V); USoundBase* DajDzwiek(const FString& Nazwa);
	double Suwak(const char* Klucz, double Brak) const; double Glowna() const;
	FString Plik() const; FString PlikKopii() const;

	UPROPERTY() TMap<FString, TObjectPtr<USoundBase>> Dzwieki;
	UPROPERTY() TMap<FString, TObjectPtr<UAudioComponent>> Petle;
	TWeakObjectPtr<ADzGracz> Gracz;
	TSet<FString> BrakDzwieku; TMap<FString, float> CelPetli, PoziomPetli; TSet<FString> PetleNarzedzi; TMap<FString, int32> Warianty, KtoryWariant;
	FString Blad; dz::Json PusteUstawienia;
	EDzMiejsce Teraz = EDzMiejsce::Menu;
	int32 StolUid = -1; dz::Json Robocza;             // Bench trzyma do niej referencję: nie podmieniaj, póki Stol żyje
	FVector2D ObrotKamery = FVector2D::ZeroVector, RozmiarStolu = FVector2D::ZeroVector; mutable FVector2D Okno = FVector2D(1920, 1080);
	int32 ObrazJakosc = -1, ObrazSkala = -1, ObrazKlatki = -1; double SyczyDo = 0, ZmianaOkna = 0, OdKopii = 0, DoZapisu = -1, OdZapisu = 0, DoKlienta = 5; int64 OstatniaChwila = 0;
	bool bZmiana = false, bKoniecPracy = false, bUkonczono = false, bWStole = false, bStolZmieniony = false;
};

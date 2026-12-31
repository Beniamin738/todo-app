// Mysz i klawisze oraz kamera gracza.
#pragma once
#include "DzGra.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "DzGracz.generated.h"

class UCameraComponent; class ADzNarzedzie; class SWidget;

// Oko gracza: miejsca w lombardzie z Dane/swiat.json, płynny przejazd, przybliżanie i ostrość przy stole
UCLASS()
class ADzOko : public APawn
{
	GENERATED_BODY()
public:
	ADzOko();
	void Ustaw(EDzMiejsce Nowe, bool bOdRazu = false);   // zaczyna przejazd
	void Takt(float Dt, const UDzGra& Gra);
	void Przybliz(float Kroki); void Przesun(const FVector2D& Piksele); void Wyzeruj();
	void Jakosc(int32 Poziom, bool bEfekty, double Jasnosc); // 0..2; efekty: ziarno i głębia ostrości, jasność w działkach przysłony
	bool WDrodze() const { return T < 1.0; }
	double Pochylenie() const;                           // o ile kamera przy stole patrzy w dół, radiany
	double Zblizenie() const { return Zoom; }
	UPROPERTY(VisibleAnywhere, Category = "Drugie Zycie") TObjectPtr<UCameraComponent> Kamera;
private:
	struct FUjecie { FVector Poz = FVector::ZeroVector; FQuat Obrot = FQuat::Identity; double Fov = 55, Ostrosc = 200, Ekspozycja = -5; };
	FUjecie Miejsce(EDzMiejsce M, const UDzGra& Gra) const;
	void Kadruj(float Dt, const UDzGra& Gra);
	FUjecie Od, Biezace; EDzMiejsce Cel = EDzMiejsce::Menu;
	double Rozjasnienie = 0, T = 1, Czas = 1.5, Zoom = 1, Uz = 1, Chwila = 0, Ostrosc = 200, Pochyl = .56, PromienRzeczy = 20; FVector2D Pan = FVector2D::ZeroVector, CelPan = FVector2D::ZeroVector; FVector Srodek = FVector::ZeroVector; bool bGlebia = false, bPierwszy = true;
};

UCLASS()
class ADzGracz : public APlayerController
{
	GENERATED_BODY()
public:
	ADzGracz();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Powod) override;
	virtual void PlayerTick(float Dt) override;
	virtual void SetupInputComponent() override;

	ADzOko* Oko() const;
	FVector2D Mysz() const;                              // piksele okna gry, także gdy mysz trzyma interfejs
	void Upusc();                                        // wkłada część niesioną z tacki
	void PoczatekPracy(); void KoniecPracy();            // woła UDzGra
	void Czastki(const FString& Rodzaj, const FVector& Gdzie, int32 Ile);

private:
	enum class ERuch : uint8 { Nic, Stanowisko, Gest, Maluje, Pracuje, Klik };
	void LewyDol(); void LewyGora(); void PrawyDol(); void PrawyGora(); void SrodkowyDol(); void SrodkowyGora(); void KoloGora(); void KoloDol();
	void Odloz(); void Pokaz(); void Proba(); void Schemat(); void Menu(); void WybierzNr(int32 N); void Pusc();
	template <int32 N> void Cyfra() { WybierzNr(N); }
	bool PrzyStole() const;
	bool Pod(const FVector2D& P, FHitResult& H, FString& Id) const;   // co jest pod punktem ekranu
	std::string CoRobic(const FVector2D& P, bool bTylkoMocowania) const; // zadanie dla trzymanego przycisku: wkręt albo część do wyjęcia
	void Maluj(const FVector2D& Od, const FVector2D& Do, float Dt);
	void TaktStolu(float Dt); void TaktNarzedzia(float Dt);

	UPROPERTY() TObjectPtr<ADzNarzedzie> Narzedzie;
	TSharedPtr<SWidget> Interfejs;
	UDzGra* Gra() const;
	ERuch Ruch = ERuch::Nic; FString Cel, NarzedzieId, KluczKoloru; FVector2D Ostatnia = FVector2D::ZeroVector, Start = FVector2D::ZeroVector;
	bool bObraca = false, bPrzesuwa = false, bTrafia = false, bGotoweMocowanie = false; double Droga = 0, Wysilek = 0;
	FVector2D Obrot = FVector2D::ZeroVector, CelObrotu = FVector2D::ZeroVector, Ped = FVector2D::ZeroVector; // (y, x) w radianach
	FVector PunktNarzedzia = FVector::ZeroVector, NormalnaNarzedzia = FVector::UpVector;
};

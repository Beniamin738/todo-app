// Narzędzie w dłoni oraz lekkie cząstki: pula małych siatek zamiast Niagary.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DzNarzedzie.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class USceneComponent;
class UStaticMeshComponent;

UENUM()
enum class EDzCzastka : uint8 { Iskra, Pyl, Kropla, Mgla, Dym, Para, Platek, Blask, Ile UMETA(Hidden) };

struct FDzDrobina
{
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector;
	FRotator Obrot = FRotator::ZeroRotator, Wir = FRotator::ZeroRotator;
	float Zycie = 0.f, Pelne = 1.f, Rozmiar = 1.f;
};

// Jeden rodzaj cząstek: stała liczba egzemplarzy, nadpisywanych w kółko
USTRUCT()
struct FDzPula
{
	GENERATED_BODY()

	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Siatki;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Mat;
	TArray<FDzDrobina> Drobiny; TArray<FTransform> Uklady;
	int32 Nastepna = 0, Zywe = 0; float Skala = 1.f;
};

UCLASS()
class ADzNarzedzie : public AActor
{
	GENERATED_BODY()

public:
	ADzNarzedzie();

	void Wybierz(const FString& Id);                             // puste: pusta ręka
	// Punkt i normalna w świecie. Bez wywołania przez chwilę narzędzie wraca do dłoni, w prawy dolny róg widoku
	void Prowadz(const FVector& Punkt, const FVector& Normalna, bool bPracuje, float Dt);
	void Schowaj(bool bSchowane);                                // na czas przejazdów kamery i paneli

	// Dla BenchEvents::particles: spark, dust, water, paint, smoke, steam, rust, glint; Gdzie w świecie
	void Czastki(const FString& Rodzaj, const FVector& Gdzie, int32 Ile);
	void KolorFarby(FLinearColor Kolor);                         // kolor mgły z pistoletu
	const FString& Wybrane() const { return Id_; }

	virtual void Tick(float Dt) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Powod) override;

private:
	void Ustaw(const FVector& Punkt, const FVector& Os, float Szybkosc, float Dt);
	void Rusz(FDzPula& Pula, EDzCzastka Rodzaj, float Dt);

	UPROPERTY() TObjectPtr<USceneComponent> Korzen;
	UPROPERTY() TObjectPtr<USceneComponent> Dlon;                // koniec roboczy narzędzia, oś Z od powierzchni
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Model;
	UPROPERTY() TArray<FDzPula> Pule;

	FString Id_;
	FVector Gdzie_ = FVector::ZeroVector, Os_ = FVector::UpVector, Normalna_ = FVector::UpVector;
	float Zegar = 0.f, OdProwadzenia = 1.f, Praca = 0.f, Kat = 0.f;
	bool bUstawione = false, bSchowane_ = false;
	FRandomStream Los;
};

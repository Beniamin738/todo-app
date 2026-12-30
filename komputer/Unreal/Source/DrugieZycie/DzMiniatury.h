// Zdjęcia rzeczy do interfejsu: małe studio daleko pod lombardem, jedno zdjęcie naraz.
// Obraz ma przezroczyste tło. Tekstura wraca od razu (pusta), a po chwili wypełnia się w miejscu, więc pędzla w Slate nie trzeba odświeżać.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "DzPrzelicz.h"
#include "DzMiniatury.generated.h"

class ADzPrzedmiot;
class URectLightComponent;
class USceneCaptureComponent2D;
class UTexture;
class UTexture2D;
class UTextureRenderTarget2D;

// Aparat i trzy lampy
UCLASS(NotPlaceable, Transient)
class ADzStudio : public AActor
{
	GENERATED_BODY()

public:
	ADzStudio();
	void Ustaw(const FVector& Srodek, float PromienCm);
	void Zapal(bool bSwieci);                                    // lampy palą się tylko na czas zdjęcia

	UPROPERTY() TObjectPtr<USceneCaptureComponent2D> Aparat;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY() TArray<TObjectPtr<URectLightComponent>> Lampy;
};

USTRUCT()
struct FDzMiniatura
{
	GENERATED_BODY()

	UPROPERTY(Transient) TObjectPtr<UTexture2D> Obraz;
	double Uzyta = 0.; bool bGotowa = false;
	TSharedPtr<dz::Json> Inst;                                   // tylko do czasu zrobienia zdjęcia
};

UCLASS()
class UDzMiniatury : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	// Inst: rzecz ze stanu gry. Trzymaj wynik w TStrongObjectPtr albo pytaj ponownie przy każdym odświeżeniu ekranu
	static UTexture* Daj(const dz::Json& Inst, UWorld* Swiat);

	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual void Deinitialize() override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Rodzaj) const override;

private:
	UTexture* Znajdz(const dz::Json& Inst);
	static FString Klucz(const dz::Json& Inst);
	bool Rozstaw(const dz::Json& Inst);
	void Zdjecie(UTexture2D* Cel);
	void Porzadek();

	UPROPERTY(Transient) TMap<FString, FDzMiniatura> Pamiec;
	UPROPERTY(Transient) TObjectPtr<ADzStudio> Studio;
	UPROPERTY(Transient) TObjectPtr<ADzPrzedmiot> Model;
	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Klisza;
	TArray<FString> Kolejka;
	FString Teraz;                                               // co stoi w studiu
	int32 Czekaj = 0;
};

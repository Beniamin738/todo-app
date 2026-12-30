// Lombard: siatki, światła, deszcz za oknem, kupione ozdoby i rzeczy na półkach. Wszystko z Dane/swiat.json.
#pragma once
#include "DzGra.h"
#include "GameFramework/Actor.h"
#include "DzLombard.generated.h"

class UStaticMesh; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class ULocalLightComponent; class USkyLightComponent; class ADzPrzedmiot;

UCLASS()
class ADzLombard : public AActor
{
	GENERATED_BODY()
public:
	ADzLombard();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Powod) override;
	virtual void Tick(float Dt) override;
	void OdswiezStan();                                  // ozdoby i półki według stanu gry

private:
	struct FSwiatlo { TWeakObjectPtr<ULocalLightComponent> L; float Sila = 0; float Miga = 0; float Faza = 0; FString Ozdoba; double Waga = 0; bool bCien = false, bWypelnia = false; };
	struct FOzdoba { FString Id; TWeakObjectPtr<UStaticMeshComponent> K; };
	void Ustaw(const dz::Json& Swiat); void DodajSwiatlo(const dz::Json& O); void DodajWypelnienie(); void UstalCienie(); void UstalEkspozycje(); void DodajDeszcz(const dz::Json& O); void DomyslneSwiatla(); void OdswiezPolki();
	bool Kupiona(const FString& Id) const;
	UDzGra* Gra() const;

	UPROPERTY() TObjectPtr<UStaticMesh> Kostka;
	UPROPERTY() TObjectPtr<USkyLightComponent> Niebo;             // odbicia i światło odbite: zdjęcie pokoju
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Siatki;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Deszcz;
	UPROPERTY() TArray<TObjectPtr<ADzPrzedmiot>> NaPolkach;
	TArray<FString> KluczePolek; TArray<FVector> PredkoscDeszczu; TArray<FVector> BazaDeszczu; TArray<double> WysokosciDeszczu;
	TArray<FSwiatlo> Swiatla; TArray<FOzdoba> Ozdoby;
	FDelegateHandle Uchwyt; double Czas = 0; TArray<double> Zdjecia; int32 CienieDla = -1, IleOzdob = -1; double Natezenie = 0;
};

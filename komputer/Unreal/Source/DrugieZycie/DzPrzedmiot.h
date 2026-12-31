// Przedmiot na stole: jedna siatka na część, farba, brud i rdza w atlasie wokseli, trafianie promieniem.
//
// OSIE MASKI (wspólne z M_Przedmiot). Przepis: x w prawo, y w górę, z do patrzącego. Unreal: X = x, Y = z, Z = y.
//   dz::Mask leży w osiach przepisu; atlas i wszystkie parametry są już w osiach Unreala:
//   MaskaWymiar = (NX = mask.nx, NY = mask.nz, NZ = mask.ny, K = liczba płatów w rzędzie)
//   MaskaLo     = (lo.x, lo.z, lo.y) * 10 cm,  MaskaKomorka = cell * 10 cm
//   Płat = warstwa po Unrealowym Z. Piksel woksela (i, j, k): x = (k % K) * NX + i,  y = (k / K) * NY + j.
//   Atlas ma K * NX na ceil(NZ / K) * NY pikseli, płaty stykają się bez marginesu.
//   Odczyt w materiale, p = (pozycja lokalna - MaskaLo) / MaskaKomorka:
//     w = clamp(p.z - 0.5, 0, NZ - 1), k0 = floor(w), k1 = min(k0 + 1, NZ - 1), t = frac(w)
//     xy = clamp(p.xy, 0.5, (NX, NY) - 0.5)          <- to przycięcie zastępuje margines przy filtrowaniu dwuliniowym
//     uv(k) = ((k mod K, floor(k / K)) * (NX, NY) + xy) / (rozmiar atlasu),  wynik = lerp(probka(k0), probka(k1), t)
//   Kanały: R brud, G rdza, B stara farba, A nowa farba. Tekstura nie jest sRGB.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DzPrzelicz.h"
#include "DzPrzedmiot.generated.h"

class UMaterialInstanceDynamic;
class UPointLightComponent;
class USceneComponent;
class UStaticMesh;
class UStaticMeshComponent;
class UTexture2D;

// Małe tekstury BGRA8 zmieniane w trakcie gry
namespace DzTekstura
{
	// Bgra: W * H * 4 bajty albo nullptr (przezroczysta czerń)
	UTexture2D* Utworz(int32 W, int32 H, bool bSRGB, const uint8* Bgra);
	// Kopiuje dane; kopię zwalnia wątek rysujący, gdy skończy
	void Wyslij(UTexture2D* Tekstura, const TArray<uint8>& Bgra);
}

USTRUCT()
struct FDzCzesc
{
	GENERATED_BODY()

	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Siatka;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Mat;
	UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Swiatla; // miejsca, które świecą
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Atlas;

	FString Nazwa;
	std::string Id; int32 Kawalek = INDEX_NONE;                 // z którym kawałkiem jedzie
	FIntVector Wymiar = FIntVector::ZeroValue;                  // w osiach Unreala
	bool bFarba = false, bWnetrze = false, bDuch = false, bDrobna = false;
	float Kurz = -1.f, Rdza = -1.f, Mat01 = -1.f, Wylom = -1.f; // ostatnio wysłane
	int32 Blysk = 0; float BlyskCzas = 0.f; bool bSwieci = false;
};

// Węzeł kawałka: początek w środku kawałka (PieceDef::center). Leży na swoim miejscu, na blacie albo w dłoni
USTRUCT()
struct FDzKawalek
{
	GENERATED_BODY()

	UPROPERTY(Transient) TObjectPtr<USceneComponent> Wezel;

	std::string Id; dz::Vec3 Srodek; float R = 1.f; bool bKorpus = false; // R w cm
	dz::PieceState Stan = dz::PieceState::On;
	FTransform Od; float T = 1.f;                                // przelot między miejscami, 0..1
	bool bNaStanowisku = false;                                  // prowadzi go Stanowisko (ostrzenie)
};

UCLASS()
class ADzPrzedmiot : public AActor
{
	GENERATED_BODY()

public:
	ADzPrzedmiot();

	// Tworzy siatki i materiały. Bez podłączonego stołu wygląd wynika z samego Inst (etap, farba, rdza)
	void Zbuduj(const dz::ItemDef& Opis, const dz::Json& Inst, bool bZMechanizmem);
	// nullptr odłącza. Właściciel stołu odłącza przedmiot, zanim usunie dz::Bench
	void Podlacz(dz::Bench* NowyStol, const dz::SurfaceData* NowePowierzchnie);
	void Odswiez(float Dt);

	bool CzescPod(const FHitResult& Trafienie, FString& Id) const;
	// P i N w układzie części, w jednostkach przepisu, gotowe dla Bench::brush
	bool PunktNaCzesci(const FHitResult& Trafienie, dz::Vec3& P, dz::Vec3& N) const;

	void UstawObrot(FVector2D YX);                               // obrót wokół osi y, potem x, w radianach
	FVector2D DajObrot() const { return ObrotYX; }
	void UstawKolor(int32 Farba);                                // kawałek w ręku, a bez niego wszystkie lakierowane części
	void UstawSwiecenie(float Moc);                              // 0..1: żarówki i neony przedmiotu
	FVector SrodekSwiata() const;
	float PromienCm() const { return Promien; }

	// Punkt ze zdarzeń i z Projector: układ przedmiotu, a gdy coś jest w dłoni, układ trzymanego kawałka
	FVector PunktWSwiecie(dz::Vec3 P) const;
	bool SrodekCzesci(const FString& Id, FVector& Swiat, float& PromienCzesci) const;

	void Wyczysc();
	float Naswietlenie = 0.f;                                    // ustaw przed Zbuduj: mnożnik świecenia dla ekspozycji widoku, 0 zostawia wartość z materiału

protected:
	virtual void EndPlay(const EEndPlayReason::Type Powod) override;

private:
	void DodajKawalek(const dz::PieceDef* K);
	void DodajCzesc(const dz::PartDef& P, bool bZMechanizmem);
	void PrzypiszKawalek(FDzCzesc& C, int32 K);
	void UstawWezly(float Dt);
	FTransform CelWezla(const FDzKawalek& K) const;              // względem Korzenia
	void ZnajdzBlat();
	void UstawCienie();                                          // w niskiej jakości drobne części nie rzucają cienia
	void Stanowisko(const dz::Bench::Station* S);                // wanna, osełka, kartka
	UStaticMeshComponent* Rekwizyt(TObjectPtr<UStaticMeshComponent>& Pole, UStaticMesh* Mesh, const TCHAR* Material);
	void UstawMaterialy(FDzCzesc& C);
	void MaskaZeStanu(FDzCzesc& C);
	void MaskaZeStolu(FDzCzesc& C, const dz::Mask& M);
	void WyslijMaske(FDzCzesc& C, const FIntVector& N, const FVector& LoCm, float KomorkaCm, const TArray<uint8>& Bgra, int32 WRzedzie, int32 W, int32 H);
	void Zuzycie(FDzCzesc& C, float Kurz, float Rdza, float Matowosc, float Wylom);
	FLinearColor Kolor(int32 Farba) const;
	int32 KolorCzesci(const FDzCzesc& C) const;
	bool StolZyje() const;
	int32 Indeks(const UPrimitiveComponent* Komponent) const;

	UPROPERTY() TObjectPtr<USceneComponent> Korzen;              // środek przedmiotu, osie stołu
	UPROPERTY() TObjectPtr<USceneComponent> Obrot;               // obrót gracza
	UPROPERTY() TObjectPtr<USceneComponent> Uklad;               // początek układu przepisu
	UPROPERTY() TObjectPtr<UPointLightComponent> Zarowka;
	UPROPERTY(Transient) TArray<FDzCzesc> Czesci;
	UPROPERTY(Transient) TArray<FDzKawalek> Kawalki;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Wanna;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Oselka;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> KartkaL;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> KartkaP;
	UPROPERTY() TObjectPtr<UStaticMesh> Kostka;                  // /Engine/BasicShapes/Cube

	TUniquePtr<dz::ItemDef> Def;                                 // kopia, żeby nie zależeć od cudzej pamięci
	dz::Json Stan;                                               // kopia opisu rzeczy
	dz::Bench* Stol = nullptr;
	TArray<FLinearColor> Farby;
	FVector2D ObrotYX = FVector2D::ZeroVector;
	float Promien = 10.f, Czas = 0.f, Swiecenie = -1.f, Blat = 0.f; // Blat: ile cm pod środkiem przedmiotu
	bool bStaraWszedzie = false;                                 // rzecz bez usuwania farby: lakier zostaje taki, jaki był
};

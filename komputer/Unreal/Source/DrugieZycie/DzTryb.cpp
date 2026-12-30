#include "DzTryb.h"
#include "DzGracz.h"
#include "DzLombard.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

ADzTryb::ADzTryb()
{
	DefaultPawnClass = ADzOko::StaticClass();
	PlayerControllerClass = ADzGracz::StaticClass();
	HUDClass = nullptr;
	bStartPlayersAsSpectators = false;
}

void ADzTryb::StartPlay()
{
	UWorld* W = GetWorld();
	if (W && !UGameplayStatics::GetActorOfClass(W, ADzLombard::StaticClass()))
	{
		FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		W->SpawnActor<ADzLombard>(ADzLombard::StaticClass(), FTransform::Identity, P);
	}
	Super::StartPlay();
}

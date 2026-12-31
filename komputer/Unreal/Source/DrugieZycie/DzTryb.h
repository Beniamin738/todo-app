// Tryb gry: wskazuje kontroler i kamerę oraz stawia lombard na pustej mapie.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DzTryb.generated.h"

UCLASS()
class ADzTryb : public AGameModeBase
{
	GENERATED_BODY()
public:
	ADzTryb();
	virtual void StartPlay() override;
};

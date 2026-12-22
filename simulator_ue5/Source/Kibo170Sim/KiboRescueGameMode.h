#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "KiboRescueGameMode.generated.h"

class AEarthquakeWorldGenerator;

UCLASS()
class KIBO170SIM_API AKiboRescueGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AKiboRescueGameMode();
	virtual void BeginPlay() override;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170")
	AEarthquakeWorldGenerator* WorldGen = nullptr;

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void RandomizeWorldAndResetDrone();
};

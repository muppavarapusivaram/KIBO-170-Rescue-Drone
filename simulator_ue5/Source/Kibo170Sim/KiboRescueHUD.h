#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KiboRescueHUD.generated.h"

class SKiboCockpitWidget;

UCLASS()
class KIBO170SIM_API AKiboRescueHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void DrawHUD() override;

private:
	TSharedPtr<SKiboCockpitWidget> CockpitWidget;
};

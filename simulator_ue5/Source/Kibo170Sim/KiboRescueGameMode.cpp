#include "KiboRescueGameMode.h"
#include "Kibo170Pawn.h"
#include "KiboRescueHUD.h"
#include "EarthquakeWorldGenerator.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"

AKiboRescueGameMode::AKiboRescueGameMode()
{
	DefaultPawnClass = AKibo170Pawn::StaticClass();
	HUDClass = AKiboRescueHUD::StaticClass();
}

void AKiboRescueGameMode::BeginPlay()
{
	Super::BeginPlay();

	// Enable comfortable mouse cursor for clicking sleek Slate Cockpit buttons!
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(GetWorld(), 0))
	{
		PC->bShowMouseCursor = true;
		PC->bEnableClickEvents = true;
		PC->bEnableMouseOverEvents = true;
		FInputModeGameAndUI InputMode;
		InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		InputMode.SetHideCursorDuringCapture(false);
		PC->SetInputMode(InputMode);
	}

	// Spawn WorldGenerator and EXPLICITLY generate building FIRST so RecommendedLaunchLoc is 100% aligned with the open breach!
	TArray<AActor*> Found;
	UGameplayStatics::GetAllActorsOfClass(GetWorld(), AEarthquakeWorldGenerator::StaticClass(), Found);
	if (Found.Num() > 0)
	{
		WorldGen = Cast<AEarthquakeWorldGenerator>(Found[0]);
	}
	else
	{
		WorldGen = GetWorld()->SpawnActor<AEarthquakeWorldGenerator>(AEarthquakeWorldGenerator::StaticClass(), FVector::ZeroVector, FRotator::ZeroRotator);
	}

	if (WorldGen)
	{
		WorldGen->GenerateRandomizedBuilding(WorldGen->CurrentSeed);
		if (AKibo170Pawn* Pawn = Cast<AKibo170Pawn>(UGameplayStatics::GetPlayerPawn(GetWorld(), 0)))
		{
			Pawn->TotalSurvivorsInWorld = WorldGen->SpawnedSurvivorCount;
			Pawn->ResetToLaunchPad(WorldGen->RecommendedLaunchLoc, FRotator::ZeroRotator);
		}
	}
}

void AKiboRescueGameMode::RandomizeWorldAndResetDrone()
{
	if (!WorldGen) return;
	const int32 NextSeed = FMath::RandRange(1000, 99999);
	WorldGen->GenerateRandomizedBuilding(NextSeed);

	if (AKibo170Pawn* Pawn = Cast<AKibo170Pawn>(UGameplayStatics::GetPlayerPawn(GetWorld(), 0)))
	{
		Pawn->TotalSurvivorsInWorld = WorldGen->SpawnedSurvivorCount;
		Pawn->SurvivorsDetectedByAI = 0;
		Pawn->ResetToLaunchPad(WorldGen->RecommendedLaunchLoc, FRotator::ZeroRotator);
	}
}

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EarthquakeWorldGenerator.generated.h"

class UStaticMesh;
class UMaterialInterface;
class USoundWave;
class USoundAttenuation;
class UPointLightComponent;

UCLASS()
class KIBO170SIM_API AEarthquakeWorldGenerator : public AActor
{
	GENERATED_BODY()

public:
	AEarthquakeWorldGenerator();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Earthquake|World")
	int32 CurrentSeed = 2048;

	UPROPERTY(BlueprintReadOnly, Category="Earthquake|World")
	int32 SpawnedSurvivorCount = 0;

	UPROPERTY(BlueprintReadOnly, Category="Earthquake|World")
	FVector RecommendedLaunchLoc = FVector(-260.0f, 0.0f, 3.0f);

	UFUNCTION(BlueprintCallable, Category="Earthquake|World")
	void GenerateRandomizedBuilding(int32 NewSeed);

	void ClearGeneratedActors();

private:
	UPROPERTY() TArray<AActor*> SpawnedActors;
	UPROPERTY() TArray<UPointLightComponent*> FlickerFireLights;
	UPROPERTY() TArray<UPointLightComponent*> SparkArcLights;
	UPROPERTY() TArray<AActor*> SurvivorActors;
	UPROPERTY() USoundAttenuation* SpatialAtten = nullptr;

	// Upgraded AAA v4 Architectural, Cracked Wall, Underground Hole & VFX Meshes
	UPROPERTY() UStaticMesh* MeshWallSolid = nullptr;
	UPROPERTY() UStaticMesh* MeshWallSolidCracked = nullptr;
	UPROPERTY() UStaticMesh* MeshWallWindow = nullptr;
	UPROPERTY() UStaticMesh* MeshWallBreach = nullptr;
	UPROPERTY() UStaticMesh* MeshWallCrackNarrow = nullptr;
	UPROPERTY() UStaticMesh* MeshWallShatteredArch = nullptr;
	UPROPERTY() UStaticMesh* MeshFloorCollapseHole = nullptr;
	UPROPERTY() UStaticMesh* MeshFallenGirder = nullptr;
	UPROPERTY() UStaticMesh* MeshHangingCable = nullptr;
	UPROPERTY() UStaticMesh* MeshColumn = nullptr;
	UPROPERTY() UStaticMesh* MeshCeilingBeam = nullptr;
	UPROPERTY() UStaticMesh* MeshOfficeDebris = nullptr;
	UPROPERTY() UStaticMesh* MeshPHDesk = nullptr;
	UPROPERTY() UStaticMesh* MeshPHBarrel = nullptr;
	UPROPERTY() UStaticMesh* MeshPHBarrier = nullptr;
	UPROPERTY() UStaticMesh* MeshPHBoulder = nullptr;
	UPROPERTY() UStaticMesh* MeshPHTrash = nullptr;
	UPROPERTY() UStaticMesh* MeshPHTable = nullptr;
	UPROPERTY() UStaticMesh* MeshPHSconce = nullptr;
	UPROPERTY() UStaticMesh* MeshPHRocks = nullptr;
	UPROPERTY() UStaticMesh* MeshRubbleA = nullptr;
	UPROPERTY() UStaticMesh* MeshRubbleB = nullptr;
	UPROPERTY() UStaticMesh* MeshPipe = nullptr;
	UPROPERTY() UStaticMesh* MeshCharred = nullptr;
	UPROPERTY() UStaticMesh* MeshFireCards = nullptr;
	UPROPERTY() UStaticMesh* MeshWaterSheet = nullptr;
	UPROPERTY() UStaticMesh* MeshSurvSeated = nullptr;
	UPROPERTY() UStaticMesh* MeshSurvCrouched = nullptr;
	UPROPERTY() UStaticMesh* MeshSurvReaching = nullptr;
	UPROPERTY() UStaticMesh* MeshCube = nullptr;
	UPROPERTY() UStaticMesh* MeshPlane = nullptr;

	// PBR, Decal & Animated VFX Materials
	UPROPERTY() UMaterialInterface* MatConcrete = nullptr;
	UPROPERTY() UMaterialInterface* MatBrick = nullptr;
	UPROPERTY() UMaterialInterface* MatRustMetal = nullptr;
	UPROPERTY() UMaterialInterface* MatCharredWood = nullptr;
	UPROPERTY() UMaterialInterface* MatWetFloor = nullptr;
	UPROPERTY() UMaterialInterface* MatFireAnimated = nullptr;
	UPROPERTY() UMaterialInterface* MatSmokeAnimated = nullptr;
	UPROPERTY() UMaterialInterface* MatWaterCascade = nullptr;
	UPROPERTY() UMaterialInterface* MatStormRain = nullptr;
	UPROPERTY() UMaterialInterface* MatDecalCrack = nullptr;
	UPROPERTY() UMaterialInterface* MatDecalScorch = nullptr;
	UPROPERTY() UMaterialInterface* MatElectricSpark = nullptr;
	UPROPERTY() UMaterialInterface* MatVolumetricDust = nullptr;

	UPROPERTY() USoundWave* SfxRain = nullptr;
	UPROPERTY() USoundWave* SfxFire = nullptr;
	UPROPERTY() USoundWave* SfxWater = nullptr;

	void LoadBuildingAssets();
	AActor* SpawnMeshActor(UStaticMesh* Mesh, FVector Loc, FRotator Rot, FVector Scale, UMaterialInterface* MatOverride = nullptr, int32 CustomStencil = 0, bool bNoCollision = false);
	void SpawnDecal(UMaterialInterface* DecalMat, FVector Loc, FRotator Rot, FVector Size);
	void SpawnFireHazard(FVector Loc, FRandomStream& Rng);
	void SpawnWaterLeak(FVector Loc, float YawDeg);
	void SpawnSparkingCable(FVector CeilingLoc, float YawDeg);
	void SpawnSurvivor(FVector Loc, float YawDeg, int32 PoseIndex);
	void SpawnEmergencyLight(FVector Loc, bool bGreenExit);
	UStaticMesh* PickCrackedBreachMesh(FRandomStream& Rng);
};

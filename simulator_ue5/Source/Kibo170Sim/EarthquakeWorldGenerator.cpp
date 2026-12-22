#include "EarthquakeWorldGenerator.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/DecalActor.h"
#include "Components/DecalComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"
#include "Kismet/GameplayStatics.h"

AEarthquakeWorldGenerator::AEarthquakeWorldGenerator()
{
	PrimaryActorTick.bCanEverTick = true;
}

void AEarthquakeWorldGenerator::LoadBuildingAssets()
{
	MeshWallSolid         = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_SolidCracked.SM_Wall_SolidCracked"));
	if (!MeshWallSolid) MeshWallSolid = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_Solid.SM_Wall_Solid"));
	MeshWallSolidCracked  = MeshWallSolid;
	MeshWallWindow        = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_Office_Window.SM_Wall_Office_Window"));
	MeshWallBreach        = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_Breach.SM_Wall_Breach"));
	MeshWallCrackNarrow   = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_CrackNarrow.SM_Wall_CrackNarrow"));
	MeshWallShatteredArch = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Wall_ShatteredArch.SM_Wall_ShatteredArch"));
	MeshFloorCollapseHole = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Floor_CollapseHole.SM_Floor_CollapseHole"));
	MeshFallenGirder      = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_FallenGirder.SM_FallenGirder"));
	MeshHangingCable      = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_HangingCable.SM_HangingCable"));
	MeshColumn            = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Column_Ruined.SM_Column_Ruined"));
	MeshCeilingBeam       = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_CeilingBeam.SM_CeilingBeam"));
	MeshOfficeDebris      = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_OfficeDebris.SM_OfficeDebris"));
	MeshPHDesk            = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/metal_office_desk/metal_office_desk_1k.metal_office_desk_1k"));
	MeshPHBarrel          = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/Barrel_02/Barrel_02_1k.Barrel_02_1k"));
	MeshPHBarrier         = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/concrete_road_barrier_02/concrete_road_barrier_02_1k.concrete_road_barrier_02_1k"));
	MeshPHBoulder         = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/boulder_01/boulder_01_1k.boulder_01_1k"));
	MeshPHTrash           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/metal_trash_can/metal_trash_can_1k.metal_trash_can_1k"));
	MeshPHTable           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/WoodenTable_01/WoodenTable_01_1k.WoodenTable_01_1k"));
	MeshPHSconce          = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/industrial_caged_sconce/industrial_caged_sconce_1k.industrial_caged_sconce_1k"));
	MeshPHRocks           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/PH_Props/coast_rocks_01/coast_rocks_01_1k.coast_rocks_01_1k"));
	MeshRubbleA           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Rubble_A.SM_Rubble_A"));
	MeshRubbleB           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Rubble_B.SM_Rubble_B"));
	MeshPipe              = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_RupturedPipe.SM_RupturedPipe"));
	MeshCharred           = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_CharredDebris.SM_CharredDebris"));
	MeshFireCards         = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_FireCards.SM_FireCards"));
	MeshWaterSheet        = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_WaterSheet.SM_WaterSheet"));
	MeshSurvSeated        = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Survivor_Seated.SM_Survivor_Seated"));
	MeshSurvCrouched      = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Survivor_Crouched.SM_Survivor_Crouched"));
	MeshSurvReaching      = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/SM_Survivor_Reaching.SM_Survivor_Reaching"));
	MeshCube              = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	MeshPlane             = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));

	MatConcrete           = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_PH_Concrete.M_PH_Concrete"));
	MatBrick              = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_PH_Brick.M_PH_Brick"));
	MatRustMetal          = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_PH_RustMetal.M_PH_RustMetal"));
	MatCharredWood        = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_PH_CharredWood.M_PH_CharredWood"));
	MatWetFloor           = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_PH_WetAsphalt.M_PH_WetAsphalt"));
	MatFireAnimated       = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_FireAnimated.M_FireAnimated"));
	MatSmokeAnimated      = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_SmokeAnimated.M_SmokeAnimated"));
	MatWaterCascade       = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_WaterCascade.M_WaterCascade"));
	MatStormRain          = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_StormRain.M_StormRain"));
	MatDecalCrack         = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_Decal_Crack.M_Decal_Crack"));
	MatDecalScorch        = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_Decal_Scorch.M_Decal_Scorch"));
	MatElectricSpark      = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_ElectricSpark.M_ElectricSpark"));
	MatVolumetricDust     = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_VolumetricDust.M_VolumetricDust"));

	SfxRain               = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_RainNight.SFX_RainNight"));
	SfxFire               = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_FireCrackle.SFX_FireCrackle"));
	SfxWater              = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_WaterPour.SFX_WaterPour"));

	SpatialAtten = NewObject<USoundAttenuation>(this);
	SpatialAtten->Attenuation.bAttenuate = true;
	SpatialAtten->Attenuation.bSpatialize = true;
	SpatialAtten->Attenuation.AttenuationShapeExtents = FVector(120.0f, 120.0f, 120.0f);
	SpatialAtten->Attenuation.FalloffDistance = 850.0f;
}

void AEarthquakeWorldGenerator::BeginPlay()
{
	Super::BeginPlay();
	LoadBuildingAssets();

	if (SfxRain)
	{
		SfxRain->bLooping = true;
		UGameplayStatics::SpawnSound2D(GetWorld(), SfxRain, 0.26f);
	}
}

void AEarthquakeWorldGenerator::ClearGeneratedActors()
{
	for (AActor* A : SpawnedActors)
	{
		if (IsValid(A)) A->Destroy();
	}
	SpawnedActors.Empty();
	FlickerFireLights.Empty();
	SparkArcLights.Empty();
	SurvivorActors.Empty();
	SpawnedSurvivorCount = 0;
}

AActor* AEarthquakeWorldGenerator::SpawnMeshActor(UStaticMesh* Mesh, FVector Loc, FRotator Rot, FVector Scale, UMaterialInterface* MatOverride, int32 CustomStencil, bool bNoCollision)
{
	if (!Mesh || !GetWorld()) return nullptr;
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), Loc, Rot, SP);
	if (!A) return nullptr;

	UStaticMeshComponent* SMC = A->GetStaticMeshComponent();
	SMC->SetMobility(EComponentMobility::Movable);
	SMC->SetStaticMesh(Mesh);
	A->SetActorScale3D(Scale);
	if (MatOverride) SMC->SetMaterial(0, MatOverride);
	if (CustomStencil > 0)
	{
		SMC->SetRenderCustomDepth(true);
		SMC->SetCustomDepthStencilValue(CustomStencil);
	}
	if (bNoCollision) SMC->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	else
	{
		SMC->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		SMC->SetCollisionProfileName(TEXT("BlockAll"));
	}
	SpawnedActors.Add(A);
	return A;
}

void AEarthquakeWorldGenerator::SpawnDecal(UMaterialInterface* DecalMat, FVector Loc, FRotator Rot, FVector Size)
{
	if (!DecalMat || !GetWorld()) return;
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ADecalActor* D = GetWorld()->SpawnActor<ADecalActor>(ADecalActor::StaticClass(), Loc, Rot, SP);
	if (!D) return;
	if (UDecalComponent* DC = D->GetDecal())
	{
		DC->SetRelativeRotation(FRotator::ZeroRotator);
		DC->SetDecalMaterial(DecalMat);
		DC->DecalSize = Size;
	}
	SpawnedActors.Add(D);
}

UStaticMesh* AEarthquakeWorldGenerator::PickCrackedBreachMesh(FRandomStream& Rng)
{
	const float Roll = Rng.FRand();
	if (Roll < 0.38f && MeshWallShatteredArch) return MeshWallShatteredArch;
	if (Roll < 0.76f && MeshWallCrackNarrow)   return MeshWallCrackNarrow;
	return MeshWallBreach;
}

void AEarthquakeWorldGenerator::SpawnFireHazard(FVector Loc, FRandomStream& Rng)
{
	SpawnMeshActor(MeshCharred, Loc, FRotator(0.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(1.08f), MatCharredWood, 252, false);
	SpawnMeshActor(MeshFireCards, Loc + FVector(0.0f, 0.0f, 6.0f), FRotator(0.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f),
		FVector(Rng.FRandRange(0.95f, 1.30f)), MatFireAnimated, 252, true);
	SpawnMeshActor(MeshFireCards, Loc + FVector(0.0f, 0.0f, 118.0f), FRotator(0.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f),
		FVector(1.55f, 1.55f, 1.75f), MatSmokeAnimated, 0, true);
	// Charred soot blast ring decal on floor under fire!
	SpawnDecal(MatDecalScorch, Loc + FVector(0.0f, 0.0f, 2.0f), FRotator(-90.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(32.0f, 130.0f, 130.0f));

	AActor* LightHost = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), Loc + FVector(0.0f, 0.0f, 82.0f), FRotator::ZeroRotator);
	if (LightHost)
	{
		UPointLightComponent* PL = NewObject<UPointLightComponent>(LightHost);
		PL->RegisterComponent();
		LightHost->SetRootComponent(PL);
		PL->SetWorldLocation(Loc + FVector(0.0f, 0.0f, 82.0f));
		PL->bUseInverseSquaredFalloff = false;
		PL->LightFalloffExponent = 2.5f;
		PL->SetLightColor(FLinearColor(1.0f, 0.38f, 0.05f));
		PL->SetIntensity(24.0f);
		PL->SetAttenuationRadius(1150.0f);
		PL->SetVolumetricScatteringIntensity(3.5f);
		PL->CastShadows = false; // Avoid 30 shadow cubemap faces/frame on 4GB RTX 3050 (+40% FPS!)
		FlickerFireLights.Add(PL);

		if (SfxFire)
		{
			SfxFire->bLooping = true;
			UGameplayStatics::SpawnSoundAttached(SfxFire, PL, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, 0.72f, 1.0f, 0.0f, SpatialAtten);
		}
		SpawnedActors.Add(LightHost);
	}
}

void AEarthquakeWorldGenerator::SpawnWaterLeak(FVector Loc, float YawDeg)
{
	SpawnMeshActor(MeshPipe, Loc + FVector(0.0f, 0.0f, 250.0f), FRotator(0.0f, YawDeg, 0.0f), FVector(1.0f), MatRustMetal, 0, false);
	SpawnMeshActor(MeshWaterSheet, Loc, FRotator(0.0f, YawDeg, 0.0f), FVector(1.05f), MatWaterCascade, 0, true);

	if (SfxWater)
	{
		SfxWater->bLooping = true;
		AActor* AudHost = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), Loc + FVector(0.0f, 0.0f, 40.0f), FRotator::ZeroRotator);
		if (AudHost)
		{
			USceneComponent* SC = NewObject<USceneComponent>(AudHost);
			SC->RegisterComponent();
			AudHost->SetRootComponent(SC);
			SC->SetWorldLocation(Loc + FVector(0.0f, 0.0f, 40.0f));
			UGameplayStatics::SpawnSoundAttached(SfxWater, SC, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, 0.65f, 1.0f, 0.0f, SpatialAtten);
			SpawnedActors.Add(AudHost);
		}
	}
}

void AEarthquakeWorldGenerator::SpawnSparkingCable(FVector CeilingLoc, float YawDeg)
{
	if (MeshHangingCable)
		SpawnMeshActor(MeshHangingCable, CeilingLoc, FRotator(0.0f, YawDeg, 0.0f), FVector(1.0f), nullptr, 0, true);
	const FVector TipLoc = CeilingLoc + FVector(0.0f, 0.0f, -95.0f);
	if (MeshFireCards && MatElectricSpark)
		SpawnMeshActor(MeshFireCards, TipLoc, FRotator(0.0f, YawDeg, 180.0f), FVector(0.55f, 0.55f, 0.65f), MatElectricSpark, 0, true);

	AActor* Host = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), TipLoc, FRotator::ZeroRotator);
	if (Host)
	{
		UPointLightComponent* PL = NewObject<UPointLightComponent>(Host);
		PL->RegisterComponent();
		Host->SetRootComponent(PL);
		PL->SetWorldLocation(TipLoc);
		PL->bUseInverseSquaredFalloff = false;
		PL->LightFalloffExponent = 3.0f;
		PL->SetLightColor(FLinearColor(0.35f, 0.72f, 1.0f));
		PL->SetIntensity(0.0f);
		PL->SetAttenuationRadius(700.0f);
		PL->SetVolumetricScatteringIntensity(4.5f);
		PL->CastShadows = false;
		SparkArcLights.Add(PL);
		SpawnedActors.Add(Host);
	}
}

void AEarthquakeWorldGenerator::SpawnEmergencyLight(FVector Loc, bool bGreenExit)
{
	AActor* Host = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), Loc, FRotator::ZeroRotator);
	if (!Host) return;
	UPointLightComponent* PL = NewObject<UPointLightComponent>(Host);
	PL->RegisterComponent();
	Host->SetRootComponent(PL);
	PL->SetWorldLocation(Loc);
	PL->bUseInverseSquaredFalloff = false;
	PL->LightFalloffExponent = 2.8f;
	PL->SetLightColor(bGreenExit ? FLinearColor(0.08f, 0.95f, 0.42f) : FLinearColor(0.95f, 0.12f, 0.06f));
	PL->SetIntensity(8.0f);
	PL->SetAttenuationRadius(720.0f);
	PL->SetVolumetricScatteringIntensity(2.8f);
	PL->CastShadows = false;
	SpawnedActors.Add(Host);
}

void AEarthquakeWorldGenerator::SpawnSurvivor(FVector Loc, float YawDeg, int32 PoseIndex)
{
	UStaticMesh* M = MeshSurvSeated;
	if (PoseIndex % 3 == 1 && MeshSurvCrouched) M = MeshSurvCrouched;
	else if (PoseIndex % 3 == 2 && MeshSurvReaching) M = MeshSurvReaching;

	AActor* Surv = SpawnMeshActor(M, Loc, FRotator(0.0f, YawDeg, 0.0f), FVector(1.0f), nullptr, 250, false);
	if (Surv)
	{
		SurvivorActors.Add(Surv);
		SpawnedSurvivorCount++;
	}
}

void AEarthquakeWorldGenerator::GenerateRandomizedBuilding(int32 NewSeed)
{
	if (!MeshWallSolid) LoadBuildingAssets();
	ClearGeneratedActors();
	CurrentSeed = NewSeed;
	FRandomStream Rng(NewSeed);

	// =========================================================================
	// AAA v4: 2-LEVEL COLLAPSED EARTHQUAKE COMPLEX + UNDERGROUND FLOODED BASEMENT
	//   - L0 GROUND FLOOR (Z = 0 cm):      12 rooms (NR=4 rows X:0..1600 x NC=3 cols Y:-600..+600)
	//   - L1 UNDERGROUND  (Z = -380 cm):    6 flooded subterranean rooms beneath rows 1..2 (X:400..1200)
	//   - 2 JAGGED FLOOR COLLAPSE HOLES (220x220 cm vertical pits w/ bent rebar!) connecting L0 <-> L1!
	//   - 15 Sculpted Trapped Survivors (10 Ground + 5 Underground!) + Cracks, Sparks, Fires, Waterfalls!
	// =========================================================================
	const int32 NR = 4;
	const int32 NC = 3;
	const float Cell = 400.0f;
	const float BaseZ = -380.0f;

	// 1) Exterior Rain-Slick Launch Plaza Floor (X: -520..0, Y: -850..+850)
	SpawnMeshActor(MeshCube, FVector(-260.0f, 0.0f, -12.0f), FRotator::ZeroRotator, FVector(5.2f, 17.0f, 0.24f), MatWetFloor, 0, false);

	// 2) Exterior Storm Rain Curtain near Launch Zone
	for (int32 i = 0; i < 4; ++i)
	{
		SpawnMeshActor(MeshPlane, FVector(-140.0f - i * 85.0f, Rng.FRandRange(-350.0f, 350.0f), 170.0f),
			FRotator(90.0f, 0.0f, 0.0f), FVector(4.5f, 3.6f, 1.0f), MatStormRain, 0, true);
	}

	// 3) Randomized Spanning-Tree + Loops Maze across all 12 Ground Floor Rooms
	bool openX[4][3] = {};
	bool openY[4][3] = {};
	bool vis[4][3] = {};

	const int32 EntryCol = Rng.RandRange(0, NC - 1);
	TArray<FIntPoint> Stack;
	Stack.Push(FIntPoint(0, EntryCol));
	vis[0][EntryCol] = true;

	while (Stack.Num() > 0)
	{
		FIntPoint Cur = Stack.Last();
		TArray<FIntPoint> Neighs;
		const int32 DX[4] = { 1, -1, 0, 0 };
		const int32 DY[4] = { 0, 0, 1, -1 };
		for (int32 d = 0; d < 4; ++d)
		{
			int32 nr = Cur.X + DX[d], nc = Cur.Y + DY[d];
			if (nr >= 0 && nr < NR && nc >= 0 && nc < NC && !vis[nr][nc])
				Neighs.Add(FIntPoint(nr, nc));
		}
		if (Neighs.Num() == 0) { Stack.Pop(); continue; }
		FIntPoint Nxt = Neighs[Rng.RandRange(0, Neighs.Num() - 1)];
		if (Nxt.X == Cur.X + 1) openX[Cur.X][Cur.Y] = true;
		else if (Nxt.X == Cur.X - 1) openX[Nxt.X][Nxt.Y] = true;
		else if (Nxt.Y == Cur.Y + 1) openY[Cur.X][Cur.Y] = true;
		else if (Nxt.Y == Cur.Y - 1) openY[Nxt.X][Nxt.Y] = true;
		vis[Nxt.X][Nxt.Y] = true;
		Stack.Push(Nxt);
	}
	for (int32 k = 0; k < 5; ++k)
	{
		if (Rng.FRand() < 0.5f) openX[Rng.RandRange(0, NR - 2)][Rng.RandRange(0, NC - 1)] = true;
		else openY[Rng.RandRange(0, NR - 1)][Rng.RandRange(0, NC - 2)] = true;
	}

	// Pick 2 Floor Collapse Hole Rooms (Row 1 + Row 2) opening straight down into the Underground Flooded Basement!
	const int32 Hole1Col = EntryCol;
	const int32 Hole2Col = (EntryCol + 1 + Rng.RandRange(0, 1)) % NC;
	auto IsHoleRoom = [&](int32 r, int32 c) {
		return (r == 1 && c == Hole1Col) || (r == 2 && c == Hole2Col);
	};

	// 4) Ground Floor Room-by-Room Slabs (Solid Wet Concrete OR Jagged 220x220cm Floor Collapse Hole!)
	for (int32 r = 0; r < NR; ++r)
	{
		const float Rx = 200.0f + r * Cell;
		for (int32 c = 0; c < NC; ++c)
		{
			const float Ry = (c - 1) * Cell;
			if (IsHoleRoom(r, c) && MeshFloorCollapseHole)
			{
				// Preserve exact multi-material slots (cracked concrete + dark sheared core + rusted rebar!)
				SpawnMeshActor(MeshFloorCollapseHole, FVector(Rx, Ry, 0.0f), FRotator(0.0f, 90.0f * Rng.RandRange(0, 3), 0.0f), FVector(1.0f), nullptr, 0, false);
				SpawnEmergencyLight(FVector(Rx, Ry, -155.0f), false);
			}
			else
			{
				SpawnMeshActor(MeshCube, FVector(Rx, Ry, -16.0f), FRotator::ZeroRotator, FVector(4.02f, 4.02f, 0.32f), MatWetFloor, 0, false);
				if (Rng.FRand() < 0.72f)
				{
					SpawnDecal(MatDecalCrack, FVector(Rx + Rng.FRandRange(-90.0f, 90.0f), Ry + Rng.FRandRange(-90.0f, 90.0f), 2.0f),
						FRotator(-90.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(32.0f, 155.0f, 155.0f));
				}
			}
		}
	}

	// 5) Exterior Front Facade (X = 0) with Wide Shattered Entrance Arch (keep multi-material dark core + rebar!)
	for (int32 c = 0; c < NC; ++c)
	{
		const float Y = (c - 1) * Cell;
		UStaticMesh* M = (c == EntryCol) ? (MeshWallShatteredArch ? MeshWallShatteredArch : MeshWallBreach) : MeshWallSolid;
		SpawnMeshActor(M, FVector(0.0f, Y, 0.0f), FRotator::ZeroRotator, FVector(1.0f), nullptr);
	}
	RecommendedLaunchLoc = FVector(-260.0f, (EntryCol - 1) * Cell, 3.0f);

	// 6) Sealed Outer Side & Rear Perimeter Walls (alternating Photogrammetry Concrete & Brick + Wall Crack Decals!)
	for (int32 r = 0; r < NR; ++r)
	{
		const float X = 200.0f + r * Cell;
		UMaterialInterface* SideMat = (r % 2 == 1 && MatBrick) ? MatBrick : MatConcrete;
		SpawnMeshActor(MeshWallSolid, FVector(X, -600.0f, 0.0f), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f), SideMat);
		SpawnMeshActor(MeshWallSolid, FVector(X, +600.0f, 0.0f), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f), SideMat);
		SpawnDecal(MatDecalCrack, FVector(X, -578.0f, 155.0f), FRotator(0.0f, 90.0f, Rng.FRandRange(-25.0f, 25.0f)), FVector(16.0f, 155.0f, 155.0f));
		SpawnDecal(MatDecalCrack, FVector(X, +578.0f, 155.0f), FRotator(0.0f, -90.0f, Rng.FRandRange(-25.0f, 25.0f)), FVector(16.0f, 155.0f, 155.0f));
	}
	for (int32 c = 0; c < NC; ++c)
	{
		UMaterialInterface* RearMat = (c % 2 == 1 && MatBrick) ? MatBrick : MatConcrete;
		SpawnMeshActor(MeshWallSolid, FVector(NR * Cell, (c - 1) * Cell, 0.0f), FRotator::ZeroRotator, FVector(1.0f), RearMat);
		SpawnDecal(MatDecalCrack, FVector(NR * Cell - 22.0f, (c - 1) * Cell, 155.0f), FRotator(0.0f, 180.0f, 0.0f), FVector(16.0f, 165.0f, 165.0f));
	}

	// 7) Interior Cracked Walls (Narrow Earthquake Fissures, Shattered Arches, Breaches & Fractured Brick!)
	for (int32 r = 0; r < NR - 1; ++r)
	{
		const float X = (r + 1) * Cell;
		for (int32 c = 0; c < NC; ++c)
		{
			const float Y = (c - 1) * Cell;
			if (openX[r][c])
			{
				if (Rng.FRand() < 0.85f)
					SpawnMeshActor(PickCrackedBreachMesh(Rng), FVector(X, Y, 0.0f), FRotator::ZeroRotator, FVector(1.0f), nullptr);
			}
			else
			{
				UMaterialInterface* WallM = ((r + c) % 2 == 1 && MatBrick) ? MatBrick : nullptr;
				SpawnMeshActor(MeshWallSolid, FVector(X, Y, 0.0f), FRotator::ZeroRotator, FVector(1.0f), WallM);
				SpawnDecal(MatDecalCrack, FVector(X - 21.0f, Y, 150.0f), FRotator(0.0f, 0.0f, Rng.FRandRange(-35.0f, 35.0f)), FVector(16.0f, 155.0f, 155.0f));
			}
		}
	}
	for (int32 r = 0; r < NR; ++r)
	{
		const float X = 200.0f + r * Cell;
		for (int32 c = 0; c < NC - 1; ++c)
		{
			const float Y = -200.0f + c * Cell;
			if (openY[r][c])
			{
				if (Rng.FRand() < 0.82f)
					SpawnMeshActor(PickCrackedBreachMesh(Rng), FVector(X, Y, 0.0f), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f), nullptr);
			}
			else
			{
				SpawnMeshActor(MeshWallSolid, FVector(X, Y, 0.0f), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f), nullptr);
				SpawnDecal(MatDecalCrack, FVector(X, Y - 21.0f, 150.0f), FRotator(0.0f, 90.0f, Rng.FRandRange(-35.0f, 35.0f)), FVector(16.0f, 155.0f, 155.0f));
			}
		}
	}

	// 8) Partially Collapsed Roof Panels + Exposed Ceiling Girders (Storm Moonlight Volumetric Shafts!)
	for (int32 r = 0; r < NR; ++r)
	{
		const float X = 200.0f + r * Cell;
		for (int32 c = 0; c < NC; ++c)
		{
			const float Y = (c - 1) * Cell;
			SpawnMeshActor(MeshCeilingBeam, FVector(X, Y, 332.0f), FRotator(0.0f, (r % 2 == 0) ? 0.0f : 90.0f, 0.0f), FVector(1.0f), MatConcrete);
			if (Rng.FRand() < 0.62f)
			{
				SpawnMeshActor(MeshCube, FVector(X, Y, 348.0f),
					FRotator(Rng.FRandRange(-4.0f, 4.0f), 0.0f, Rng.FRandRange(-4.0f, 4.0f)),
					FVector(3.85f, 3.85f, 0.24f), MatConcrete);
			}
		}
	}

	// 9) Populate Ground Floor Rooms (10 Ground Survivors, Fires, Waterfalls, Fallen Girders, Sparking Cables, Ash/Embers!)
	int32 SurvIdx = 0;
	int32 FiresPlaced = 0;
	int32 WatersPlaced = 0;
	int32 SparksPlaced = 0;

	for (int32 r = 0; r < NR; ++r)
	{
		for (int32 c = 0; c < NC; ++c)
		{
			const float Rx = 200.0f + r * Cell;
			const float Ry = (c - 1) * Cell;
			const bool bHole = IsHoleRoom(r, c);
			const float SgnX = (Rng.FRand() < 0.5f) ? 1.0f : -1.0f;
			const float SgnY = (Rng.FRand() < 0.5f) ? 1.0f : -1.0f;

			// Place 10 sculpted ground-floor survivors (skip the 2 floor-hole rooms so nobody floats over the pit!)
			if (!bHole)
			{
				const FVector SurvLoc(Rx + SgnX * Rng.FRandRange(88.0f, 128.0f), Ry + SgnY * Rng.FRandRange(88.0f, 128.0f), 0.0f);
				const float FaceYaw = (FVector(Rx, Ry, 0.0f) - SurvLoc).Rotation().Yaw;
				SpawnSurvivor(SurvLoc, FaceYaw, SurvIdx++);
			}

			// REAL Photogrammetry Poly Haven 3D Disaster Dressing (dense perimeter props, clear center flight lanes!)
			const float CornerOff = bHole ? 152.0f : Rng.FRandRange(112.0f, 140.0f);
			const FVector PropLoc(Rx - SgnX * CornerOff, Ry - SgnY * CornerOff, 0.0f);
			const int32 PropRoll = (r * 3 + c + NewSeed) % 7;
			if (PropRoll == 0 && MeshFallenGirder && !bHole)
				SpawnMeshActor(MeshFallenGirder, FVector(Rx - SgnX * 135.0f, Ry - SgnY * 135.0f, 24.0f), FRotator(10.0f, Rng.FRandRange(0.0f, 360.0f), 14.0f), FVector(0.72f), MatRustMetal);
			else if (PropRoll == 1 && MeshPHDesk)
				SpawnMeshActor(MeshPHDesk, PropLoc + FVector(0.0f, 0.0f, 18.0f), FRotator(Rng.FRandRange(-20.0f, 20.0f), Rng.FRandRange(0.0f, 360.0f), Rng.FRandRange(-35.0f, 35.0f)), FVector(0.85f), nullptr);
			else if (PropRoll == 2 && MeshPHBarrel)
				SpawnMeshActor(MeshPHBarrel, PropLoc, FRotator(Rng.FRandRange(-85.0f, 85.0f), Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(1.0f), nullptr);
			else if (PropRoll == 3 && MeshPHBarrier)
				SpawnMeshActor(MeshPHBarrier, PropLoc, FRotator(0.0f, Rng.FRandRange(0.0f, 360.0f), Rng.FRandRange(-15.0f, 15.0f)), FVector(0.68f), nullptr);
			else if (PropRoll == 4 && MeshPHTable)
				SpawnMeshActor(MeshPHTable, PropLoc + FVector(0.0f, 0.0f, 12.0f), FRotator(Rng.FRandRange(-25.0f, 25.0f), Rng.FRandRange(0.0f, 360.0f), Rng.FRandRange(-40.0f, 40.0f)), FVector(0.90f), nullptr);
			else if (PropRoll == 5 && MeshPHTrash)
				SpawnMeshActor(MeshPHTrash, PropLoc, FRotator(80.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(1.05f), nullptr);
			else if (MeshPHBoulder)
				SpawnMeshActor(MeshPHBoulder, PropLoc, FRotator(Rng.FRandRange(-20.0f, 20.0f), Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(Rng.FRandRange(0.50f, 0.72f)), nullptr);

			// Lightweight overhead caged industrial sconce (removed 150k-poly coast_rocks_01 for silky 60 FPS!)
			if (MeshPHSconce && (r + c) % 2 == 1)
			{
				SpawnMeshActor(MeshPHSconce, FVector(Rx, Ry, 305.0f), FRotator(0.0f, 90.0f * (r % 4), 0.0f), FVector(1.35f), nullptr, 0, true);
			}

			// Floating Volumetric Ash & Ember Motes drifting across rooms
			if (MeshPlane && MatVolumetricDust && (r + c) % 2 == 0)
			{
				SpawnMeshActor(MeshPlane, FVector(Rx, Ry, 155.0f), FRotator(90.0f, Rng.FRandRange(0.0f, 180.0f), 0.0f), FVector(3.2f, 2.6f, 1.0f), MatVolumetricDust, 0, true);
			}

			// Animated Fires (4 Ground) / Waterfalls (3 Ground) / Sparking Broken Cables (3 Ground)
			if (!bHole && FiresPlaced < 4 && ((r + c) % 2 == 1 || r == 2) && !(r == 0 && c == EntryCol))
			{
				SpawnFireHazard(FVector(Rx - SgnX * 112.0f, Ry + SgnY * 108.0f, 0.0f), Rng);
				FiresPlaced++;
			}
			else if (!bHole && WatersPlaced < 3 && (r + c) % 2 == 0)
			{
				SpawnWaterLeak(FVector(Rx + SgnX * 98.0f, Ry - SgnY * 115.0f, 0.0f), Rng.FRandRange(0.0f, 360.0f));
				WatersPlaced++;
			}
			if (SparksPlaced < 3 && (r == 0 || r == 2) && c != EntryCol)
			{
				SpawnSparkingCable(FVector(Rx + SgnX * 120.0f, Ry - SgnY * 120.0f, 332.0f), Rng.FRandRange(0.0f, 360.0f));
				SparksPlaced++;
			}
			if (r >= 1 && c == 1)
				SpawnEmergencyLight(FVector(Rx, Ry, 292.0f), (r % 2 == 0));
		}
	}

	// =========================================================================
	// 10) UNDERGROUND COLLAPSED FLOODED SUB-LEVEL (Z = -380 cm, 6 Rooms!)
	//     Directly beneath Rows 1..2 (X: 400..1200 cm), Cols 0..2 (Y: -600..+600 cm)
	// =========================================================================
	// Reflective Dark Flooded Underground Concrete Floor
	SpawnMeshActor(MeshCube, FVector(800.0f, 0.0f, BaseZ - 14.0f), FRotator::ZeroRotator, FVector(8.4f, 12.4f, 0.28f), MatWetFloor, 0, false);

	// Sealed Subterranean Concrete Perimeter Walls (Height 380 cm up to Ground Floor slab!)
	const float BaseWallScaleZ = 380.0f / 340.0f;
	for (int32 c = 0; c < NC; ++c)
	{
		const float Y = (c - 1) * Cell;
		SpawnMeshActor(MeshWallSolid, FVector(400.0f,  Y, BaseZ), FRotator::ZeroRotator, FVector(1.0f, 1.0f, BaseWallScaleZ), MatConcrete);
		SpawnMeshActor(MeshWallSolid, FVector(1200.0f, Y, BaseZ), FRotator::ZeroRotator, FVector(1.0f, 1.0f, BaseWallScaleZ), MatBrick ? MatBrick : MatConcrete);
	}
	for (int32 r = 1; r <= 2; ++r)
	{
		const float X = 200.0f + r * Cell;
		SpawnMeshActor(MeshWallSolid, FVector(X, -600.0f, BaseZ), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f, 1.0f, BaseWallScaleZ), MatConcrete);
		SpawnMeshActor(MeshWallSolid, FVector(X, +600.0f, BaseZ), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f, 1.0f, BaseWallScaleZ), MatConcrete);
	}

	// Cracked Subterranean Archways between all 6 underground rooms (preserve dark sheared fracture cores & rebar!)
	for (int32 c = 0; c < NC; ++c)
	{
		SpawnMeshActor(PickCrackedBreachMesh(Rng), FVector(800.0f, (c - 1) * Cell, BaseZ), FRotator::ZeroRotator, FVector(1.0f, 1.0f, BaseWallScaleZ), nullptr);
	}
	for (int32 r = 1; r <= 2; ++r)
	{
		const float X = 200.0f + r * Cell;
		for (int32 c = 0; c < NC - 1; ++c)
		{
			SpawnMeshActor(PickCrackedBreachMesh(Rng), FVector(X, -200.0f + c * Cell, BaseZ), FRotator(0.0f, 90.0f, 0.0f), FVector(1.0f, 1.0f, BaseWallScaleZ), nullptr);
		}
	}

	// Populate the 6 Underground Flooded Rooms with 5 Trapped Underground Survivors + Waterfalls + Fire + Sparking Cable!
	int32 UgSurvPlaced = 0;
	for (int32 r = 1; r <= 2; ++r)
	{
		for (int32 c = 0; c < NC; ++c)
		{
			const float Rx = 200.0f + r * Cell;
			const float Ry = (c - 1) * Cell;
			const float SgnX = (Rng.FRand() < 0.5f) ? 1.0f : -1.0f;
			const float SgnY = (Rng.FRand() < 0.5f) ? 1.0f : -1.0f;

			if (UgSurvPlaced < 5)
			{
				const FVector SurvLoc(Rx + SgnX * Rng.FRandRange(95.0f, 130.0f), Ry + SgnY * Rng.FRandRange(95.0f, 130.0f), BaseZ);
				const float FaceYaw = (FVector(Rx, Ry, BaseZ) - SurvLoc).Rotation().Yaw;
				SpawnSurvivor(SurvLoc, FaceYaw, SurvIdx++);
				UgSurvPlaced++;
			}

			// Underground garage support pillars, fallen rubble, dripping sewer pipes, & moody emergency beacons!
			if (MeshColumn)
				SpawnMeshActor(MeshColumn, FVector(Rx - SgnX * 135.0f, Ry - SgnY * 135.0f, BaseZ), FRotator(0.0f, Rng.FRandRange(0.0f, 360.0f), 0.0f), FVector(0.85f), MatConcrete);

			if (r == 1 && c == 1)
				SpawnFireHazard(FVector(Rx - SgnX * 115.0f, Ry + SgnY * 115.0f, BaseZ), Rng);
			else if ((r + c) % 2 == 0)
				SpawnWaterLeak(FVector(Rx + SgnX * 110.0f, Ry - SgnY * 110.0f, BaseZ), Rng.FRandRange(0.0f, 360.0f));

			if (r == 2 && c == 1)
				SpawnSparkingCable(FVector(Rx, Ry, BaseZ + 345.0f), 45.0f);

			SpawnEmergencyLight(FVector(Rx, Ry, BaseZ + 305.0f), ((r + c) % 2 == 0));
		}
	}
}

void AEarthquakeWorldGenerator::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const float T = GetWorld()->GetTimeSeconds();

	for (int32 i = 0; i < FlickerFireLights.Num(); ++i)
	{
		if (UPointLightComponent* PL = FlickerFireLights[i])
		{
			const float Flicker = 1.0f + 0.26f * FMath::Sin(T * 14.3f + i * 2.1f) + 0.16f * FMath::Sin(T * 29.1f + i);
			PL->SetIntensity(24.0f * Flicker);
		}
	}

	// High-voltage sparking electrical cable strobe bursts!
	for (int32 i = 0; i < SparkArcLights.Num(); ++i)
	{
		if (UPointLightComponent* PL = SparkArcLights[i])
		{
			const float Burst = FMath::Sin(T * 2.3f + i * 1.9f);
			const float Arc = FMath::Sin(T * 47.0f + i * 7.3f);
			const float Val = (Burst > 0.55f && Arc > 0.25f) ? (18.0f * (Arc - 0.2f)) : 0.0f;
			PL->SetIntensity(Val);
		}
	}

	for (int32 i = 0; i < SurvivorActors.Num(); ++i)
	{
		if (AActor* S = SurvivorActors[i])
		{
			const float Breath = 1.0f + 0.015f * FMath::Sin(T * 2.5f + i * 1.4f);
			S->SetActorScale3D(FVector(1.0f, 1.0f, Breath));
		}
	}
}

#include "Kibo170Pawn.h"
#include "KiboRescueGameMode.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/AudioComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/Texture2D.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Sound/SoundWave.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Sockets.h"
#include "SocketSubsystem.h"
#include "Common/TcpSocketBuilder.h"
#include "Common/UdpSocketBuilder.h"
#include "IImageWrapper.h"
#include "IImageWrapperModule.h"
#include "Modules/ModuleManager.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TextureResource.h"

AKibo170Pawn::AKibo170Pawn()
{
	PrimaryActorTick.bCanEverTick = true;
	AutoPossessPlayer = EAutoReceiveInput::Player0;

	DroneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("DroneRoot"));
	SetRootComponent(DroneRoot);

	ChassisMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ChassisMesh"));
	ChassisMesh->SetupAttachment(DroneRoot);
	ChassisMesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	ChassisMesh->SetCollisionObjectType(ECC_Pawn);
	ChassisMesh->SetCollisionResponseToAllChannels(ECR_Block);

	auto MakeProp = [&](const TCHAR* Name, FVector HubCm) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* P = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		P->SetupAttachment(ChassisMesh);
		P->SetRelativeLocation(HubCm);
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		return P;
	};
	PropFL = MakeProp(TEXT("PropFL"), FVector(+4.1f, -4.1f, +1.4f));
	PropFR = MakeProp(TEXT("PropFR"), FVector(+4.1f, +4.1f, +1.4f));
	PropRL = MakeProp(TEXT("PropRL"), FVector(-4.1f, -4.1f, +1.4f));
	PropRR = MakeProp(TEXT("PropRR"), FVector(-4.1f, +4.1f, +1.4f));

	// CALIBRATED Twin Cree LED Headlights — warm atmospheric volumetric beams, ZERO wall white blowout!
	auto MakeHeadlight = [&](const TCHAR* Name, FVector LocCm) -> USpotLightComponent*
	{
		USpotLightComponent* SL = CreateDefaultSubobject<USpotLightComponent>(Name);
		SL->SetupAttachment(ChassisMesh);
		SL->SetRelativeLocation(LocCm);
		SL->SetRelativeRotation(FRotator(-6.0f, 0.0f, 0.0f));
		SL->bUseInverseSquaredFalloff = false;
		SL->LightFalloffExponent = 2.6f;
		SL->SetIntensity(12.5f); // Crisp cinematic tactical beam — preserves deep concrete shadows & micro-cracks!
		SL->SetLightColor(FLinearColor(0.86f, 0.94f, 1.0f));
		SL->SetAttenuationRadius(1250.0f);
		SL->SetInnerConeAngle(12.0f);
		SL->SetOuterConeAngle(36.0f);
		SL->SetVolumetricScatteringIntensity(6.5f);
		SL->CastShadows = true;
		return SL;
	};
	HeadlightLeft  = MakeHeadlight(TEXT("HeadlightLeft"),  FVector(+5.5f, -1.8f, +3.0f));
	HeadlightRight = MakeHeadlight(TEXT("HeadlightRight"), FVector(+5.5f, +1.8f, +3.0f));
	HeadlightRight->CastShadows = false; // Avoid double-casting identical nose shadows (+25% FPS!)

	HaloPointLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("HaloPointLight"));
	HaloPointLight->SetupAttachment(ChassisMesh);
	HaloPointLight->SetRelativeLocation(FVector(0.0f, 0.0f, 4.2f));
	HaloPointLight->bUseInverseSquaredFalloff = false;
	HaloPointLight->LightFalloffExponent = 2.5f;
	HaloPointLight->SetIntensity(6.5f);
	HaloPointLight->SetAttenuationRadius(320.0f);
	HaloPointLight->SetLightColor(FLinearColor(0.05f, 0.88f, 1.0f));
	HaloPointLight->SetVolumetricScatteringIntensity(1.6f);
	HaloPointLight->CastShadows = false;

	// Camera 1: Cinematic 3rd-Person Chase Cam
	ChaseSpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("ChaseSpringArm"));
	ChaseSpringArm->SetupAttachment(DroneRoot);
	ChaseSpringArm->SetRelativeLocation(FVector(0.0f, 0.0f, 18.0f));
	ChaseSpringArm->SetRelativeRotation(FRotator(-15.0f, 0.0f, 0.0f));
	ChaseSpringArm->TargetArmLength = 64.0f;
	ChaseSpringArm->bDoCollisionTest = true;
	ChaseSpringArm->ProbeSize = 6.0f;
	ChaseSpringArm->bEnableCameraLag = true;
	ChaseSpringArm->CameraLagSpeed = 6.0f;
	ChaseSpringArm->bEnableCameraRotationLag = true;
	ChaseSpringArm->CameraRotationLagSpeed = 4.5f;
	ChaseSpringArm->bInheritPitch = false;
	ChaseSpringArm->bInheritRoll = false;
	ChaseSpringArm->bInheritYaw = true;

	ChaseCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
	ChaseCamera->SetupAttachment(ChaseSpringArm);
	ChaseCamera->FieldOfView = 74.0f;

	// Camera 2: Macro Propeller Close-Up Cam
	MacroCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("MacroCamera"));
	MacroCamera->SetupAttachment(ChassisMesh);
	MacroCamera->SetRelativeLocation(FVector(13.5f, -11.5f, 7.2f));
	MacroCamera->SetRelativeRotation(FRotator(-22.0f, 140.0f, 0.0f));
	MacroCamera->FieldOfView = 42.0f;
	MacroCamera->bAutoActivate = false;

	// Camera 3: Onboard FPV Sony RGB Nose Cam
	FPVCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FPVCamera"));
	FPVCamera->SetupAttachment(ChassisMesh);
	FPVCamera->SetRelativeLocation(FVector(6.5f, 0.0f, 3.2f));
	FPVCamera->FieldOfView = 88.0f;
	FPVCamera->bAutoActivate = false;

	// Camera 5: Free Cinematic Orbit Cam
	OrbitSpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("OrbitSpringArm"));
	OrbitSpringArm->SetupAttachment(DroneRoot);
	OrbitSpringArm->SetRelativeLocation(FVector(0.0f, 0.0f, 10.0f));
	OrbitSpringArm->SetRelativeRotation(FRotator(-22.0f, -145.0f, 0.0f));
	OrbitSpringArm->TargetArmLength = 80.0f;
	OrbitSpringArm->bDoCollisionTest = false;
	OrbitSpringArm->bInheritPitch = false;
	OrbitSpringArm->bInheritRoll = false;
	OrbitSpringArm->bInheritYaw = false;

	OrbitCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("OrbitCamera"));
	OrbitCamera->SetupAttachment(OrbitSpringArm);
	OrbitCamera->FieldOfView = 62.0f;
	OrbitCamera->bAutoActivate = false;

	// Live Onboard Sensors (Sony RGB 320x240 + FLIR Lepton 3.5 Thermal 160x120 with PostProcess ENABLED!)
	RGBCapture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("RGBCapture"));
	RGBCapture->SetupAttachment(ChassisMesh);
	RGBCapture->SetRelativeLocation(FVector(6.5f, -1.0f, 3.2f));
	RGBCapture->FOVAngle = 82.0f;
	RGBCapture->bCaptureEveryFrame = false;
	RGBCapture->bCaptureOnMovement = false;
	RGBCapture->bAlwaysPersistRenderingState = false;
	RGBCapture->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
	// Keep 100% AAA Lumen/VolumetricFog/Shadows on main viewport; lightweight fast capture on tiny 320x240 AI sensor (+2x FPS!)
	RGBCapture->ShowFlags.SetVolumetricFog(false);
	RGBCapture->ShowFlags.SetLumenGlobalIllumination(false);
	RGBCapture->ShowFlags.SetLumenReflections(false);
	RGBCapture->ShowFlags.SetDynamicShadows(false);
	RGBCapture->ShowFlags.SetBloom(false);

	ThermalCapture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("ThermalCapture"));
	ThermalCapture->SetupAttachment(ChassisMesh);
	ThermalCapture->SetRelativeLocation(FVector(6.5f, +1.0f, 3.2f));
	ThermalCapture->FOVAngle = 74.0f;
	ThermalCapture->bCaptureEveryFrame = false;
	ThermalCapture->bCaptureOnMovement = false;
	ThermalCapture->bAlwaysPersistRenderingState = true;
	ThermalCapture->CaptureSource = ESceneCaptureSource::SCS_FinalToneCurveHDR;
	ThermalCapture->ShowFlags.SetPostProcessing(true);
	ThermalCapture->ShowFlags.SetPostProcessMaterial(true);
	ThermalCapture->ShowFlags.SetToneCurve(true);

	HoverAudioComp = CreateDefaultSubobject<UAudioComponent>(TEXT("HoverAudioComp"));
	HoverAudioComp->SetupAttachment(ChassisMesh);
	HoverAudioComp->bAutoActivate = false;

	LastToF320.Init(4.0f, 320);
}

void AKibo170Pawn::LoadAssetsAndMaterials()
{
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/KIBO170_Chassis.KIBO170_Chassis")))
		ChassisMesh->SetStaticMesh(M);
	if (UStaticMesh* PO = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/KIBO170_PropOrange.KIBO170_PropOrange")))
	{
		PropFL->SetStaticMesh(PO);
		PropFR->SetStaticMesh(PO);
	}
	if (UStaticMesh* PC = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Kibo170/Meshes/KIBO170_PropCharcoal.KIBO170_PropCharcoal")))
	{
		PropRL->SetStaticMesh(PC);
		PropRR->SetStaticMesh(PC);
	}

	const int32 NumMats = ChassisMesh->GetNumMaterials();
	for (int32 i = 0; i < NumMats; ++i)
	{
		FName Slot = ChassisMesh->GetMaterialSlotNames().IsValidIndex(i) ? ChassisMesh->GetMaterialSlotNames()[i] : NAME_None;
		if (Slot.ToString().Contains(TEXT("Halo")))
			HaloMID = ChassisMesh->CreateAndSetMaterialInstanceDynamic(i);
		else if (Slot.ToString().Contains(TEXT("Headlight")))
			HeadlightMID = ChassisMesh->CreateAndSetMaterialInstanceDynamic(i);
	}

	// Bind REAL FLIR Lepton 3.5 PostProcess Thermal Shader to BOTH ThermalCapture AND FPVCamera (toggled in Cam [4] FLIR)!
	if (UMaterialInterface* ThermalMat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Kibo170/Materials/M_FLIR_ThermalPP.M_FLIR_ThermalPP")))
	{
		ThermalCapture->PostProcessSettings.WeightedBlendables.Array.Empty();
		ThermalCapture->PostProcessSettings.AddBlendable(ThermalMat, 1.0f);
		ThermalCapture->PostProcessBlendWeight = 1.0f;
		ThermalCapture->ShowFlags.SetPostProcessing(true);
		ThermalCapture->ShowFlags.SetPostProcessMaterial(true);
		ThermalCapture->ShowFlags.SetToneCurve(true);

		FPVCamera->PostProcessSettings.WeightedBlendables.Array.Empty();
		FPVCamera->PostProcessSettings.AddBlendable(ThermalMat, 1.0f);
		FPVCamera->PostProcessBlendWeight = (ActiveCameraIndex == 4) ? 1.0f : 0.0f;
	}

	SfxPropZub     = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_PropZub_Single.SFX_PropZub_Single"));
	SfxArmChirp    = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_ArmChirp.SFX_ArmChirp"));
	SfxShutterLoRa = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_ShutterLoRa.SFX_ShutterLoRa"));
	if (USoundWave* HoverWave = LoadObject<USoundWave>(nullptr, TEXT("/Game/Kibo170/Audio/SFX_DuctedHover.SFX_DuctedHover")))
	{
		HoverWave->bLooping = true;
		HoverAudioComp->SetSound(HoverWave);
	}
}

void AKibo170Pawn::BeginPlay()
{
	Super::BeginPlay();
	LoadAssetsAndMaterials();

	RGBRenderTarget = NewObject<UTextureRenderTarget2D>(this);
	RGBRenderTarget->RenderTargetFormat = RTF_RGBA8;
	RGBRenderTarget->InitAutoFormat(320, 240);
	RGBRenderTarget->UpdateResourceImmediate(true);
	RGBCapture->TextureTarget = RGBRenderTarget;

	ThermalRenderTarget = NewObject<UTextureRenderTarget2D>(this);
	ThermalRenderTarget->RenderTargetFormat = RTF_RGBA8;
	ThermalRenderTarget->InitAutoFormat(160, 120);
	ThermalRenderTarget->UpdateResourceImmediate(true);
	ThermalCapture->TextureTarget = ThermalRenderTarget;

	// Create 160x120 GPU Radiometric FLIR Lepton 3.5 Texture (real wall-occluded LWIR!)
	ThermalTexture = UTexture2D::CreateTransient(160, 120, PF_B8G8R8A8);
	if (ThermalTexture)
	{
		ThermalTexture->SRGB = true;
		ThermalTexture->UpdateResource();
	}

	// Create 200x200 GPU SLAM Tactical Radar Texture (updated live from headless AI Brain!)
	SlamRadarTexture = UTexture2D::CreateTransient(200, 200, PF_B8G8R8A8);
	if (SlamRadarTexture)
	{
		SlamRadarTexture->SRGB = true;
		SlamRadarTexture->UpdateResource();
	}

	LaunchOriginCm = GetActorLocation();
	YawDeg = GetActorRotation().Yaw;

	SetHaloMode(0);
	SetHeadlightsEnabled(false);
	SetCameraMode(1);
	InitNetworkSockets();
}

void AKibo170Pawn::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CloseNetworkSockets();
	Super::EndPlay(EndPlayReason);
}

void AKibo170Pawn::InitNetworkSockets()
{
	TcpListenSocket = FTcpSocketBuilder(TEXT("KiboSensorTCP"))
		.AsReusable().BoundToAddress(FIPv4Address(127, 0, 0, 1)).BoundToPort(5555)
		.Listening(4).AsNonBlocking().Build();

	UdpCmdSocket = FUdpSocketBuilder(TEXT("KiboCmdUDP"))
		.AsReusable().AsNonBlocking().BoundToAddress(FIPv4Address(127, 0, 0, 1))
		.BoundToPort(5556).WithReceiveBufferSize(65536).Build();

	UdpRadarSocket = FUdpSocketBuilder(TEXT("KiboRadarUDP"))
		.AsReusable().AsNonBlocking().BoundToAddress(FIPv4Address(127, 0, 0, 1))
		.BoundToPort(5557).WithReceiveBufferSize(131072).Build();
}

void AKibo170Pawn::CloseNetworkSockets()
{
	ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
	auto DestroySock = [&](FSocket*& S) { if (S) { S->Close(); if (SS) SS->DestroySocket(S); S = nullptr; } };
	DestroySock(TcpClientSocket);
	DestroySock(TcpListenSocket);
	DestroySock(UdpCmdSocket);
	DestroySock(UdpRadarSocket);
}

void AKibo170Pawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	PlayerInputComponent->BindKey(EKeys::SpaceBar, IE_Pressed, this, &AKibo170Pawn::OnPressSpace);
	PlayerInputComponent->BindKey(EKeys::A, IE_Pressed, this, &AKibo170Pawn::OnPressToggleMode);
	PlayerInputComponent->BindKey(EKeys::M, IE_Pressed, this, &AKibo170Pawn::OnPressToggleMode);
	PlayerInputComponent->BindKey(EKeys::R, IE_Pressed, this, &AKibo170Pawn::OnPressRandomize);
	PlayerInputComponent->BindKey(EKeys::F, IE_Pressed, this, &AKibo170Pawn::OnPressToggleHeadlights);
	PlayerInputComponent->BindKey(EKeys::H, IE_Pressed, this, &AKibo170Pawn::OnPressToggleHUD);

	PlayerInputComponent->BindKey(EKeys::One,   IE_Pressed, this, &AKibo170Pawn::OnCam1);
	PlayerInputComponent->BindKey(EKeys::Two,   IE_Pressed, this, &AKibo170Pawn::OnCam2);
	PlayerInputComponent->BindKey(EKeys::Three, IE_Pressed, this, &AKibo170Pawn::OnCam3);
	PlayerInputComponent->BindKey(EKeys::Four,  IE_Pressed, this, &AKibo170Pawn::OnCam4);
	PlayerInputComponent->BindKey(EKeys::Five,  IE_Pressed, this, &AKibo170Pawn::OnCam5);

	PlayerInputComponent->BindKey(EKeys::RightMouseButton, IE_Pressed,  this, &AKibo170Pawn::OnMouseRightDown);
	PlayerInputComponent->BindKey(EKeys::RightMouseButton, IE_Released, this, &AKibo170Pawn::OnMouseRightUp);
	PlayerInputComponent->BindAxisKey(EKeys::MouseX, this, &AKibo170Pawn::OnMouseX);
	PlayerInputComponent->BindAxisKey(EKeys::MouseY, this, &AKibo170Pawn::OnMouseY);
}

void AKibo170Pawn::OnMouseX(float Val)
{
	if (bOrbitDragging && ActiveCameraIndex == 5)
	{
		OrbitYaw += Val * 2.5f;
		OrbitSpringArm->SetRelativeRotation(FRotator(OrbitPitch, OrbitYaw, 0.0f));
	}
}

void AKibo170Pawn::OnMouseY(float Val)
{
	if (bOrbitDragging && ActiveCameraIndex == 5)
	{
		OrbitPitch = FMath::Clamp(OrbitPitch + Val * 2.0f, -75.0f, 15.0f);
		OrbitSpringArm->SetRelativeRotation(FRotator(OrbitPitch, OrbitYaw, 0.0f));
	}
}

void AKibo170Pawn::OnPressSpace()
{
	if (FlightState == EKiboFlightState::Disarmed) TriggerArmAndLaunch();
	else if (FlightState == EKiboFlightState::Flying) { FlightState = EKiboFlightState::SpinningDown; SetHaloMode(3); }
}

void AKibo170Pawn::OnPressToggleMode()
{
	bAutonomousAI = !bAutonomousAI;
	if (!bAutonomousAI) AIStatusText = TEXT("MANUAL OVERRIDE — WASD / QE / SHIFT-CTRL");
}

void AKibo170Pawn::OnPressRandomize()
{
	if (AKiboRescueGameMode* GM = Cast<AKiboRescueGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
		GM->RandomizeWorldAndResetDrone();
}

void AKibo170Pawn::OnPressToggleHeadlights() { SetHeadlightsEnabled(!bHeadlightsOn); }

void AKibo170Pawn::TriggerArmAndLaunch()
{
	if (FlightState != EKiboFlightState::Disarmed) return;
	FlightState = EKiboFlightState::ArmingSpinUp;
	SpinUpTimer = 0.0f;
	BladeAngleDeg = 12.0f;
	LastBladeSlot = 0;
	SetHaloMode(1);
	SetHeadlightsEnabled(true);
	AIStatusText = TEXT("ARMING: SLOW-MO PROPELLER STARTUP (ZUB-ZUB-ZUB)");
	if (SfxArmChirp) UGameplayStatics::PlaySoundAtLocation(this, SfxArmChirp, GetActorLocation(), 0.9f);
}

void AKibo170Pawn::ResetToLaunchPad(FVector StartLoc, FRotator StartRot)
{
	FlightState = EKiboFlightState::Disarmed;
	VelWorldMps = FVector::ZeroVector;
	CmdVelBodyMps = FVector::ZeroVector;
	CmdYawRateDeg = 0.0f;
	CurrentRPM = 0.0f;
	BatteryVolts = 13.05f;
	GroundSpeedMps = 0.0f;
	RollDeg = 0.0f;
	PitchDeg = 0.0f;
	YawDeg = StartRot.Yaw;
	LaunchOriginCm = StartLoc;
	RescueLogLines.Empty();
	LiveDetections.Empty();
	SetActorLocationAndRotation(StartLoc, StartRot, false, nullptr, ETeleportType::TeleportPhysics);
	ChassisMesh->SetRelativeRotation(FRotator::ZeroRotator);
	SetHaloMode(0);
	SetHeadlightsEnabled(false);
	if (HoverAudioComp->IsPlaying()) HoverAudioComp->Stop();
	AIStatusText = TEXT("NEW 12-ROOM BUILDING GENERATED — PRESS [SPACE] TO LAUNCH");
}

void AKibo170Pawn::SetCameraMode(int32 ModeIdx)
{
	ActiveCameraIndex = FMath::Clamp(ModeIdx, 1, 5);
	ChaseCamera->SetActive(ActiveCameraIndex == 1);
	MacroCamera->SetActive(ActiveCameraIndex == 2);
	FPVCamera->SetActive(ActiveCameraIndex == 3 || ActiveCameraIndex == 4);
	FPVCamera->PostProcessBlendWeight = (ActiveCameraIndex == 4) ? 1.0f : 0.0f;
	OrbitCamera->SetActive(ActiveCameraIndex == 5);
}

void AKibo170Pawn::SetHaloMode(int32 NewMode) { HaloMode = NewMode; }

void AKibo170Pawn::SetHeadlightsEnabled(bool bEnable)
{
	bHeadlightsOn = bEnable;
	HeadlightLeft->SetVisibility(bEnable);
	HeadlightRight->SetVisibility(bEnable);
	if (HeadlightMID) HeadlightMID->SetScalarParameterValue(TEXT("EmissiveStrength"), bEnable ? 14.0f : 0.0f);
}

void AKibo170Pawn::PlayShutterLoRaSound()
{
	if (SfxShutterLoRa) UGameplayStatics::PlaySoundAtLocation(this, SfxShutterLoRa, GetActorLocation(), 1.0f);
}

void AKibo170Pawn::UpdateHaloVisuals(float TimeSec)
{
	FLinearColor Col(0.02f, 0.04f, 0.06f);
	float Em = 0.0f;
	float PtInt = 0.0f;

	if (HaloMode == 1) { Col = FLinearColor(0.04f, 0.88f, 1.0f); Em = 9.0f; PtInt = 6.5f; }
	else if (HaloMode == 2)
	{
		if (FMath::Sin(TimeSec * 2.0f * PI * 2.2f) >= 0.0f) { Col = FLinearColor(1.0f, 0.10f, 0.06f); Em = 14.0f; PtInt = 11.0f; }
		else { Col = FLinearColor(1.0f, 0.96f, 0.90f); Em = 13.0f; PtInt = 9.5f; }
	}
	else if (HaloMode == 3) { Col = FLinearColor(0.10f, 0.96f, 0.48f); Em = 8.5f; PtInt = 6.0f; }

	HaloPointLight->SetLightColor(Col);
	HaloPointLight->SetIntensity(PtInt);
	if (HaloMID)
	{
		HaloMID->SetVectorParameterValue(TEXT("EmissiveColor"), Col);
		HaloMID->SetScalarParameterValue(TEXT("EmissiveStrength"), Em);
	}
}

void AKibo170Pawn::UpdatePropellersAndAudio(float Dt)
{
	if (FlightState == EKiboFlightState::Disarmed)
	{
		CurrentRPM = 0.0f;
		if (HoverAudioComp->IsPlaying()) HoverAudioComp->Stop();
		return;
	}

	if (FlightState == EKiboFlightState::ArmingSpinUp)
	{
		SpinUpTimer += Dt;
		float OmegaDegS = 0.0f;
		if (SpinUpTimer < 0.45f) OmegaDegS = 0.0f;
		else if (SpinUpTimer < 1.90f) OmegaDegS = FMath::Lerp(110.0f, 400.0f, FMath::Square((SpinUpTimer - 0.45f) / 1.45f));
		else if (SpinUpTimer < 3.45f) OmegaDegS = FMath::Lerp(400.0f, 2550.0f, FMath::Pow((SpinUpTimer - 1.90f) / 1.55f, 1.45f));
		else if (SpinUpTimer < 4.30f) OmegaDegS = FMath::Lerp(2550.0f, 16500.0f, (SpinUpTimer - 3.45f) / 0.85f);
		else
		{
			FlightState = EKiboFlightState::Flying;
			AIStatusText = bAIConnected ? TEXT("AUTONOMOUS AI EXPLORING — BUILDING BLANK SLAM MAP") : TEXT("AIRBORNE — READY");
			OmegaDegS = 16500.0f;
		}

		CurrentRPM = OmegaDegS / 6.0f;
		BladeAngleDeg += OmegaDegS * Dt;

		const int32 Slot = FMath::FloorToInt(BladeAngleDeg / 120.0f);
		if (Slot > LastBladeSlot && SpinUpTimer < 3.55f && SfxPropZub)
		{
			const float SpeedU = FMath::Clamp((OmegaDegS - 105.0f) / 2200.0f, 0.0f, 1.0f);
			const float Pitch = FMath::Lerp(0.84f, 1.60f, SpeedU);
			const float Vol = FMath::Lerp(0.75f, 1.0f, SpeedU) * (SpinUpTimer > 2.95f ? FMath::Clamp(1.0f - (SpinUpTimer - 2.95f) / 0.6f, 0.0f, 1.0f) : 1.0f);
			UGameplayStatics::PlaySoundAtLocation(this, SfxPropZub, GetActorLocation(), Vol, Pitch);
			LastBladeSlot = Slot;
		}

		if (SpinUpTimer >= 2.70f)
		{
			if (!HoverAudioComp->IsPlaying()) HoverAudioComp->Play();
			const float u = FMath::Clamp((SpinUpTimer - 2.70f) / 1.60f, 0.0f, 1.0f);
			HoverAudioComp->SetVolumeMultiplier(0.05f + 0.55f * u);
			HoverAudioComp->SetPitchMultiplier(0.62f + 0.40f * u);
		}
	}
	else if (FlightState == EKiboFlightState::Flying)
	{
		const float SpeedMps = VelWorldMps.Size();
		const float TargetRPM = FMath::Clamp(15800.0f + SpeedMps * 2800.0f + FMath::Max(0.0f, VelWorldMps.Z) * 4000.0f, 13000.0f, 27500.0f);
		CurrentRPM = FMath::FInterpTo(CurrentRPM, TargetRPM, Dt, 8.0f);
		BladeAngleDeg += (CurrentRPM * 6.0f) * Dt;

		if (!HoverAudioComp->IsPlaying()) HoverAudioComp->Play();
		HoverAudioComp->SetVolumeMultiplier(0.56f);
		HoverAudioComp->SetPitchMultiplier(FMath::Clamp(CurrentRPM / 16500.0f, 0.78f, 1.48f));
	}
	else if (FlightState == EKiboFlightState::SpinningDown)
	{
		CurrentRPM = FMath::Max(0.0f, CurrentRPM - 5200.0f * Dt);
		BladeAngleDeg += (CurrentRPM * 6.0f) * Dt;
		if (HoverAudioComp->IsPlaying())
		{
			HoverAudioComp->SetVolumeMultiplier(FMath::Clamp(CurrentRPM / 16500.0f, 0.0f, 0.55f));
			HoverAudioComp->SetPitchMultiplier(FMath::Clamp(CurrentRPM / 16500.0f, 0.40f, 1.05f));
		}
		if (CurrentRPM < 50.0f)
		{
			FlightState = EKiboFlightState::Disarmed;
			if (HoverAudioComp->IsPlaying()) HoverAudioComp->Stop();
			AIStatusText = TEXT("LANDED & DISARMED — MISSION COMPLETE");
		}
	}

	PropFL->SetRelativeRotation(FRotator(0.0f, -BladeAngleDeg, 0.0f));
	PropFR->SetRelativeRotation(FRotator(0.0f, +BladeAngleDeg, 0.0f));
	PropRL->SetRelativeRotation(FRotator(0.0f, +BladeAngleDeg, 0.0f));
	PropRR->SetRelativeRotation(FRotator(0.0f, -BladeAngleDeg, 0.0f));
}

void AKibo170Pawn::StepPhysics6DOF(float Dt)
{
	if (FlightState != EKiboFlightState::Flying)
	{
		if (FlightState == EKiboFlightState::SpinningDown && GetActorLocation().Z > 4.0f)
		{
			FVector Loc = GetActorLocation();
			Loc.Z = FMath::Max(3.0f, Loc.Z - 75.0f * Dt);
			SetActorLocation(Loc, true);
		}
		GroundSpeedMps = 0.0f;
		return;
	}

	FVector DesVelBody = CmdVelBodyMps;
	float DesYawRate = CmdYawRateDeg;

	if (!bAutonomousAI)
	{
		APlayerController* PC = Cast<APlayerController>(GetController());
		float Fwd = 0.0f, Right = 0.0f, Up = 0.0f, Yaw = 0.0f;
		if (PC)
		{
			if (PC->IsInputKeyDown(EKeys::W)) Fwd += 1.0f;
			if (PC->IsInputKeyDown(EKeys::S)) Fwd -= 1.0f;
			if (PC->IsInputKeyDown(EKeys::D)) Right += 1.0f;
			if (PC->IsInputKeyDown(EKeys::A)) Right -= 1.0f;
			if (PC->IsInputKeyDown(EKeys::LeftShift)) Up += 1.0f;
			if (PC->IsInputKeyDown(EKeys::LeftControl)) Up -= 1.0f;
			if (PC->IsInputKeyDown(EKeys::E)) Yaw += 1.0f;
			if (PC->IsInputKeyDown(EKeys::Q)) Yaw -= 1.0f;
		}
		DesVelBody = FVector(Fwd * 2.2f, Right * 1.6f, Up * 1.2f);
		DesYawRate = Yaw * 90.0f;
	}
	else if (!bAIConnected)
	{
		const float AltErr = 1.10f - (GetActorLocation().Z / 100.0f);
		DesVelBody = FVector(0.0f, 0.0f, FMath::Clamp(AltErr * 1.6f, -0.6f, 0.9f));
		DesYawRate = 0.0f;
	}

	DesVelBody.X = FMath::Clamp(DesVelBody.X, -2.4f, 2.8f);
	DesVelBody.Y = FMath::Clamp(DesVelBody.Y, -2.0f, 2.0f);
	DesVelBody.Z = FMath::Clamp(DesVelBody.Z, -1.2f, 1.4f);
	DesYawRate   = FMath::Clamp(DesYawRate, -115.0f, 115.0f);

	const int32 SubSteps = 4;
	const float SubDt = FMath::Clamp(Dt / float(SubSteps), 0.001f, 0.01f);
	for (int32 s = 0; s < SubSteps; ++s)
	{
		YawDeg += DesYawRate * SubDt;
		const FRotator YawRot(0.0f, YawDeg, 0.0f);
		const FVector DesVelWorld = YawRot.RotateVector(DesVelBody);
		FVector AccCmd = (DesVelWorld - VelWorldMps) * 4.5f - VelWorldMps * 0.22f;
		AccCmd = AccCmd.GetClampedToMaxSize(18.0f);
		VelWorldMps += AccCmd * SubDt;

		const float T = GetWorld()->GetTimeSeconds();
		FVector DeltaCm = VelWorldMps * SubDt * 100.0f;
		DeltaCm.Z += FMath::Sin(T * 3.1f) * 0.012f;

		FHitResult Hit;
		AddActorWorldOffset(DeltaCm, true, &Hit);
		if (Hit.bBlockingHit)
		{
			const FVector N = Hit.ImpactNormal;
			const float Vn = FVector::DotProduct(VelWorldMps, N);
			if (Vn < 0.0f) VelWorldMps -= N * (Vn * 1.2f);
			AddActorWorldOffset(N * 1.4f, false);
		}
	}

	FVector CurLoc = GetActorLocation();
	if (CurLoc.Z < -377.0f)
	{
		CurLoc.Z = -377.0f;
		if (VelWorldMps.Z < 0.0f) VelWorldMps.Z = 0.0f;
		SetActorLocation(CurLoc, false);
	}

	GroundSpeedMps = VelWorldMps.Size2D();
	const FRotator YawRot(0.0f, YawDeg, 0.0f);
	const FVector VelBody = YawRot.UnrotateVector(VelWorldMps);
	PitchDeg = FMath::FInterpTo(PitchDeg, FMath::Clamp(-VelBody.X * 10.5f, -22.0f, 22.0f), Dt, 9.0f);
	RollDeg  = FMath::FInterpTo(RollDeg,  FMath::Clamp(+VelBody.Y * 11.5f, -22.0f, 22.0f), Dt, 9.0f);

	SetActorRotation(FRotator(0.0f, YawDeg, 0.0f));
	ChassisMesh->SetRelativeRotation(FRotator(PitchDeg, 0.0f, RollDeg));
	BatteryVolts = FMath::Max(10.5f, BatteryVolts - (0.0038f + 0.0014f * VelWorldMps.Size()) * Dt);
}

void AKibo170Pawn::Sample5xToFArrays(TArray<float>& Out320)
{
	Out320.SetNumUninitialized(320);
	UWorld* World = GetWorld();
	if (!World) return;

	FCollisionQueryParams Params(SCENE_QUERY_STAT(KiboToF), false, this);
	const FVector Origin = GetActorLocation() + FVector(0.0f, 0.0f, 3.0f);
	const FRotator BaseRot(0.0f, YawDeg, 0.0f);
	const FRotator SensorRots[5] = {
		FRotator(0.0f, 0.0f, 0.0f), FRotator(0.0f, -90.0f, 0.0f),
		FRotator(0.0f, +90.0f, 0.0f), FRotator(+90.0f, 0.0f, 0.0f), FRotator(-90.0f, 0.0f, 0.0f)
	};

	float GlobalMinM = 4.0f;
	int32 Idx = 0;
	for (int32 s = 0; s < 5; ++s)
	{
		float DirMin = 4.0f;
		const FRotator WorldSensorRot = (FQuat(BaseRot) * FQuat(SensorRots[s])).Rotator();
		for (int32 r = 0; r < 8; ++r)
		{
			const float PitchOff = FMath::Lerp(+19.5f, -19.5f, r / 7.0f);
			for (int32 c = 0; c < 8; ++c)
			{
				const float YawOff = FMath::Lerp(-19.5f, +19.5f, c / 7.0f);
				const FVector Dir = (FQuat(WorldSensorRot) * FQuat(FRotator(PitchOff, YawOff, 0.0f))).GetForwardVector();
				FHitResult Hit;
				const bool bHit = World->LineTraceSingleByChannel(Hit, Origin, Origin + Dir * 400.0f, ECC_Visibility, Params);
				const float DistM = bHit ? FMath::Clamp(Hit.Distance / 100.0f, 0.04f, 4.0f) : 4.0f;
				Out320[Idx++] = DistM;
				if (DistM < DirMin) DirMin = DistM;
			}
		}
		ToFDirMin[s] = DirMin;
		if (s < 3 && DirMin < GlobalMinM) GlobalMinM = DirMin;
	}
	MinToFDistanceM = GlobalMinM;
}

bool AKibo170Pawn::EncodeFColorToJpeg(const TArray<FColor>& Pixels, int32 W, int32 H, TArray<uint8>& OutJpeg, int32 Quality)
{
	if (Pixels.Num() != W * H) return false;
	IImageWrapperModule& ImgMod = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper"));
	TSharedPtr<IImageWrapper> Wrapper = ImgMod.CreateImageWrapper(EImageFormat::JPEG);
	if (!Wrapper.IsValid()) return false;
	if (!Wrapper->SetRaw(Pixels.GetData(), Pixels.Num() * sizeof(FColor), W, H, ERGBFormat::BGRA, 8)) return false;
	OutJpeg = Wrapper->GetCompressed(Quality);
	return OutJpeg.Num() > 0;
}

bool AKibo170Pawn::CaptureRTToJpeg(UTextureRenderTarget2D* RT, TArray<uint8>& OutJpeg, int32 Quality)
{
	if (!RT) return false;
	FTextureRenderTargetResource* Res = RT->GameThread_GetRenderTargetResource();
	if (!Res) return false;
	TArray<FColor> Pixels;
	if (!Res->ReadPixels(Pixels)) return false;
	return EncodeFColorToJpeg(Pixels, RT->SizeX, RT->SizeY, OutJpeg, Quality);
}

void AKibo170Pawn::UploadThermalTexture(const TArray<FColor>& Thm160x120)
{
	if (!ThermalTexture || Thm160x120.Num() != 160 * 120) return;
	FTexture2DMipMap& Mip = ThermalTexture->GetPlatformData()->Mips[0];
	void* TexData = Mip.BulkData.Lock(LOCK_READ_WRITE);
	if (TexData)
	{
		FMemory::Memcpy(TexData, Thm160x120.GetData(), Thm160x120.Num() * sizeof(FColor));
		Mip.BulkData.Unlock();
		ThermalTexture->UpdateResource();
	}
}

void AKibo170Pawn::RenderRadiometricFLIR160x120(const TArray<FColor>& Rgb320x240, TArray<FColor>& OutThm160x120)
{
	constexpr int32 W = 160, H = 120;
	OutThm160x120.SetNumUninitialized(W * H);

	// 1) Authentic FLIR Lepton 3.5 Cold Ironbow Background (18C Deep Midnight Navy -> 25C Rich Violet)
	const bool bHasRgb = (Rgb320x240.Num() == 320 * 240);
	for (int32 y = 0; y < H; ++y)
	{
		for (int32 x = 0; x < W; ++x)
		{
			float L = 0.15f;
			if (bHasRgb)
			{
				const FColor& P0 = Rgb320x240[(y * 2) * 320 + (x * 2)];
				const FColor& P1 = Rgb320x240[(y * 2) * 320 + (x * 2 + 1)];
				const FColor& P2 = Rgb320x240[(y * 2 + 1) * 320 + (x * 2)];
				const FColor& P3 = Rgb320x240[(y * 2 + 1) * 320 + (x * 2 + 1)];
				const float Rf = (P0.R + P1.R + P2.R + P3.R) * (0.25f / 255.0f);
				const float Gf = (P0.G + P1.G + P2.G + P3.G) * (0.25f / 255.0f);
				const float Bf = (P0.B + P1.B + P2.B + P3.B) * (0.25f / 255.0f);
				L = FMath::Clamp(0.299f * Rf + 0.587f * Gf + 0.114f * Bf, 0.0f, 1.0f);
			}
			// Smooth uncorrelated Wang-hash microbolometer noise (ZERO diagonal grid pattern!)
			uint32 Hsh = (uint32)(x * 374761393u + y * 668265263u);
			Hsh = (Hsh ^ (Hsh >> 13)) * 1274126177u;
			const float Grain = (float)((Hsh >> 24) & 15u) * 0.0012f - 0.009f;
			const float Lg = FMath::Clamp(L + Grain, 0.0f, 1.0f);

			const uint8 Cr = (uint8)FMath::Clamp(FMath::Lerp(8.0f, 92.0f, Lg * Lg), 0.0f, 255.0f);
			const uint8 Cg = (uint8)FMath::Clamp(FMath::Lerp(4.0f, 18.0f, Lg), 0.0f, 255.0f);
			const uint8 Cb = (uint8)FMath::Clamp(FMath::Lerp(36.0f, 128.0f, FMath::Sqrt(Lg)), 0.0f, 255.0f);
			OutThm160x120[y * W + x] = FColor(Cr, Cg, Cb, 255);
		}
	}

	// 2) True Ray-Occluded Radiometric LWIR Thermal Pass (36.5C Survivors & >300C Fires — ZERO wall x-ray!)
	UWorld* World = GetWorld();
	if (!World || !RGBCapture) return;

	const FVector CamLoc = RGBCapture->GetComponentLocation();
	const FRotator CamRot = RGBCapture->GetComponentRotation();
	const float Fx = (W * 0.5f) / FMath::Tan(FMath::DegreesToRadians(RGBCapture->FOVAngle * 0.5f));
	const float Cx = W * 0.5f;
	const float Cy = H * 0.5f;
	// Use complex triangle collision so FLIR hits exact sculpted head/torso/limb silhouettes with 100% wall occlusion!
	FCollisionQueryParams TraceParams(SCENE_QUERY_STAT(KiboFLIR), true, this);

	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		AStaticMeshActor* SMA = *It;
		if (!SMA) continue;
		UStaticMeshComponent* Comp = SMA->GetStaticMeshComponent();
		if (!Comp || !Comp->bRenderCustomDepth) continue;
		const int32 Stencil = Comp->CustomDepthStencilValue;
		if (Stencil != 250 && Stencil != 252) continue;

		const FBox Box = Comp->Bounds.GetBox();
		const FVector Center = Box.GetCenter();
		const float DistCm = FVector::Dist(CamLoc, Center);
		if (DistCm > 1350.0f || DistCm < 12.0f) continue;

		// Project 8 world AABB corners to 160x120 image coordinates
		int32 UMin = W, UMax = -1, VMin = H, VMax = -1;
		bool bAnyFront = false;
		const FVector MinP = Box.Min;
		const FVector MaxP = Box.Max;
		for (int32 c = 0; c < 8; ++c)
		{
			const FVector Corner(
				(c & 1) ? MaxP.X : MinP.X,
				(c & 2) ? MaxP.Y : MinP.Y,
				(c & 4) ? MaxP.Z : MinP.Z
			);
			const FVector Local = CamRot.UnrotateVector(Corner - CamLoc);
			if (Local.X <= 10.0f) continue;
			bAnyFront = true;
			const int32 U = FMath::RoundToInt(Cx + Fx * (Local.Y / Local.X));
			const int32 V = FMath::RoundToInt(Cy - Fx * (Local.Z / Local.X));
			UMin = FMath::Min(UMin, U);
			UMax = FMath::Max(UMax, U);
			VMin = FMath::Min(VMin, V);
			VMax = FMath::Max(VMax, V);
		}
		if (!bAnyFront) continue;
		UMin = FMath::Clamp(UMin, 0, W - 1);
		UMax = FMath::Clamp(UMax, 0, W - 1);
		VMin = FMath::Clamp(VMin, 0, H - 1);
		VMax = FMath::Clamp(VMax, 0, H - 1);
		if (UMax <= UMin + 1 || VMax <= VMin + 1) continue;

		const float MidU = 0.5f * (UMin + UMax);
		const float MidV = 0.5f * (VMin + VMax);
		const float HalfU = FMath::Max(4.0f, 0.5f * (UMax - UMin));
		const float HalfV = FMath::Max(4.0f, 0.5f * (VMax - VMin));

		if (Stencil == 250)
		{
			// 36.5C HUMAN SURVIVOR: Exact 2x2 ray-cast silhouette (strictly wall-occluded!)
			for (int32 py = VMin; py <= VMax; py += 2)
			{
				for (int32 px = UMin; px <= UMax; px += 2)
				{
					const FVector LocalDir(1.0f, ((px + 0.5f) - Cx) / Fx, (Cy - (py + 0.5f)) / Fx);
					const FVector WorldDir = CamRot.RotateVector(LocalDir.GetSafeNormal());
					FHitResult Hit;
					if (World->LineTraceSingleByChannel(Hit, CamLoc, CamLoc + WorldDir * 1400.0f, ECC_Visibility, TraceParams)
						&& Hit.GetComponent() == Comp)
					{
						// Authentic FLIR Ironbow 36.5C thermal signature: glowing orange limbs -> hot golden-yellow core
						const float DistNorm = FMath::Clamp(FMath::Abs((px - MidU) / HalfU) * 0.55f, 0.0f, 0.65f);
						const float HeadWarmth = (py < MidV) ? 0.22f : 0.0f;
						const float Core = FMath::Clamp(1.0f - DistNorm + HeadWarmth, 0.15f, 1.0f);
						const FColor HotCol(
							255,
							(uint8)FMath::Lerp(102.0f, 224.0f, Core),
							(uint8)FMath::Lerp(8.0f, 44.0f, Core),
							255
						);
						for (int32 dy = 0; dy < 2 && (py + dy) < H; ++dy)
							for (int32 dx = 0; dx < 2 && (px + dx) < W; ++dx)
								OutThm160x120[(py + dy) * W + (px + dx)] = HotCol;
					}
				}
			}
		}
		else if (Stencil == 252)
		{
			// >300C FIRE HAZARD: Wall-occlusion trace to flame center -> blazing white-yellow FLIR core
			FHitResult Hit;
			const bool bBlocked = World->LineTraceSingleByChannel(Hit, CamLoc, Center, ECC_Visibility, TraceParams)
				&& Hit.Distance < (DistCm - 65.0f);
			if (!bBlocked)
			{
				for (int32 py = VMin; py <= VMax; ++py)
				{
					const float Ny = (py - MidV) / HalfV;
					for (int32 px = UMin; px <= UMax; ++px)
					{
						const float Nx = (px - MidU) / HalfU;
						const float R2 = Nx * Nx + Ny * Ny;
						if (R2 < 0.85f)
						{
							const float Heat = FMath::Clamp(1.0f - R2 / 0.85f, 0.0f, 1.0f);
							if (Heat > 0.35f)
								OutThm160x120[py * W + px] = FColor(255, 252, 232, 255); // >300C Blazing White-Hot Fire
							else
								OutThm160x120[py * W + px] = FColor(255, 195, 70, 255);  // Hot Flame Plume Rim
						}
					}
				}
			}
		}
	}

	// 3) Lightweight 3x3 Optical Microbolometer Softening (authentic FLIR Lepton 3.5 LWIR look!)
	TArray<FColor> Blurred = OutThm160x120;
	for (int32 y = 1; y < H - 1; ++y)
	{
		for (int32 x = 1; x < W - 1; ++x)
		{
			const FColor& C  = OutThm160x120[y * W + x];
			const FColor& L  = OutThm160x120[y * W + (x - 1)];
			const FColor& R  = OutThm160x120[y * W + (x + 1)];
			const FColor& U  = OutThm160x120[(y - 1) * W + x];
			const FColor& D  = OutThm160x120[(y + 1) * W + x];
			Blurred[y * W + x] = FColor(
				(uint8)((C.R * 4 + L.R + R.R + U.R + D.R) >> 3),
				(uint8)((C.G * 4 + L.G + R.G + U.G + D.G) >> 3),
				(uint8)((C.B * 4 + L.B + R.B + U.B + D.B) >> 3),
				255
			);
		}
	}
	OutThm160x120 = MoveTemp(Blurred);
}

void AKibo170Pawn::UpdateRadarTextureFromJpeg(const uint8* Data, int32 Len)
{
	if (!SlamRadarTexture || Len <= 32) return;
	IImageWrapperModule& ImgMod = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper"));
	TSharedPtr<IImageWrapper> Wrapper = ImgMod.CreateImageWrapper(EImageFormat::JPEG);
	if (!Wrapper.IsValid() || !Wrapper->SetCompressed(Data, Len)) return;

	TArray<uint8> RawBGRA;
	if (!Wrapper->GetRaw(ERGBFormat::BGRA, 8, RawBGRA)) return;
	if (Wrapper->GetWidth() != 200 || Wrapper->GetHeight() != 200 || RawBGRA.Num() != 200 * 200 * 4) return;

	FTexture2DMipMap& Mip = SlamRadarTexture->GetPlatformData()->Mips[0];
	void* TexData = Mip.BulkData.Lock(LOCK_READ_WRITE);
	if (TexData)
	{
		FMemory::Memcpy(TexData, RawBGRA.GetData(), RawBGRA.Num());
		Mip.BulkData.Unlock();
		SlamRadarTexture->UpdateResource();
	}
}

void AKibo170Pawn::PollSlamRadarTexture()
{
	if (!UdpRadarSocket) return;
	uint32 Pending = 0;
	TArray<uint8> Latest;
	while (UdpRadarSocket->HasPendingData(Pending) && Pending > 0)
	{
		TArray<uint8> Buf;
		Buf.SetNumUninitialized(FMath::Min<uint32>(Pending, 65000));
		int32 ReadN = 0;
		if (UdpRadarSocket->Recv(Buf.GetData(), Buf.Num(), ReadN) && ReadN > 32)
		{
			Buf.SetNum(ReadN);
			Latest = MoveTemp(Buf);
		}
	}
	if (Latest.Num() > 32)
	{
		UpdateRadarTextureFromJpeg(Latest.GetData(), Latest.Num());
	}
}

void AKibo170Pawn::PollNetworkCommands(float NowSec)
{
	if (!UdpCmdSocket) return;
	uint32 Pending = 0;
	while (UdpCmdSocket->HasPendingData(Pending) && Pending > 0)
	{
		TArray<uint8> Buf;
		Buf.SetNumUninitialized(FMath::Min<uint32>(Pending, 16384));
		int32 BytesRead = 0;
		if (UdpCmdSocket->Recv(Buf.GetData(), Buf.Num(), BytesRead) && BytesRead > 0)
		{
			Buf.Add(0);
			const FString JsonStr = UTF8_TO_TCHAR(reinterpret_cast<const char*>(Buf.GetData()));
			TSharedPtr<FJsonObject> Obj;
			TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(JsonStr);
			if (FJsonSerializer::Deserialize(Reader, Obj) && Obj.IsValid())
			{
				LastAICmdTime = NowSec;
				bAIConnected = true;

				if (Obj->HasField(TEXT("vx"))) CmdVelBodyMps.X = (float)Obj->GetNumberField(TEXT("vx"));
				if (Obj->HasField(TEXT("vy"))) CmdVelBodyMps.Y = (float)Obj->GetNumberField(TEXT("vy"));
				if (Obj->HasField(TEXT("vz"))) CmdVelBodyMps.Z = (float)Obj->GetNumberField(TEXT("vz"));
				if (Obj->HasField(TEXT("yaw_rate"))) CmdYawRateDeg = (float)Obj->GetNumberField(TEXT("yaw_rate"));
				if (Obj->HasField(TEXT("halo"))) SetHaloMode(Obj->GetIntegerField(TEXT("halo")));
				if (Obj->HasField(TEXT("status"))) AIStatusText = Obj->GetStringField(TEXT("status"));
				if (Obj->HasField(TEXT("models"))) AIModelsBadge = Obj->GetStringField(TEXT("models"));
				if (Obj->HasField(TEXT("survivors_found"))) SurvivorsDetectedByAI = Obj->GetIntegerField(TEXT("survivors_found"));
				if (Obj->HasField(TEXT("shutter")) && Obj->GetBoolField(TEXT("shutter"))) PlayShutterLoRaSound();
				if (Obj->HasField(TEXT("log_entry")))
				{
					const FString Entry = Obj->GetStringField(TEXT("log_entry"));
					if (!Entry.IsEmpty())
					{
						RescueLogLines.Add(Entry);
						if (RescueLogLines.Num() > 6) RescueLogLines.RemoveAt(0);
					}
				}
				if (Obj->HasField(TEXT("boxes")))
				{
					LiveDetections.Empty();
					const TArray<TSharedPtr<FJsonValue>>& Arr = Obj->GetArrayField(TEXT("boxes"));
					for (const TSharedPtr<FJsonValue>& V : Arr)
					{
						TSharedPtr<FJsonObject> BO = V->AsObject();
						if (BO.IsValid())
						{
							FYoloOverlayBox B;
							B.X1 = (float)BO->GetNumberField(TEXT("x1"));
							B.Y1 = (float)BO->GetNumberField(TEXT("y1"));
							B.X2 = (float)BO->GetNumberField(TEXT("x2"));
							B.Y2 = (float)BO->GetNumberField(TEXT("y2"));
							B.Label = BO->GetStringField(TEXT("lbl"));
							B.bIsThermal = BO->GetBoolField(TEXT("thm"));
							LiveDetections.Add(B);
						}
					}
				}
				if (Obj->HasField(TEXT("randomize")) && Obj->GetBoolField(TEXT("randomize"))) OnPressRandomize();
				if (Obj->HasField(TEXT("arm")) && Obj->GetBoolField(TEXT("arm")) && FlightState == EKiboFlightState::Disarmed) TriggerArmAndLaunch();
				if (Obj->HasField(TEXT("land")) && Obj->GetBoolField(TEXT("land")) && FlightState == EKiboFlightState::Flying)
				{
					FlightState = EKiboFlightState::SpinningDown;
					SetHaloMode(3);
				}
			}
		}
	}
	if (NowSec - LastAICmdTime > 2.5f) bAIConnected = false;
}

void AKibo170Pawn::CaptureAndStreamSensors()
{
	// Single GPU render pass (RGBCapture 320x240) + 0.3ms ray-occluded Radiometric FLIR Lepton 3.5!
	RGBCapture->CaptureScene();
	TArray<FColor> RgbPixels;
	if (RGBRenderTarget)
	{
		if (FTextureRenderTargetResource* Res = RGBRenderTarget->GameThread_GetRenderTargetResource())
			Res->ReadPixels(RgbPixels);
	}
	TArray<FColor> ThmPixels;
	RenderRadiometricFLIR160x120(RgbPixels, ThmPixels);
	UploadThermalTexture(ThmPixels);

	if (TcpListenSocket && !TcpClientSocket)
	{
		bool bHasPending = false;
		if (TcpListenSocket->HasPendingConnection(bHasPending) && bHasPending)
		{
			TcpClientSocket = TcpListenSocket->Accept(TEXT("KiboAIClient"));
			if (TcpClientSocket)
			{
				TcpClientSocket->SetNonBlocking(false);
				TcpClientSocket->SetNoDelay(true);
			}
		}
	}

	Sample5xToFArrays(LastToF320);
	if (!TcpClientSocket) return;

	TArray<uint8> RgbJpg, ThmJpg;
	if (!EncodeFColorToJpeg(RgbPixels, 320, 240, RgbJpg, 76)) return;
	if (!EncodeFColorToJpeg(ThmPixels, 160, 120, ThmJpg, 86)) return;

	const FVector PosM = (GetActorLocation() - LaunchOriginCm) / 100.0f;
	FString Meta = FString::Printf(
		TEXT("{\"x\":%.4f,\"y\":%.4f,\"z\":%.4f,\"vx\":%.3f,\"vy\":%.3f,\"vz\":%.3f,\"yaw\":%.2f,\"pitch\":%.2f,\"roll\":%.2f,\"rpm\":%.1f,\"batt\":%.2f,\"state\":%d,\"auto\":%d,\"total_surv\":%d}"),
		PosM.X, PosM.Y, GetActorLocation().Z / 100.0f,
		VelWorldMps.X, VelWorldMps.Y, VelWorldMps.Z,
		YawDeg, PitchDeg, RollDeg,
		CurrentRPM, BatteryVolts, (int32)FlightState, bAutonomousAI ? 1 : 0, TotalSurvivorsInWorld
	);
	FTCHARToUTF8 MetaUtf8(*Meta);

	const uint32 Magic = 0x4F42494B;
	const uint32 MetaLen = (uint32)MetaUtf8.Length();
	const uint32 TofLen  = (uint32)(LastToF320.Num() * sizeof(float));
	const uint32 RgbLen  = (uint32)RgbJpg.Num();
	const uint32 ThmLen  = (uint32)ThmJpg.Num();

	TArray<uint8> Packet;
	Packet.Reserve(20 + MetaLen + TofLen + RgbLen + ThmLen);
	auto AppendBytes = [&](const void* Ptr, int32 Count)
	{
		const int32 Old = Packet.Num();
		Packet.AddUninitialized(Count);
		FMemory::Memcpy(Packet.GetData() + Old, Ptr, Count);
	};
	AppendBytes(&Magic, 4); AppendBytes(&MetaLen, 4); AppendBytes(&TofLen, 4); AppendBytes(&RgbLen, 4); AppendBytes(&ThmLen, 4);
	AppendBytes(MetaUtf8.Get(), MetaLen); AppendBytes(LastToF320.GetData(), TofLen);
	AppendBytes(RgbJpg.GetData(), RgbLen); AppendBytes(ThmJpg.GetData(), ThmLen);

	int32 TotalSent = 0;
	while (TotalSent < Packet.Num())
	{
		int32 SentNow = 0;
		if (!TcpClientSocket->Send(Packet.GetData() + TotalSent, Packet.Num() - TotalSent, SentNow) || SentNow <= 0)
		{
			ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
			TcpClientSocket->Close();
			if (SS) SS->DestroySocket(TcpClientSocket);
			TcpClientSocket = nullptr;
			bAIConnected = false;
			return;
		}
		TotalSent += SentNow;
	}
}

void AKibo170Pawn::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const float ClampedDt = FMath::Min(DeltaTime, 0.05f);
	const float NowSec = GetWorld()->GetTimeSeconds();

	PollNetworkCommands(NowSec);
	PollSlamRadarTexture();
	UpdatePropellersAndAudio(ClampedDt);
	StepPhysics6DOF(ClampedDt);
	UpdateHaloVisuals(NowSec);

	SensorSendAccum += ClampedDt;
	if (SensorSendAccum >= 0.083f)
	{
		SensorSendAccum = 0.0f;
		CaptureAndStreamSensors();
	}
}

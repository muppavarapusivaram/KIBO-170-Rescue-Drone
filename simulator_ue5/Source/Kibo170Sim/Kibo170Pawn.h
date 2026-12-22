#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "Kibo170Pawn.generated.h"

class UStaticMeshComponent;
class USpringArmComponent;
class UCameraComponent;
class USpotLightComponent;
class UPointLightComponent;
class USceneCaptureComponent2D;
class UTextureRenderTarget2D;
class UTexture2D;
class UAudioComponent;
class USoundWave;
class UMaterialInstanceDynamic;
class FSocket;

UENUM(BlueprintType)
enum class EKiboFlightState : uint8
{
	Disarmed,
	ArmingSpinUp,
	Flying,
	SpinningDown
};

USTRUCT(BlueprintType)
struct FYoloOverlayBox
{
	GENERATED_BODY()
	float X1 = 0.0f; // normalized 0..1
	float Y1 = 0.0f;
	float X2 = 0.0f;
	float Y2 = 0.0f;
	FString Label;
	bool bIsThermal = false;
};

UCLASS()
class KIBO170SIM_API AKibo170Pawn : public APawn
{
	GENERATED_BODY()

public:
	AKibo170Pawn();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|State")
	EKiboFlightState FlightState = EKiboFlightState::Disarmed;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|State")
	bool bAutonomousAI = true;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|State")
	bool bShowHUD = true;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|State")
	int32 ActiveCameraIndex = 1; // 1=Chase, 2=Macro, 3=FPV, 4=Thermal, 5=Orbit

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	float CurrentRPM = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	float BatteryVolts = 13.05f;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	float GroundSpeedMps = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	float MinToFDistanceM = 4.0f;

	// 5-direction live VL53L5CX minimum clearances (Front, Left, Right, Top, Bottom)
	float ToFDirMin[5] = { 4.0f, 4.0f, 4.0f, 4.0f, 4.0f };

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	FString AIStatusText = TEXT("INITIALIZING LOCAL AI BRAIN...");

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	FString AIModelsBadge = TEXT("YOLOv8n RGB + FLIR 36.5C + 3D SLAM");

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	int32 SurvivorsDetectedByAI = 0;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	int32 TotalSurvivorsInWorld = 12;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	bool bAIConnected = false;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Telemetry")
	int32 HaloMode = 0; // 0=Off, 1=Cyan, 2=Red/White Strobe, 3=Emerald

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Sensors")
	UTextureRenderTarget2D* ThermalRenderTarget = nullptr;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Sensors")
	UTexture2D* ThermalTexture = nullptr;

	UPROPERTY(BlueprintReadOnly, Category="KIBO170|Sensors")
	UTextureRenderTarget2D* RGBRenderTarget = nullptr;

	// Live SLAM Tactical Radar texture streamed from headless Python AI Brain into unified UE5 HUD!
	UPROPERTY(BlueprintReadOnly, Category="KIBO170|HUD")
	UTexture2D* SlamRadarTexture = nullptr;

	TArray<FYoloOverlayBox> LiveDetections;
	TArray<FString> RescueLogLines;

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void TriggerArmAndLaunch();

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void ResetToLaunchPad(FVector StartLoc, FRotator StartRot);

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void SetCameraMode(int32 ModeIdx);

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void SetHaloMode(int32 NewMode);

	UFUNCTION(BlueprintCallable, Category="KIBO170")
	void SetHeadlightsEnabled(bool bEnable);

	void PlayShutterLoRaSound();

protected:
	UPROPERTY(VisibleAnywhere) USceneComponent* DroneRoot = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* ChassisMesh = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* PropFL = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* PropFR = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* PropRL = nullptr;
	UPROPERTY(VisibleAnywhere) UStaticMeshComponent* PropRR = nullptr;

	UPROPERTY(VisibleAnywhere) USpotLightComponent* HeadlightLeft = nullptr;
	UPROPERTY(VisibleAnywhere) USpotLightComponent* HeadlightRight = nullptr;
	UPROPERTY(VisibleAnywhere) UPointLightComponent* HaloPointLight = nullptr;

	UPROPERTY(VisibleAnywhere) USpringArmComponent* ChaseSpringArm = nullptr;
	UPROPERTY(VisibleAnywhere) UCameraComponent* ChaseCamera = nullptr;
	UPROPERTY(VisibleAnywhere) UCameraComponent* MacroCamera = nullptr;
	UPROPERTY(VisibleAnywhere) UCameraComponent* FPVCamera = nullptr;
	UPROPERTY(VisibleAnywhere) USpringArmComponent* OrbitSpringArm = nullptr;
	UPROPERTY(VisibleAnywhere) UCameraComponent* OrbitCamera = nullptr;

	UPROPERTY(VisibleAnywhere) USceneCaptureComponent2D* RGBCapture = nullptr;
	UPROPERTY(VisibleAnywhere) USceneCaptureComponent2D* ThermalCapture = nullptr;

	UPROPERTY(VisibleAnywhere) UAudioComponent* HoverAudioComp = nullptr;
	UPROPERTY() USoundWave* SfxPropZub = nullptr;
	UPROPERTY() USoundWave* SfxArmChirp = nullptr;
	UPROPERTY() USoundWave* SfxShutterLoRa = nullptr;

	UPROPERTY() UMaterialInstanceDynamic* HaloMID = nullptr;
	UPROPERTY() UMaterialInstanceDynamic* HeadlightMID = nullptr;

private:
	FVector VelWorldMps = FVector::ZeroVector;
	FVector LaunchOriginCm = FVector::ZeroVector;
	float YawDeg = 0.0f;
	float RollDeg = 0.0f;
	float PitchDeg = 0.0f;
	float SpinUpTimer = 0.0f;
	float BladeAngleDeg = 12.0f;
	int32 LastBladeSlot = 0;
	bool bHeadlightsOn = true;

	FVector CmdVelBodyMps = FVector::ZeroVector;
	float CmdYawRateDeg = 0.0f;

	float OrbitYaw = -145.0f;
	float OrbitPitch = -22.0f;
	bool bOrbitDragging = false;

	// Networking: TCP 5555 Sensor Server, UDP 5556 Command Listener, UDP 5557 Live SLAM Radar Image
	FSocket* TcpListenSocket = nullptr;
	FSocket* TcpClientSocket = nullptr;
	FSocket* UdpCmdSocket = nullptr;
	FSocket* UdpRadarSocket = nullptr;
	float SensorSendAccum = 0.0f;
	float LastAICmdTime = -10.0f;
	TArray<float> LastToF320;

	void LoadAssetsAndMaterials();
	void InitNetworkSockets();
	void CloseNetworkSockets();
	void PollNetworkCommands(float NowSec);
	void PollSlamRadarTexture();
	void UpdateRadarTextureFromJpeg(const uint8* Data, int32 Len);
	void StepPhysics6DOF(float Dt);
	void UpdatePropellersAndAudio(float Dt);
	void UpdateHaloVisuals(float TimeSec);
	void Sample5xToFArrays(TArray<float>& Out320);
	void CaptureAndStreamSensors();
	void RenderRadiometricFLIR160x120(const TArray<FColor>& Rgb320x240, TArray<FColor>& OutThm160x120);
	void UploadThermalTexture(const TArray<FColor>& Thm160x120);
	bool EncodeFColorToJpeg(const TArray<FColor>& Pixels, int32 W, int32 H, TArray<uint8>& OutJpeg, int32 Quality = 78);
	bool CaptureRTToJpeg(UTextureRenderTarget2D* RT, TArray<uint8>& OutJpeg, int32 Quality = 74);

	void OnPressSpace();
	void OnPressToggleMode();
	void OnPressRandomize();
	void OnPressToggleHeadlights();
	void OnPressToggleHUD() { bShowHUD = !bShowHUD; }
	void OnCam1() { SetCameraMode(1); }
	void OnCam2() { SetCameraMode(2); }
	void OnCam3() { SetCameraMode(3); }
	void OnCam4() { SetCameraMode(4); }
	void OnCam5() { SetCameraMode(5); }
	void OnMouseX(float Val);
	void OnMouseY(float Val);
	void OnMouseRightDown() { bOrbitDragging = true; }
	void OnMouseRightUp() { bOrbitDragging = false; }
};

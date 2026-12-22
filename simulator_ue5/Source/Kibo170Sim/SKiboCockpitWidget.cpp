#include "SKiboCockpitWidget.h"
#include "Kibo170Pawn.h"
#include "KiboRescueGameMode.h"
#include "EarthquakeWorldGenerator.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Images/SImage.h"
#include "Styling/CoreStyle.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/Texture2D.h"
#include "Kismet/GameplayStatics.h"

void SKiboCockpitWidget::Construct(const FArguments& InArgs)
{
	Drone = InArgs._DronePawn;

	ThermalBrush.ImageSize = FVector2D(216.0f, 162.0f);
	RadarBrush.ImageSize   = FVector2D(172.0f, 172.0f);

	const FSlateBrush* WhiteBrush = FCoreStyle::Get().GetBrush("WhiteBrush");
	const FLinearColor GlassBg(0.025f, 0.038f, 0.065f, 0.80f);
	const FLinearColor GlassCard(0.018f, 0.028f, 0.050f, 0.86f);
	const FLinearColor AccentCyan(0.14f, 0.80f, 0.98f, 1.0f);
	const FLinearColor AccentOrange(0.98f, 0.48f, 0.12f, 1.0f);

	FSlateFontInfo TitleFont = FCoreStyle::GetDefaultFontStyle("Bold", 13);
	FSlateFontInfo BigFont   = FCoreStyle::GetDefaultFontStyle("Bold", 18);
	FSlateFontInfo BodyFont  = FCoreStyle::GetDefaultFontStyle("Regular", 10);
	FSlateFontInfo SmallBold = FCoreStyle::GetDefaultFontStyle("Bold", 9);
	FSlateFontInfo MonoFont  = FCoreStyle::GetDefaultFontStyle("Mono", 10);

	ChildSlot
	[
		SNew(SOverlay)

		// 0) Full-screen FLIR Thermal Mode when Cam 4 selected
		+ SOverlay::Slot()
		.HAlign(HAlign_Fill).VAlign(VAlign_Fill)
		[
			SNew(SImage)
			.Image(&ThermalBrush)
			.Visibility(this, &SKiboCockpitWidget::GetFullThermalVisibility)
		]

		// 1) TOP BAR: Left Brand & Live Mission Status | Right Clickable Camera & Action Pills
		+ SOverlay::Slot()
		.HAlign(HAlign_Fill).VAlign(VAlign_Top)
		.Padding(FMargin(18.0f, 14.0f, 18.0f, 0.0f))
		[
			SNew(SHorizontalBox)
			.Visibility(this, &SKiboCockpitWidget::GetHudVisibility)

			// Left Sleek Status Card
			+ SHorizontalBox::Slot().AutoWidth()
			[
				SNew(SBorder)
				.BorderImage(WhiteBrush)
				.BorderBackgroundColor(GlassBg)
				.Padding(FMargin(14.0f, 9.0f))
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("KIBO-170"))).Font(TitleFont).ColorAndOpacity(AccentOrange)
						]
						+ SHorizontalBox::Slot().AutoWidth().Padding(10.0f, 0.0f).VAlign(VAlign_Center)
						[
							SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetSurvivorsText).Font(TitleFont).ColorAndOpacity(FLinearColor(0.22f, 0.96f, 0.56f))
						]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetSeedText).Font(BodyFont).ColorAndOpacity(FLinearColor(0.65f, 0.74f, 0.85f))
						]
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.0f, 3.0f, 0.0f, 0.0f)
					[
						SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetStatusText).Font(BodyFont).ColorAndOpacity(this, &SKiboCockpitWidget::GetStatusColor)
					]
				]
			]

			+ SHorizontalBox::Slot().FillWidth(1.0f)[ SNew(SSpacer) ]

			// Right Interactive Camera & Action Pill Bar (Comfortable 1-click mouse OR keyboard!)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top)
			[
				SNew(SBorder)
				.BorderImage(WhiteBrush)
				.BorderBackgroundColor(GlassBg)
				.Padding(FMargin(8.0f, 6.0f))
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)[ MakeCamButton(TEXT("1 Chase"), 1) ]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)[ MakeCamButton(TEXT("2 Macro"), 2) ]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)[ MakeCamButton(TEXT("3 FPV"),   3) ]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)[ MakeCamButton(TEXT("4 FLIR"),  4) ]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)[ MakeCamButton(TEXT("5 Orbit"), 5) ]
					+ SHorizontalBox::Slot().AutoWidth().Padding(8.0f, 0.0f, 2.0f, 0.0f)
					[
						SNew(SButton)
						.ButtonColorAndOpacity(FLinearColor(0.10f, 0.34f, 0.55f, 0.95f))
						.OnClicked(this, &SKiboCockpitWidget::OnClickToggleMode)
						[
							SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetModeButtonText).Font(SmallBold).ColorAndOpacity(FLinearColor::White)
						]
					]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)
					[
						SNew(SButton)
						.ButtonColorAndOpacity(FLinearColor(0.28f, 0.20f, 0.42f, 0.95f))
						.OnClicked(this, &SKiboCockpitWidget::OnClickRandomize)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("New Building [R]"))).Font(SmallBold).ColorAndOpacity(FLinearColor::White)
						]
					]
					+ SHorizontalBox::Slot().AutoWidth().Padding(2.0f, 0.0f)
					[
						SNew(SButton)
						.ButtonColorAndOpacity(FLinearColor(0.16f, 0.22f, 0.30f, 0.95f))
						.OnClicked(this, &SKiboCockpitWidget::OnClickToggleLights)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("Lights [F]"))).Font(SmallBold).ColorAndOpacity(FLinearColor::White)
						]
					]
				]
			]
		]

		// 2) CLEAN WELCOME / MISSION LAUNCH BANNER (Only visible when Disarmed on pad!)
		+ SOverlay::Slot()
		.HAlign(HAlign_Center).VAlign(VAlign_Bottom)
		.Padding(FMargin(0.0f, 0.0f, 0.0f, 210.0f))
		[
			SNew(SBorder)
			.BorderImage(WhiteBrush)
			.BorderBackgroundColor(FLinearColor(0.02f, 0.035f, 0.06f, 0.88f))
			.Padding(FMargin(26.0f, 16.0f))
			.Visibility(this, &SKiboCockpitWidget::GetWelcomeVisibility)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
				[
					SNew(STextBlock)
					.Text(FText::FromString(TEXT("KIBO-170 AUTONOMOUS DISASTER RESCUE SIMULATOR")))
					.Font(BigFont).ColorAndOpacity(FLinearColor::White)
				]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.0f, 4.0f, 0.0f, 12.0f)
				[
					SNew(STextBlock)
					.Text(FText::FromString(TEXT("12-Room Randomized Earthquake Complex  |  Real Neural Pilot + YOLOv8 + 36.5C FLIR + Blank-Map SLAM")))
					.Font(BodyFont).ColorAndOpacity(FLinearColor(0.72f, 0.82f, 0.94f))
				]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().Padding(6.0f, 0.0f)
					[
						SNew(SButton)
						.ButtonColorAndOpacity(FLinearColor(0.92f, 0.36f, 0.06f, 1.0f))
						.ContentPadding(FMargin(20.0f, 9.0f))
						.OnClicked(this, &SKiboCockpitWidget::OnClickLaunch)
						[
							SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetLaunchButtonText).Font(TitleFont).ColorAndOpacity(FLinearColor::White)
						]
					]
					+ SHorizontalBox::Slot().AutoWidth().Padding(6.0f, 0.0f)
					[
						SNew(SButton)
						.ButtonColorAndOpacity(FLinearColor(0.14f, 0.24f, 0.36f, 1.0f))
						.ContentPadding(FMargin(16.0f, 9.0f))
						.OnClicked(this, &SKiboCockpitWidget::OnClickRandomize)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("RANDOMIZE NEW BUILDING [R]"))).Font(TitleFont).ColorAndOpacity(FLinearColor::White)
						]
					]
				]
			]
		]

		// 3) BOTTOM BAR: Left Compact Telemetry & Rescue Log | Right Compact Dual FLIR + SLAM Radar
		+ SOverlay::Slot()
		.HAlign(HAlign_Fill).VAlign(VAlign_Bottom)
		.Padding(FMargin(18.0f, 0.0f, 18.0f, 14.0f))
		[
			SNew(SHorizontalBox)
			.Visibility(this, &SKiboCockpitWidget::GetHudVisibility)

			// Bottom-Left Telemetry + Survivor Event Feed
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)
			[
				SNew(SBorder)
				.BorderImage(WhiteBrush)
				.BorderBackgroundColor(GlassCard)
				.Padding(FMargin(14.0f, 10.0f))
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetTelemetryText).Font(MonoFont).ColorAndOpacity(FLinearColor(0.92f, 0.96f, 1.0f))
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.0f, 6.0f, 0.0f, 2.0f)
					[
						SNew(STextBlock).Text(FText::FromString(TEXT("LIVE SURVIVOR RESCUE LOG"))).Font(SmallBold).ColorAndOpacity(AccentCyan)
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBox).WidthOverride(420.0f)
						[
							SNew(STextBlock).Text(this, &SKiboCockpitWidget::GetRescueLogText).Font(MonoFont).ColorAndOpacity(FLinearColor(0.32f, 0.95f, 0.62f))
						]
					]
				]
			]

			+ SHorizontalBox::Slot().FillWidth(1.0f)[ SNew(SSpacer) ]

			// Bottom-Right Sleek Dual Sensor Deck (FLIR Thermal + Live 2D SLAM Radar)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)
			[
				SNew(SBorder)
				.BorderImage(WhiteBrush)
				.BorderBackgroundColor(GlassCard)
				.Padding(FMargin(10.0f, 8.0f))
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().Padding(0.0f, 0.0f, 10.0f, 0.0f)
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("FLIR LEPTON 3.5 THERMAL"))).Font(SmallBold).ColorAndOpacity(AccentOrange)
						]
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SBox).WidthOverride(216.0f).HeightOverride(162.0f)
							[
								SNew(SImage).Image(&ThermalBrush)
							]
						]
					]
					+ SHorizontalBox::Slot().AutoWidth()
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().Padding(0.0f, 0.0f, 0.0f, 4.0f)
						[
							SNew(STextBlock).Text(FText::FromString(TEXT("LIVE 3D SLAM RADAR"))).Font(SmallBold).ColorAndOpacity(FLinearColor(0.25f, 0.95f, 0.62f))
						]
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SBox).WidthOverride(162.0f).HeightOverride(162.0f)
							[
								SNew(SImage).Image(&RadarBrush)
							]
						]
					]
				]
			]
		]
	];
}

TSharedRef<SWidget> SKiboCockpitWidget::MakeCamButton(const FString& Label, int32 CamIdx)
{
	return SNew(SButton)
		.ButtonColorAndOpacity_Lambda([this, CamIdx]()
		{
			const bool bActive = Drone.IsValid() && Drone->ActiveCameraIndex == CamIdx;
			return bActive ? FLinearColor(0.95f, 0.44f, 0.10f, 1.0f) : FLinearColor(0.10f, 0.15f, 0.22f, 0.92f);
		})
		.OnClicked_Lambda([this, CamIdx]()
		{
			if (Drone.IsValid()) Drone->SetCameraMode(CamIdx);
			return FReply::Handled();
		})
		[
			SNew(STextBlock).Text(FText::FromString(Label)).Font(FCoreStyle::GetDefaultFontStyle("Bold", 9)).ColorAndOpacity(FLinearColor::White)
		];
}

void SKiboCockpitWidget::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
	if (Drone.IsValid())
	{
		if (Drone->ThermalTexture && ThermalBrush.GetResourceObject() != Drone->ThermalTexture)
			ThermalBrush.SetResourceObject(Drone->ThermalTexture);
		if (Drone->SlamRadarTexture && RadarBrush.GetResourceObject() != Drone->SlamRadarTexture)
			RadarBrush.SetResourceObject(Drone->SlamRadarTexture);
	}
}

FText SKiboCockpitWidget::GetStatusText() const
{
	if (!Drone.IsValid()) return FText::GetEmpty();
	return FText::FromString(Drone->AIStatusText);
}

FText SKiboCockpitWidget::GetSurvivorsText() const
{
	if (!Drone.IsValid()) return FText::GetEmpty();
	return FText::FromString(FString::Printf(TEXT("SURVIVORS: %d / %d"), Drone->SurvivorsDetectedByAI, Drone->TotalSurvivorsInWorld));
}

FText SKiboCockpitWidget::GetSeedText() const
{
	if (!Drone.IsValid() || !Drone->GetWorld()) return FText::GetEmpty();
	int32 Seed = 2048;
	if (AKiboRescueGameMode* GM = Cast<AKiboRescueGameMode>(UGameplayStatics::GetGameMode(Drone->GetWorld())))
		if (GM->WorldGen) Seed = GM->WorldGen->CurrentSeed;
	return FText::FromString(FString::Printf(TEXT("|  SEED #%d  |  [H] Hide HUD"), Seed));
}

FText SKiboCockpitWidget::GetTelemetryText() const
{
	if (!Drone.IsValid()) return FText::GetEmpty();
	const float Alt = Drone->GetActorLocation().Z / 100.0f;
	const TCHAR* FloorTag = (Alt < -0.55f) ? TEXT("L1 UNDERGROUND") : TEXT("L0 GROUND");
	return FText::FromString(FString::Printf(
		TEXT("RPM %5.0f  |  SPD %.1f m/s  |  ALT %+.2fm [%s]  |  BATT %.2fV  |  TOF %.1fm"),
		Drone->CurrentRPM, Drone->GroundSpeedMps, Alt, FloorTag, Drone->BatteryVolts, Drone->MinToFDistanceM));
}

FText SKiboCockpitWidget::GetModeButtonText() const
{
	if (!Drone.IsValid()) return FText::FromString(TEXT("AI MODE"));
	return FText::FromString(Drone->bAutonomousAI ? TEXT("AI PILOT [A/M]") : TEXT("MANUAL [A/M]"));
}

FText SKiboCockpitWidget::GetLaunchButtonText() const
{
	if (!Drone.IsValid()) return FText::FromString(TEXT("LAUNCH MISSION"));
	return FText::FromString(Drone->FlightState == EKiboFlightState::Disarmed ? TEXT("LAUNCH AI MISSION [SPACE]") : TEXT("RETURN & LAND [SPACE]"));
}

FText SKiboCockpitWidget::GetRescueLogText() const
{
	if (!Drone.IsValid() || Drone->RescueLogLines.Num() == 0)
		return FText::FromString(TEXT("Scanning collapsed rooms via Neural Pilot + YOLOv8 + FLIR 36.5C..."));
	FString Joined;
	for (int32 i = 0; i < Drone->RescueLogLines.Num(); ++i)
	{
		if (i > 0) Joined += TEXT("\n");
		Joined += Drone->RescueLogLines[i];
	}
	return FText::FromString(Joined);
}

FSlateColor SKiboCockpitWidget::GetStatusColor() const
{
	if (!Drone.IsValid()) return FLinearColor::White;
	if (Drone->HaloMode == 2) return FLinearColor(1.0f, 0.30f, 0.22f);
	return Drone->bAIConnected ? FLinearColor(0.28f, 0.90f, 1.0f) : FLinearColor(0.98f, 0.72f, 0.22f);
}

EVisibility SKiboCockpitWidget::GetHudVisibility() const
{
	return (Drone.IsValid() && Drone->bShowHUD) ? EVisibility::Visible : EVisibility::Collapsed;
}

EVisibility SKiboCockpitWidget::GetWelcomeVisibility() const
{
	return (Drone.IsValid() && Drone->bShowHUD && Drone->FlightState == EKiboFlightState::Disarmed) ? EVisibility::Visible : EVisibility::Collapsed;
}

EVisibility SKiboCockpitWidget::GetFullThermalVisibility() const
{
	return (Drone.IsValid() && Drone->ActiveCameraIndex == 4) ? EVisibility::Visible : EVisibility::Collapsed;
}

FReply SKiboCockpitWidget::OnClickLaunch()
{
	if (Drone.IsValid())
	{
		if (Drone->FlightState == EKiboFlightState::Disarmed) Drone->TriggerArmAndLaunch();
		else if (Drone->FlightState == EKiboFlightState::Flying) { Drone->FlightState = EKiboFlightState::SpinningDown; Drone->SetHaloMode(3); }
	}
	return FReply::Handled();
}

FReply SKiboCockpitWidget::OnClickRandomize()
{
	if (Drone.IsValid() && Drone->GetWorld())
	{
		if (AKiboRescueGameMode* GM = Cast<AKiboRescueGameMode>(UGameplayStatics::GetGameMode(Drone->GetWorld())))
			GM->RandomizeWorldAndResetDrone();
	}
	return FReply::Handled();
}

FReply SKiboCockpitWidget::OnClickToggleMode()
{
	if (Drone.IsValid()) Drone->bAutonomousAI = !Drone->bAutonomousAI;
	return FReply::Handled();
}

FReply SKiboCockpitWidget::OnClickToggleLights()
{
	if (Drone.IsValid()) Drone->SetHeadlightsEnabled(true);
	return FReply::Handled();
}

FReply SKiboCockpitWidget::OnClickToggleHUD()
{
	if (Drone.IsValid()) Drone->bShowHUD = !Drone->bShowHUD;
	return FReply::Handled();
}

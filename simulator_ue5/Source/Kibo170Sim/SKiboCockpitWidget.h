#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
#include "Styling/SlateBrush.h"

class AKibo170Pawn;

/**
 * Modern Sleek AAA Glassmorphism Unreal Slate Cockpit UI (replaces old bitmap debug HUD!).
 * Features anti-aliased crisp Roboto typography, clickable camera & mission buttons,
 * clean non-intrusive floating cards, live FLIR Thermal + Live SLAM Radar, and Welcome Launch Overlay.
 */
class SKiboCockpitWidget : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SKiboCockpitWidget) : _DronePawn(nullptr) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AKibo170Pawn>, DronePawn)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	virtual void Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime) override;

private:
	TWeakObjectPtr<AKibo170Pawn> Drone;
	FSlateBrush ThermalBrush;
	FSlateBrush RadarBrush;

	TSharedRef<SWidget> MakeCamButton(const FString& Label, int32 CamIdx);

	FText GetStatusText() const;
	FText GetSurvivorsText() const;
	FText GetTelemetryText() const;
	FText GetSeedText() const;
	FText GetModeButtonText() const;
	FText GetLaunchButtonText() const;
	FText GetRescueLogText() const;
	FSlateColor GetStatusColor() const;
	EVisibility GetHudVisibility() const;
	EVisibility GetWelcomeVisibility() const;
	EVisibility GetFullThermalVisibility() const;

	FReply OnClickLaunch();
	FReply OnClickRandomize();
	FReply OnClickToggleMode();
	FReply OnClickToggleLights();
	FReply OnClickToggleHUD();
};

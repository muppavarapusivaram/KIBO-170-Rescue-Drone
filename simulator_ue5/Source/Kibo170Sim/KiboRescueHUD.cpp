#include "KiboRescueHUD.h"
#include "Kibo170Pawn.h"
#include "SKiboCockpitWidget.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Canvas.h"
#include "Widgets/SWeakWidget.h"

void AKiboRescueHUD::BeginPlay()
{
	Super::BeginPlay();

	if (GEngine && GEngine->GameViewport)
	{
		AKibo170Pawn* Drone = Cast<AKibo170Pawn>(GetOwningPawn());
		CockpitWidget = SNew(SKiboCockpitWidget).DronePawn(Drone);
		GEngine->GameViewport->AddViewportWidgetContent(
			SNew(SWeakWidget).PossiblyNullContent(CockpitWidget.ToSharedRef()),
			10
		);
	}
}

void AKiboRescueHUD::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (GEngine && GEngine->GameViewport && CockpitWidget.IsValid())
	{
		GEngine->GameViewport->RemoveAllViewportWidgets();
	}
	CockpitWidget.Reset();
	Super::EndPlay(EndPlayReason);
}

void AKiboRescueHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas) return;

	AKibo170Pawn* Drone = Cast<AKibo170Pawn>(GetOwningPawn());
	if (!Drone || !Drone->bShowHUD) return;

	// Draw ONLY crisp live YOLOv8 / FLIR bounding boxes over FPV ([3]) or FLIR ([4]) views!
	if ((Drone->ActiveCameraIndex == 3 || Drone->ActiveCameraIndex == 4) && Drone->LiveDetections.Num() > 0)
	{
		const float W = Canvas->ClipX;
		const float H = Canvas->ClipY;
		UFont* SmallFont = GEngine ? GEngine->GetSmallFont() : nullptr;

		for (const FYoloOverlayBox& B : Drone->LiveDetections)
		{
			const float X1 = B.X1 * W, Y1 = B.Y1 * H;
			const float BW = (B.X2 - B.X1) * W, BH = (B.Y2 - B.Y1) * H;
			const FLinearColor Col = B.bIsThermal ? FLinearColor(1.0f, 0.52f, 0.08f) : FLinearColor(0.20f, 0.98f, 0.48f);
			DrawLine(X1, Y1, X1 + BW, Y1, Col, 2.5f);
			DrawLine(X1 + BW, Y1, X1 + BW, Y1 + BH, Col, 2.5f);
			DrawLine(X1 + BW, Y1 + BH, X1, Y1 + BH, Col, 2.5f);
			DrawLine(X1, Y1 + BH, X1, Y1, Col, 2.5f);
			DrawRect(FLinearColor(0.02f, 0.03f, 0.06f, 0.82f), X1, FMath::Max(6.0f, Y1 - 22.0f), 205.0f, 20.0f);
			DrawText(B.Label, Col, X1 + 6.0f, FMath::Max(8.0f, Y1 - 20.0f), SmallFont, 0.92f);
		}
	}
}

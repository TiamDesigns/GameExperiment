#include "NTCoalTestHud.h"

#include "Components/InputComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "NTCoalFireLooks.h"
#include "NTTrain.h"

namespace
{
	const FName AddCoalBox(TEXT("AddCoal"));
	const FLinearColor PanelColor(0.0f, 0.0f, 0.0f, 0.65f);
	const FLinearColor EmptyColor(0.12f, 0.12f, 0.12f, 1.0f);
	const FLinearColor BlueColor(0.1f, 0.4f, 1.0f, 1.0f);

	// The panel is designed for a screen 1080 pixels high and scales with it.
	constexpr float DesignHeight = 1080.0f;
	constexpr float PanelWidth = 560.0f;
	constexpr float PanelHeight = 390.0f;
	constexpr float Margin = 30.0f;
	constexpr float BarWidth = PanelWidth - Margin * 2.0f;
	constexpr float BarHeight = 26.0f;
}

ANTCoalTestGameMode::ANTCoalTestGameMode()
{
	HUDClass = ANTCoalTestHud::StaticClass();
}

void ANTCoalTestHud::BeginPlay()
{
	Super::BeginPlay();

	APlayerController* Player = GetOwningPlayerController();
	if (!Player)
	{
		return;
	}
	Player->bShowMouseCursor = true;
	Player->bEnableClickEvents = true;
	FInputModeGameAndUI InputMode;
	InputMode.SetHideCursorDuringCapture(false);
	Player->SetInputMode(InputMode);

	// FAKE(3.3): A key and a button add coal until a character can shovel it.
	EnableInput(Player);
	InputComponent->BindKey(EKeys::F, IE_Pressed, this, &ANTCoalTestHud::AddCoal);
}

void ANTCoalTestHud::NotifyHitBoxClick(FName BoxName)
{
	Super::NotifyHitBoxClick(BoxName);
	if (BoxName == AddCoalBox)
	{
		AddCoal();
	}
}

void ANTCoalTestHud::AddCoal()
{
	if (ANTTrain* Found = FindTrain())
	{
		Found->AddCoal();
	}
}

ANTTrain* ANTCoalTestHud::FindTrain()
{
	if (!Train)
	{
		TActorIterator<ANTTrain> It(GetWorld());
		Train = It ? *It : nullptr;
	}
	return Train;
}

void ANTCoalTestHud::DrawHUD()
{
	Super::DrawHUD();
	if (!FindTrain() || !Train->UsesCoal())
	{
		return;
	}

	const FNTCoalFire& Fire = Train->GetCoalFire();
	const FNTCoalSettings& Settings = Fire.GetSettings();
	const float Scale = Canvas->SizeY / DesignHeight;
	const float Left = 40.0f;
	const float Top = 40.0f;
	const float X = Left + Margin;

	const auto Rect = [this, Scale](const FLinearColor& Color, float RectX, float RectY, float Width, float Height)
	{
		DrawRect(Color, RectX * Scale, RectY * Scale, Width * Scale, Height * Scale);
	};
	const auto Text = [this, Scale](const FString& Words, const FLinearColor& Color, float TextX, float TextY, float Size)
	{
		UFont* Font = GEngine->GetLargeFont();
		DrawText(Words, Color, TextX * Scale, TextY * Scale, Font, Size * Scale / Font->GetMaxCharHeight());
	};
	const auto Bar = [&Rect, X](float Share, const FLinearColor& Color, float BarY)
	{
		Rect(EmptyColor, X, BarY, BarWidth, BarHeight);
		Rect(Color, X, BarY, BarWidth * FMath::Clamp(Share, 0.0f, 1.0f), BarHeight);
	};

	FString StateWords;
	FLinearColor StateColor = UNTCoalFireLooks::GetFireColor(Fire.GetState());
	switch (Fire.GetState())
	{
	case ENTFireState::Out:
		StateWords = Fire.GetSpeedCmPerSecond() > 0.0f ? TEXT("NO COAL: coasting") : TEXT("NO COAL: stopped");
		StateColor = FLinearColor::White;
		break;
	case ENTFireState::Burning:
		StateWords = Fire.GetPeakProgress() > 0.0f ? TEXT("BURNING: turning blue...") : TEXT("BURNING");
		StateColor = FLinearColor(1.0f, 0.35f, 0.05f);
		break;
	case ENTFireState::Peak:
		StateWords = TEXT("PEAK BURN");
		StateColor = BlueColor;
		break;
	case ENTFireState::Smothered:
		StateWords = TEXT("SMOTHERED: too much coal");
		StateColor = FLinearColor(0.8f, 0.08f, 0.05f);
		break;
	}

	Rect(PanelColor, Left, Top, PanelWidth, PanelHeight);
	Text(StateWords, StateColor, X, Top + 16.0f, 34.0f);

	Text(FString::Printf(TEXT("Coal %.1f / %d   (blue zone %.0f to %.0f)"), Fire.GetCoal(), Settings.MaxCoal, Settings.PeakMinCoal, Settings.PeakMaxCoal),
		FLinearColor::White, X, Top + 68.0f, 24.0f);
	const float CoalBarY = Top + 98.0f;
	Bar(Fire.GetCoal() / Settings.MaxCoal, StateColor, CoalBarY);
	// The frame marks where the coal has to stay.
	const float ZoneX = X + BarWidth * Settings.PeakMinCoal / Settings.MaxCoal;
	const float ZoneWidth = BarWidth * (Settings.PeakMaxCoal - Settings.PeakMinCoal) / Settings.MaxCoal;
	Rect(BlueColor, ZoneX, CoalBarY - 5.0f, ZoneWidth, 5.0f);
	Rect(BlueColor, ZoneX, CoalBarY + BarHeight, ZoneWidth, 5.0f);
	Rect(BlueColor, ZoneX - 2.0f, CoalBarY - 5.0f, 4.0f, BarHeight + 10.0f);
	Rect(BlueColor, ZoneX + ZoneWidth - 2.0f, CoalBarY - 5.0f, 4.0f, BarHeight + 10.0f);

	Text(FString::Printf(TEXT("Speed %.1f m/s"), Fire.GetSpeedCmPerSecond() / 100.0f), FLinearColor::White, X, Top + 142.0f, 24.0f);
	Bar(Fire.GetSpeedCmPerSecond() / FMath::Max(1.0f, Fire.GetTopSpeedCmPerSecond()), FLinearColor(0.8f, 0.8f, 0.8f), Top + 172.0f);

	Text(FString::Printf(TEXT("Extra momentum %.0f s"), Fire.GetExtraMomentumSeconds()), FLinearColor::White, X, Top + 212.0f, 24.0f);
	Bar(Fire.GetExtraMomentumSeconds() / FMath::Max(1.0f, Settings.MaxExtraMomentumSeconds), BlueColor, Top + 242.0f);

	const FVector2D ButtonAt(X, Top + 296.0f);
	const FVector2D ButtonSize(BarWidth, 66.0f);
	const bool bHasRoom = Fire.GetCoal() + 1.0f <= Settings.MaxCoal;
	Rect(bHasRoom ? FLinearColor(0.75f, 0.28f, 0.03f) : FLinearColor(0.2f, 0.2f, 0.2f), ButtonAt.X, ButtonAt.Y, ButtonSize.X, ButtonSize.Y);
	Text(bHasRoom ? TEXT("ADD COAL  (click, or press F)") : TEXT("FULL"), FLinearColor::White, X + 20.0f, ButtonAt.Y + 16.0f, 32.0f);
	AddHitBox(ButtonAt * Scale, ButtonSize * Scale, AddCoalBox, true);
}

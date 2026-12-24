#include "NTHeroTestHud.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "GameFramework/PlayerController.h"
#include "NTHeroCharacter.h"
#include "../Train/NTTrain.h"

namespace
{
	constexpr float HeroDesignHeight = 1080.0f;
	constexpr float HeroPanelWidth = 560.0f;
	constexpr float HeroPanelHeight = 470.0f;
	const FLinearColor HeroPanelColor(0.0f, 0.0f, 0.0f, 0.65f);
	const FLinearColor DoneColor(0.25f, 0.9f, 0.35f);
	const FLinearColor MarkerColor(0.1f, 1.0f, 0.9f);
}

ANTHeroTestGameMode::ANTHeroTestGameMode()
{
	HUDClass = ANTHeroTestHud::StaticClass();
	DefaultPawnClass = ANTHeroCharacter::StaticClass();
}

void ANTHeroTestHud::DrawHUD()
{
	Super::DrawHUD();
	const ANTHeroCharacter* Hero = Cast<ANTHeroCharacter>(GetOwningPawn());
	if (!Hero || !Hero->GetTrain())
	{
		return;
	}
	Goals.Update(*Hero);

	const float Scale = Canvas->SizeY / HeroDesignHeight;
	const float Left = Canvas->SizeX / Scale - HeroPanelWidth - 40.0f;
	const float X = Left + 30.0f;
	float Y = 40.0f;
	UFont* Font = GEngine->GetLargeFont();
	const auto Text = [&](const FString& Words, const FLinearColor& Color, float Size, float AtX, float AtY)
	{
		DrawText(Words, Color, AtX * Scale, AtY * Scale, Font, Size * Scale / Font->GetMaxCharHeight());
	};
	const auto Line = [&](const FString& Words, const FLinearColor& Color, float Size)
	{
		Text(Words, Color, Size, X, Y);
		Y += Size + 8.0f;
	};

	DrawRect(HeroPanelColor, Left * Scale, Y * Scale, HeroPanelWidth * Scale, HeroPanelHeight * Scale);
	Y += 16.0f;
	Line(Goals.IsAllDone() ? TEXT("TEST DONE: well played") : TEXT("MINI PLAYER TEST"), Goals.IsAllDone() ? DoneColor : FLinearColor::White, 34.0f);

	const auto Goal = [&](ENTTestGoal Which, const FString& Words)
	{
		const bool bDone = Goals.IsDone(Which);
		Line(FString::Printf(TEXT("[%s] %s"), bDone ? TEXT("x") : TEXT("  "), *Words), bDone ? DoneColor : FLinearColor::White, 24.0f);
	};
	Goal(ENTTestGoal::GrabCoal, TEXT("Run over coal to pick it up"));
	Goal(ENTTestGoal::ClimbOn, TEXT("Climb a yellow ladder"));
	Goal(ENTTestGoal::FeedFire, TEXT("Feed the fire at the front"));
	Goal(ENTTestGoal::WalkEveryPlatform, FString::Printf(TEXT("Walk every platform while moving (%d/%d)"), Goals.GetPlatformsWalked(), Hero->GetTrain()->GetCarCount()));
	Goal(ENTTestGoal::RunOutAndBack, TEXT("Leave the moving train, grab coal, get back on"));
	Y += 12.0f;
	Line(FString::Printf(TEXT("Carrying %d / %d coal"), Hero->GetCarriedCoal(), Hero->GetSettings().MaxCarriedCoal), FLinearColor(1.0f, 0.6f, 0.2f), 28.0f);
	Y += 8.0f;
	const FLinearColor Quiet(0.75f, 0.75f, 0.75f);
	Line(TEXT("WASD or left stick: run     Space or A: jump, let go"), Quiet, 20.0f);
	Line(TEXT("E or X: climb, feed the fire     Mouse wheel: zoom"), Quiet, 20.0f);
	Line(TEXT("R or Y: back to the train     F: free coal (shortcut)"), Quiet, 20.0f);

	// From this high up the character is small, so an arrow shows where they are.
	const FVector Head = Hero->GetActorLocation() + FVector(0.0f, 0.0f, 130.0f);
	const FVector Seen = Project(Head);
	if (Seen.Z <= 0.0f)
	{
		return;
	}
	for (int32 Row = 0; Row < 12; ++Row)
	{
		const float HalfWidth = (Row + 1) * Scale;
		DrawRect(MarkerColor, Seen.X - HalfWidth, Seen.Y - (Row + 1) * 1.5f * Scale, HalfWidth * 2.0f, 1.5f * Scale + 1.0f);
	}

	FString Prompt;
	switch (Hero->GetAvailableAction())
	{
	case ENTHeroAction::ClimbUp:
		Prompt = TEXT("E: climb up");
		break;
	case ENTHeroAction::ClimbDown:
		Prompt = TEXT("E: climb down");
		break;
	case ENTHeroAction::FeedFire:
		Prompt = TEXT("E: add coal");
		break;
	default:
		return;
	}
	const float PromptX = Seen.X / Scale + 24.0f;
	const float PromptY = Seen.Y / Scale - 36.0f;
	DrawRect(HeroPanelColor, (PromptX - 8.0f) * Scale, (PromptY - 4.0f) * Scale, 170.0f * Scale, 38.0f * Scale);
	Text(Prompt, MarkerColor, 26.0f, PromptX, PromptY);
}

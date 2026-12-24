#include "NTHeroPreviewGameMode.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "NTDeckHero.h"
#include "NTHeroCamera.h"
#include "NTTrainDeck.h"
#include "../Train/NTTrain.h"
#include "../Train/NTTrainCamera.h"

ANTHeroPreviewGameMode::ANTHeroPreviewGameMode()
{
	DefaultPawnClass = nullptr;
}

void ANTHeroPreviewGameMode::StartPlay()
{
	Super::StartPlay();

	// The train builds its cars when play begins, so the preview can't start before that.
	StartPreview(GetWorld()->GetFirstPlayerController());
}

void ANTHeroPreviewGameMode::HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer)
{
	// This replaces the usual start, which would look for a pawn and a start point. Players who join early wait for StartPlay.
	if (GetWorld()->HasBegunPlay())
	{
		StartPreview(NewPlayer);
	}
}

void ANTHeroPreviewGameMode::StartPreview(APlayerController* Player)
{
	if (!Player || Player->GetPawn())
	{
		return;
	}

	UWorld* World = GetWorld();
	TActorIterator<ANTTrain> Train(World);
	if (!Train || Train->GetCarCount() == 0)
	{
		UE_LOG(LogTemp, Warning, TEXT("The hero camera preview needs a level with a train."));
		return;
	}

	ANTTrainDeck* Deck = World->SpawnActor<ANTTrainDeck>();
	Deck->SetTrain(*Train);

	// Start on the last car, so the first run forward crosses the whole train.
	FNTDeckSpot Start;
	Start.CarIndex = Train->GetCarCount() - 1;
	ANTDeckHero* Hero = World->SpawnActor<ANTDeckHero>();
	Hero->SetDeck(Deck, Start);

	// Look the same way as the camera that the level already has.
	TActorIterator<ANTTrainCamera> TrainCamera(World);
	const FRotator Facing(0.0, TrainCamera ? TrainCamera->GetActorRotation().Yaw : 0.0, 0.0);
	ANTHeroCamera* Camera = World->SpawnActor<ANTHeroCamera>(FVector::ZeroVector, Facing);
	Camera->SetHeroes({ Hero });

	// Otherwise the level's own camera takes over as soon as the player gets the hero.
	Player->bAutoManageActiveCameraTarget = false;
	Player->Possess(Hero);
	Player->SetViewTarget(Camera);
}

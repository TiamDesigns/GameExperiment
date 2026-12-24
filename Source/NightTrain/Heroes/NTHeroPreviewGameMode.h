#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "NTHeroPreviewGameMode.generated.h"

/**
 * Tries out the hero camera in any level that has a train, without changing the level.
 * Start it by adding ?game=/Script/NightTrain.NTHeroPreviewGameMode to the level's name.
 * It is a preview for one player. The normal game doesn't use it.
 */
UCLASS()
class NIGHTTRAIN_API ANTHeroPreviewGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ANTHeroPreviewGameMode();

	virtual void StartPlay() override;
	virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override;

private:
	/** Adds a deck, a hero and the camera, and gives them to the player. Logs a warning if the level has no train. */
	void StartPreview(APlayerController* Player);
};

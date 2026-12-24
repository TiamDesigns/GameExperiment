#pragma once

#include "CoreMinimal.h"
#include "NTHeroTestGoals.h"
#include "../Train/NTCoalTestHud.h"
#include "NTHeroTestHud.generated.h"

class UFont;

/**
 * The panel of the mini player test: its steps, the controls and what the action button does now, next to the coal panel.
 * It is a test tool, so its words are English only and are not in the text table.
 */
UCLASS()
class NIGHTTRAIN_API ANTHeroTestHud : public ANTCoalTestHud
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;

private:
	FNTHeroTestGoals Goals;
};

/** Starts the mini player test with a character the player controls. Set it as the game mode of a test level. */
UCLASS()
class NIGHTTRAIN_API ANTHeroTestGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ANTHeroTestGameMode();
};

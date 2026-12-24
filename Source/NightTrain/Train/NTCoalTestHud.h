#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "NTCoalTestHud.generated.h"

class ANTTrain;

/**
 * A panel for testing coal without a player character: an Add Coal button and the numbers behind the fire.
 * It is a test tool, so its words are English only and are not in the text table.
 */
UCLASS()
class NIGHTTRAIN_API ANTCoalTestHud : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override;
	virtual void NotifyHitBoxClick(FName BoxName) override;

private:
	void AddCoal();
	ANTTrain* FindTrain();

	UPROPERTY(Transient)
	TObjectPtr<ANTTrain> Train;
};

/** Shows the coal test panel. Set it as the game mode of a test level. */
UCLASS()
class NIGHTTRAIN_API ANTCoalTestGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ANTCoalTestGameMode();
};

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "NTHeroSettings.generated.h"

/**
 * One row of Content/NightTrain/Data/HeroSettings.csv: how a character moves and works around the train.
 * Edit the CSV and re-import it. Don't edit the Data Table by hand.
 */
USTRUCT(BlueprintType)
struct FNTHeroSettings : public FTableRowBase
{
	GENERATED_BODY()

	/** How fast a character runs. A higher value makes it easier to catch the train. Keep it above the train's speed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hero", meta = (ClampMin = "0"))
	float RunCmPerSecond = 600.0f;

	/** How fast a character climbs. A higher value gets them on and off sooner. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hero", meta = (ClampMin = "10"))
	float ClimbCmPerSecond = 300.0f;

	/** How fast a jump starts. A higher value jumps higher. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hero", meta = (ClampMin = "0"))
	float JumpCmPerSecond = 420.0f;

	/** How far a character can reach a ladder or the fire. A higher value is more forgiving. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hero", meta = (ClampMin = "10"))
	float ReachCm = 140.0f;

	/** Most coal a character can carry. A higher value needs fewer trips outside. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Hero", meta = (ClampMin = "1"))
	int32 MaxCarriedCoal = 8;
};

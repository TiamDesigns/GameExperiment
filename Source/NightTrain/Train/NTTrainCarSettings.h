#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "NTTrainCarSettings.generated.h"

/**
 * One row of Content/NightTrain/Data/TrainCarSettings.csv: the sizes of the cars and their platforms.
 * Edit the CSV and re-import it. Don't edit the Data Table by hand.
 * Wider or longer cars need gentler curves, or the platforms of two cars touch on the inside of a bend.
 */
USTRUCT(BlueprintType)
struct FNTTrainCarSettings : public FTableRowBase
{
	GENERATED_BODY()

	/** Width of every car and its platform. A higher value gives battles more room and needs gentler curves. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "300"))
	float WidthCm = 500.0f;

	/** Length of a carriage and its platform. A higher value gives battles more room and makes the train cut curves more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "300"))
	float CarriageLengthCm = 800.0f;

	/** Length of the engine, with its nose. A higher value makes its platform longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "600"))
	float EngineLengthCm = 1050.0f;

	/** Length of the front of the engine, where the fire is. A higher value makes the engine's platform shorter. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "200"))
	float EngineNoseCm = 250.0f;

	/** Empty space between two cars, crossed by a bridge. A higher value allows sharper curves. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "0"))
	float GapCm = 150.0f;

	/** Height of the platforms above the rails. A higher value makes the ladders longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Cars", meta = (ClampMin = "150"))
	float PlatformHeightCm = 300.0f;
};

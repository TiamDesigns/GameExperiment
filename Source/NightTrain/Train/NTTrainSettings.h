#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "NTTrainSettings.generated.h"

/**
 * One row of Content/NightTrain/Data/TrainSettings.csv.
 * Edit the CSV and re-import it. Don't edit the Data Table by hand.
 */
USTRUCT(BlueprintType)
struct FNTTrainSettings : public FTableRowBase
{
	GENERATED_BODY()

	/** How fast the train moves. A higher value makes it harder for someone outside to catch up. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Train", meta = (ClampMin = "0"))
	float SpeedCmPerSecond = 400.0f;

	/** Carriages behind the engine. A higher value makes the train longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Train", meta = (ClampMin = "0"))
	int32 CarriageCount = 3;

	/** Length of the engine and of each carriage. A higher value makes the train cut curves more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Train", meta = (ClampMin = "100"))
	float CarLengthCm = 600.0f;

	/** Empty space between two cars. A higher value spreads the train out. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Train", meta = (ClampMin = "0"))
	float CarGapCm = 80.0f;
};

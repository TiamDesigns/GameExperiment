#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "NTCoalSettings.generated.h"

/**
 * One row of Content/NightTrain/Data/CoalSettings.csv.
 * Edit the CSV and re-import it. Don't edit the Data Table by hand.
 * The train's top speed is SpeedCmPerSecond in TrainSettings.csv.
 */
USTRUCT(BlueprintType)
struct FNTCoalSettings : public FTableRowBase
{
	GENERATED_BODY()

	/** Most coal the engine can hold. A higher value lets the player prepare for a longer time away. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Coal", meta = (ClampMin = "1"))
	int32 MaxCoal = 10;

	/** How long one coal burns with a normal fire. A higher value means less shoveling. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Coal", meta = (ClampMin = "0.1"))
	float SecondsPerCoal = 3.0f;

	/** Seconds from standing still to top speed. A higher value makes the train feel heavier. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Momentum", meta = (ClampMin = "0.1"))
	float SpeedUpSeconds = 5.0f;

	/** Seconds from top speed to standing still after the coal runs out. A higher value forgives an empty fire for longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Momentum", meta = (ClampMin = "0.1"))
	float CoastSeconds = 8.0f;

	/** Least coal that can reach peak burn. A higher value makes the blue zone smaller and peak burn harder. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0"))
	float PeakMinCoal = 5.0f;

	/** Most coal that can reach peak burn. More than this smothers the fire. A higher value makes the blue zone larger and peak burn easier. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0"))
	float PeakMaxCoal = 8.0f;

	/** How long the coal must stay in the blue zone before peak burn starts. A higher value makes peak burn harder. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0"))
	float PeakBuildSeconds = 3.0f;

	/** How long one coal burns during peak burn. A higher value makes the coal last longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0.1"))
	float PeakSecondsPerCoal = 6.0f;

	/** How many times longer the train coasts while it has extra momentum. A higher value gives more time away from the fire. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "1"))
	float ExtraMomentumTimes = 4.0f;

	/** Seconds of extra momentum saved by each second of peak burn. A higher value rewards short peak burns more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0"))
	float ExtraMomentumPerSecond = 2.0f;

	/** Most seconds of extra momentum that can be saved. A higher value rewards long peak burns more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Peak Burn", meta = (ClampMin = "0"))
	float MaxExtraMomentumSeconds = 20.0f;
};

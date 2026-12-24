#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "NTTrainCameraSettings.generated.h"

/**
 * One row of Content/NightTrain/Data/TrainCameraSettings.csv.
 * Edit the CSV and re-import it. Don't edit the Data Table by hand.
 */
USTRUCT(BlueprintType)
struct FNTTrainCameraSettings : public FTableRowBase
{
	GENERATED_BODY()

	/** Distance from the camera to the middle of the train when zoomed out. A higher value shows more ground and makes characters smaller. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "500"))
	float DistanceCm = 8200.0f;

	/** Distance from the camera to a character when zoomed all the way in. A higher value shows more around them. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "300"))
	float CloseDistanceCm = 1800.0f;

	/** How steeply the camera looks down. A higher value is closer to a map view. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "20", ClampMax = "85"))
	float DownAngleDegrees = 50.0f;

	/** Width of the view. A higher value shows more ground and bends the edges of the picture more. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "20", ClampMax = "100"))
	float FieldOfViewDegrees = 60.0f;

	/** How quickly the camera catches up with the train. A higher value follows more tightly and feels stiffer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "0.1"))
	float FollowSpeed = 3.0f;
};

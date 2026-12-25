#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraActor.h"
#include "../Train/NTTrainCameraSettings.h"
#include "NTHeroCamera.generated.h"

/**
 * The view during play: it follows the heroes from 25 meters instead of watching the whole train.
 * Like ANTTrainCamera, it never turns, so "up" on the controls keeps the same direction on every curve.
 * UNTHeroCameraSubsystem adds it to a level. Don't place one by hand.
 */
UCLASS(NotPlaceable)
class NIGHTTRAIN_API ANTHeroCamera : public ACameraActor
{
	GENERATED_BODY()

public:
	ANTHeroCamera(const FObjectInitializer& ObjectInitializer);

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Chooses who to follow and jumps to the middle of them. An empty list leaves the camera where it is. */
	void SetHeroes(const TArray<AActor*>& NewHeroes);

	/** Returns true if the camera already follows exactly these actors, in this order. */
	bool IsFollowing(const TArray<AActor*>& Others) const;

	/** Moves the camera toward the middle of the heroes. Does nothing without heroes. */
	void FollowHeroes(float DeltaSeconds);

	/** Zooms in for positive steps and out for negative ones. It stops at the closest and furthest distance. */
	void AddZoomSteps(float Steps);

	/** Returns the distance to the middle of the heroes that the camera is at or moving toward, in centimeters. */
	float GetWantedDistanceCm() const { return WantedDistanceCm; }

private:
	/** Finds the middle of the heroes. Returns false if there is nobody left to follow. */
	bool FindMiddle(FVector& OutMiddle) const;

	/** The same settings as the train camera, but closer and quicker to follow. */
	UPROPERTY(EditAnywhere, Category = "Camera")
	FNTTrainCameraSettings Settings;

	/** Closest distance for zooming in. A higher value keeps more of the train in view. */
	UPROPERTY(EditAnywhere, Category = "Camera", meta = (ClampMin = "300"))
	float ClosestDistanceCm = 1500.0f;

	/** Furthest distance for zooming out. A higher value shows more of the train and makes heroes smaller. */
	UPROPERTY(EditAnywhere, Category = "Camera", meta = (ClampMin = "500"))
	float FurthestDistanceCm = 8200.0f;

	/** Everyone who must stay in the picture. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<AActor>> Heroes;

	/** The point the camera looks at, which trails a little behind the heroes. */
	FVector LookAt = FVector::ZeroVector;
	float WantedDistanceCm = 0.0f;
	float DistanceCm = 0.0f;
};

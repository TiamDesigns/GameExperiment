#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraActor.h"
#include "../Train/NTTrainCameraSettings.h"
#include "NTHeroCamera.generated.h"

/**
 * A closer view that follows the heroes instead of the whole train.
 * Like ANTTrainCamera, it never turns, so "up" on the controls keeps the same direction on every curve.
 */
UCLASS()
class NIGHTTRAIN_API ANTHeroCamera : public ACameraActor
{
	GENERATED_BODY()

public:
	ANTHeroCamera(const FObjectInitializer& ObjectInitializer);

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Chooses who to follow and jumps to the middle of them. An empty list leaves the camera where it is. */
	void SetHeroes(const TArray<AActor*>& NewHeroes);

	/** Moves the camera toward the middle of the heroes. Does nothing without heroes. */
	void FollowHeroes(float DeltaSeconds);

	/** Returns the distance to the middle of the heroes, in centimeters. */
	float GetDistanceCm() const { return Settings.DistanceCm; }

private:
	/** Finds where the camera should be. Returns false if there is nobody left to follow. */
	bool FindWantedLocation(FVector& OutLocation) const;

	/** The same settings as the train camera, but closer and quicker to follow. */
	UPROPERTY(EditAnywhere, Category = "Camera")
	FNTTrainCameraSettings Settings;

	/** Everyone who must stay in the picture. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<AActor>> Heroes;
};

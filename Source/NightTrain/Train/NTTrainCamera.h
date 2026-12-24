#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraActor.h"
#include "Engine/DataTable.h"
#include "NTTrainCameraSettings.h"
#include "NTTrainCamera.generated.h"

class ANTTrain;

/**
 * The shared view: it looks down at the train and follows it.
 * Set Auto Activate for Player to Player 0 on the one in the level, or the game won't use it.
 * It never turns, so "up" on the controls keeps the same direction on every curve.
 */
UCLASS()
class NIGHTTRAIN_API ANTTrainCamera : public ACameraActor
{
	GENERATED_BODY()

public:
	ANTTrainCamera(const FObjectInitializer& ObjectInitializer);

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Chooses the train to follow and jumps to it. Passing null leaves the camera where it is. */
	void SetTrain(ANTTrain* NewTrain);

	/** Moves the camera toward the train. Does nothing without a train. */
	void FollowTrain(float DeltaSeconds);

	/**
	 * Zooms in on an actor for positive steps and back out to the whole train for negative ones.
	 * Zoomed in, the view follows the actor. The view starts zoomed out.
	 */
	UFUNCTION(BlueprintCallable, Category = "Camera")
	void ZoomIn(float Steps, const AActor* NewCloseUp);

private:
	void LoadSettings();
	void JumpToTrain();
	FVector GetWantedLocation() const;

	/** The train this camera follows. */
	UPROPERTY(EditAnywhere, Category = "Camera")
	TObjectPtr<ANTTrain> Train;

	/** The row of camera settings to use. If it's empty, the default values in code are used. */
	UPROPERTY(EditAnywhere, Category = "Camera", meta = (RowType = "/Script/NightTrain.NTTrainCameraSettings"))
	FDataTableRowHandle SettingsRow;

	UPROPERTY(Transient)
	FNTTrainCameraSettings Settings;

	/** Who the view follows when zoomed in. */
	UPROPERTY(Transient)
	TObjectPtr<const AActor> CloseUp;

	/** 0 shows the whole train and 1 is closest to CloseUp. */
	float WantedZoom = 0.0f;
	float Zoom = 0.0f;
};

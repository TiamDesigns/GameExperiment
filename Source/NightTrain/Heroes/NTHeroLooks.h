#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "NTHeroLooks.generated.h"

/** Everything a character's looks need to know. The rules fill it in, and the looks only show it. */
USTRUCT(BlueprintType)
struct FNTHeroPose
{
	GENERATED_BODY()

	/** Speed over whatever the character stands on, so someone standing on a moving train has none. */
	UPROPERTY(BlueprintReadOnly, Category = "Hero")
	float SpeedCmPerSecond = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Hero")
	bool bClimbing = false;

	UPROPERTY(BlueprintReadOnly, Category = "Hero")
	bool bInAir = false;

	/** Pieces of coal in the arms. */
	UPROPERTY(BlueprintReadOnly, Category = "Hero")
	int32 CarriedCoal = 0;
};

/**
 * What a character looks like. The character works without it, and never asks it anything.
 * A finished hero model replaces the block figure by making its own class of this and choosing it in LooksClass on the character.
 */
UCLASS(Abstract, Blueprintable)
class NIGHTTRAIN_API UNTHeroLooks : public USceneComponent
{
	GENERATED_BODY()

public:
	/** Makes the parts. Called once. The component sits at the character's feet, facing X. */
	virtual void Build() {}

	/** Shows this pose. Called every frame. */
	virtual void ShowPose(const FNTHeroPose& Pose, float DeltaSeconds) { OnShowPose(Pose, DeltaSeconds); }

protected:
	/** The same as ShowPose, for looks made in a Blueprint. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Hero")
	void OnShowPose(const FNTHeroPose& Pose, float DeltaSeconds);
};

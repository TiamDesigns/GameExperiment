#pragma once

#include "CoreMinimal.h"
#include "../Train/NTTrain.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "NTHeroMovement.generated.h"

/**
 * Walking and climbing on a moving train.
 * Unreal already carries a character along with the block they stand on. This adds the ladders,
 * landing on something that moves, and getting out of the way of the train.
 */
UCLASS()
class NIGHTTRAIN_API UNTHeroMovement : public UCharacterMovementComponent
{
	GENERATED_BODY()

public:
	UNTHeroMovement();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Chooses the train to climb on and to keep out of the way of. May be null. */
	void SetTrain(ANTTrain* NewTrain) { Train = NewTrain; }

	/** Climbs a whole ladder, up from the ground or down from the platform, while the train moves. Does nothing without a train. */
	void StartClimb(const FNTLadder& NewLadder);

	/** Lets go of the ladder and drops away from the train, keeping its speed. */
	void LetGo();

	bool IsClimbing() const { return MovementMode == MOVE_Custom; }

	/** Returns true if the climb goes up. Only means something while climbing. */
	bool IsClimbingUp() const { return bClimbUp; }

protected:
	virtual void PhysCustom(float DeltaTime, int32 Iterations) override;
	virtual void SetPostLandedPhysics(const FHitResult& Hit) override;

private:
	float GetHalfHeightCm() const;
	FVector GetClimbLocation() const;

	UPROPERTY(Transient)
	TObjectPtr<ANTTrain> Train;

	FNTLadder Ladder;
	bool bClimbUp = true;

	/** Height of the feet above the rails. */
	float ClimbHeightCm = 0.0f;

	/** Distance of the middle of the body out from the side of the car. Negative is on the platform. */
	float ClimbOutCm = 0.0f;

	/** The feet stop here on the way down. */
	float ClimbBottomCm = 0.0f;

	/** What is left of the step from where the climb started, so the character doesn't jump to the ladder. */
	FVector StartOffset = FVector::ZeroVector;
};

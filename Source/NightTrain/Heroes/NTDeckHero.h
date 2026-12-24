#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "NTTrainDeck.h"
#include "NTDeckHero.generated.h"

class UStaticMeshComponent;

/**
 * A stand-in hero, 1.8 meters tall, that walks on the train's deck.
 * It isn't the real hero. It exists so the camera has someone to follow.
 */
UCLASS()
class NIGHTTRAIN_API ANTDeckHero : public APawn
{
	GENERATED_BODY()

public:
	ANTDeckHero();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Stands the hero on a deck. Passing null leaves the hero where it is. */
	void SetDeck(ANTTrainDeck* NewDeck, const FNTDeckSpot& StartSpot);

	/**
	 * Walks for one frame and moves with the train. Does nothing without a deck.
	 * The direction is in world space, and a length of 1 is full speed.
	 */
	void WalkOnDeck(const FVector& WorldDirection, float DeltaSeconds);

	/** Returns where the hero stands on the train. */
	const FNTDeckSpot& GetSpot() const { return Spot; }

	/** Returns the walking speed in centimeters per second. */
	float GetSpeedCmPerSecond() const { return SpeedCmPerSecond; }

private:
	/** Returns the pressed direction, turned to match the view, or zero if nobody controls this hero. */
	FVector GetWantedDirection() const;

	/** Running speed, compared with the deck. A higher value crosses the train sooner. */
	UPROPERTY(EditAnywhere, Category = "Hero", meta = (ClampMin = "0"))
	float SpeedCmPerSecond = 600.0f;

	UPROPERTY(VisibleAnywhere, Category = "Hero")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "Hero")
	TObjectPtr<UStaticMeshComponent> Head;

	UPROPERTY(Transient)
	TObjectPtr<ANTTrainDeck> Deck;

	UPROPERTY(Transient)
	FNTDeckSpot Spot;
};

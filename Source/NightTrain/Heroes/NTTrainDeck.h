#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "NTTrainDeck.generated.h"

class ANTTrain;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

/** A place on top of one car. It is relative to the car, so the train carries whoever stands there. */
USTRUCT()
struct FNTDeckSpot
{
	GENERATED_BODY()

	/** Which car. Car 0 is the engine. */
	UPROPERTY()
	int32 CarIndex = 0;

	/** Centimeters from the middle of the car: X toward the engine, Y to the right. */
	UPROPERTY()
	FVector2D OffsetCm = FVector2D::ZeroVector;
};

/**
 * A flat walkway over the tops of all cars, with a narrower gangway across each gap.
 * It draws plain plates, because the block engine has no flat top to stand on.
 */
UCLASS()
class NIGHTTRAIN_API ANTTrainDeck : public AActor
{
	GENERATED_BODY()

public:
	ANTTrainDeck();

	virtual void Tick(float DeltaSeconds) override;

	/** Puts the deck on a train. Passing null leaves the deck where it is and stops anyone from walking. */
	void SetTrain(ANTTrain* NewTrain);

	/** Moves the plates onto the cars. Does nothing without a train. */
	void FollowTrain();

	/** Returns true if the deck has a train with at least one car. */
	bool HasCars() const;

	/** Returns the world position of a spot. The deck must have cars, and the spot must be on one of them. */
	FVector GetLocation(const FNTDeckSpot& Spot) const;

	/**
	 * Returns where a walk in a world direction ends, in centimeters.
	 * It stops at the edges, and pushing against the end of a car slides toward the gangway.
	 * Keep each step shorter than the gap between two cars. Without cars it returns the same spot.
	 */
	FNTDeckSpot Walk(const FNTDeckSpot& From, const FVector& WorldMoveCm) const;

	/** Returns how far from the middle of a car the last standing place before the gap is, in centimeters. */
	float GetCarEndCm() const;

private:
	float GetCarSpacingCm() const;
	float GetCarLengthCm() const;
	void RebuildPlates();
	UStaticMeshComponent* AddPlate(const FVector& SizeCm, const FLinearColor& Color);

	/** Height of the walkway above the rails. A higher value lifts heroes further above the block cars. */
	UPROPERTY(EditAnywhere, Category = "Deck", meta = (ClampMin = "0"))
	float DeckHeightCm = 325.0f;

	/** Half the width of the walkway. A higher value gives heroes more room to the sides. */
	UPROPERTY(EditAnywhere, Category = "Deck", meta = (ClampMin = "50"))
	float DeckHalfWidthCm = 130.0f;

	/** Half the width of the gangway between two cars. A higher value makes crossing easier. */
	UPROPERTY(EditAnywhere, Category = "Deck", meta = (ClampMin = "40"))
	float GangwayHalfWidthCm = 80.0f;

	/** How far heroes stay from every edge. A higher value keeps their feet further from the drop. */
	UPROPERTY(EditAnywhere, Category = "Deck", meta = (ClampMin = "0"))
	float EdgeMarginCm = 30.0f;

	UPROPERTY(Transient)
	TObjectPtr<ANTTrain> Train;

	/** One plate for each car, then one for each gap. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> Plates;

	UPROPERTY()
	TObjectPtr<UStaticMesh> PlateMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> PlateMaterial;
};

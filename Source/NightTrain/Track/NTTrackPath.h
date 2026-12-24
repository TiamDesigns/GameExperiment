#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "NTTrackPath.generated.h"

class UInstancedStaticMeshComponent;
class USplineComponent;

/**
 * A line of track that a train can follow, drawn with plain blocks.
 * The spline is the truth. The rails and sleepers are only a picture of it.
 */
UCLASS()
class NIGHTTRAIN_API ANTTrackPath : public AActor
{
	GENERATED_BODY()

public:
	ANTTrackPath();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Replaces the line with these local points, in centimeters, and redraws the track. Needs at least two points. */
	void SetTrackPoints(const TArray<FVector>& LocalPoints, bool bClosedLoop);

	/** Returns the length of the line in centimeters. */
	float GetLengthCm() const;

	/** Returns true if the end of the line joins its start. */
	bool IsClosedLoop() const;

	/** Returns a point on top of the rails, in world space. Distances wrap on a closed loop and stop at the ends of an open line. */
	FVector GetLocationAtDistance(float DistanceCm) const;

private:
	void RebuildTrackMeshes();

	UPROPERTY(VisibleAnywhere, Category = "Track")
	TObjectPtr<USplineComponent> Spline;

	UPROPERTY(VisibleAnywhere, Category = "Track")
	TObjectPtr<UInstancedStaticMeshComponent> Rails;

	UPROPERTY(VisibleAnywhere, Category = "Track")
	TObjectPtr<UInstancedStaticMeshComponent> Sleepers;
};

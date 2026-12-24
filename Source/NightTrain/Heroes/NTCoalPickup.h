#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "NTCoalPickup.generated.h"

class ANTHeroCharacter;
class USphereComponent;
class UStaticMeshComponent;

/** Coal on the ground. A character takes it by running over it, and it comes back later so a test never runs out. */
UCLASS()
class NIGHTTRAIN_API ANTCoalPickup : public AActor
{
	GENERATED_BODY()

public:
	ANTCoalPickup();

	virtual void BeginPlay() override;
	virtual void NotifyActorBeginOverlap(AActor* OtherActor) override;

	/** Returns true if the coal is on the ground and can be taken. */
	UFUNCTION(BlueprintPure, Category = "Coal")
	bool IsAvailable() const { return bAvailable; }

private:
	void SetAvailable(bool bNewAvailable);
	void ComeBack();

	/** Seconds until the coal is back. A higher value makes the player run further for more. */
	UPROPERTY(EditAnywhere, Category = "Coal", meta = (ClampMin = "0.1"))
	float ReturnSeconds = 30.0f;

	UPROPERTY(VisibleAnywhere, Category = "Coal")
	TObjectPtr<USphereComponent> Reach;

	UPROPERTY(VisibleAnywhere, Category = "Coal")
	TObjectPtr<UStaticMeshComponent> Lump;

	UPROPERTY(VisibleAnywhere, Category = "Coal")
	TObjectPtr<UStaticMeshComponent> Marker;

	FTimerHandle ReturnTimer;
	bool bAvailable = true;
};

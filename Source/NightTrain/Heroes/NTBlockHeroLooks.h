#pragma once

#include "CoreMinimal.h"
#include "NTHeroLooks.h"
#include "NTBlockHeroLooks.generated.h"

class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

/** The placeholder character: a plain figure 1.8 meters tall that swings its arms and legs, climbs and carries coal. */
UCLASS()
class NIGHTTRAIN_API UNTBlockHeroLooks : public UNTHeroLooks
{
	GENERATED_BODY()

public:
	UNTBlockHeroLooks();

	virtual void Build() override;
	virtual void ShowPose(const FNTHeroPose& Pose, float DeltaSeconds) override;

	/** Returns how many pieces of coal are visible in the arms. */
	int32 GetVisibleCoalCount() const;

private:
	USceneComponent* AddJoint(const FVector& Location);
	UStaticMeshComponent* AddPart(USceneComponent* Parent, UStaticMesh* Mesh, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color);

	UPROPERTY()
	TObjectPtr<UStaticMesh> CubeMesh;

	UPROPERTY()
	TObjectPtr<UStaticMesh> SphereMesh;

	UPROPERTY()
	TObjectPtr<UStaticMesh> CylinderMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> PartMaterial;

	/** Left arm, right arm, left leg and right leg. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<USceneComponent>> Limbs;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> CoalPieces;

	float StrideRadians = 0.0f;
};

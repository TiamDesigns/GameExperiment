#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "NTCoalFire.h"
#include "NTCoalFireLooks.generated.h"

class UMaterialInstanceDynamic;
class UMaterialInterface;
class UPointLightComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * The placeholder picture of the fire: glowing coal, block flames and a light.
 * It only shows what FNTCoalFire decided and never changes it.
 */
UCLASS()
class NIGHTTRAIN_API UNTCoalFireLooks : public USceneComponent
{
	GENERATED_BODY()

public:
	UNTCoalFireLooks();

	/** Makes the coal, flames and light. Call it once, after the component is registered. */
	void Build(int32 MaxCoal);

	/** Shows this fire. The colors fade over a moment, and the flames flicker. */
	void ShowFire(const FNTCoalFire& Fire, float DeltaSeconds);

	/** Returns the color the fire is heading for in a state. */
	static FLinearColor GetFireColor(ENTFireState State);

	/** Returns the color shown now, before it is made brighter. */
	FLinearColor GetShownColor() const { return ShownColor; }

	/** Returns how many pieces of coal are visible. */
	int32 GetVisibleCoalCount() const;

private:
	UStaticMeshComponent* AddPiece(UStaticMesh* Mesh, UMaterialInterface* Material);

	UPROPERTY()
	TObjectPtr<UStaticMesh> CubeMesh;

	UPROPERTY()
	TObjectPtr<UStaticMesh> ConeMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> FireMaterial;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> CoalGlow;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> FlameGlow;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> CoalPieces;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> Flames;

	UPROPERTY(Transient)
	TObjectPtr<UPointLightComponent> Light;

	FLinearColor ShownColor = FLinearColor::Black;
	float FlameHeightCm = 0.0f;
	float FlickerSeconds = 0.0f;
};

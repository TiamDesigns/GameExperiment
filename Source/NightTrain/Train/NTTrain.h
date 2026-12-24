#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameFramework/Actor.h"
#include "NTCoalFire.h"
#include "NTTrainSettings.h"
#include "NTTrain.generated.h"

class ANTTrackPath;
class UMaterialInterface;
class UNTCoalFireLooks;
class UStaticMesh;

/**
 * An engine and its carriages, made of plain blocks, that follow a track path.
 * Every car rests on two points of the line, as real wheel sets do, so it turns with the curve.
 * With coal settings it needs coal to move. Without them it always runs at its top speed.
 */
UCLASS()
class NIGHTTRAIN_API ANTTrain : public AActor
{
	GENERATED_BODY()

public:
	ANTTrain();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Puts the train at the start of a track. Passing null leaves the train where it is and stops it. */
	void SetTrackPath(ANTTrackPath* NewTrackPath);

	/** Replaces the settings and rebuilds the cars. Used when no Data Table row is chosen. */
	void SetTrainSettings(const FNTTrainSettings& NewSettings);

	/** Makes the train run on coal, starting empty and standing still. Used when no coal Data Table row is chosen. */
	void SetCoalSettings(const FNTCoalSettings& NewSettings);

	/** Puts one coal in the engine. Returns false if it is full or the train doesn't use coal. */
	UFUNCTION(BlueprintCallable, Category = "Train")
	bool AddCoal();

	/** Returns true if this train needs coal to move. */
	UFUNCTION(BlueprintPure, Category = "Train")
	bool UsesCoal() const { return bUsesCoal; }

	/** Returns the fire in the engine. It stays out if the train doesn't use coal. */
	const FNTCoalFire& GetCoalFire() const { return CoalFire; }

	/** Returns the picture of the fire, or null if the train doesn't use coal. */
	const UNTCoalFireLooks* GetCoalFireLooks() const { return CoalFireLooks; }

	/** Returns the speed now, in centimeters per second. */
	UFUNCTION(BlueprintPure, Category = "Train")
	float GetSpeedCmPerSecond() const;

	/** Returns the coal left in the engine, where a half-burned piece counts as a half. */
	UFUNCTION(BlueprintPure, Category = "Train")
	float GetCoal() const { return CoalFire.GetCoal(); }

	/** Returns what the fire in the engine is doing. */
	UFUNCTION(BlueprintPure, Category = "Train")
	ENTFireState GetFireState() const { return CoalFire.GetState(); }

	/** Moves the train by its speed and burns its coal. On an open line it stops with its nose at the end. */
	void AdvanceTrain(float DeltaSeconds);

	/** Returns how far the nose of the engine is along the track, in centimeters. */
	float GetFrontDistanceCm() const { return FrontDistanceCm; }

	/** Returns the length from the nose of the engine to the tail of the last carriage, in centimeters. */
	float GetTrainLengthCm() const;

	/** Returns true if the train can't move, because it has no track or has reached the end of it. */
	bool IsStopped() const;

	/** Returns the number of cars, counting the engine. */
	int32 GetCarCount() const { return Cars.Num(); }

	/** Returns the world transform of a car at rail height. Car 0 is the engine. The index must be valid. */
	FTransform GetCarTransform(int32 CarIndex) const;

	/** Returns the average position of all cars, in world space. */
	FVector GetMiddleLocation() const;

	/** Returns the distance along the track of a car's front or rear wheels, in centimeters. */
	float GetWheelDistanceCm(int32 CarIndex, bool bFrontWheels) const;

private:
	void LoadSettings();
	void RebuildCars();
	void PlaceCars();
	void MoveToStart();
	void AddBlock(USceneComponent* Car, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color);

	/** The track this train follows. */
	UPROPERTY(EditAnywhere, Category = "Train")
	TObjectPtr<ANTTrackPath> TrackPath;

	/** The row of train settings to use. If it's empty, the default values in code are used. */
	UPROPERTY(EditAnywhere, Category = "Train", meta = (RowType = "/Script/NightTrain.NTTrainSettings"))
	FDataTableRowHandle SettingsRow;

	/** The row of coal settings to use. If it's empty, the train needs no coal and always runs at its top speed. */
	UPROPERTY(EditAnywhere, Category = "Train", meta = (RowType = "/Script/NightTrain.NTCoalSettings"))
	FDataTableRowHandle CoalSettingsRow;

	UPROPERTY(Transient)
	FNTTrainSettings Settings;

	UPROPERTY(Transient)
	FNTCoalSettings CoalSettings;

	UPROPERTY(Transient)
	TObjectPtr<UNTCoalFireLooks> CoalFireLooks;

	UPROPERTY(Transient)
	TArray<TObjectPtr<USceneComponent>> Cars;

	UPROPERTY()
	TObjectPtr<UStaticMesh> BlockMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> BlockMaterial;

	FNTCoalFire CoalFire;
	bool bUsesCoal = false;
	float FrontDistanceCm = 0.0f;
};

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameFramework/Actor.h"
#include "NTCoalFire.h"
#include "NTTrainCarSettings.h"
#include "NTTrainSettings.h"
#include "NTTrain.generated.h"

class ANTTrackPath;
class UMaterialInterface;
class UNTCoalFireLooks;
class UStaticMesh;
class UStaticMeshComponent;

/** One ladder on the side of a car. */
USTRUCT(BlueprintType)
struct FNTLadder
{
	GENERATED_BODY()

	/** The car it is on. Car 0 is the engine. */
	UPROPERTY(BlueprintReadOnly, Category = "Train")
	int32 CarIndex = 0;

	/** True for the right side, looking the way the train goes. */
	UPROPERTY(BlueprintReadOnly, Category = "Train")
	bool bRightSide = false;
};

/**
 * An engine and its carriages, made of plain blocks, that follow a track path.
 * Every car has a platform on top that characters can stand, walk and fight on, and a ladder on each side.
 * Bridges join the platforms. Every car rests on two points of the line, as real wheel sets do,
 * so it turns with the curve.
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

	/** Replaces the sizes and rebuilds the cars. Used when no Data Table row is chosen. */
	void SetCarSettings(const FNTTrainCarSettings& NewSettings);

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

	/** Returns the sizes of the cars and platforms. */
	const FNTTrainCarSettings& GetCarSettings() const { return CarSettings; }

	/** Returns the length of a car in centimeters. Car 0 is the engine. */
	float GetCarLengthCm(int32 CarIndex) const;

	/** Returns how a car moves now, in centimeters per second. */
	FVector GetCarVelocity(int32 CarIndex) const { return CarVelocities[CarIndex]; }

	/** Returns the middle of a car's platform, on its surface. X points to the front of the train. */
	UFUNCTION(BlueprintPure, Category = "Train")
	FTransform GetPlatformTransform(int32 CarIndex) const;

	/** Returns the free length (X) and width (Y) of a car's platform in centimeters. */
	UFUNCTION(BlueprintPure, Category = "Train")
	FVector2D GetPlatformSizeCm(int32 CarIndex) const;

	/** Returns the car whose platform is under a pair of feet, or -1 if there is none. Someone in the air above it counts. */
	UFUNCTION(BlueprintPure, Category = "Train")
	int32 FindPlatformUnder(const FVector& FeetLocation) const;

	/**
	 * Finds the closest ladder that feet can reach, from the ground or from the platform.
	 * Returns false if none is close enough.
	 */
	bool FindLadder(const FVector& FeetLocation, float ReachCm, FNTLadder& OutLadder) const;

	/** Returns a point on a ladder in world space. Height is above the rails, and Out is the distance out from the side of the car. */
	FVector GetLadderLocation(const FNTLadder& Ladder, float HeightCm, float OutCm) const;

	/** Returns true if feet on the engine's platform are close enough to put coal in the fire. */
	bool CanReachFire(const FVector& FeetLocation, float ReachCm) const;

	/** Returns the place on the engine's platform where someone stands to feed the fire. */
	UFUNCTION(BlueprintPure, Category = "Train")
	FVector GetFirePlace() const;

	/**
	 * Returns the move that takes someone out of the way of the train, or zero if they aren't in its way.
	 * The train doesn't push anyone by itself, because it is placed on the track and not moved by physics.
	 */
	FVector GetMoveOutOfTheWay(const FVector& FeetLocation, float RadiusCm, float DeltaSeconds) const;

	/** Returns the average position of all cars, in world space. */
	FVector GetMiddleLocation() const;

	/** Returns the distance along the track of a car's front or rear wheels, in centimeters. */
	float GetWheelDistanceCm(int32 CarIndex, bool bFrontWheels) const;

private:
	void LoadSettings();
	void RebuildCars();
	void PlaceCars(float DeltaSeconds = 0.0f);
	void StopCars();
	void MoveToStart();
	void BuildEngine(USceneComponent* Car);
	void BuildCarriage(USceneComponent* Car);
	void BuildPlatform(USceneComponent* Car, float LengthCm, float MiddleCm, bool bOpenFront, bool bOpenRear);
	USceneComponent* AddPart();
	UStaticMeshComponent* AddBlock(USceneComponent* Car, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color, bool bSolid = true);
	float GetMiddleDistanceCm(int32 CarIndex) const;

	/** The track this train follows. */
	UPROPERTY(EditAnywhere, Category = "Train")
	TObjectPtr<ANTTrackPath> TrackPath;

	/** The row of train settings to use. If it's empty, the default values in code are used. */
	UPROPERTY(EditAnywhere, Category = "Train", meta = (RowType = "/Script/NightTrain.NTTrainSettings"))
	FDataTableRowHandle SettingsRow;

	/** The row of car sizes to use. If it's empty, the default values in code are used. */
	UPROPERTY(EditAnywhere, Category = "Train", meta = (RowType = "/Script/NightTrain.NTTrainCarSettings"))
	FDataTableRowHandle CarSettingsRow;

	/** The row of coal settings to use. If it's empty, the train needs no coal and always runs at its top speed. */
	UPROPERTY(EditAnywhere, Category = "Train", meta = (RowType = "/Script/NightTrain.NTCoalSettings"))
	FDataTableRowHandle CoalSettingsRow;

	UPROPERTY(Transient)
	FNTTrainSettings Settings;

	UPROPERTY(Transient)
	FNTTrainCarSettings CarSettings;

	UPROPERTY(Transient)
	FNTCoalSettings CoalSettings;

	UPROPERTY(Transient)
	TObjectPtr<UNTCoalFireLooks> CoalFireLooks;

	UPROPERTY(Transient)
	TArray<TObjectPtr<USceneComponent>> Cars;

	/** The bridge behind each car, except the last one. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<USceneComponent>> Bridges;

	UPROPERTY()
	TObjectPtr<UStaticMesh> BlockMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> BlockMaterial;

	TArray<FVector> CarVelocities;
	FNTCoalFire CoalFire;
	bool bUsesCoal = false;
	float FrontDistanceCm = 0.0f;
};

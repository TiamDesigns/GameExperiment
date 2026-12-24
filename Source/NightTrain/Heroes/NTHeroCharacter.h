#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameFramework/Character.h"
#include "NTHeroSettings.h"
#include "NTHeroCharacter.generated.h"

class ANTTrain;
class UInputAction;
class UInputMappingContext;
class UNTHeroLooks;
class UNTHeroMovement;
struct FInputActionValue;

/** What the action button would do now. */
UENUM(BlueprintType)
enum class ENTHeroAction : uint8
{
	None,
	ClimbUp,
	ClimbDown,
	FeedFire
};

/**
 * A character who runs, climbs the train and carries coal.
 * It holds the rules only. What it looks like is a separate class, so finished heroes can replace the block figure.
 */
UCLASS()
class NIGHTTRAIN_API ANTHeroCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ANTHeroCharacter(const FObjectInitializer& ObjectInitializer);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void PossessedBy(AController* NewController) override;

	/** Chooses the train to work on. Without this call, the first train in the level is used. */
	void SetTrain(ANTTrain* NewTrain);

	/** Runs in a direction on the ground for this frame. Longer than 1 is the same as 1. */
	UFUNCTION(BlueprintCallable, Category = "Hero")
	void RunToward(const FVector& Direction);

	/** Returns what the action button would do now. Feeding the fire comes before climbing. */
	UFUNCTION(BlueprintPure, Category = "Hero")
	ENTHeroAction GetAvailableAction() const;

	/** Presses the action button. Does nothing if no action is available. */
	UFUNCTION(BlueprintCallable, Category = "Hero")
	void UseAction();

	/** Jumps, or lets go of the ladder. */
	UFUNCTION(BlueprintCallable, Category = "Hero")
	void JumpOrLetGo();

	/** Moves the character to the platform of the last carriage. It is for testing, in case the train is far away. */
	UFUNCTION(BlueprintCallable, Category = "Hero")
	void ReturnToTrain();

	/** Puts one coal in the arms. Returns false if they are full. */
	UFUNCTION(BlueprintCallable, Category = "Hero")
	bool TakeCoal();

	UFUNCTION(BlueprintPure, Category = "Hero")
	int32 GetCarriedCoal() const { return CarriedCoal; }

	/** Returns how much coal this character has put in the fire. */
	UFUNCTION(BlueprintPure, Category = "Hero")
	int32 GetFedCoal() const { return FedCoal; }

	/** Returns the car this character stands on, or -1. Climbing and jumping don't count as standing. */
	UFUNCTION(BlueprintPure, Category = "Hero")
	int32 GetCarStoodOn() const;

	/** Returns true if the character stands on the ground beside the train. */
	UFUNCTION(BlueprintPure, Category = "Hero")
	bool IsOnGround() const;

	UFUNCTION(BlueprintPure, Category = "Hero")
	bool IsClimbing() const;

	UFUNCTION(BlueprintPure, Category = "Hero")
	FVector GetFeetLocation() const;

	const FNTHeroSettings& GetSettings() const { return Settings; }
	ANTTrain* GetTrain() const { return Train; }
	UNTHeroLooks* GetLooks() const { return Looks; }

private:
	void ApplySettings();
	void BuildLooks();
	void AddInputMapping();
	void OnMoveInput(const FInputActionValue& Value);
	void OnZoomInput(const FInputActionValue& Value);

	/** The row of settings to use. If it's empty, the default values in code are used. */
	UPROPERTY(EditAnywhere, Category = "Hero", meta = (RowType = "/Script/NightTrain.NTHeroSettings"))
	FDataTableRowHandle SettingsRow;

	/** What this character looks like. Choose another class here to replace the block figure. */
	UPROPERTY(EditAnywhere, Category = "Hero")
	TSubclassOf<UNTHeroLooks> LooksClass;

	UPROPERTY(Transient)
	FNTHeroSettings Settings;

	UPROPERTY(Transient)
	TObjectPtr<UNTHeroLooks> Looks;

	UPROPERTY(Transient)
	TObjectPtr<ANTTrain> Train;

	UPROPERTY()
	TObjectPtr<UNTHeroMovement> HeroMovement;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> InputMapping;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> JumpAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> UseInputAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> ReturnAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> ZoomAction;

	int32 CarriedCoal = 0;
	int32 FedCoal = 0;
};

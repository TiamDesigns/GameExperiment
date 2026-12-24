#pragma once

#include "CoreMinimal.h"
#include "NTCoalSettings.h"
#include "NTCoalFire.generated.h"

/** What the fire in the engine is doing. */
UENUM(BlueprintType)
enum class ENTFireState : uint8
{
	/** There is no coal, so the train coasts. */
	Out,
	/** A normal orange fire. */
	Burning,
	/** The blue fire. Coal lasts longer and the train saves extra momentum. */
	Peak,
	/** Too much coal was added. It still pulls, but can't reach peak burn until the coal burns down below the blue zone. */
	Smothered
};

/**
 * The rules for burning coal and for the momentum it gives the train.
 * It knows nothing about the track or how the fire looks, so tests can run it alone.
 */
struct NIGHTTRAIN_API FNTCoalFire
{
	/** Replaces the settings and puts the fire out, with the train standing still. */
	void Reset(const FNTCoalSettings& NewSettings, float NewTopSpeedCmPerSecond);

	/** Adds one coal. Returns false and adds nothing if there is no room for a whole one. */
	bool AddCoal();

	/** Burns coal and changes the speed. Returns the distance traveled in centimeters. */
	float Advance(float DeltaSeconds);

	/** Takes away all speed and extra momentum, such as when the track ends. The fire keeps burning. */
	void StopMoving();

	ENTFireState GetState() const { return State; }

	/** Returns the coal left, where a half-burned piece counts as a half. */
	float GetCoal() const { return Coal; }

	float GetSpeedCmPerSecond() const { return SpeedCmPerSecond; }
	float GetTopSpeedCmPerSecond() const { return TopSpeedCmPerSecond; }

	/** Returns how close the fire is to peak burn, from 0 to 1. */
	float GetPeakProgress() const;

	/** Returns how many seconds of slower coasting are saved. */
	float GetExtraMomentumSeconds() const { return ExtraMomentumSeconds; }

	const FNTCoalSettings& GetSettings() const { return Settings; }

private:
	float AdvanceStep(float StepSeconds);
	void UpdateState(float StepSeconds);

	FNTCoalSettings Settings;
	ENTFireState State = ENTFireState::Out;
	float TopSpeedCmPerSecond = 0.0f;
	float SpeedCmPerSecond = 0.0f;
	float Coal = 0.0f;
	float PeakBuiltSeconds = 0.0f;
	float ExtraMomentumSeconds = 0.0f;
};

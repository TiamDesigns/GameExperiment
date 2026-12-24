#pragma once

#include "CoreMinimal.h"

class ANTHeroCharacter;

/** The steps of the mini player test, in the order a player usually does them. */
enum class ENTTestGoal : uint8
{
	GrabCoal,
	ClimbOn,
	FeedFire,
	WalkEveryPlatform,
	RunOutAndBack,
	Count
};

/** Watches a character and ticks off the steps of the mini player test. It never changes the game. */
struct NIGHTTRAIN_API FNTHeroTestGoals
{
	/** Looks at what the character is doing. Call it every frame. */
	void Update(const ANTHeroCharacter& Hero);

	bool IsDone(ENTTestGoal Goal) const { return (DoneBits & (1 << static_cast<int32>(Goal))) != 0; }
	bool IsAllDone() const { return DoneBits == (1 << static_cast<int32>(ENTTestGoal::Count)) - 1; }

	/** Returns how many different platforms were walked on while the train moved. */
	int32 GetPlatformsWalked() const { return FMath::CountBits(PlatformBits); }

private:
	void SetDone(ENTTestGoal Goal) { DoneBits |= 1 << static_cast<int32>(Goal); }

	int32 DoneBits = 0;
	uint32 PlatformBits = 0;
	int32 LastCarriedCoal = 0;
	bool bLeftMovingTrain = false;
	bool bGrabbedOutside = false;
	bool bWasOnTrain = false;
};

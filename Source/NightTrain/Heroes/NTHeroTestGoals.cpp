#include "NTHeroTestGoals.h"

#include "NTHeroCharacter.h"
#include "../Train/NTTrain.h"

void FNTHeroTestGoals::Update(const ANTHeroCharacter& Hero)
{
	const ANTTrain* Train = Hero.GetTrain();
	if (!Train)
	{
		return;
	}
	const int32 Car = Hero.GetCarStoodOn();
	const bool bMoving = Train->GetSpeedCmPerSecond() > 0.0f;
	const bool bGrabbed = Hero.GetCarriedCoal() > LastCarriedCoal;
	LastCarriedCoal = Hero.GetCarriedCoal();

	if (bGrabbed)
	{
		SetDone(ENTTestGoal::GrabCoal);
	}
	if (Car != INDEX_NONE)
	{
		SetDone(ENTTestGoal::ClimbOn);
	}
	if (Hero.GetFedCoal() > 0)
	{
		SetDone(ENTTestGoal::FeedFire);
	}
	if (Car != INDEX_NONE && bMoving)
	{
		PlatformBits |= 1u << Car;
		if (GetPlatformsWalked() == Train->GetCarCount())
		{
			SetDone(ENTTestGoal::WalkEveryPlatform);
		}
	}

	// The trip outside only counts if the train keeps moving the whole time.
	if (Hero.IsOnGround())
	{
		if (bWasOnTrain && bMoving)
		{
			bLeftMovingTrain = true;
			bGrabbedOutside = false;
		}
		bWasOnTrain = false;
		bLeftMovingTrain &= bMoving;
		bGrabbedOutside |= bGrabbed;
	}
	else if (Car != INDEX_NONE)
	{
		if (bLeftMovingTrain && bGrabbedOutside && bMoving)
		{
			SetDone(ENTTestGoal::RunOutAndBack);
		}
		bLeftMovingTrain = false;
		bWasOnTrain = true;
	}
}

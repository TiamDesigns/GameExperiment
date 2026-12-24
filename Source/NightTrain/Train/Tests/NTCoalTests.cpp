#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "../../Track/NTTrackPath.h"
#include "../NTCoalFire.h"
#include "../NTCoalFireLooks.h"
#include "../NTTrain.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	constexpr EAutomationTestFlags CoalTestFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
	constexpr float CoalFrameSeconds = 1.0f / 60.0f;
	constexpr float TopSpeed = 400.0f;

	FNTCoalFire MakeFire(int32 CoalCount, const FNTCoalSettings& Settings = FNTCoalSettings())
	{
		FNTCoalFire Fire;
		Fire.Reset(Settings, TopSpeed);
		for (int32 Index = 0; Index < CoalCount; ++Index)
		{
			Fire.AddCoal();
		}
		return Fire;
	}

	/** Runs until the train stands still with no coal. Returns the seconds that took, or 1000 if it never happened. */
	float RunUntilStopped(FNTCoalFire& Fire, float FrameSeconds = CoalFrameSeconds)
	{
		float Seconds = 0.0f;
		while ((Fire.GetState() != ENTFireState::Out || Fire.GetSpeedCmPerSecond() > 0.0f) && Seconds < 1000.0f)
		{
			Fire.Advance(FrameSeconds);
			Seconds += FrameSeconds;
		}
		return Seconds;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalMomentumTest, "NightTrain.Coal.GivesSpeedThatFadesWhenItRunsOut", CoalTestFlags)
bool FNTCoalMomentumTest::RunTest(const FString& Parameters)
{
	FNTCoalFire Fire = MakeFire(0);
	TestEqual(TEXT("Without coal the train goes nowhere"), Fire.Advance(5.0f), 0.0f);

	// Four coals stay below the blue zone, so this is a normal fire.
	Fire = MakeFire(4);
	Fire.Advance(2.5f);
	TestEqual(TEXT("Speed builds up instead of jumping"), Fire.GetSpeedCmPerSecond(), 200.0f, 5.0f);
	Fire.Advance(9.4f);
	TestEqual(TEXT("The train is at top speed while coal burns"), Fire.GetSpeedCmPerSecond(), TopSpeed, 0.1f);
	TestEqual(TEXT("The fire is orange"), Fire.GetState(), ENTFireState::Burning);
	Fire.Advance(0.2f);
	TestEqual(TEXT("Four coals burn for 12 seconds"), Fire.GetState(), ENTFireState::Out);
	Fire.Advance(4.0f);
	TestEqual(TEXT("Halfway through coasting, half the speed is left"), Fire.GetSpeedCmPerSecond(), 200.0f, 10.0f);
	Fire.Advance(4.2f);
	TestEqual(TEXT("The train ends up standing still"), Fire.GetSpeedCmPerSecond(), 0.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalPeakTest, "NightTrain.Coal.ReachesPeakOnlyInTheBlueZone", CoalTestFlags)
bool FNTCoalPeakTest::RunTest(const FString& Parameters)
{
	const auto EverPeaks = [](int32 CoalCount)
	{
		FNTCoalFire Fire = MakeFire(CoalCount);
		bool bPeaked = false;
		while (Fire.GetState() != ENTFireState::Out)
		{
			Fire.Advance(CoalFrameSeconds);
			bPeaked |= Fire.GetState() == ENTFireState::Peak;
		}
		return bPeaked;
	};
	TestFalse(TEXT("4 coals are too few"), EverPeaks(4));
	TestFalse(TEXT("5 coals leave the zone too soon"), EverPeaks(5));
	TestTrue(TEXT("7 coals reach peak burn"), EverPeaks(7));
	TestTrue(TEXT("8 coals reach peak burn"), EverPeaks(8));
	TestFalse(TEXT("9 coals smother the fire, even after burning down through the zone"), EverPeaks(9));

	FNTCoalFire Fire = MakeFire(7);
	Fire.Advance(2.9f);
	TestEqual(TEXT("Just before 3 seconds the fire is still orange"), Fire.GetState(), ENTFireState::Burning);
	Fire.Advance(0.2f);
	TestEqual(TEXT("After 3 seconds it is blue"), Fire.GetState(), ENTFireState::Peak);
	Fire.AddCoal();
	Fire.Advance(1.0f);
	TestEqual(TEXT("Topping up inside the zone keeps it blue"), Fire.GetState(), ENTFireState::Peak);
	Fire.AddCoal();
	Fire.AddCoal();
	TestEqual(TEXT("Going over the zone smothers it at once"), Fire.GetState(), ENTFireState::Smothered);

	// A smothered fire has to burn down below the zone before it gets another chance.
	while (Fire.GetState() == ENTFireState::Smothered)
	{
		Fire.Advance(CoalFrameSeconds);
	}
	TestEqual(TEXT("It becomes a normal fire below the zone"), Fire.GetState(), ENTFireState::Burning);
	Fire.AddCoal();
	Fire.AddCoal();
	Fire.Advance(3.1f);
	TestEqual(TEXT("Then it can reach peak burn again"), Fire.GetState(), ENTFireState::Peak);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalLongerTest, "NightTrain.Coal.PeakMakesMomentumLastLonger", CoalTestFlags)
bool FNTCoalLongerTest::RunTest(const FString& Parameters)
{
	// The same coal, once with peak burn and once with a zone that can't be reached.
	FNTCoalSettings NoPeak;
	NoPeak.PeakBuildSeconds = 1000.0f;
	FNTCoalFire Normal = MakeFire(8, NoPeak);
	FNTCoalFire Peak = MakeFire(8);
	const float NormalSeconds = RunUntilStopped(Normal);
	const float PeakSeconds = RunUntilStopped(Peak);
	AddInfo(FString::Printf(TEXT("8 coals keep the train moving for %.1f seconds normally and %.1f seconds with peak burn."), NormalSeconds, PeakSeconds));
	TestEqual(TEXT("A normal fire gives 24 seconds of coal and 8 of coasting"), NormalSeconds, 32.0f, 0.2f);
	TestTrue(TEXT("Peak burn gives at least half as much time again"), PeakSeconds > NormalSeconds * 1.5f);

	const auto CoastSeconds = [](FNTCoalFire& Fire)
	{
		while (Fire.GetState() != ENTFireState::Out)
		{
			Fire.Advance(CoalFrameSeconds);
		}
		return RunUntilStopped(Fire);
	};
	Normal = MakeFire(8, NoPeak);
	Peak = MakeFire(8);
	const float NormalCoast = CoastSeconds(Normal);
	const float PeakCoast = CoastSeconds(Peak);
	AddInfo(FString::Printf(TEXT("After the last coal the train coasts for %.1f seconds normally and %.1f seconds after peak burn."), NormalCoast, PeakCoast));
	TestTrue(TEXT("The train coasts at least twice as long after peak burn"), PeakCoast > NormalCoast * 2.0f);
	TestEqual(TEXT("Extra momentum is used up"), Peak.GetExtraMomentumSeconds(), 0.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalLimitsTest, "NightTrain.Coal.KeepsItsLimits", CoalTestFlags)
bool FNTCoalLimitsTest::RunTest(const FString& Parameters)
{
	FNTCoalFire Fire = MakeFire(10);
	TestFalse(TEXT("A full engine takes no more coal"), Fire.AddCoal());
	TestEqual(TEXT("It holds 10"), Fire.GetCoal(), 10.0f);

	// A slow PC must get the same result as a fast one.
	FNTCoalFire Slow = MakeFire(8);
	FNTCoalFire Fast = MakeFire(8);
	const float SlowSeconds = RunUntilStopped(Slow, 1.0f / 15.0f);
	const float FastSeconds = RunUntilStopped(Fast, 1.0f / 144.0f);
	AddInfo(FString::Printf(TEXT("8 coals last %.2f seconds at 15 frames per second and %.2f at 144."), SlowSeconds, FastSeconds));
	TestEqual(TEXT("The frame rate doesn't change the rules"), SlowSeconds, FastSeconds, 0.25f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalTrainTest, "NightTrain.Coal.MovesTheTrainAndColorsTheFire", CoalTestFlags)
bool FNTCoalTrainTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	ANTTrackPath* Track = World->SpawnActor<ANTTrackPath>();
	ANTTrain* Train = World->SpawnActor<ANTTrain>();
	Train->SetTrackPath(Track);

	TestFalse(TEXT("A train without coal settings takes no coal"), Train->AddCoal());
	TestEqual(TEXT("It runs at its fixed speed"), Train->GetSpeedCmPerSecond(), TopSpeed);

	Train->SetCoalSettings(FNTCoalSettings());
	const float StartCm = Train->GetFrontDistanceCm();
	const auto Run = [Train](float Seconds)
	{
		for (float Done = 0.0f; Done < Seconds; Done += CoalFrameSeconds)
		{
			Train->AdvanceTrain(CoalFrameSeconds);
		}
	};
	Run(1.0f);
	TestEqual(TEXT("Without coal the train stays put"), Train->GetFrontDistanceCm(), StartCm);
	TestEqual(TEXT("No coal is visible"), Train->GetCoalFireLooks()->GetVisibleCoalCount(), 0);

	for (int32 Index = 0; Index < 7; ++Index)
	{
		TestTrue(TEXT("The engine takes coal"), Train->AddCoal());
	}
	Run(2.0f);
	const FLinearColor Orange = Train->GetCoalFireLooks()->GetShownColor();
	TestTrue(TEXT("The train moves"), Train->GetFrontDistanceCm() > StartCm + 50.0f);
	TestTrue(TEXT("A normal fire is more red than blue"), Orange.R > Orange.B * 5.0f);
	TestEqual(TEXT("Every piece of coal left is visible"), Train->GetCoalFireLooks()->GetVisibleCoalCount(), 7);
	Run(3.0f);
	const FLinearColor Blue = Train->GetCoalFireLooks()->GetShownColor();
	TestTrue(TEXT("Peak burn is more blue than red"), Blue.B > Blue.R * 5.0f);

	// The end of an open line stops the train even with a fire.
	Track->SetTrackPoints({ FVector::ZeroVector, FVector(5000.0f, 0.0f, 0.0f) }, false);
	Train->SetCoalSettings(FNTCoalSettings());
	for (int32 Index = 0; Index < 10; ++Index)
	{
		Train->AddCoal();
	}
	Run(15.0f);
	TestTrue(TEXT("The train stops at the end of the track"), Train->IsStopped());
	TestEqual(TEXT("Its speed is zero there"), Train->GetSpeedCmPerSecond(), 0.0f);

	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

/** Adds 7 coals to the train in the level being played, then waits for a blue fire and a moving train. Fails after 15 seconds. */
class FNTWaitForPeakInLevel : public IAutomationLatentCommand
{
public:
	explicit FNTWaitForPeakInLevel(FAutomationTestBase* InTest)
		: Test(InTest)
	{
	}

	virtual bool Update() override
	{
		TActorIterator<ANTTrain> Train(AutomationCommon::GetAnyGameWorld());
		if (!Train || !Train->UsesCoal())
		{
			Test->AddError(TEXT("The level being played has no train that uses coal."));
			return true;
		}
		if (!bAdded)
		{
			Test->TestEqual(TEXT("The train waits for coal"), Train->GetSpeedCmPerSecond(), 0.0f);
			for (int32 Index = 0; Index < 7; ++Index)
			{
				Train->AddCoal();
			}
			bAdded = true;
		}
		if (Train->GetFireState() == ENTFireState::Peak)
		{
			Test->TestTrue(TEXT("The train is moving at peak burn"), Train->GetSpeedCmPerSecond() > 100.0f);
			return true;
		}
		if (GetCurrentRunTime() > 15.0)
		{
			Test->AddError(TEXT("The fire did not reach peak burn in the level being played."));
			return true;
		}
		return false;
	}

private:
	FAutomationTestBase* Test;
	bool bAdded = false;
};

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTCoalLevelTest, "NightTrain.Coal.ReachesPeakWhenTheTestLevelIsPlayed", CoalTestFlags)
bool FNTCoalLevelTest::RunTest(const FString& Parameters)
{
	if (!TestTrue(TEXT("The test level opens"), AutomationOpenMap(TEXT("/Game/NightTrain/Train/L_Test_Coal"))))
	{
		return false;
	}
	ADD_LATENT_AUTOMATION_COMMAND(FNTWaitForPeakInLevel(this));
	ADD_LATENT_AUTOMATION_COMMAND(FExitGameCommand());
	return true;
}

#endif

#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "../../Track/NTTrackPath.h"
#include "../NTTrain.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	constexpr EAutomationTestFlags TestFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
	constexpr float FrameSeconds = 1.0f / 60.0f;

	/** An empty world that exists only for one test, so tests can't affect the open level. */
	struct FTestWorld
	{
		FTestWorld()
		{
			World = UWorld::CreateWorld(EWorldType::Game, false);
			GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
		}

		~FTestWorld()
		{
			GEngine->DestroyWorldContext(World);
			World->DestroyWorld(false);
		}

		UWorld* World = nullptr;
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainFollowsCurveTest, "NightTrain.Train.KeepsEveryCarOnTheCurve", TestFlags)
bool FNTTrainFollowsCurveTest::RunTest(const FString& Parameters)
{
	FTestWorld Test;
	ANTTrackPath* Track = Test.World->SpawnActor<ANTTrackPath>();
	ANTTrain* Train = Test.World->SpawnActor<ANTTrain>();
	Train->SetTrackPath(Track);

	float TurnedLeftDegrees = 0.0f;
	float TurnedRightDegrees = 0.0f;
	float WorstOffsetCm = 0.0f;
	float WorstJumpCm = 0.0f;
	float WorstAngleDegrees = 0.0f;

	const FNTTrainSettings Defaults;
	const int32 FrameCount = FMath::CeilToInt32(Track->GetLengthCm() / (Defaults.SpeedCmPerSecond * FrameSeconds));
	for (int32 Frame = 0; Frame < FrameCount; ++Frame)
	{
		TArray<FTransform> Before;
		for (int32 Car = 0; Car < Train->GetCarCount(); ++Car)
		{
			Before.Add(Train->GetCarTransform(Car));
		}
		Train->AdvanceTrain(FrameSeconds);

		for (int32 Car = 0; Car < Train->GetCarCount(); ++Car)
		{
			const FTransform Now = Train->GetCarTransform(Car);
			// Measure against the track itself, independently of how the train placed the car.
			const float MiddleCm = (Train->GetWheelDistanceCm(Car, true) + Train->GetWheelDistanceCm(Car, false)) * 0.5f;
			const FVector OnTrack = Track->GetLocationAtDistance(MiddleCm);
			const FVector Along = (Track->GetLocationAtDistance(MiddleCm + 5.0f) - Track->GetLocationAtDistance(MiddleCm - 5.0f)).GetSafeNormal();
			const float Dot = FMath::Clamp(FVector::DotProduct(Now.GetUnitAxis(EAxis::X), Along), -1.0, 1.0);

			WorstOffsetCm = FMath::Max(WorstOffsetCm, FVector::Dist(Now.GetLocation(), OnTrack));
			WorstJumpCm = FMath::Max(WorstJumpCm, FVector::Dist(Now.GetLocation(), Before[Car].GetLocation()));
			WorstAngleDegrees = FMath::Max(WorstAngleDegrees, FMath::RadiansToDegrees(FMath::Acos(Dot)));
		}

		const float Turn = FMath::FindDeltaAngleDegrees(Before[0].Rotator().Yaw, Train->GetCarTransform(0).Rotator().Yaw);
		(Turn < 0.0f ? TurnedLeftDegrees : TurnedRightDegrees) += FMath::Abs(Turn);
	}

	AddInfo(FString::Printf(TEXT("One lap of %.0f cm: worst offset %.1f cm, worst step %.1f cm, worst angle %.1f degrees, turned %.0f left and %.0f right."),
		Track->GetLengthCm(), WorstOffsetCm, WorstJumpCm, WorstAngleDegrees, TurnedLeftDegrees, TurnedRightDegrees));
	TestEqual(TEXT("The engine and three carriages exist"), Train->GetCarCount(), 4);
	TestTrue(TEXT("Every car stays within half a rail gauge of the line"), WorstOffsetCm < 75.0f);
	TestTrue(TEXT("Every car faces along the track"), WorstAngleDegrees < 10.0f);
	TestTrue(TEXT("No car jumps, even where the loop closes"), WorstJumpCm < 2.0f * Defaults.SpeedCmPerSecond * FrameSeconds);
	TestTrue(TEXT("The track bends both ways"), TurnedLeftDegrees > 90.0f && TurnedRightDegrees > 90.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainSpacingTest, "NightTrain.Train.KeepsCarsApart", TestFlags)
bool FNTTrainSpacingTest::RunTest(const FString& Parameters)
{
	FTestWorld Test;
	ANTTrackPath* Track = Test.World->SpawnActor<ANTTrackPath>();
	Track->SetTrackPoints({ FVector::ZeroVector, FVector(10000.0f, 0.0f, 0.0f) }, false);

	FNTTrainSettings Settings;
	Settings.CarriageCount = 5;
	FNTTrainCarSettings CarSettings;
	CarSettings.EngineLengthCm = 700.0f;
	CarSettings.CarriageLengthCm = 400.0f;
	CarSettings.GapCm = 50.0f;
	ANTTrain* Train = Test.World->SpawnActor<ANTTrain>();
	Train->SetTrainSettings(Settings);
	Train->SetCarSettings(CarSettings);
	Train->SetTrackPath(Track);
	Train->AdvanceTrain(1.0f);

	TestEqual(TEXT("The settings decide how many cars there are"), Train->GetCarCount(), 6);
	for (int32 Car = 1; Car < Train->GetCarCount(); ++Car)
	{
		const float SpacingCm = FVector::Dist(Train->GetCarTransform(Car - 1).GetLocation(), Train->GetCarTransform(Car).GetLocation());
		TestEqual(TEXT("There is one gap between two cars"), SpacingCm, Car == 1 ? 600.0f : 450.0f, 1.0f);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainWideTest, "NightTrain.Train.KeepsWideCarsFromTouchingOnCurves", TestFlags)
bool FNTTrainWideTest::RunTest(const FString& Parameters)
{
	FTestWorld Test;
	ANTTrackPath* Track = Test.World->SpawnActor<ANTTrackPath>();
	ANTTrain* Train = Test.World->SpawnActor<ANTTrain>();
	Train->SetTrackPath(Track);

	// How far the corners of one platform stay clear of the end of the next one. Below zero, they overlap.
	const auto ClearCm = [Train](int32 Car, int32 Other)
	{
		const FTransform Mine = Train->GetCarTransform(Car);
		const float TowardOther = Other > Car ? -1.0f : 1.0f;
		const float HalfWidthCm = Train->GetCarSettings().WidthCm * 0.5f;
		float LeastCm = MAX_flt;
		for (const float Side : { -1.0f, 1.0f })
		{
			const FVector Corner = Mine.TransformPosition(FVector(TowardOther * Train->GetCarLengthCm(Car) * 0.5f, Side * HalfWidthCm, 0.0f));
			const FVector Seen = Train->GetCarTransform(Other).InverseTransformPosition(Corner);
			LeastCm = FMath::Min(LeastCm, static_cast<float>(-TowardOther * Seen.X) - Train->GetCarLengthCm(Other) * 0.5f);
		}
		return LeastCm;
	};
	const auto LeastOverALap = [&]()
	{
		float LeastCm = MAX_flt;
		const int32 FrameCount = FMath::CeilToInt32(Track->GetLengthCm() / (FNTTrainSettings().SpeedCmPerSecond * FrameSeconds));
		for (int32 Frame = 0; Frame < FrameCount; ++Frame)
		{
			Train->AdvanceTrain(FrameSeconds);
			for (int32 Car = 1; Car < Train->GetCarCount(); ++Car)
			{
				LeastCm = FMath::Min3(LeastCm, ClearCm(Car, Car - 1), ClearCm(Car - 1, Car));
			}
		}
		return LeastCm;
	};

	const float WideTrackCm = LeastOverALap();
	AddInfo(FString::Printf(TEXT("The platforms stay at least %.0f cm apart on the test track."), WideTrackCm));
	TestTrue(TEXT("Wide platforms never touch on the test track"), WideTrackCm > 10.0f);

	// A 60 degree curve on the proposed 12 meter hex tiles, repeated into a circle, and the same on tiles twice as wide.
	for (const float TileCm : { 1200.0f, 2400.0f })
	{
		const float RadiusCm = TileCm * 0.5f * FMath::Tan(FMath::DegreesToRadians(60.0f));
		TArray<FVector> Circle;
		for (int32 Index = 0; Index < 16; ++Index)
		{
			const float Angle = UE_TWO_PI * Index / 16;
			Circle.Add(FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.0f) * RadiusCm);
		}
		Track->SetTrackPoints(Circle, true);
		Train->SetTrackPath(Track);
		AddInfo(FString::Printf(TEXT("On curves of %.0f m hex tiles (radius %.1f m) the platforms are %.0f cm apart."), TileCm / 100.0f, RadiusCm / 100.0f, LeastOverALap()));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainStopsTest, "NightTrain.Train.StopsWhenTheTrackRunsOut", TestFlags)
bool FNTTrainStopsTest::RunTest(const FString& Parameters)
{
	FTestWorld Test;
	ANTTrackPath* Track = Test.World->SpawnActor<ANTTrackPath>();
	Track->SetTrackPoints({ FVector::ZeroVector, FVector(6000.0f, 0.0f, 0.0f) }, false);
	ANTTrain* Train = Test.World->SpawnActor<ANTTrain>();
	Train->SetTrackPath(Track);

	TestFalse(TEXT("The train starts with track ahead of it"), Train->IsStopped());
	const float StartCm = Train->GetFrontDistanceCm();
	Train->AdvanceTrain(1.0f);
	TestEqual(TEXT("One second moves the train by its speed"), Train->GetFrontDistanceCm() - StartCm, FNTTrainSettings().SpeedCmPerSecond, 0.1f);

	for (int32 Step = 0; Step < 600; ++Step)
	{
		Train->AdvanceTrain(FrameSeconds);
	}
	TestTrue(TEXT("The train stops"), Train->IsStopped());
	TestEqual(TEXT("Its nose is at the end of the track"), Train->GetFrontDistanceCm(), Track->GetLengthCm(), 0.1f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainNoTrackTest, "NightTrain.Train.WaitsWithoutTrack", TestFlags)
bool FNTTrainNoTrackTest::RunTest(const FString& Parameters)
{
	FTestWorld Test;
	ANTTrain* Train = Test.World->SpawnActor<ANTTrain>();
	Train->AdvanceTrain(1.0f);
	TestTrue(TEXT("A train without a track is stopped"), Train->IsStopped());
	return true;
}

/** Waits until the train in the level being played has moved 5 meters, and fails after 10 seconds. */
class FNTWaitForTrainToMove : public IAutomationLatentCommand
{
public:
	explicit FNTWaitForTrainToMove(FAutomationTestBase* InTest)
		: Test(InTest)
	{
	}

	virtual bool Update() override
	{
		UWorld* World = AutomationCommon::GetAnyGameWorld();
		TActorIterator<ANTTrain> Train(World);
		if (!Train)
		{
			Test->AddError(TEXT("The level being played has no train."));
			return true;
		}
		if (Train->GetCarCount() > 0)
		{
			const FVector Now = Train->GetCarTransform(0).GetLocation();
			if (!Start.IsSet())
			{
				Start = Now;
			}
			if (FVector::Dist(Start.GetValue(), Now) > 500.0f)
			{
				Test->TestEqual(TEXT("The settings table gives an engine and three carriages"), Train->GetCarCount(), 4);
				return true;
			}
		}
		if (GetCurrentRunTime() > 10.0)
		{
			Test->AddError(TEXT("The train did not move in the level being played."));
			return true;
		}
		return false;
	}

private:
	FAutomationTestBase* Test;
	TOptional<FVector> Start;
};

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainLevelTest, "NightTrain.Train.MovesWhenTheTestLevelIsPlayed", TestFlags)
bool FNTTrainLevelTest::RunTest(const FString& Parameters)
{
	// Playing a level copies its actors, which the other tests don't cover.
	if (!TestTrue(TEXT("The test level opens"), AutomationOpenMap(TEXT("/Game/NightTrain/Train/L_Test_Train"))))
	{
		return false;
	}
	ADD_LATENT_AUTOMATION_COMMAND(FNTWaitForTrainToMove(this));
	ADD_LATENT_AUTOMATION_COMMAND(FExitGameCommand());
	return true;
}

#endif

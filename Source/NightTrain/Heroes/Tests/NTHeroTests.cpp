#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "../../Track/NTTrackPath.h"
#include "../../Train/NTTrain.h"
#include "../NTBlockHeroLooks.h"
#include "../NTCoalPickup.h"
#include "../NTHeroCharacter.h"
#include "../NTHeroTestGoals.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	constexpr EAutomationTestFlags HeroTestFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
	constexpr float HeroFrameSeconds = 1.0f / 60.0f;

	/** A world with ground, a track and a train without coal, so the train always runs at top speed. */
	struct FHeroTestWorld
	{
		FHeroTestWorld()
		{
			World = UWorld::CreateWorld(EWorldType::Game, false);
			GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
			World->InitializeActorsForPlay(FURL());
			World->GetWorldSettings()->NotifyBeginPlay();

			// The top of the ground is 24 cm below the rails, where the sleepers end.
			AStaticMeshActor* Ground = World->SpawnActorDeferred<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform(FRotator::ZeroRotator, FVector(0.0f, 0.0f, -74.0f), FVector(400.0f, 400.0f, 1.0f)));
			Ground->SetMobility(EComponentMobility::Movable);
			Ground->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
			Ground->FinishSpawning(FTransform::Identity, true);

			Track = World->SpawnActor<ANTTrackPath>();
			Train = World->SpawnActor<ANTTrain>();
			Train->SetTrackPath(Track);
		}

		~FHeroTestWorld()
		{
			World->EndPlay(EEndPlayReason::Quit);
			GEngine->DestroyWorldContext(World);
			World->DestroyWorld(false);
		}

		ANTHeroCharacter* AddHero(const FVector& Feet)
		{
			FActorSpawnParameters Parameters;
			Parameters.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			return World->SpawnActor<ANTHeroCharacter>(Feet + FVector(0.0f, 0.0f, 92.0f), FRotator::ZeroRotator, Parameters);
		}

		void Step()
		{
			World->Tick(LEVELTICK_All, HeroFrameSeconds);
			++GFrameCounter;
		}

		UWorld* World = nullptr;
		ANTTrackPath* Track = nullptr;
		ANTTrain* Train = nullptr;
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroStandsTest, "NightTrain.Heroes.StandStillOnEveryMovingPlatform", HeroTestFlags)
bool FNTHeroStandsTest::RunTest(const FString& Parameters)
{
	// Two heroes face three enemies on every platform for a whole lap. That is the biggest battle in the design.
	FHeroTestWorld Test;
	const TArray<FVector> Places = {
		FVector(-300.0f, -120.0f, 0.0f), FVector(-300.0f, 120.0f, 0.0f),
		FVector(300.0f, -170.0f, 0.0f), FVector(300.0f, 0.0f, 0.0f), FVector(300.0f, 170.0f, 0.0f) };
	TArray<ANTHeroCharacter*> Heroes;
	for (int32 Car = 0; Car < Test.Train->GetCarCount(); ++Car)
	{
		for (const FVector& Place : Places)
		{
			Heroes.Add(Test.AddHero(Test.Train->GetPlatformTransform(Car).TransformPosition(Place)));
		}
	}
	for (int32 Frame = 0; Frame < 30; ++Frame)
	{
		Test.Step();
	}
	const auto LocalPlace = [&](int32 Index)
	{
		return Test.Train->GetPlatformTransform(Index / Places.Num()).InverseTransformPosition(Heroes[Index]->GetFeetLocation());
	};
	TArray<FVector> Start;
	for (int32 Index = 0; Index < Heroes.Num(); ++Index)
	{
		TestEqual(TEXT("Everyone stands on their own platform"), Heroes[Index]->GetCarStoodOn(), Index / Places.Num());
		Start.Add(LocalPlace(Index));
	}

	float WorstSlideCm = 0.0f;
	const int32 FrameCount = FMath::CeilToInt32(Test.Track->GetLengthCm() / (FNTTrainSettings().SpeedCmPerSecond * HeroFrameSeconds));
	for (int32 Frame = 0; Frame < FrameCount; ++Frame)
	{
		Test.Step();
		for (int32 Index = 0; Index < Heroes.Num(); ++Index)
		{
			WorstSlideCm = FMath::Max(WorstSlideCm, FVector::Dist(LocalPlace(Index), Start[Index]));
		}
	}
	AddInfo(FString::Printf(TEXT("%d characters rode a whole lap of %.0f m. The furthest anyone slid is %.2f cm."), Heroes.Num(), Test.Track->GetLengthCm() / 100.0f, WorstSlideCm));
	TestTrue(TEXT("Nobody slides more than 5 cm in a lap"), WorstSlideCm < 5.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroJumpsTest, "NightTrain.Heroes.LandWhereTheyJumpedOnAMovingTrain", HeroTestFlags)
bool FNTHeroJumpsTest::RunTest(const FString& Parameters)
{
	FHeroTestWorld Test;
	ANTHeroCharacter* Hero = Test.AddHero(Test.Train->GetPlatformTransform(1).GetLocation());
	for (int32 Frame = 0; Frame < 30; ++Frame)
	{
		Test.Step();
	}
	float WorstCm = 0.0f;
	for (int32 Jump = 0; Jump < 10; ++Jump)
	{
		const FVector Before = Test.Train->GetPlatformTransform(1).InverseTransformPosition(Hero->GetFeetLocation());
		Hero->JumpOrLetGo();
		float HighestCm = 0.0f;
		for (int32 Frame = 0; Frame < 90; ++Frame)
		{
			Test.Step();
			Hero->StopJumping();
			HighestCm = FMath::Max(HighestCm, Test.Train->GetPlatformTransform(1).InverseTransformPosition(Hero->GetFeetLocation()).Z);
		}
		TestTrue(TEXT("The jump leaves the platform"), HighestCm > 40.0f);
		TestEqual(TEXT("The jump ends on the same platform"), Hero->GetCarStoodOn(), 1);
		WorstCm = FMath::Max(WorstCm, FVector::Dist2D(Before, Test.Train->GetPlatformTransform(1).InverseTransformPosition(Hero->GetFeetLocation())));
	}
	AddInfo(FString::Printf(TEXT("The furthest a standing jump lands from where it started is %.0f cm."), WorstCm));
	TestTrue(TEXT("A standing jump lands within 40 cm of its start"), WorstCm < 40.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroLaddersTest, "NightTrain.Heroes.ClimbEveryLadderOfAMovingTrain", HeroTestFlags)
bool FNTHeroLaddersTest::RunTest(const FString& Parameters)
{
	FHeroTestWorld Test;
	float LongestSeconds = 0.0f;
	for (int32 Car = 0; Car < Test.Train->GetCarCount(); ++Car)
	{
		for (const bool bRightSide : { false, true })
		{
			const FString Name = FString::Printf(TEXT("car %d, %s side"), Car, bRightSide ? TEXT("right") : TEXT("left"));
			const FNTLadder Ladder{ Car, bRightSide };

			// Start behind the ladder, like someone who has to catch up with it.
			const FVector Along = Test.Train->GetCarTransform(Car).GetUnitAxis(EAxis::X);
			ANTHeroCharacter* Hero = Test.AddHero(Test.Train->GetLadderLocation(Ladder, -20.0f, 200.0f) - Along * 300.0f);
			float Seconds = 0.0f;
			while (Hero->GetAvailableAction() != ENTHeroAction::ClimbUp && Seconds < 10.0f)
			{
				Hero->RunToward((Test.Train->GetLadderLocation(Ladder, 0.0f, 60.0f) - Hero->GetFeetLocation()).GetSafeNormal2D());
				Test.Step();
				Seconds += HeroFrameSeconds;
			}
			if (!TestTrue(FString::Printf(TEXT("A runner catches the ladder on %s"), *Name), Seconds < 10.0f))
			{
				Hero->Destroy();
				continue;
			}
			LongestSeconds = FMath::Max(LongestSeconds, Seconds);

			const auto Climb = [&]()
			{
				Hero->UseAction();
				TestTrue(TEXT("The climb starts"), Hero->IsClimbing());
				for (int32 Frame = 0; Frame < 180 && Hero->IsClimbing(); ++Frame)
				{
					Test.Step();
				}
				for (int32 Frame = 0; Frame < 20; ++Frame)
				{
					Test.Step();
				}
			};
			Climb();
			TestEqual(FString::Printf(TEXT("The climb ends on the platform of %s"), *Name), Hero->GetCarStoodOn(), Car);
			TestEqual(TEXT("The top of the ladder offers the way down"), Hero->GetAvailableAction(), ENTHeroAction::ClimbDown);
			Climb();
			TestTrue(FString::Printf(TEXT("The climb down ends on the ground beside %s"), *Name), Hero->IsOnGround());
			Hero->Destroy();
		}
	}
	AddInfo(FString::Printf(TEXT("Starting 3 m behind and 2 m beside a ladder, the longest chase took %.1f seconds."), LongestSeconds));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroHitTest, "NightTrain.Heroes.GetOutOfTheWayOfTheTrain", HeroTestFlags)
bool FNTHeroHitTest::RunTest(const FString& Parameters)
{
	// One person stands still in the middle of the track and one near its edge, while the whole train goes by.
	FHeroTestWorld Test;
	const FTransform Engine = Test.Train->GetCarTransform(0);
	const float NoseCm = Test.Train->GetCarLengthCm(0) * 0.5f;
	const TArray<ANTHeroCharacter*> Heroes = {
		Test.AddHero(Engine.TransformPosition(FVector(NoseCm + 500.0f, 5.0f, -20.0f))),
		Test.AddHero(Engine.TransformPosition(FVector(NoseCm + 500.0f, -200.0f, -20.0f))) };

	int32 InsideFrames = 0;
	float WorstStepCm = 0.0f;
	for (int32 Frame = 0; Frame < 1200; ++Frame)
	{
		TArray<FVector> Before;
		for (const ANTHeroCharacter* Hero : Heroes)
		{
			Before.Add(Hero->GetFeetLocation());
		}
		Test.Step();
		for (int32 Index = 0; Index < Heroes.Num(); ++Index)
		{
			const FVector Feet = Heroes[Index]->GetFeetLocation();
			const float StepCm = FVector::Dist(Before[Index], Feet);
			if (StepCm > 30.0f)
			{
				AddInfo(FString::Printf(TEXT("Frame %d: person %d was pushed %.0f cm."), Frame, Index, StepCm));
			}
			WorstStepCm = FMath::Max(WorstStepCm, StepCm);
			for (int32 Car = 0; Car < Test.Train->GetCarCount(); ++Car)
			{
				const FVector Local = Test.Train->GetCarTransform(Car).InverseTransformPosition(Feet);
				const bool bInside = FMath::Abs(Local.X) < Test.Train->GetCarLengthCm(Car) * 0.5f - 10.0f && FMath::Abs(Local.Y) < Test.Train->GetCarSettings().WidthCm * 0.5f - 20.0f;
				InsideFrames += bInside && Local.Z < 200.0f ? 1 : 0;
			}
		}
	}
	for (const ANTHeroCharacter* Hero : Heroes)
	{
		TestTrue(TEXT("Everyone ends up standing on the ground"), Hero->IsOnGround());
	}
	AddInfo(FString::Printf(TEXT("Frames spent inside a car: %d. The biggest push in one frame was %.0f cm."), InsideFrames, WorstStepCm));
	TestEqual(TEXT("Nobody is ever inside a car"), InsideFrames, 0);
	TestTrue(TEXT("Nobody is thrown"), WorstStepCm < 60.0f);
	return true;
}

/** Plays the mini player test in the level being played, using only what a player can do. Fails after 150 seconds. */
class FNTPlayMiniTest : public IAutomationLatentCommand
{
public:
	explicit FNTPlayMiniTest(FAutomationTestBase* InTest)
		: Test(InTest)
	{
	}

	virtual bool Update() override
	{
		UWorld* World = AutomationCommon::GetAnyGameWorld();
		if (!Hero.IsValid())
		{
			APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
			Hero = Player ? Cast<ANTHeroCharacter>(Player->GetPawn()) : nullptr;
			if (!Hero.IsValid() || !Hero->GetTrain())
			{
				if (GetCurrentRunTime() > 10.0)
				{
					Test->AddError(TEXT("The level being played gives the player no character or has no train."));
					return true;
				}
				return false;
			}
			Test->TestEqual(TEXT("The train waits for coal"), Hero->GetTrain()->GetSpeedCmPerSecond(), 0.0f);
		}

		Goals.Update(*Hero);
		if (Goals.IsAllDone())
		{
			Test->AddInfo(FString::Printf(TEXT("All steps of the mini test were done in %.0f seconds, with %d coal put in the fire."), GetCurrentRunTime(), Hero->GetFedCoal()));
			return true;
		}
		if (GetCurrentRunTime() > 150.0)
		{
			Test->AddError(FString::Printf(TEXT("The mini test wasn't finished. Step %d, carrying %d coal, fed %d, platforms %d, on car %d."),
				Step, Hero->GetCarriedCoal(), Hero->GetFedCoal(), Goals.GetPlatformsWalked(), Hero->GetCarStoodOn()));
			return true;
		}
		if (!Hero->IsClimbing())
		{
			Play(World);
		}
		return false;
	}

private:
	void Play(UWorld* World)
	{
		const ANTTrain* Train = Hero->GetTrain();
		const int32 LastCar = Train->GetCarCount() - 1;
		switch (Step)
		{
		case 0: // Fill the arms.
			if (Hero->GetCarriedCoal() >= Hero->GetSettings().MaxCarriedCoal || !RunToCoal(World))
			{
				++Step;
			}
			break;
		case 1: // Get on, then walk forward to the fire.
			if (Hero->IsOnGround())
			{
				RunToLadder(0, LastCar);
			}
			else if (Hero->GetAvailableAction() == ENTHeroAction::FeedFire)
			{
				++Step;
			}
			else
			{
				WalkToCar(0, Train->GetFirePlace());
			}
			break;
		case 2: // One coal every quarter of a second, like someone pressing a button.
			if (Hero->GetCarriedCoal() == 0)
			{
				++Step;
			}
			else if (World->GetTimeSeconds() > NextPressSeconds)
			{
				Hero->UseAction();
				NextPressSeconds = World->GetTimeSeconds() + 0.25;
			}
			break;
		case 3: // Walk to the tail and climb down.
		{
			const FNTLadder Ladder{ LastCar, bRightSide };
			WalkToCar(LastCar, Train->GetLadderLocation(Ladder, Train->GetCarSettings().PlatformHeightCm, -60.0f));
			if (Hero->GetCarStoodOn() == LastCar && Hero->GetAvailableAction() == ENTHeroAction::ClimbDown)
			{
				Hero->UseAction();
				++Step;
			}
			break;
		}
		case 4: // Grab one coal outside.
			if (Hero->GetCarriedCoal() > 0 || !RunToCoal(World))
			{
				++Step;
			}
			break;
		default: // Catch the train again.
			if (Hero->IsOnGround())
			{
				RunToLadder(0, LastCar);
			}
			break;
		}
	}

	bool RunToCoal(UWorld* World)
	{
		const ANTTrain* Train = Hero->GetTrain();
		const ANTCoalPickup* Closest = nullptr;
		float ClosestCm = MAX_flt;
		for (TActorIterator<ANTCoalPickup> It(World); It; ++It)
		{
			// Stay on this side, because the train is in the way of the other one.
			const float DistanceCm = Hero->GetDistanceTo(*It);
			if (It->IsAvailable() && IsRightOfTrain(It->GetActorLocation()) == IsRightOfTrain(Hero->GetFeetLocation()) && DistanceCm < ClosestCm)
			{
				Closest = *It;
				ClosestCm = DistanceCm;
			}
		}
		if (Closest)
		{
			RunTo(Closest->GetActorLocation());
		}
		bRightSide = IsRightOfTrain(Hero->GetFeetLocation());
		return Closest && Train;
	}

	bool IsRightOfTrain(const FVector& Location) const
	{
		const ANTTrain* Train = Hero->GetTrain();
		int32 Nearest = 0;
		for (int32 Car = 1; Car < Train->GetCarCount(); ++Car)
		{
			if (FVector::DistSquared(Train->GetCarTransform(Car).GetLocation(), Location) < FVector::DistSquared(Train->GetCarTransform(Nearest).GetLocation(), Location))
			{
				Nearest = Car;
			}
		}
		return Train->GetCarTransform(Nearest).InverseTransformPosition(Location).Y > 0.0;
	}

	void RunToLadder(int32 FirstCar, int32 LastCar)
	{
		const ANTTrain* Train = Hero->GetTrain();
		bRightSide = IsRightOfTrain(Hero->GetFeetLocation());
		FVector Target = FVector::ZeroVector;
		double ClosestCm = TNumericLimits<double>::Max();
		for (int32 Car = FirstCar; Car <= LastCar; ++Car)
		{
			const FVector Foot = Train->GetLadderLocation(FNTLadder{ Car, bRightSide }, 0.0f, 60.0f);
			const double DistanceCm = FVector::Dist2D(Foot, Hero->GetFeetLocation());
			if (DistanceCm < ClosestCm)
			{
				ClosestCm = DistanceCm;
				Target = Foot;
			}
		}
		RunTo(Target);
		if (Hero->GetAvailableAction() == ENTHeroAction::ClimbUp)
		{
			Hero->UseAction();
		}
	}

	/** Walks over the bridges to a car, then to a place on it. */
	void WalkToCar(int32 Car, const FVector& Place)
	{
		const ANTTrain* Train = Hero->GetTrain();
		const int32 Now = Hero->GetCarStoodOn();
		if (Now != INDEX_NONE)
		{
			LastStoodOn = Now;
		}
		if (LastStoodOn == Car)
		{
			RunTo(Place);
			return;
		}
		const int32 Next = LastStoodOn + (Car > LastStoodOn ? 1 : -1);
		const float Exit = Car > LastStoodOn ? -1.0f : 1.0f;
		const FTransform Here = Train->GetPlatformTransform(LastStoodOn);
		const FVector Local = Here.InverseTransformPosition(Hero->GetFeetLocation());
		// Line up with the bridge before crossing it.
		const bool bLinedUp = FMath::Abs(Local.Y) < 40.0f || Now == INDEX_NONE;
		const float HereEndCm = Exit * (Train->GetPlatformSizeCm(LastStoodOn).X * 0.5f - 80.0f);
		const float ThereEndCm = -Exit * (Train->GetPlatformSizeCm(Next).X * 0.5f - 80.0f);
		RunTo(bLinedUp ? Train->GetPlatformTransform(Next).TransformPosition(FVector(ThereEndCm, 0.0f, 0.0f)) : Here.TransformPosition(FVector(HereEndCm, 0.0f, 0.0f)));
	}

	void RunTo(const FVector& Place)
	{
		const FVector Way = Place - Hero->GetFeetLocation();
		Hero->RunToward(FVector(Way.X, Way.Y, 0.0f) / 50.0f);
	}

	FAutomationTestBase* Test;
	TWeakObjectPtr<ANTHeroCharacter> Hero;
	FNTHeroTestGoals Goals;
	int32 Step = 0;
	int32 LastStoodOn = 0;
	bool bRightSide = false;
	double NextPressSeconds = 0.0;
};

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroLevelTest, "NightTrain.Heroes.PlayTheMiniTestInTheTestLevel", HeroTestFlags)
bool FNTHeroLevelTest::RunTest(const FString& Parameters)
{
	if (!TestTrue(TEXT("The test level opens"), AutomationOpenMap(TEXT("/Game/NightTrain/Heroes/L_Test_Heroes"))))
	{
		return false;
	}
	ADD_LATENT_AUTOMATION_COMMAND(FNTPlayMiniTest(this));
	ADD_LATENT_AUTOMATION_COMMAND(FExitGameCommand());
	return true;
}

#endif

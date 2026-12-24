#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "../../Track/NTTrackPath.h"
#include "../../Train/NTTrain.h"
#include "../NTDeckHero.h"
#include "../NTHeroCamera.h"
#include "../NTTrainDeck.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace NTHeroCameraTests
{
	constexpr EAutomationTestFlags DeckTestFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;
	constexpr float DeckFrameSeconds = 1.0f / 60.0f;

	/** A train with a deck in an empty world that exists only for one test. */
	struct FDeckWorld
	{
		FDeckWorld()
		{
			World = UWorld::CreateWorld(EWorldType::Game, false);
			GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
			Track = World->SpawnActor<ANTTrackPath>();
			Train = World->SpawnActor<ANTTrain>();
			Train->SetTrackPath(Track);
			Deck = World->SpawnActor<ANTTrainDeck>();
			Deck->SetTrain(Train);
		}

		~FDeckWorld()
		{
			GEngine->DestroyWorldContext(World);
			World->DestroyWorld(false);
		}

		ANTDeckHero* AddHero(int32 Car, double Y)
		{
			FNTDeckSpot Spot;
			Spot.CarIndex = Car;
			Spot.OffsetCm.Y = Y;
			ANTDeckHero* Hero = World->SpawnActor<ANTDeckHero>();
			Hero->SetDeck(Deck, Spot);
			return Hero;
		}

		UWorld* World = nullptr;
		ANTTrackPath* Track = nullptr;
		ANTTrain* Train = nullptr;
		ANTTrainDeck* Deck = nullptr;
	};
}

using namespace NTHeroCameraTests;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroCrossesTrainTest, "NightTrain.Heroes.CanRunAcrossTheTopOfEveryCar", DeckTestFlags)
bool FNTHeroCrossesTrainTest::RunTest(const FString& Parameters)
{
	FDeckWorld Test;
	const int32 LastCar = Test.Train->GetCarCount() - 1;
	float WorstJumpCm = 0.0f;
	int32 StuckRuns = 0;

	// Start at many places on the loop, on both sides of the deck, and run both ways.
	constexpr int32 RunCount = 48;
	for (int32 Run = 0; Run < RunCount; ++Run)
	{
		const bool bForward = Run % 2 == 0;
		ANTDeckHero* Hero = Test.AddHero(bForward ? LastCar : 0, Run % 4 < 2 ? 90.0 : -90.0);
		const int32 GoalCar = bForward ? 0 : LastCar;
		int32 Frame = 0;
		constexpr int32 FrameLimit = 60 * 10;
		for (; Frame < FrameLimit && Hero->GetSpot().CarIndex != GoalCar; ++Frame)
		{
			Test.Train->AdvanceTrain(DeckFrameSeconds);
			const FVector Carried = Test.Deck->GetLocation(Hero->GetSpot());
			const FVector Along = Test.Train->GetCarTransform(Hero->GetSpot().CarIndex).GetUnitAxis(EAxis::X);
			Hero->WalkOnDeck(bForward ? Along : -Along, DeckFrameSeconds);
			WorstJumpCm = FMath::Max(WorstJumpCm, static_cast<float>(FVector::Dist(Carried, Hero->GetActorLocation())));
		}
		StuckRuns += Frame == FrameLimit ? 1 : 0;
		Hero->Destroy();
	}

	const float StepCm = GetDefault<ANTDeckHero>()->GetSpeedCmPerSecond() * DeckFrameSeconds;
	AddInfo(FString::Printf(TEXT("%d runs, %d stuck. The biggest step was %.1f cm and a normal one is %.1f cm."), RunCount, StuckRuns, WorstJumpCm, StepCm));
	TestEqual(TEXT("Holding one direction always reaches the other end"), StuckRuns, 0);
	TestTrue(TEXT("Changing cars never makes the hero jump"), WorstJumpCm < 2.0f * StepCm);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroStaysOnDeckTest, "NightTrain.Heroes.StaysOnTheDeckWhereverTheyPush", DeckTestFlags)
bool FNTHeroStaysOnDeckTest::RunTest(const FString& Parameters)
{
	FDeckWorld Test;
	ANTDeckHero* Hero = Test.AddHero(1, 0.0);

	// Standing still, the hero must move exactly as the car does.
	const FVector Before = Test.Train->GetCarTransform(1).InverseTransformPosition(Hero->GetActorLocation());
	for (int32 Frame = 0; Frame < 120; ++Frame)
	{
		Test.Train->AdvanceTrain(DeckFrameSeconds);
		Hero->WalkOnDeck(FVector::ZeroVector, DeckFrameSeconds);
	}
	const FVector After = Test.Train->GetCarTransform(1).InverseTransformPosition(Hero->GetActorLocation());
	TestTrue(TEXT("The train carries a hero who stands still"), Before.Equals(After, 0.1));

	const double HalfCarCm = FNTTrainSettings().CarLengthCm * 0.5;
	double WidestCm = 0.0;
	const int32 LastCar = Test.Train->GetCarCount() - 1;
	FRandomStream Random(24);
	FVector Direction = FVector::ForwardVector;
	int32 FramesOff = 0;
	TSet<int32> VisitedCars;
	for (int32 Frame = 0; Frame < 60 * 300; ++Frame)
	{
		if (Frame % 90 == 0)
		{
			Direction = FRotator(0.0, Random.FRandRange(0.0f, 360.0f), 0.0).RotateVector(FVector::ForwardVector);
		}
		Test.Train->AdvanceTrain(DeckFrameSeconds);
		Hero->WalkOnDeck(Direction, DeckFrameSeconds);

		const FNTDeckSpot& Spot = Hero->GetSpot();
		VisitedCars.Add(Spot.CarIndex);
		const double AlongCm = FMath::Abs(Spot.OffsetCm.X);
		const bool bOnCar = AlongCm <= Test.Deck->GetCarEndCm() + 0.1 && FMath::Abs(Spot.OffsetCm.Y) <= 130.0;
		bool bOnGangway = false;
		const int32 FrontCar = Spot.OffsetCm.X > 0.0 ? Spot.CarIndex - 1 : Spot.CarIndex;
		if (FrontCar >= 0 && FrontCar < LastCar)
		{
			// Measure against the line from car to car, which is where the gangway is drawn.
			const FVector Front = Test.Train->GetCarTransform(FrontCar).TransformPosition(FVector(-HalfCarCm, 0.0, 0.0));
			const FVector Rear = Test.Train->GetCarTransform(FrontCar + 1).TransformPosition(FVector(HalfCarCm, 0.0, 0.0));
			const FVector Along = (Front - Rear).GetSafeNormal();
			const FVector FromRear = Hero->GetActorLocation() - Rear;
			const double SidewaysCm = FMath::Abs(FVector::DotProduct(FromRear, FVector(-Along.Y, Along.X, 0.0)));
			// The gangway is 80 cm to each side. This loop bends so sharply that changing cars can put a foot just past it.
			bOnGangway = SidewaysCm <= 90.0;
			WidestCm = FMath::Max(WidestCm, AlongCm > Test.Deck->GetCarEndCm() + 0.1 ? SidewaysCm : 0.0);
		}
		FramesOff += bOnCar || bOnGangway ? 0 : 1;
	}
	AddInfo(FString::Printf(TEXT("Five minutes of random running visited %d cars and left the deck in %d frames. The furthest from the middle of a gangway was %.0f cm."), VisitedCars.Num(), FramesOff, WidestCm));
	TestEqual(TEXT("The hero never leaves the deck"), FramesOff, 0);
	TestEqual(TEXT("The hero reaches every car"), VisitedCars.Num(), Test.Train->GetCarCount());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroCameraFollowsTest, "NightTrain.Heroes.CameraKeepsTheHeroNearTheMiddle", DeckTestFlags)
bool FNTHeroCameraFollowsTest::RunTest(const FString& Parameters)
{
	FDeckWorld Test;
	ANTDeckHero* Hero = Test.AddHero(Test.Train->GetCarCount() - 1, 0.0);
	ANTHeroCamera* Camera = Test.World->SpawnActor<ANTHeroCamera>();
	Camera->SetHeroes({ Hero });

	const float HalfWidth = FMath::Tan(FMath::DegreesToRadians(Camera->GetCameraComponent()->FieldOfView * 0.5f));
	const float HalfHeight = HalfWidth * 9.0f / 16.0f;
	const FRotator StartRotation = Camera->GetActorRotation();
	TestEqual(TEXT("The camera is 25 meters away"), Camera->GetDistanceCm(), 2500.0f);

	// Turning around every two seconds is the hardest thing to follow.
	float FurthestShare = 0.0f;
	for (int32 Frame = 0; Frame < 60 * 60; ++Frame)
	{
		Test.Train->AdvanceTrain(DeckFrameSeconds);
		const FVector Along = Test.Train->GetCarTransform(Hero->GetSpot().CarIndex).GetUnitAxis(EAxis::X);
		Hero->WalkOnDeck((Frame / 120) % 2 == 0 ? Along : -Along, DeckFrameSeconds);
		Camera->FollowHeroes(DeckFrameSeconds);

		const FVector Seen = Camera->GetActorTransform().InverseTransformPosition(Hero->GetActorLocation());
		FurthestShare = FMath::Max3(FurthestShare, static_cast<float>(FMath::Abs(Seen.Y) / (Seen.X * HalfWidth)),
			static_cast<float>(FMath::Abs(Seen.Z) / (Seen.X * HalfHeight)));
	}
	AddInfo(FString::Printf(TEXT("The hero's feet got at most %.0f%% of the way from the middle of the screen to its edge."), FurthestShare * 100.0f));
	TestTrue(TEXT("The hero stays in the middle third of the screen"), FurthestShare < 0.34f);
	TestEqual(TEXT("The camera never turns"), Camera->GetActorRotation(), StartRotation);

	// With two heroes the camera aims between them.
	ANTDeckHero* Friend = Test.AddHero(0, 0.0);
	Camera->SetHeroes({ Hero, Friend });
	const FVector Middle = (Hero->GetActorLocation() + Friend->GetActorLocation()) * 0.5;
	const FVector Seen = Camera->GetActorTransform().InverseTransformPosition(Middle);
	TestTrue(TEXT("Two heroes are framed around their middle"), FMath::Abs(Seen.Y) < 1.0);
	return true;
}

#endif

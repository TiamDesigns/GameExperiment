#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "Misc/AutomationTest.h"
#include "../../Train/NTTrainCamera.h"
#include "../NTHeroCamera.h"
#include "../NTHeroCameraSubsystem.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace NTHeroCameraTests
{
	constexpr EAutomationTestFlags CameraTestFlags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter;

	/** An empty world that exists only for one test. */
	struct FCameraWorld
	{
		FCameraWorld()
		{
			World = UWorld::CreateWorld(EWorldType::Game, false);
			GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
		}

		~FCameraWorld()
		{
			GEngine->DestroyWorldContext(World);
			World->DestroyWorld(false);
		}

		UWorld* World = nullptr;
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroCameraFollowsTest, "NightTrain.Heroes.CameraKeepsTheHeroNearTheMiddle", NTHeroCameraTests::CameraTestFlags)
bool FNTHeroCameraFollowsTest::RunTest(const FString& Parameters)
{
	NTHeroCameraTests::FCameraWorld Test;
	AActor* Hero = Test.World->SpawnActor<ACharacter>();
	ANTHeroCamera* Camera = Test.World->SpawnActor<ANTHeroCamera>();
	Camera->SetHeroes({ Hero });

	const float HalfWidth = FMath::Tan(FMath::DegreesToRadians(Camera->GetCameraComponent()->FieldOfView * 0.5f));
	const float HalfHeight = HalfWidth * 9.0f / 16.0f;
	const FRotator StartRotation = Camera->GetActorRotation();
	TestEqual(TEXT("The camera starts 25 meters away"), static_cast<float>(FVector::Dist(Camera->GetActorLocation(), Hero->GetActorLocation())), 2500.0f, 1.0f);

	// The hardest case: a train at 4 m/s carries a hero who runs at 6 m/s and turns around every two seconds.
	constexpr float FrameSeconds = 1.0f / 60.0f;
	float FurthestShare = 0.0f;
	for (int32 Frame = 0; Frame < 60 * 60; ++Frame)
	{
		const float Direction = (Frame / 120) % 2 == 0 ? 1.0f : -1.0f;
		const FVector Along = FRotator(0.0, Frame * 0.1, 0.0).RotateVector(FVector::ForwardVector);
		Hero->SetActorLocation(Hero->GetActorLocation() + Along * (400.0f + Direction * 600.0f) * FrameSeconds);
		Camera->FollowHeroes(FrameSeconds);

		const FVector Seen = Camera->GetActorTransform().InverseTransformPosition(Hero->GetActorLocation());
		FurthestShare = FMath::Max3(FurthestShare, static_cast<float>(FMath::Abs(Seen.Y) / (Seen.X * HalfWidth)),
			static_cast<float>(FMath::Abs(Seen.Z) / (Seen.X * HalfHeight)));
	}
	AddInfo(FString::Printf(TEXT("The hero got at most %.0f%% of the way from the middle of the screen to its edge."), FurthestShare * 100.0f));
	TestTrue(TEXT("The hero stays in the middle third of the screen"), FurthestShare < 0.34f);
	TestEqual(TEXT("The camera never turns"), Camera->GetActorRotation(), StartRotation);

	Camera->AddZoomSteps(100.0f);
	TestEqual(TEXT("Zooming in stops at the closest distance"), Camera->GetWantedDistanceCm(), 1500.0f, 1.0f);
	Camera->AddZoomSteps(-100.0f);
	TestEqual(TEXT("Zooming out stops at the furthest distance"), Camera->GetWantedDistanceCm(), 8200.0f, 1.0f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTHeroCameraTakesOverTest, "NightTrain.Heroes.CameraTakesOverWhenAPlayerHasACharacter", NTHeroCameraTests::CameraTestFlags)
bool FNTHeroCameraTakesOverTest::RunTest(const FString& Parameters)
{
	NTHeroCameraTests::FCameraWorld Test;
	UNTHeroCameraSubsystem* Subsystem = Test.World->GetSubsystem<UNTHeroCameraSubsystem>();
	ANTTrainCamera* TrainCamera = Test.World->SpawnActor<ANTTrainCamera>(FVector::ZeroVector, FRotator(0.0, 35.0, 0.0));
	APlayerController* Player = Test.World->SpawnActor<APlayerController>();
	if (!TestNotNull(TEXT("The game world has the camera subsystem"), Subsystem) || !TestNotNull(TEXT("The test has a player"), Player))
	{
		return false;
	}

	Player->Possess(Test.World->SpawnActor<APawn>());
	Player->SetViewTarget(TrainCamera);
	Subsystem->UpdatePlayers();
	TestTrue(TEXT("Without a character, the player keeps the train camera"), Player->GetViewTarget() == TrainCamera);

	ACharacter* Hero = Test.World->SpawnActor<ACharacter>();
	Player->Possess(Hero);
	Player->SetViewTarget(TrainCamera);
	Subsystem->UpdatePlayers();
	ANTHeroCamera* HeroCamera = Subsystem->GetHeroCamera();
	if (!TestNotNull(TEXT("A character brings the hero camera"), HeroCamera))
	{
		return false;
	}
	TestTrue(TEXT("The player looks through it"), Player->GetViewTarget() == HeroCamera);
	TestTrue(TEXT("It follows the character"), HeroCamera->IsFollowing({ Hero }));
	TestEqual(TEXT("It looks the same way as the train camera"), static_cast<float>(HeroCamera->GetActorRotation().Yaw), 35.0f, 0.1f);

	AActor* Cutscene = Test.World->SpawnActor<ACameraActor>();
	Player->SetViewTarget(Cutscene);
	Subsystem->UpdatePlayers();
	TestTrue(TEXT("It doesn't interrupt another view"), Player->GetViewTarget() == Cutscene);
	return true;
}

#endif

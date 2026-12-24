#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "../../Track/NTTrackPath.h"
#include "../NTTrain.h"
#include "../NTTrainCamera.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FNTTrainCameraViewTest, "NightTrain.Train.CameraShowsTheTrainAndRoomToRun",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FNTTrainCameraViewTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);

	ANTTrackPath* Track = World->SpawnActor<ANTTrackPath>();
	ANTTrain* Train = World->SpawnActor<ANTTrain>();
	Train->SetTrackPath(Track);
	ANTTrainCamera* Camera = World->SpawnActor<ANTTrainCamera>();
	Camera->SetTrain(Train);

	// Room to run on both sides of every car, and behind the last one, must stay on a 16:9 screen.
	const float RoomBesideCm = Train->GetCarSettings().WidthCm * 0.5f + 800.0f;
	constexpr float RoomBehindCm = 500.0f;
	constexpr float FrameSeconds = 1.0f / 60.0f;
	const float HalfWidth = FMath::Tan(FMath::DegreesToRadians(Camera->GetCameraComponent()->FieldOfView * 0.5f));
	const float HalfHeight = HalfWidth * 9.0f / 16.0f;

	const FRotator StartRotation = Camera->GetActorRotation();
	float FullestShare = 0.0f;
	float WorstStepCm = 0.0f;
	const int32 FrameCount = FMath::CeilToInt32(Track->GetLengthCm() / (FNTTrainSettings().SpeedCmPerSecond * FrameSeconds));
	for (int32 Frame = 0; Frame < FrameCount; ++Frame)
	{
		const FVector Before = Camera->GetActorLocation();
		Train->AdvanceTrain(FrameSeconds);
		Camera->FollowTrain(FrameSeconds);
		WorstStepCm = FMath::Max(WorstStepCm, FVector::Dist(Before, Camera->GetActorLocation()));

		TArray<FVector> MustSee;
		for (int32 Car = 0; Car < Train->GetCarCount(); ++Car)
		{
			const FTransform CarTransform = Train->GetCarTransform(Car);
			for (const float End : { -0.5f, 0.0f, 0.5f })
			{
				const float X = End * Train->GetCarLengthCm(Car);
				MustSee.Add(CarTransform.TransformPosition(FVector(X, RoomBesideCm, 0.0f)));
				MustSee.Add(CarTransform.TransformPosition(FVector(X, -RoomBesideCm, 0.0f)));
			}
		}
		const int32 LastCar = Train->GetCarCount() - 1;
		MustSee.Add(Train->GetCarTransform(0).TransformPosition(FVector(Train->GetCarLengthCm(0) * 0.5f, 0.0f, 420.0f)));
		MustSee.Add(Train->GetCarTransform(LastCar).TransformPosition(FVector(Train->GetCarLengthCm(LastCar) * -0.5f - RoomBehindCm, 0.0f, 0.0f)));

		for (const FVector& Point : MustSee)
		{
			const FVector Seen = Camera->GetActorTransform().InverseTransformPosition(Point);
			FullestShare = FMath::Max3(FullestShare, static_cast<float>(FMath::Abs(Seen.Y) / (Seen.X * HalfWidth)),
				static_cast<float>(FMath::Abs(Seen.Z) / (Seen.X * HalfHeight)));
		}
	}

	AddInfo(FString::Printf(TEXT("The furthest point that must be seen is %.0f%% of the way from the middle of the screen to its edge. The biggest camera step is %.1f cm."),
		FullestShare * 100.0f, WorstStepCm));
	TestTrue(TEXT("The train and the room around it stay on the screen for a whole lap"), FullestShare < 1.0f);
	TestTrue(TEXT("The camera moves smoothly"), WorstStepCm < 2.0f * FNTTrainSettings().SpeedCmPerSecond * FrameSeconds);
	TestEqual(TEXT("The camera never turns"), Camera->GetActorRotation(), StartRotation);

	// Zoomed all the way in, the view follows one actor and still never turns.
	const AActor* CloseUp = World->SpawnActor<ANTTrackPath>();
	Camera->ZoomIn(5.0f, CloseUp);
	for (int32 Frame = 0; Frame < 600; ++Frame)
	{
		Camera->FollowTrain(FrameSeconds);
	}
	TestEqual(TEXT("Zoomed in, the camera is close to the actor"), static_cast<float>(FVector::Dist(Camera->GetActorLocation(), CloseUp->GetActorLocation())),
		FNTTrainCameraSettings().CloseDistanceCm, 5.0f);
	TestEqual(TEXT("Zoomed in, it still doesn't turn"), Camera->GetActorRotation(), StartRotation);

	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif

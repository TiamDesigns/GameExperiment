#include "NTHeroCamera.h"

#include "Camera/CameraComponent.h"

ANTHeroCamera::ANTHeroCamera(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryActorTick.bCanEverTick = true;

	// TODO(2.6): Move these to TrainCameraSettings.csv. That also means importing its Data Table again in the editor.
	Settings.DistanceCm = 2500.0f;
	// Heroes run and turn suddenly, so the train camera's speed of 3 trails too far behind.
	Settings.FollowSpeed = 6.0f;
	WantedDistanceCm = DistanceCm = Settings.DistanceCm;

	// Fill the whole screen instead of adding black bars.
	GetCameraComponent()->SetConstraintAspectRatio(false);
}

void ANTHeroCamera::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	GetCameraComponent()->SetFieldOfView(Settings.FieldOfViewDegrees);
	SetActorRotation(FRotator(-Settings.DownAngleDegrees, GetActorRotation().Yaw, 0.0f));
}

void ANTHeroCamera::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	FollowHeroes(DeltaSeconds);
}

void ANTHeroCamera::SetHeroes(const TArray<AActor*>& NewHeroes)
{
	for (AActor* Hero : Heroes)
	{
		if (IsValid(Hero))
		{
			RemoveTickPrerequisiteActor(Hero);
		}
	}
	Heroes.Reset();
	for (AActor* Hero : NewHeroes)
	{
		if (IsValid(Hero))
		{
			// Moving after the heroes keeps the picture from shaking.
			AddTickPrerequisiteActor(Hero);
			Heroes.Add(Hero);
		}
	}

	if (FindMiddle(LookAt))
	{
		SetActorLocation(LookAt - GetActorForwardVector() * DistanceCm);
	}
}

bool ANTHeroCamera::IsFollowing(const TArray<AActor*>& Others) const
{
	if (Heroes.Num() != Others.Num())
	{
		return false;
	}
	for (int32 Index = 0; Index < Others.Num(); ++Index)
	{
		if (Heroes[Index] != Others[Index])
		{
			return false;
		}
	}
	return true;
}

void ANTHeroCamera::FollowHeroes(float DeltaSeconds)
{
	FVector Middle;
	if (FindMiddle(Middle))
	{
		LookAt = FMath::VInterpTo(LookAt, Middle, DeltaSeconds, Settings.FollowSpeed);
		DistanceCm = FMath::FInterpTo(DistanceCm, WantedDistanceCm, DeltaSeconds, Settings.FollowSpeed);
		SetActorLocation(LookAt - GetActorForwardVector() * DistanceCm);
	}
}

void ANTHeroCamera::AddZoomSteps(float Steps)
{
	// Each step is a share of the distance, so zooming feels the same up close and far away.
	constexpr float ZoomPerStep = 1.2f;
	WantedDistanceCm = FMath::Clamp(WantedDistanceCm * FMath::Pow(ZoomPerStep, -Steps), ClosestDistanceCm, FurthestDistanceCm);
}

bool ANTHeroCamera::FindMiddle(FVector& OutMiddle) const
{
	FVector Sum = FVector::ZeroVector;
	int32 Count = 0;
	for (const AActor* Hero : Heroes)
	{
		if (IsValid(Hero))
		{
			Sum += Hero->GetActorLocation();
			++Count;
		}
	}
	if (Count == 0)
	{
		return false;
	}
	OutMiddle = Sum / Count;
	return true;
}

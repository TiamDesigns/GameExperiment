#include "NTHeroCamera.h"

#include "Camera/CameraComponent.h"

namespace
{
	// Aim at the body instead of the feet, so the hero sits in the middle of the picture.
	constexpr float AimHeightCm = 100.0f;
}

ANTHeroCamera::ANTHeroCamera(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryActorTick.bCanEverTick = true;

	// TODO(2.6): Move these to TrainCameraSettings.csv once both owners agree on this camera.
	Settings.DistanceCm = 2500.0f;
	// Heroes run faster than the train and turn suddenly, so the train camera's speed of 3 trails too far behind.
	Settings.FollowSpeed = 6.0f;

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
		if (Hero)
		{
			RemoveTickPrerequisiteActor(Hero);
		}
	}
	Heroes.Reset();
	for (AActor* Hero : NewHeroes)
	{
		if (Hero)
		{
			// Moving after the heroes keeps the picture from shaking.
			AddTickPrerequisiteActor(Hero);
			Heroes.Add(Hero);
		}
	}

	FVector Wanted;
	if (FindWantedLocation(Wanted))
	{
		SetActorLocation(Wanted);
	}
}

void ANTHeroCamera::FollowHeroes(float DeltaSeconds)
{
	FVector Wanted;
	if (FindWantedLocation(Wanted))
	{
		SetActorLocation(FMath::VInterpTo(GetActorLocation(), Wanted, DeltaSeconds, Settings.FollowSpeed));
	}
}

bool ANTHeroCamera::FindWantedLocation(FVector& OutLocation) const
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
	OutLocation = Sum / Count + FVector::UpVector * AimHeightCm - GetActorForwardVector() * Settings.DistanceCm;
	return true;
}

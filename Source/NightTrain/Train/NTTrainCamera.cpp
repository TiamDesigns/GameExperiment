#include "NTTrainCamera.h"

#include "Camera/CameraComponent.h"
#include "NTTrain.h"

ANTTrainCamera::ANTTrainCamera(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryActorTick.bCanEverTick = true;

	// Fill the whole screen instead of adding black bars.
	GetCameraComponent()->SetConstraintAspectRatio(false);
}

void ANTTrainCamera::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadSettings();
	JumpToTrain();
}

void ANTTrainCamera::BeginPlay()
{
	Super::BeginPlay();
	LoadSettings();
	SetTrain(Train);
}

void ANTTrainCamera::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	FollowTrain(DeltaSeconds);
}

void ANTTrainCamera::SetTrain(ANTTrain* NewTrain)
{
	if (Train)
	{
		RemoveTickPrerequisiteActor(Train);
	}
	Train = NewTrain;
	if (Train)
	{
		// Moving after the train keeps the picture from shaking.
		AddTickPrerequisiteActor(Train);
	}
	JumpToTrain();
}

void ANTTrainCamera::FollowTrain(float DeltaSeconds)
{
	if (Train)
	{
		SetActorLocation(FMath::VInterpTo(GetActorLocation(), GetWantedLocation(), DeltaSeconds, Settings.FollowSpeed));
	}
}

void ANTTrainCamera::LoadSettings()
{
	if (!SettingsRow.IsNull())
	{
		if (const FNTTrainCameraSettings* Row = SettingsRow.GetRow<FNTTrainCameraSettings>(TEXT("ANTTrainCamera")))
		{
			Settings = *Row;
		}
	}
	GetCameraComponent()->SetFieldOfView(Settings.FieldOfViewDegrees);
	SetActorRotation(FRotator(-Settings.DownAngleDegrees, GetActorRotation().Yaw, 0.0f));
}

void ANTTrainCamera::JumpToTrain()
{
	if (Train)
	{
		SetActorLocation(GetWantedLocation());
	}
}

FVector ANTTrainCamera::GetWantedLocation() const
{
	return Train->GetMiddleLocation() - GetActorForwardVector() * Settings.DistanceCm;
}

#include "NTTrain.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NTCoalFireLooks.h"
#include "../Track/NTTrackPath.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// Wheels sit this far from the middle of a car, as a share of its length.
	constexpr float WheelOffsetShare = 0.35f;
	constexpr float CubeSizeCm = 100.0f;
}

ANTTrain::ANTTrain()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	BlockMesh = CubeMesh.Object;
	BlockMaterial = ShapeMaterial.Object;
}

void ANTTrain::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LoadSettings();
	RebuildCars();
	MoveToStart();
}

void ANTTrain::BeginPlay()
{
	Super::BeginPlay();

	// Copying a level to play it keeps the blocks but not the list of cars, so build them again.
	LoadSettings();
	RebuildCars();
	MoveToStart();
}

void ANTTrain::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AdvanceTrain(DeltaSeconds);
}

void ANTTrain::SetTrackPath(ANTTrackPath* NewTrackPath)
{
	TrackPath = NewTrackPath;
	MoveToStart();
}

void ANTTrain::SetTrainSettings(const FNTTrainSettings& NewSettings)
{
	Settings = NewSettings;
	RebuildCars();
	MoveToStart();
}

void ANTTrain::SetCoalSettings(const FNTCoalSettings& NewSettings)
{
	bUsesCoal = true;
	CoalSettings = NewSettings;
	RebuildCars();
	MoveToStart();
}

bool ANTTrain::AddCoal()
{
	return bUsesCoal && CoalFire.AddCoal();
}

float ANTTrain::GetSpeedCmPerSecond() const
{
	if (IsStopped())
	{
		return 0.0f;
	}
	return bUsesCoal ? CoalFire.GetSpeedCmPerSecond() : Settings.SpeedCmPerSecond;
}

void ANTTrain::AdvanceTrain(float DeltaSeconds)
{
	float MoveCm = Settings.SpeedCmPerSecond * DeltaSeconds;
	if (bUsesCoal)
	{
		MoveCm = CoalFire.Advance(DeltaSeconds);
		if (IsStopped())
		{
			CoalFire.StopMoving();
		}
		CoalFireLooks->ShowFire(CoalFire, DeltaSeconds);
	}
	if (IsStopped())
	{
		return;
	}

	const float LengthCm = TrackPath->GetLengthCm();
	FrontDistanceCm += MoveCm;
	// Wrapping keeps the number small, so a long run doesn't lose precision.
	FrontDistanceCm = TrackPath->IsClosedLoop() ? FMath::Fmod(FrontDistanceCm, LengthCm) : FMath::Min(FrontDistanceCm, LengthCm);
	PlaceCars();
}

float ANTTrain::GetTrainLengthCm() const
{
	return Cars.Num() * Settings.CarLengthCm + FMath::Max(0, Cars.Num() - 1) * Settings.CarGapCm;
}

bool ANTTrain::IsStopped() const
{
	if (!TrackPath || TrackPath->GetLengthCm() <= 0.0f)
	{
		return true;
	}
	return !TrackPath->IsClosedLoop() && FrontDistanceCm >= TrackPath->GetLengthCm();
}

FTransform ANTTrain::GetCarTransform(int32 CarIndex) const
{
	return Cars[CarIndex]->GetComponentTransform();
}

FVector ANTTrain::GetMiddleLocation() const
{
	FVector Sum = FVector::ZeroVector;
	for (const USceneComponent* Car : Cars)
	{
		Sum += Car->GetComponentLocation();
	}
	return Cars.IsEmpty() ? GetActorLocation() : Sum / Cars.Num();
}

float ANTTrain::GetWheelDistanceCm(int32 CarIndex, bool bFrontWheels) const
{
	const float MiddleCm = FrontDistanceCm - CarIndex * (Settings.CarLengthCm + Settings.CarGapCm) - Settings.CarLengthCm * 0.5f;
	return MiddleCm + (bFrontWheels ? 1.0f : -1.0f) * Settings.CarLengthCm * WheelOffsetShare;
}

void ANTTrain::LoadSettings()
{
	if (!CoalSettingsRow.IsNull())
	{
		if (const FNTCoalSettings* Row = CoalSettingsRow.GetRow<FNTCoalSettings>(TEXT("ANTTrain")))
		{
			CoalSettings = *Row;
			bUsesCoal = true;
		}
	}
	if (SettingsRow.IsNull())
	{
		return;
	}
	if (const FNTTrainSettings* Row = SettingsRow.GetRow<FNTTrainSettings>(TEXT("ANTTrain")))
	{
		Settings = *Row;
	}
}

void ANTTrain::MoveToStart()
{
	if (!TrackPath)
	{
		return;
	}

	// The whole train starts on the track, so its nose starts one train length in.
	FrontDistanceCm = GetTrainLengthCm();
	if (FrontDistanceCm > TrackPath->GetLengthCm())
	{
		UE_LOG(LogTemp, Warning, TEXT("%s is longer than its track, so some cars will overlap."), *GetName());
		FrontDistanceCm = TrackPath->GetLengthCm();
	}
	PlaceCars();
}

void ANTTrain::PlaceCars()
{
	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		const FVector Front = TrackPath->GetLocationAtDistance(GetWheelDistanceCm(Index, true));
		const FVector Rear = TrackPath->GetLocationAtDistance(GetWheelDistanceCm(Index, false));
		Cars[Index]->SetWorldLocationAndRotation((Front + Rear) * 0.5f, FRotationMatrix::MakeFromXZ(Front - Rear, FVector::UpVector).ToQuat());
	}
}

void ANTTrain::RebuildCars()
{
	// Search the actor instead of using Cars, because blocks can outlive that list.
	TArray<USceneComponent*> OldComponents;
	GetComponents(OldComponents);
	for (USceneComponent* Component : OldComponents)
	{
		if (Component != GetRootComponent())
		{
			Component->DestroyComponent();
		}
	}
	Cars.Reset();
	CoalFireLooks = nullptr;
	CoalFire.Reset(CoalSettings, Settings.SpeedCmPerSecond);

	const float Length = Settings.CarLengthCm;
	for (int32 Index = 0; Index <= Settings.CarriageCount; ++Index)
	{
		USceneComponent* Car = NewObject<USceneComponent>(this);
		Car->CreationMethod = EComponentCreationMethod::UserConstructionScript;
		Car->SetupAttachment(GetRootComponent());
		Car->RegisterComponent();
		Cars.Add(Car);

		// The dark base shows where the wheels are until the real models exist.
		AddBlock(Car, FVector(0.0f, 0.0f, 35.0f), FVector(Length * 0.95f, 160.0f, 70.0f), FLinearColor(0.03f, 0.03f, 0.04f));
		if (Index == 0)
		{
			AddBlock(Car, FVector(Length * 0.12f, 0.0f, 145.0f), FVector(Length * 0.7f, 170.0f, 150.0f), FLinearColor(0.55f, 0.05f, 0.04f));
			AddBlock(Car, FVector(Length * -0.35f, 0.0f, 190.0f), FVector(Length * 0.28f, 240.0f, 240.0f), FLinearColor(0.35f, 0.03f, 0.03f));
			AddBlock(Car, FVector(Length * 0.36f, 0.0f, 265.0f), FVector(50.0f, 50.0f, 90.0f), FLinearColor(0.03f, 0.03f, 0.04f));
			if (bUsesCoal)
			{
				// The coal lies on top of the boiler, because the camera looks down at the train.
				CoalFireLooks = NewObject<UNTCoalFireLooks>(this);
				CoalFireLooks->CreationMethod = EComponentCreationMethod::UserConstructionScript;
				CoalFireLooks->SetupAttachment(Car);
				CoalFireLooks->SetRelativeLocation(FVector(Length * 0.04f, 0.0f, 220.0f));
				CoalFireLooks->RegisterComponent();
				CoalFireLooks->Build(CoalSettings.MaxCoal);
			}
		}
		else
		{
			AddBlock(Car, FVector(0.0f, 0.0f, 175.0f), FVector(Length, 240.0f, 210.0f), FLinearColor(0.05f, 0.16f, 0.32f));
			AddBlock(Car, FVector(0.0f, 0.0f, 290.0f), FVector(Length * 0.96f, 200.0f, 20.0f), FLinearColor(0.5f, 0.36f, 0.12f));
		}
	}
}

void ANTTrain::AddBlock(USceneComponent* Car, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color)
{
	UStaticMeshComponent* Block = NewObject<UStaticMeshComponent>(this);
	Block->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Block->SetStaticMesh(BlockMesh);
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(BlockMaterial, Block);
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	Block->SetMaterial(0, Material);
	Block->SetupAttachment(Car);
	Block->SetRelativeLocation(CenterCm);
	Block->SetRelativeScale3D(SizeCm / CubeSizeCm);
	Block->RegisterComponent();
}

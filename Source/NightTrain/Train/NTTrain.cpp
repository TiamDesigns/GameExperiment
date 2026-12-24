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
	constexpr float CarCubeSizeCm = 100.0f;

	// These shape the placeholder blocks, so they stay out of the tuning data.
	constexpr float PlatformThicknessCm = 20.0f;
	constexpr float BridgeWidthCm = 170.0f;
	constexpr float BridgeOverlapCm = 40.0f;
	constexpr float BridgeThicknessCm = 6.0f;
	constexpr float EndRailHeightCm = 60.0f;
	constexpr float LadderWidthCm = 70.0f;
	constexpr float LadderFromRearCm = 170.0f;
	constexpr float BodyInsetCm = 10.0f;
	// The rails lie this far above the ground.
	constexpr float RailAboveGroundCm = 24.0f;

	const FLinearColor DarkColor(0.03f, 0.03f, 0.04f);
	const FLinearColor RedColor(0.55f, 0.05f, 0.04f);
	const FLinearColor CarriageBlueColor(0.05f, 0.16f, 0.32f);
	const FLinearColor WindowColor(0.85f, 0.65f, 0.28f);
	const FLinearColor PlatformColor(0.17f, 0.1f, 0.055f);
	const FLinearColor TrimColor(0.5f, 0.36f, 0.12f);
	const FLinearColor LadderColor(0.95f, 0.75f, 0.1f);
}

ANTTrain::ANTTrain()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	BlockMesh = CubeMesh.Object;
	BlockMaterial = ShapeMaterial.Object;

	// Every train uses the same car sizes unless its level chooses another row.
	static ConstructorHelpers::FObjectFinder<UDataTable> CarTable(TEXT("/Game/NightTrain/Data/DT_TrainCarSettings.DT_TrainCarSettings"));
	CarSettingsRow.DataTable = CarTable.Object;
	CarSettingsRow.RowName = TEXT("Default");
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

void ANTTrain::SetCarSettings(const FNTTrainCarSettings& NewSettings)
{
	CarSettings = NewSettings;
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
		StopCars();
		return;
	}

	const float LengthCm = TrackPath->GetLengthCm();
	FrontDistanceCm += MoveCm;
	// Wrapping keeps the number small, so a long run doesn't lose precision.
	FrontDistanceCm = TrackPath->IsClosedLoop() ? FMath::Fmod(FrontDistanceCm, LengthCm) : FMath::Min(FrontDistanceCm, LengthCm);
	PlaceCars(DeltaSeconds);
}

float ANTTrain::GetTrainLengthCm() const
{
	const int32 Carriages = FMath::Max(0, Cars.Num() - 1);
	return Cars.IsEmpty() ? 0.0f : CarSettings.EngineLengthCm + Carriages * (CarSettings.CarriageLengthCm + CarSettings.GapCm);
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

float ANTTrain::GetCarLengthCm(int32 CarIndex) const
{
	return CarIndex == 0 ? CarSettings.EngineLengthCm : CarSettings.CarriageLengthCm;
}

float ANTTrain::GetMiddleDistanceCm(int32 CarIndex) const
{
	if (CarIndex == 0)
	{
		return FrontDistanceCm - CarSettings.EngineLengthCm * 0.5f;
	}
	return FrontDistanceCm - CarSettings.EngineLengthCm - CarIndex * (CarSettings.CarriageLengthCm + CarSettings.GapCm) + CarSettings.CarriageLengthCm * 0.5f;
}

float ANTTrain::GetWheelDistanceCm(int32 CarIndex, bool bFrontWheels) const
{
	return GetMiddleDistanceCm(CarIndex) + (bFrontWheels ? 1.0f : -1.0f) * GetCarLengthCm(CarIndex) * WheelOffsetShare;
}

FTransform ANTTrain::GetPlatformTransform(int32 CarIndex) const
{
	const float MiddleCm = CarIndex == 0 ? CarSettings.EngineNoseCm * -0.5f : 0.0f;
	return FTransform(FVector(MiddleCm, 0.0f, CarSettings.PlatformHeightCm)) * GetCarTransform(CarIndex);
}

FVector2D ANTTrain::GetPlatformSizeCm(int32 CarIndex) const
{
	return FVector2D(GetCarLengthCm(CarIndex) - (CarIndex == 0 ? CarSettings.EngineNoseCm : 0.0f), CarSettings.WidthCm);
}

int32 ANTTrain::FindPlatformUnder(const FVector& FeetLocation) const
{
	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		const FVector Local = GetPlatformTransform(Index).InverseTransformPosition(FeetLocation);
		const FVector2D HalfCm = GetPlatformSizeCm(Index) * 0.5f;
		if (FMath::Abs(Local.X) <= HalfCm.X && FMath::Abs(Local.Y) <= HalfCm.Y && Local.Z > -PlatformThicknessCm)
		{
			return Index;
		}
	}
	return INDEX_NONE;
}

FVector ANTTrain::GetLadderLocation(const FNTLadder& Ladder, float HeightCm, float OutCm) const
{
	const float Side = Ladder.bRightSide ? 1.0f : -1.0f;
	const FVector Local(LadderFromRearCm - GetCarLengthCm(Ladder.CarIndex) * 0.5f, Side * (CarSettings.WidthCm * 0.5f + OutCm), HeightCm);
	return GetCarTransform(Ladder.CarIndex).TransformPosition(Local);
}

bool ANTTrain::FindLadder(const FVector& FeetLocation, float ReachCm, FNTLadder& OutLadder) const
{
	float ClosestCm = ReachCm;
	bool bFound = false;
	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		const FVector Local = GetCarTransform(Index).InverseTransformPosition(FeetLocation);
		// Someone falling past the middle of a ladder can't grab it.
		const bool bOnPlatform = FMath::Abs(Local.Z - CarSettings.PlatformHeightCm) < 30.0f;
		const bool bOnGround = Local.Z < 60.0f;
		if (!bOnPlatform && !bOnGround)
		{
			continue;
		}
		for (const bool bRightSide : { false, true })
		{
			const FNTLadder Ladder{ Index, bRightSide };
			const float DistanceCm = FVector::Dist2D(FeetLocation, GetLadderLocation(Ladder, 0.0f, 0.0f));
			// The body of the car is between the ground and the ladder on the other side.
			const bool bSameSide = (Local.Y > 0.0f) == bRightSide;
			if (bSameSide && DistanceCm < ClosestCm)
			{
				ClosestCm = DistanceCm;
				OutLadder = Ladder;
				bFound = true;
			}
		}
	}
	return bFound;
}

FVector ANTTrain::GetFirePlace() const
{
	return GetPlatformTransform(0).TransformPosition(FVector(GetPlatformSizeCm(0).X * 0.5f - 70.0f, 0.0f, 0.0f));
}

bool ANTTrain::CanReachFire(const FVector& FeetLocation, float ReachCm) const
{
	return bUsesCoal && FindPlatformUnder(FeetLocation) == 0 && FVector::Dist2D(FeetLocation, GetFirePlace()) < ReachCm;
}

FVector ANTTrain::GetMoveOutOfTheWay(const FVector& FeetLocation, float RadiusCm, float DeltaSeconds) const
{
	constexpr float NoseDepthCm = 60.0f;
	constexpr float SideSpeedCmPerSecond = 400.0f;
	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		const FTransform Car = GetCarTransform(Index);
		const FVector Local = Car.InverseTransformPosition(FeetLocation);
		const float InFrontCm = GetCarLengthCm(Index) * 0.5f + RadiusCm - FMath::Abs(Local.X);
		const float InSideCm = CarSettings.WidthCm * 0.5f - BodyInsetCm + RadiusCm - FMath::Abs(Local.Y);
		if (InFrontCm <= 0.0f || InSideCm <= 0.0f || Local.Z > CarSettings.PlatformHeightCm - PlatformThicknessCm)
		{
			continue;
		}
		const float Side = Local.Y < 0.0f ? -1.0f : 1.0f;
		if (Local.X > 0.0f && InFrontCm < NoseDepthCm && InSideCm > InFrontCm)
		{
			// Carried along by the nose, someone also slides to the side, so they aren't stuck in front of it forever.
			return Car.TransformVector(FVector(InFrontCm, Side * SideSpeedCmPerSecond * DeltaSeconds, 0.0f));
		}
		return Car.TransformVector(FVector(0.0f, Side * InSideCm, 0.0f));
	}
	return FVector::ZeroVector;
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
	if (!CarSettingsRow.IsNull())
	{
		if (const FNTTrainCarSettings* Row = CarSettingsRow.GetRow<FNTTrainCarSettings>(TEXT("ANTTrain")))
		{
			CarSettings = *Row;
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

void ANTTrain::PlaceCars(float DeltaSeconds)
{
	const auto MovePart = [DeltaSeconds](USceneComponent* Part, const FVector& Location, const FQuat& Rotation)
	{
		const FVector Velocity = DeltaSeconds > 0.0f ? (Location - Part->GetComponentLocation()) / DeltaSeconds : FVector::ZeroVector;
		Part->SetWorldLocationAndRotation(Location, Rotation);
		// Someone who jumps off a block takes its velocity along, and Unreal can't work it out for blocks that are placed by hand.
		for (USceneComponent* Block : Part->GetAttachChildren())
		{
			Block->ComponentVelocity = Velocity;
		}
		return Velocity;
	};

	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		const FVector Front = TrackPath->GetLocationAtDistance(GetWheelDistanceCm(Index, true));
		const FVector Rear = TrackPath->GetLocationAtDistance(GetWheelDistanceCm(Index, false));
		CarVelocities[Index] = MovePart(Cars[Index], (Front + Rear) * 0.5f, FRotationMatrix::MakeFromXZ(Front - Rear, FVector::UpVector).ToQuat());
	}
	for (int32 Index = 0; Index < Bridges.Num(); ++Index)
	{
		const FVector Ahead = GetCarTransform(Index).TransformPosition(FVector(GetCarLengthCm(Index) * -0.5f, 0.0f, CarSettings.PlatformHeightCm));
		const FVector Behind = GetCarTransform(Index + 1).TransformPosition(FVector(GetCarLengthCm(Index + 1) * 0.5f, 0.0f, CarSettings.PlatformHeightCm));
		MovePart(Bridges[Index], (Ahead + Behind) * 0.5f, FRotationMatrix::MakeFromXZ(Ahead - Behind, FVector::UpVector).ToQuat());
	}
}

void ANTTrain::StopCars()
{
	for (int32 Index = 0; Index < Cars.Num(); ++Index)
	{
		CarVelocities[Index] = FVector::ZeroVector;
		for (USceneComponent* Block : Cars[Index]->GetAttachChildren())
		{
			Block->ComponentVelocity = FVector::ZeroVector;
		}
	}
	for (USceneComponent* Bridge : Bridges)
	{
		for (USceneComponent* Block : Bridge->GetAttachChildren())
		{
			Block->ComponentVelocity = FVector::ZeroVector;
		}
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
	Bridges.Reset();
	CoalFireLooks = nullptr;
	CoalFire.Reset(CoalSettings, Settings.SpeedCmPerSecond);

	for (int32 Index = 0; Index <= Settings.CarriageCount; ++Index)
	{
		USceneComponent* Car = AddPart();
		Cars.Add(Car);

		// The dark base shows where the wheels are until the real models exist.
		AddBlock(Car, FVector(0.0f, 0.0f, 35.0f), FVector(GetCarLengthCm(Index) * 0.95f, CarSettings.WidthCm * 0.8f, 70.0f), DarkColor);
		if (Index == 0)
		{
			BuildEngine(Car);
		}
		else
		{
			BuildCarriage(Car);
		}
		const float PlatformMiddleCm = Index == 0 ? CarSettings.EngineNoseCm * -0.5f : 0.0f;
		BuildPlatform(Car, GetPlatformSizeCm(Index).X, PlatformMiddleCm, Index > 0, Index < Settings.CarriageCount);

		if (Index < Settings.CarriageCount)
		{
			USceneComponent* Bridge = AddPart();
			Bridges.Add(Bridge);
			AddBlock(Bridge, FVector(0.0f, 0.0f, 0.0f), FVector(CarSettings.GapCm + BridgeOverlapCm * 2.0f, BridgeWidthCm, BridgeThicknessCm), TrimColor);
		}
	}
	CarVelocities.Init(FVector::ZeroVector, Cars.Num());
}

void ANTTrain::BuildEngine(USceneComponent* Car)
{
	const float FrontCm = CarSettings.EngineLengthCm * 0.5f;
	const float NoseCm = CarSettings.EngineNoseCm;
	const float TopCm = CarSettings.PlatformHeightCm;
	const float BodyWidthCm = CarSettings.WidthCm - BodyInsetCm * 2.0f;
	const float CabLengthCm = CarSettings.EngineLengthCm - NoseCm;
	const float BodyTopCm = TopCm - PlatformThicknessCm;

	AddBlock(Car, FVector(NoseCm * -0.5f, 0.0f, (70.0f + BodyTopCm) * 0.5f), FVector(CabLengthCm - 20.0f, BodyWidthCm, BodyTopCm - 70.0f), RedColor);
	AddBlock(Car, FVector(FrontCm - NoseCm * 0.5f, 0.0f, (70.0f + TopCm) * 0.5f), FVector(NoseCm, BodyWidthCm * 0.8f, TopCm - 70.0f), RedColor * 0.7f);
	AddBlock(Car, FVector(FrontCm - 35.0f, 0.0f, TopCm + 60.0f), FVector(60.0f, 60.0f, 120.0f), DarkColor);
	AddBlock(Car, FVector(FrontCm + 10.0f, 0.0f, 35.0f), FVector(40.0f, BodyWidthCm * 0.9f, 40.0f), DarkColor, false);
	if (bUsesCoal)
	{
		// The coal lies across the nose, in front of the platform, so it can be fed from there and seen from above.
		CoalFireLooks = NewObject<UNTCoalFireLooks>(this);
		CoalFireLooks->CreationMethod = EComponentCreationMethod::UserConstructionScript;
		CoalFireLooks->SetupAttachment(Car);
		CoalFireLooks->SetRelativeLocationAndRotation(FVector(FrontCm - NoseCm + 95.0f, 0.0f, TopCm + 4.0f), FRotator(0.0f, 90.0f, 0.0f));
		CoalFireLooks->RegisterComponent();
		CoalFireLooks->Build(CoalSettings.MaxCoal);
	}
}

void ANTTrain::BuildCarriage(USceneComponent* Car)
{
	const float LengthCm = CarSettings.CarriageLengthCm;
	const float BodyWidthCm = CarSettings.WidthCm - BodyInsetCm * 2.0f;
	const float BodyTopCm = CarSettings.PlatformHeightCm - PlatformThicknessCm;
	AddBlock(Car, FVector(0.0f, 0.0f, (70.0f + BodyTopCm) * 0.5f), FVector(LengthCm - 20.0f, BodyWidthCm, BodyTopCm - 70.0f), CarriageBlueColor);

	// Lit windows and a door on both sides make it read as a passenger car.
	const float WindowZ = BodyTopCm - 70.0f;
	const float FirstWindowX = LadderFromRearCm - LengthCm * 0.5f + 130.0f;
	const float DoorX = LengthCm * 0.5f - 90.0f;
	const int32 WindowCount = FMath::Max(1, FMath::FloorToInt32((DoorX - 70.0f - FirstWindowX) / 110.0f) + 1);
	for (const float Side : { -1.0f, 1.0f })
	{
		const float Y = Side * BodyWidthCm * 0.5f;
		for (int32 Index = 0; Index < WindowCount; ++Index)
		{
			AddBlock(Car, FVector(FirstWindowX + Index * 110.0f, Y, WindowZ), FVector(80.0f, 6.0f, 80.0f), WindowColor, false);
		}
		AddBlock(Car, FVector(DoorX, Y, 165.0f), FVector(85.0f, 6.0f, 180.0f), TrimColor, false);
	}
}

void ANTTrain::BuildPlatform(USceneComponent* Car, float LengthCm, float MiddleCm, bool bOpenFront, bool bOpenRear)
{
	const float TopCm = CarSettings.PlatformHeightCm;
	const float WidthCm = CarSettings.WidthCm;
	AddBlock(Car, FVector(MiddleCm, 0.0f, TopCm - PlatformThicknessCm * 0.5f), FVector(LengthCm, WidthCm, PlatformThicknessCm), PlatformColor);

	// Low rails at the ends keep people out of the gap between two cars. The sides stay open, for ladders and quick exits.
	for (const float End : { -1.0f, 1.0f })
	{
		const float X = MiddleCm + End * (LengthCm * 0.5f - 5.0f);
		const float Z = TopCm + EndRailHeightCm * 0.5f;
		if (End > 0.0f ? bOpenFront : bOpenRear)
		{
			const float RailCm = (WidthCm - BridgeWidthCm - 20.0f) * 0.5f;
			for (const float Side : { -1.0f, 1.0f })
			{
				AddBlock(Car, FVector(X, Side * (WidthCm - RailCm) * 0.5f, Z), FVector(10.0f, RailCm, EndRailHeightCm), TrimColor);
			}
		}
		else
		{
			AddBlock(Car, FVector(X, 0.0f, Z), FVector(10.0f, WidthCm, EndRailHeightCm), TrimColor);
		}
	}

	// The ladders aren't solid, so nobody gets caught on them while running past.
	const float LadderX = LadderFromRearCm - LengthCm * 0.5f + MiddleCm;
	const float LadderHeightCm = TopCm + RailAboveGroundCm - 10.0f;
	for (const float Side : { -1.0f, 1.0f })
	{
		const float Y = Side * (WidthCm * 0.5f + 6.0f);
		for (const float Post : { -0.5f, 0.5f })
		{
			AddBlock(Car, FVector(LadderX + Post * LadderWidthCm, Y, TopCm - LadderHeightCm * 0.5f + 4.0f), FVector(8.0f, 10.0f, LadderHeightCm), LadderColor, false);
		}
		for (float RungZ = TopCm - 20.0f; RungZ > 0.0f; RungZ -= 40.0f)
		{
			AddBlock(Car, FVector(LadderX, Y, RungZ), FVector(LadderWidthCm, 8.0f, 8.0f), LadderColor, false);
		}
		// A bright patch marks the top of the ladder for someone looking down from the camera.
		AddBlock(Car, FVector(LadderX, Side * (WidthCm * 0.5f - 30.0f), TopCm + 1.0f), FVector(LadderWidthCm, 60.0f, 3.0f), LadderColor, false);
	}
}

USceneComponent* ANTTrain::AddPart()
{
	USceneComponent* Part = NewObject<USceneComponent>(this);
	Part->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Part->SetupAttachment(GetRootComponent());
	Part->RegisterComponent();
	return Part;
}

UStaticMeshComponent* ANTTrain::AddBlock(USceneComponent* Car, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color, bool bSolid)
{
	UStaticMeshComponent* Block = NewObject<UStaticMeshComponent>(this);
	Block->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Block->SetStaticMesh(BlockMesh);
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(BlockMaterial, Block);
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	Block->SetMaterial(0, Material);
	Block->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	Block->SetupAttachment(Car);
	Block->SetRelativeLocation(CenterCm);
	Block->SetRelativeScale3D(SizeCm / CarCubeSizeCm);
	Block->RegisterComponent();
	return Block;
}

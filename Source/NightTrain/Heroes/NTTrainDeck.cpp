#include "NTTrainDeck.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "../Train/NTTrain.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr float PlateMeshSizeCm = 100.0f;
	constexpr float PlateThicknessCm = 10.0f;
	// Without this, someone in the exact middle of a gangway could switch cars every frame.
	constexpr float ChangeCarMarginCm = 5.0f;
	// Below this share of the push, a hero is walking along the end of a car, not trying to leave it.
	constexpr double TowardGapShare = 0.5;
}

ANTTrainDeck::ANTTrainDeck()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	PlateMesh = CubeMesh.Object;
	PlateMaterial = ShapeMaterial.Object;
}

void ANTTrainDeck::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	FollowTrain();
}

void ANTTrainDeck::SetTrain(ANTTrain* NewTrain)
{
	if (Train)
	{
		RemoveTickPrerequisiteActor(Train);
	}
	Train = NewTrain;
	if (Train)
	{
		// Moving after the train keeps the plates from trailing behind the cars.
		AddTickPrerequisiteActor(Train);
	}
	RebuildPlates();
	FollowTrain();
}

void ANTTrainDeck::FollowTrain()
{
	if (!HasCars())
	{
		return;
	}

	const int32 CarCount = Train->GetCarCount();
	if (Plates.Num() != CarCount * 2 - 1)
	{
		RebuildPlates();
	}

	const FVector PlateMiddle(0.0f, 0.0f, DeckHeightCm - PlateThicknessCm * 0.5f);
	for (int32 Car = 0; Car < CarCount; ++Car)
	{
		const FTransform CarTransform = Train->GetCarTransform(Car);
		Plates[Car]->SetWorldLocationAndRotation(CarTransform.TransformPosition(PlateMiddle), CarTransform.GetRotation());

		if (Car > 0)
		{
			// Aim each gangway from one car to the next, so it also joins them on a curve.
			const FVector HalfCar(GetCarLengthCm() * 0.5f, 0.0f, 0.0f);
			const FVector Front = Train->GetCarTransform(Car - 1).TransformPosition(PlateMiddle - HalfCar);
			const FVector Rear = CarTransform.TransformPosition(PlateMiddle + HalfCar);
			Plates[CarCount + Car - 1]->SetWorldLocationAndRotation((Front + Rear) * 0.5f, FRotationMatrix::MakeFromXZ(Front - Rear, FVector::UpVector).ToQuat());
		}
	}
}

bool ANTTrainDeck::HasCars() const
{
	return Train && Train->GetCarCount() > 0;
}

FVector ANTTrainDeck::GetLocation(const FNTDeckSpot& Spot) const
{
	return Train->GetCarTransform(Spot.CarIndex).TransformPosition(FVector(Spot.OffsetCm.X, Spot.OffsetCm.Y, DeckHeightCm));
}

FNTDeckSpot ANTTrainDeck::Walk(const FNTDeckSpot& From, const FVector& WorldMoveCm) const
{
	if (!HasCars())
	{
		return From;
	}

	const FVector Move = Train->GetCarTransform(From.CarIndex).InverseTransformVectorNoScale(WorldMoveCm);
	const double EndCm = GetCarEndCm();
	const double SideCm = DeckHalfWidthCm - EdgeMarginCm;
	const double GangwayCm = GangwayHalfWidthCm - EdgeMarginCm;

	FNTDeckSpot To = From;
	To.OffsetCm.X = From.OffsetCm.X + Move.X;
	To.OffsetCm.Y = FMath::Clamp(From.OffsetCm.Y + Move.Y, -SideCm, SideCm);
	if (FMath::Abs(To.OffsetCm.X) <= EndCm)
	{
		return To;
	}

	const bool bTowardEngine = To.OffsetCm.X > 0.0;
	const int32 NextCar = From.CarIndex + (bTowardEngine ? -1 : 1);
	const bool bHasNextCar = NextCar >= 0 && NextCar < Train->GetCarCount();
	const bool bIsOnGangway = FMath::Abs(From.OffsetCm.X) > EndCm;
	if (!bHasNextCar || (!bIsOnGangway && FMath::Abs(From.OffsetCm.Y) > GangwayCm))
	{
		To.OffsetCm.X = bTowardEngine ? EndCm : -EndCm;
		if (bHasNextCar && FMath::Abs(Move.X) > FMath::Abs(Move.Y) * TowardGapShare)
		{
			// Slide to the gangway even if the push points outward. The camera never turns, so on a curve most pushes do.
			const double TargetY = FMath::Clamp(From.OffsetCm.Y, -GangwayCm, GangwayCm);
			To.OffsetCm.Y = FMath::FInterpConstantTo(From.OffsetCm.Y, TargetY, 1.0, Move.Size2D());
		}
		return To;
	}

	// On a bend two cars don't line up exactly, so a hero can arrive a little past this limit. Ease them back at walking speed.
	const double LimitCm = FMath::Max(GangwayCm, FMath::Abs(From.OffsetCm.Y) - Move.Size2D());
	To.OffsetCm.Y = FMath::Clamp(To.OffsetCm.Y, -LimitCm, LimitCm);

	// Change cars where both are equally far away. On a curve that isn't the same distance along every part of the gangway.
	const FVector Offset = Train->GetCarTransform(NextCar).InverseTransformPosition(GetLocation(To));
	if (FMath::Abs(Offset.X) + ChangeCarMarginCm < FMath::Abs(To.OffsetCm.X))
	{
		// The place in the world stays the same. Only the car that carries the hero changes.
		To.CarIndex = NextCar;
		To.OffsetCm = FVector2D(Offset.X, Offset.Y);
	}
	return To;
}

float ANTTrainDeck::GetCarEndCm() const
{
	return GetCarLengthCm() * 0.5f - EdgeMarginCm;
}

float ANTTrainDeck::GetCarSpacingCm() const
{
	// With one car there is no gap, so any spacing longer than the car works.
	return Train->GetCarCount() > 1 ? Train->GetWheelDistanceCm(0, true) - Train->GetWheelDistanceCm(1, true) : Train->GetTrainLengthCm() * 2.0f;
}

float ANTTrainDeck::GetCarLengthCm() const
{
	return Train->GetTrainLengthCm() - (Train->GetCarCount() - 1) * GetCarSpacingCm();
}

void ANTTrainDeck::RebuildPlates()
{
	for (UStaticMeshComponent* Plate : Plates)
	{
		Plate->DestroyComponent();
	}
	Plates.Reset();
	if (!HasCars())
	{
		return;
	}

	const int32 CarCount = Train->GetCarCount();
	for (int32 Car = 0; Car < CarCount; ++Car)
	{
		Plates.Add(AddPlate(FVector(GetCarLengthCm(), DeckHalfWidthCm * 2.0f, PlateThicknessCm), FLinearColor(0.12f, 0.11f, 0.14f)));
	}
	for (int32 Gap = 1; Gap < CarCount; ++Gap)
	{
		// The gangway reaches a little onto both cars, which hides the corners on a curve.
		const float LengthCm = GetCarSpacingCm() - GetCarLengthCm() + EdgeMarginCm;
		Plates.Add(AddPlate(FVector(LengthCm, GangwayHalfWidthCm * 2.0f, PlateThicknessCm * 1.2f), FLinearColor(0.35f, 0.16f, 0.07f)));
	}
}

UStaticMeshComponent* ANTTrainDeck::AddPlate(const FVector& SizeCm, const FLinearColor& Color)
{
	UStaticMeshComponent* Plate = NewObject<UStaticMeshComponent>(this);
	Plate->SetStaticMesh(PlateMesh);
	Plate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(PlateMaterial, Plate);
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	Plate->SetMaterial(0, Material);
	Plate->SetupAttachment(GetRootComponent());
	Plate->SetRelativeScale3D(SizeCm / PlateMeshSizeCm);
	Plate->RegisterComponent();
	return Plate;
}

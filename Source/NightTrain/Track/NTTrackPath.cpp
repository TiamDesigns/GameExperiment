#include "NTTrackPath.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SplineComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// These only change how the placeholder track looks, so they stay out of the tuning data.
	constexpr float RailGaugeCm = 280.0f;
	constexpr float RailSizeCm = 12.0f;
	constexpr float SleeperSpacingCm = 100.0f;
	constexpr float SleeperHeightCm = 12.0f;
	constexpr float CubeSizeCm = 100.0f;
}

ANTTrackPath::ANTTrackPath()
{
	PrimaryActorTick.bCanEverTick = false;

	Spline = CreateDefaultSubobject<USplineComponent>(TEXT("Spline"));
	SetRootComponent(Spline);

	Rails = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Rails"));
	Rails->SetupAttachment(Spline);
	Sleepers = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Sleepers"));
	Sleepers->SetupAttachment(Spline);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	Rails->SetStaticMesh(CubeMesh.Object);
	Sleepers->SetStaticMesh(CubeMesh.Object);

	// The default line is a three-lobed loop, because it bends both left and right.
	// Its sharpest bend has a radius of about 20 meters. Much less makes the wide cars touch each other.
	// With fewer points, the line between them bends more sharply than that.
	TArray<FVector> Points;
	constexpr int32 PointCount = 36;
	for (int32 Index = 0; Index < PointCount; ++Index)
	{
		const float Angle = UE_TWO_PI * Index / PointCount;
		const float Radius = 4500.0f + 1050.0f * FMath::Cos(3.0f * Angle);
		Points.Add(FVector(Radius * FMath::Cos(Angle), Radius * FMath::Sin(Angle), 0.0f));
	}
	Spline->SetSplinePoints(Points, ESplineCoordinateSpace::Local, false);
	Spline->SetClosedLoop(true, true);
}

void ANTTrackPath::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	RebuildTrackMeshes();
}

void ANTTrackPath::SetTrackPoints(const TArray<FVector>& LocalPoints, bool bClosedLoop)
{
	if (!ensureMsgf(LocalPoints.Num() >= 2, TEXT("A track needs at least two points.")))
	{
		return;
	}

	Spline->SetSplinePoints(LocalPoints, ESplineCoordinateSpace::Local, false);
	Spline->SetClosedLoop(bClosedLoop, true);
	RebuildTrackMeshes();
}

float ANTTrackPath::GetLengthCm() const
{
	return Spline->GetSplineLength();
}

bool ANTTrackPath::IsClosedLoop() const
{
	return Spline->IsClosedLoop();
}

FVector ANTTrackPath::GetLocationAtDistance(float DistanceCm) const
{
	const float LengthCm = GetLengthCm();
	if (IsClosedLoop() && LengthCm > 0.0f)
	{
		DistanceCm = FMath::Fmod(DistanceCm, LengthCm);
		if (DistanceCm < 0.0f)
		{
			DistanceCm += LengthCm;
		}
	}
	return Spline->GetLocationAtDistanceAlongSpline(DistanceCm, ESplineCoordinateSpace::World);
}

void ANTTrackPath::RebuildTrackMeshes()
{
	Rails->ClearInstances();
	Sleepers->ClearInstances();

	const float LengthCm = GetLengthCm();
	const int32 SegmentCount = FMath::Max(1, FMath::RoundToInt32(LengthCm / SleeperSpacingCm));
	const float SegmentCm = LengthCm / SegmentCount;

	TArray<FTransform> RailTransforms;
	TArray<FTransform> SleeperTransforms;
	for (int32 Index = 0; Index < SegmentCount; ++Index)
	{
		const float MiddleCm = (Index + 0.5f) * SegmentCm;
		const FVector Middle = Spline->GetLocationAtDistanceAlongSpline(MiddleCm, ESplineCoordinateSpace::Local);
		const FQuat Rotation = Spline->GetQuaternionAtDistanceAlongSpline(MiddleCm, ESplineCoordinateSpace::Local);
		const FVector Up = Rotation.GetUpVector();
		const FVector Right = Rotation.GetRightVector();

		SleeperTransforms.Add(FTransform(Rotation, Middle - Up * (RailSizeCm + SleeperHeightCm * 0.5f),
			FVector(35.0f, RailGaugeCm + 90.0f, SleeperHeightCm) / CubeSizeCm));

		for (const float Side : { -0.5f, 0.5f })
		{
			// The small overlap hides gaps on the outside of a curve.
			RailTransforms.Add(FTransform(Rotation, Middle + Right * Side * RailGaugeCm - Up * RailSizeCm * 0.5f,
				FVector(SegmentCm * 1.08f, RailSizeCm, RailSizeCm) / CubeSizeCm));
		}
	}
	Rails->AddInstances(RailTransforms, false);
	Sleepers->AddInstances(SleeperTransforms, false);
}

#include "NTBlockHeroLooks.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr float BodyShapeSizeCm = 100.0f;
	constexpr int32 MaxShownCoal = 8;
	constexpr float StrideCm = 75.0f;

	const FLinearColor BodyColor(0.72f, 0.74f, 0.78f);
	const FLinearColor JointColor(0.2f, 0.22f, 0.26f);
	const FLinearColor VestColor(0.02f, 0.65f, 0.6f);
	const FLinearColor CoalColor(0.015f, 0.015f, 0.02f);
}

UNTBlockHeroLooks::UNTBlockHeroLooks()
{
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	CubeMesh = Cube.Object;
	SphereMesh = Sphere.Object;
	CylinderMesh = Cylinder.Object;
	PartMaterial = Material.Object;
}

void UNTBlockHeroLooks::Build()
{
	AddPart(this, CubeMesh, FVector(0.0f, 0.0f, 90.0f), FVector(24.0f, 36.0f, 16.0f), JointColor);
	AddPart(this, CubeMesh, FVector(0.0f, 0.0f, 122.0f), FVector(28.0f, 46.0f, 50.0f), VestColor);
	AddPart(this, SphereMesh, FVector(0.0f, 0.0f, 164.0f), FVector(32.0f, 32.0f, 34.0f), BodyColor);
	// The dark visor shows which way the character faces.
	AddPart(this, CubeMesh, FVector(12.0f, 0.0f, 167.0f), FVector(12.0f, 24.0f, 8.0f), JointColor);

	for (const float Side : { -1.0f, 1.0f })
	{
		USceneComponent* Arm = AddJoint(FVector(0.0f, Side * 31.0f, 143.0f));
		AddPart(Arm, CylinderMesh, FVector(0.0f, 0.0f, -28.0f), FVector(13.0f, 13.0f, 56.0f), BodyColor);
		AddPart(Arm, SphereMesh, FVector(0.0f, 0.0f, -60.0f), FVector(17.0f, 17.0f, 17.0f), JointColor);
		Limbs.Add(Arm);
	}
	for (const float Side : { -1.0f, 1.0f })
	{
		USceneComponent* Leg = AddJoint(FVector(0.0f, Side * 12.0f, 86.0f));
		AddPart(Leg, CylinderMesh, FVector(0.0f, 0.0f, -40.0f), FVector(17.0f, 17.0f, 76.0f), BodyColor);
		AddPart(Leg, CubeMesh, FVector(5.0f, 0.0f, -80.0f), FVector(30.0f, 15.0f, 12.0f), JointColor);
		Limbs.Add(Leg);
	}
	for (int32 Index = 0; Index < MaxShownCoal; ++Index)
	{
		const FVector Center(34.0f + (Index / 2 % 2) * 17.0f, (Index % 2 - 0.5f) * 18.0f, 104.0f + Index / 4 * 17.0f);
		UStaticMeshComponent* Piece = AddPart(this, CubeMesh, Center, FVector(16.0f), CoalColor);
		Piece->SetRelativeRotation(FRotator(0.0f, Index * 31.0f, 0.0f));
		Piece->SetVisibility(false);
		CoalPieces.Add(Piece);
	}
}

void UNTBlockHeroLooks::ShowPose(const FNTHeroPose& Pose, float DeltaSeconds)
{
	Super::ShowPose(Pose, DeltaSeconds);

	const float PaceCmPerSecond = Pose.bClimbing ? 350.0f : Pose.SpeedCmPerSecond;
	StrideRadians = FMath::Fmod(StrideRadians + PaceCmPerSecond / StrideCm * DeltaSeconds, UE_TWO_PI);
	const float Swing = FMath::Sin(StrideRadians);
	const float SwingDegrees = FMath::Min(PaceCmPerSecond / 600.0f, 1.0f) * 45.0f * Swing;

	float ArmDegrees[2] = { SwingDegrees, -SwingDegrees };
	float LegDegrees[2] = { -SwingDegrees, SwingDegrees };
	if (Pose.bClimbing)
	{
		ArmDegrees[0] = 145.0f + 25.0f * Swing;
		ArmDegrees[1] = 145.0f - 25.0f * Swing;
		LegDegrees[0] = 25.0f - 25.0f * Swing;
		LegDegrees[1] = 25.0f + 25.0f * Swing;
	}
	else
	{
		if (Pose.CarriedCoal > 0)
		{
			ArmDegrees[0] = ArmDegrees[1] = 65.0f;
		}
		if (Pose.bInAir)
		{
			LegDegrees[0] = 30.0f;
			LegDegrees[1] = -20.0f;
		}
	}
	for (int32 Index = 0; Index < 2; ++Index)
	{
		Limbs[Index]->SetRelativeRotation(FRotator(ArmDegrees[Index], 0.0f, 0.0f));
		Limbs[Index + 2]->SetRelativeRotation(FRotator(LegDegrees[Index], 0.0f, 0.0f));
	}
	for (int32 Index = 0; Index < CoalPieces.Num(); ++Index)
	{
		CoalPieces[Index]->SetVisibility(Index < Pose.CarriedCoal);
	}
}

int32 UNTBlockHeroLooks::GetVisibleCoalCount() const
{
	int32 Count = 0;
	for (const UStaticMeshComponent* Piece : CoalPieces)
	{
		Count += Piece->IsVisible() ? 1 : 0;
	}
	return Count;
}

USceneComponent* UNTBlockHeroLooks::AddJoint(const FVector& Location)
{
	USceneComponent* Joint = NewObject<USceneComponent>(GetOwner());
	Joint->SetupAttachment(this);
	Joint->SetRelativeLocation(Location);
	Joint->RegisterComponent();
	return Joint;
}

UStaticMeshComponent* UNTBlockHeroLooks::AddPart(USceneComponent* Parent, UStaticMesh* Mesh, const FVector& CenterCm, const FVector& SizeCm, const FLinearColor& Color)
{
	UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(GetOwner());
	Part->SetStaticMesh(Mesh);
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(PartMaterial, Part);
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	Part->SetMaterial(0, Material);
	Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Part->SetupAttachment(Parent);
	Part->SetRelativeLocation(CenterCm);
	Part->SetRelativeScale3D(SizeCm / BodyShapeSizeCm);
	Part->RegisterComponent();
	return Part;
}

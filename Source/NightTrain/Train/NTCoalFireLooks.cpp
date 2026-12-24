#include "NTCoalFireLooks.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// These only change how the placeholder fire looks, so they stay out of the tuning data.
	constexpr int32 CoalPerRow = 2;
	constexpr int32 FlameCount = 5;
	constexpr float CoalSizeCm = 44.0f;
	constexpr float CoalSpacingCm = 52.0f;
	constexpr float ShapeSizeCm = 100.0f;
	constexpr float FadeSpeed = 6.0f;
}

UNTCoalFireLooks::UNTCoalFireLooks()
{
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cone(TEXT("/Engine/BasicShapes/Cone.Cone"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Game/NightTrain/Train/M_CoalFire.M_CoalFire"));
	CubeMesh = Cube.Object;
	ConeMesh = Cone.Object;
	FireMaterial = Material.Object;
}

void UNTCoalFireLooks::Build(int32 MaxCoal)
{
	CoalGlow = UMaterialInstanceDynamic::Create(FireMaterial, this);
	FlameGlow = UMaterialInstanceDynamic::Create(FireMaterial, this);

	const int32 RowCount = FMath::DivideAndRoundUp(MaxCoal, CoalPerRow);

	// A dark tray keeps the glow easy to see on the red engine.
	UMaterialInstanceDynamic* TrayColor = UMaterialInstanceDynamic::Create(FireMaterial, this);
	TrayColor->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.004f, 0.004f, 0.005f));
	UStaticMeshComponent* Tray = AddPiece(CubeMesh, TrayColor);
	Tray->SetRelativeScale3D(FVector(RowCount * CoalSpacingCm + 20.0f, CoalPerRow * CoalSpacingCm + 30.0f, 8.0f) / ShapeSizeCm);

	for (int32 Index = 0; Index < MaxCoal; ++Index)
	{
		UStaticMeshComponent* Piece = AddPiece(CubeMesh, CoalGlow);
		const float X = (Index / CoalPerRow - (RowCount - 1) * 0.5f) * CoalSpacingCm;
		const float Y = (Index % CoalPerRow - (CoalPerRow - 1) * 0.5f) * CoalSpacingCm;
		Piece->SetRelativeLocationAndRotation(FVector(X, Y, CoalSizeCm * 0.5f), FRotator(0.0f, Index * 37.0f, 0.0f));
		Piece->SetRelativeScale3D(FVector(CoalSizeCm / ShapeSizeCm));
		CoalPieces.Add(Piece);
	}
	for (int32 Index = 0; Index < FlameCount; ++Index)
	{
		Flames.Add(AddPiece(ConeMesh, FlameGlow));
	}

	Light = NewObject<UPointLightComponent>(GetOwner());
	Light->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Light->SetupAttachment(this);
	Light->SetRelativeLocation(FVector(0.0f, 0.0f, 250.0f));
	Light->SetAttenuationRadius(1800.0f);
	Light->SetCastShadows(false);
	Light->RegisterComponent();

	ShowFire(FNTCoalFire(), 0.0f);
}

void UNTCoalFireLooks::ShowFire(const FNTCoalFire& Fire, float DeltaSeconds)
{
	const ENTFireState State = Fire.GetState();
	const bool bPeak = State == ENTFireState::Peak;
	float WantedHeightCm = 0.0f;
	switch (State)
	{
	case ENTFireState::Burning:
		WantedHeightCm = 110.0f;
		break;
	case ENTFireState::Peak:
		WantedHeightCm = 220.0f;
		break;
	case ENTFireState::Smothered:
		WantedHeightCm = 45.0f;
		break;
	default:
		break;
	}

	FlickerSeconds += DeltaSeconds;
	ShownColor = FMath::CInterpTo(ShownColor, GetFireColor(State), DeltaSeconds, FadeSpeed);
	FlameHeightCm = FMath::FInterpTo(FlameHeightCm, WantedHeightCm, DeltaSeconds, FadeSpeed);

	const int32 VisibleCoal = FMath::CeilToInt32(Fire.GetCoal());
	for (int32 Index = 0; Index < CoalPieces.Num(); ++Index)
	{
		CoalPieces[Index]->SetVisibility(Index < VisibleCoal);
	}
	for (int32 Index = 0; Index < Flames.Num(); ++Index)
	{
		// Different speeds keep the flames from moving together.
		const float Flicker = 1.0f + 0.25f * FMath::Sin(FlickerSeconds * (9.0f + Index * 2.3f) + Index * 1.7f);
		const float HeightCm = FlameHeightCm * Flicker;
		const float X = (Index - (Flames.Num() - 1) * 0.5f) * CoalSpacingCm * 0.8f;
		Flames[Index]->SetVisibility(HeightCm > 5.0f);
		Flames[Index]->SetRelativeLocation(FVector(X, Index % 2 == 0 ? -18.0f : 18.0f, CoalSizeCm + HeightCm * 0.5f));
		Flames[Index]->SetRelativeScale3D(FVector(0.4f, 0.4f, FMath::Max(HeightCm, 1.0f) / ShapeSizeCm));
	}

	const FLinearColor Glow = ShownColor * (bPeak ? 2.0f : 1.4f);
	CoalGlow->SetVectorParameterValue(TEXT("Color"), Glow * 0.5f);
	FlameGlow->SetVectorParameterValue(TEXT("Color"), Glow);
	Light->SetLightColor(ShownColor);
	Light->SetIntensity(FlameHeightCm * 300.0f);
}

FLinearColor UNTCoalFireLooks::GetFireColor(ENTFireState State)
{
	switch (State)
	{
	case ENTFireState::Burning:
		return FLinearColor(1.0f, 0.16f, 0.01f);
	case ENTFireState::Peak:
		return FLinearColor(0.02f, 0.2f, 1.0f);
	case ENTFireState::Smothered:
		return FLinearColor(0.35f, 0.02f, 0.01f);
	default:
		return FLinearColor::Black;
	}
}

int32 UNTCoalFireLooks::GetVisibleCoalCount() const
{
	int32 Count = 0;
	for (const UStaticMeshComponent* Piece : CoalPieces)
	{
		Count += Piece->IsVisible() ? 1 : 0;
	}
	return Count;
}

UStaticMeshComponent* UNTCoalFireLooks::AddPiece(UStaticMesh* Mesh, UMaterialInterface* Material)
{
	UStaticMeshComponent* Piece = NewObject<UStaticMeshComponent>(GetOwner());
	Piece->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Piece->SetStaticMesh(Mesh);
	Piece->SetMaterial(0, Material);
	Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Piece->SetCastShadow(false);
	Piece->SetupAttachment(this);
	Piece->RegisterComponent();
	return Piece;
}

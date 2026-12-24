#include "NTHeroMovement.h"

#include "Components/CapsuleComponent.h"
#include "GameFramework/Character.h"

namespace
{
	// The character hangs this far out, so the body doesn't touch the car.
	constexpr float HangOutCm = 50.0f;
	// The climb ends this far in from the edge of the platform.
	constexpr float StepInCm = 60.0f;
	constexpr float GroundBelowRailsCm = 24.0f;
	constexpr float OffsetFadeSpeed = 12.0f;
}

UNTHeroMovement::UNTHeroMovement()
{
	GravityScale = 1.4f;
	MaxAcceleration = 4000.0f;
	BrakingDecelerationWalking = 4000.0f;
	AirControl = 0.25f;
	bOrientRotationToMovement = true;
	RotationRate = FRotator(0.0f, 900.0f, 0.0f);

	// A second character without a player still has to stand on the moving train.
	bRunPhysicsWithNoController = true;
}

void UNTHeroMovement::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	if (Train && UpdatedComponent && !IsClimbing())
	{
		const FVector Feet = UpdatedComponent->GetComponentLocation() - FVector(0.0f, 0.0f, GetHalfHeightCm());
		const float RadiusCm = CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleRadius();
		const FVector Move = Train->GetMoveOutOfTheWay(Feet, RadiusCm, DeltaTime);
		if (!Move.IsZero())
		{
			// Sweeping would stop at the car that is already touching the character.
			UpdatedComponent->MoveComponent(Move, UpdatedComponent->GetComponentQuat(), false);
			bForceNextFloorCheck = true;
		}
	}
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

void UNTHeroMovement::StartClimb(const FNTLadder& NewLadder)
{
	if (!Train || IsClimbing())
	{
		return;
	}

	Ladder = NewLadder;
	const FTransform Car = Train->GetCarTransform(Ladder.CarIndex);
	const float FeetCm = Car.InverseTransformPosition(UpdatedComponent->GetComponentLocation()).Z - GetHalfHeightCm();
	const float TopCm = Train->GetCarSettings().PlatformHeightCm;
	bClimbUp = FeetCm < TopCm * 0.5f;
	ClimbHeightCm = bClimbUp ? FeetCm : TopCm;
	ClimbOutCm = bClimbUp ? HangOutCm : -StepInCm;
	ClimbBottomCm = bClimbUp ? FeetCm : -GroundBelowRailsCm;
	StartOffset = Car.InverseTransformVector(UpdatedComponent->GetComponentLocation() - GetClimbLocation());

	SetMovementMode(MOVE_Custom);
	Velocity = FVector::ZeroVector;
	// The ladder has to move first, or the character shakes. Unreal forgets this link whenever the character leaves a car.
	AddTickPrerequisiteActor(Train);
}

void UNTHeroMovement::LetGo()
{
	if (!IsClimbing())
	{
		return;
	}
	const FTransform Car = Train->GetCarTransform(Ladder.CarIndex);
	const FVector Away = Car.TransformVector(FVector(0.0f, Ladder.bRightSide ? 150.0f : -150.0f, 0.0f));
	SetMovementMode(MOVE_Falling);
	Velocity = Train->GetCarVelocity(Ladder.CarIndex) + Away;
}

void UNTHeroMovement::PhysCustom(float DeltaTime, int32 Iterations)
{
	Super::PhysCustom(DeltaTime, Iterations);
	if (!Train)
	{
		SetMovementMode(MOVE_Falling);
		return;
	}

	// Going up, the feet reach the top first and then the body steps in. Going down is the reverse.
	const float TopCm = Train->GetCarSettings().PlatformHeightCm + 2.0f;
	float LeftCm = MaxCustomMovementSpeed * DeltaTime;
	if (bClimbUp)
	{
		const float UpCm = FMath::Min(LeftCm, TopCm - ClimbHeightCm);
		ClimbHeightCm += UpCm;
		LeftCm -= UpCm;
		ClimbOutCm = FMath::Max(ClimbOutCm - LeftCm, -StepInCm);
	}
	else
	{
		const float SideCm = FMath::Min(LeftCm, HangOutCm - ClimbOutCm);
		ClimbOutCm += SideCm;
		LeftCm -= SideCm;
		ClimbHeightCm = FMath::Max(ClimbHeightCm - LeftCm, ClimbBottomCm);
	}

	StartOffset = FMath::VInterpTo(StartOffset, FVector::ZeroVector, DeltaTime, OffsetFadeSpeed);
	const FTransform Car = Train->GetCarTransform(Ladder.CarIndex);
	const FVector ToCar = Car.TransformVector(FVector(0.0f, Ladder.bRightSide ? -1.0f : 1.0f, 0.0f));
	UpdatedComponent->SetWorldLocationAndRotation(GetClimbLocation() + Car.TransformVector(StartOffset), ToCar.ToOrientationQuat());

	if (bClimbUp && ClimbOutCm <= -StepInCm)
	{
		SetMovementMode(MOVE_Walking);
	}
	else if (!bClimbUp && ClimbHeightCm <= ClimbBottomCm)
	{
		SetMovementMode(MOVE_Falling);
		Velocity = Train->GetCarVelocity(Ladder.CarIndex);
	}
}

void UNTHeroMovement::SetPostLandedPhysics(const FHitResult& Hit)
{
	// In the air the speed is measured against the ground, but on a car it is measured against the car.
	// Without this, someone who jumps on a moving train slides forward when they land.
	const FVector FloorVelocity = Hit.GetComponent() ? Hit.GetComponent()->GetComponentVelocity() : FVector::ZeroVector;
	Super::SetPostLandedPhysics(Hit);
	if (IsWalking())
	{
		Velocity -= FVector(FloorVelocity.X, FloorVelocity.Y, 0.0f);
	}
}

float UNTHeroMovement::GetHalfHeightCm() const
{
	return CharacterOwner->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
}

FVector UNTHeroMovement::GetClimbLocation() const
{
	return Train->GetLadderLocation(Ladder, ClimbHeightCm + GetHalfHeightCm(), ClimbOutCm);
}

#include "NTDeckHero.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// A thumbstick at rest is rarely at exactly zero.
	constexpr float StickDeadZone = 0.2f;
}

ANTDeckHero::ANTDeckHero()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(GetRootComponent());
	Body->SetStaticMesh(CylinderMesh.Object);
	Body->SetMaterial(0, ShapeMaterial.Object);
	Body->SetRelativeLocation(FVector(0.0f, 0.0f, 65.0f));
	Body->SetRelativeScale3D(FVector(0.6f, 0.6f, 1.3f));
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Head = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Head"));
	Head->SetupAttachment(GetRootComponent());
	Head->SetStaticMesh(SphereMesh.Object);
	Head->SetMaterial(0, ShapeMaterial.Object);
	Head->SetRelativeLocation(FVector(0.0f, 0.0f, 155.0f));
	Head->SetRelativeScale3D(FVector(0.5f));
	Head->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ANTDeckHero::BeginPlay()
{
	Super::BeginPlay();

	// Strong colors that the deck doesn't have, so the hero stands out from 25 meters away.
	Body->CreateAndSetMaterialInstanceDynamic(0)->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.8f, 0.05f, 0.03f));
	Head->CreateAndSetMaterialInstanceDynamic(0)->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.9f, 0.6f, 0.2f));
}

void ANTDeckHero::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	WalkOnDeck(GetWantedDirection(), DeltaSeconds);
}

void ANTDeckHero::SetDeck(ANTTrainDeck* NewDeck, const FNTDeckSpot& StartSpot)
{
	if (Deck)
	{
		RemoveTickPrerequisiteActor(Deck);
	}
	Deck = NewDeck;
	Spot = StartSpot;
	if (Deck)
	{
		// The deck follows the train first, so the hero never trails behind it.
		AddTickPrerequisiteActor(Deck);
	}
	WalkOnDeck(FVector::ZeroVector, 0.0f);
}

void ANTDeckHero::WalkOnDeck(const FVector& WorldDirection, float DeltaSeconds)
{
	if (!Deck || !Deck->HasCars())
	{
		return;
	}
	Spot = Deck->Walk(Spot, WorldDirection.GetClampedToMaxSize(1.0) * SpeedCmPerSecond * DeltaSeconds);
	SetActorLocation(Deck->GetLocation(Spot));
}

FVector ANTDeckHero::GetWantedDirection() const
{
	const APlayerController* Player = Cast<APlayerController>(GetController());
	if (!Player)
	{
		return FVector::ZeroVector;
	}

	const auto IsDown = [Player](const FKey& Key) { return Player->IsInputKeyDown(Key) ? 1.0 : 0.0; };
	const auto Stick = [Player](const FKey& Key)
	{
		const float Value = Player->GetInputAnalogKeyState(Key);
		return FMath::Abs(Value) > StickDeadZone ? static_cast<double>(Value) : 0.0;
	};
	// FAKE(3.1): Reads the keys directly, so the preview needs no input assets.
	const double Up = IsDown(EKeys::W) + IsDown(EKeys::Up) - IsDown(EKeys::S) - IsDown(EKeys::Down) + Stick(EKeys::Gamepad_LeftY);
	const double Right = IsDown(EKeys::D) + IsDown(EKeys::Right) - IsDown(EKeys::A) - IsDown(EKeys::Left) + Stick(EKeys::Gamepad_LeftX);

	const AActor* View = Player->GetViewTarget();
	return FRotator(0.0, View ? View->GetActorRotation().Yaw : 0.0, 0.0).RotateVector(FVector(Up, Right, 0.0));
}

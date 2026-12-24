#include "NTCoalPickup.h"

#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NTHeroCharacter.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

ANTCoalPickup::ANTCoalPickup()
{
	Reach = CreateDefaultSubobject<USphereComponent>(TEXT("Reach"));
	Reach->InitSphereRadius(90.0f);
	Reach->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	SetRootComponent(Reach);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> CoalMaterial(TEXT("/Game/NightTrain/Train/M_CoalFire.M_CoalFire"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	Lump = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Lump"));
	Lump->SetupAttachment(Reach);
	Lump->SetStaticMesh(Cube.Object);
	Lump->SetRelativeLocationAndRotation(FVector(0.0f, 0.0f, 32.0f), FRotator(35.0f, 45.0f, 0.0f));
	Lump->SetRelativeScale3D(FVector(0.5f));
	Lump->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// The disc makes dark coal easy to find from the high camera.
	Marker = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Marker"));
	Marker->SetupAttachment(Reach);
	Marker->SetStaticMesh(Cylinder.Object);
	Marker->SetRelativeLocation(FVector(0.0f, 0.0f, 2.0f));
	Marker->SetRelativeScale3D(FVector(1.3f, 1.3f, 0.03f));
	Marker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Marker->SetCastShadow(false);
	Marker->SetMaterial(0, ShapeMaterial.Object);

	Lump->SetMaterial(0, CoalMaterial.Object);
}

void ANTCoalPickup::BeginPlay()
{
	Super::BeginPlay();
	Marker->CreateDynamicMaterialInstance(0)->SetVectorParameterValue(TEXT("Color"), FLinearColor(1.0f, 0.35f, 0.02f));
}

void ANTCoalPickup::NotifyActorBeginOverlap(AActor* OtherActor)
{
	Super::NotifyActorBeginOverlap(OtherActor);
	ANTHeroCharacter* Hero = Cast<ANTHeroCharacter>(OtherActor);
	if (bAvailable && Hero && Hero->TakeCoal())
	{
		SetAvailable(false);
		GetWorldTimerManager().SetTimer(ReturnTimer, this, &ANTCoalPickup::ComeBack, ReturnSeconds);
	}
}

void ANTCoalPickup::ComeBack()
{
	SetAvailable(true);
}

void ANTCoalPickup::SetAvailable(bool bNewAvailable)
{
	bAvailable = bNewAvailable;
	Lump->SetVisibility(bAvailable);
	Marker->SetVisibility(bAvailable);
}

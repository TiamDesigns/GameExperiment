#include "NTHeroCameraSubsystem.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "NTHeroCamera.h"
#include "Stats/Stats.h"
#include "../Train/NTTrainCamera.h"

void UNTHeroCameraSubsystem::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdatePlayers();
}

TStatId UNTHeroCameraSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UNTHeroCameraSubsystem, STATGROUP_Tickables);
}

bool UNTHeroCameraSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UNTHeroCameraSubsystem::UpdatePlayers()
{
	UWorld* World = GetWorld();
	TArray<APlayerController*> Players;
	TArray<AActor*> Heroes;
	for (FConstPlayerControllerIterator It = World->GetPlayerControllerIterator(); It; ++It)
	{
		// Only characters count. A level without heroes gives players a flying pawn, which nobody wants to look at.
		APlayerController* Player = It->Get();
		ACharacter* Hero = Player && Player->IsLocalController() ? Cast<ACharacter>(Player->GetPawn()) : nullptr;
		if (Hero)
		{
			Players.Add(Player);
			Heroes.Add(Hero);
		}
	}
	if (Heroes.IsEmpty())
	{
		return;
	}

	if (!IsValid(HeroCamera))
	{
		TActorIterator<ANTTrainCamera> TrainCamera(World);
		if (!TrainCamera)
		{
			return;
		}
		// Keep the direction of the level's own camera, because the controls follow it.
		HeroCamera = World->SpawnActor<ANTHeroCamera>(FVector::ZeroVector, FRotator(0.0, TrainCamera->GetActorRotation().Yaw, 0.0));
	}
	ANTHeroCamera* Camera = HeroCamera;
	if (!Camera->IsFollowing(Heroes))
	{
		Camera->SetHeroes(Heroes);
	}

	for (APlayerController* Player : Players)
	{
		// Replace only the train camera and the character's own view, so a cutscene can still show something else.
		const AActor* View = Player->GetViewTarget();
		if (View != Camera && (Cast<ANTTrainCamera>(View) || View == Player->GetPawn()))
		{
			Player->SetViewTarget(Camera);
		}
		if (View == Camera)
		{
			const float StepsIn = Player->WasInputKeyJustPressed(EKeys::MouseScrollUp) ? 1.0f : 0.0f;
			const float StepsOut = Player->WasInputKeyJustPressed(EKeys::MouseScrollDown) ? 1.0f : 0.0f;
			Camera->AddZoomSteps(StepsIn - StepsOut);
		}
	}
}

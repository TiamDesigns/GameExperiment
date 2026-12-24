#include "NTHeroCharacter.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Engine/LocalPlayer.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "NTBlockHeroLooks.h"
#include "NTHeroMovement.h"
#include "../Train/NTTrain.h"
#include "../Train/NTTrainCamera.h"
#include "UObject/ConstructorHelpers.h"

ANTHeroCharacter::ANTHeroCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UNTHeroMovement>(CharacterMovementComponentName))
{
	PrimaryActorTick.bCanEverTick = true;
	HeroMovement = CastChecked<UNTHeroMovement>(GetCharacterMovement());
	GetCapsuleComponent()->InitCapsuleSize(34.0f, 90.0f);

	// The shared camera never turns, so the body turns toward where it runs instead of where a player looks.
	bUseControllerRotationYaw = false;
	LooksClass = UNTBlockHeroLooks::StaticClass();

	static ConstructorHelpers::FObjectFinder<UDataTable> SettingsTable(TEXT("/Game/NightTrain/Data/DT_HeroSettings.DT_HeroSettings"));
	SettingsRow.DataTable = SettingsTable.Object;
	SettingsRow.RowName = TEXT("Default");
}

void ANTHeroCharacter::BeginPlay()
{
	Super::BeginPlay();
	ApplySettings();
	BuildLooks();
	if (!Train)
	{
		TActorIterator<ANTTrain> It(GetWorld());
		SetTrain(It ? *It : nullptr);
	}
}

void ANTHeroCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Looks)
	{
		FNTHeroPose Pose;
		Pose.SpeedCmPerSecond = HeroMovement->IsWalking() ? HeroMovement->Velocity.Size2D() : 0.0f;
		Pose.bClimbing = IsClimbing();
		Pose.bInAir = HeroMovement->IsFalling();
		Pose.CarriedCoal = CarriedCoal;
		Looks->ShowPose(Pose, DeltaSeconds);
	}
}

void ANTHeroCharacter::SetTrain(ANTTrain* NewTrain)
{
	Train = NewTrain;
	HeroMovement->SetTrain(NewTrain);
}

void ANTHeroCharacter::RunToward(const FVector& Direction)
{
	AddMovementInput(FVector(Direction.X, Direction.Y, 0.0f).GetClampedToMaxSize(1.0f));
}

ENTHeroAction ANTHeroCharacter::GetAvailableAction() const
{
	if (!Train || !HeroMovement->IsWalking())
	{
		return ENTHeroAction::None;
	}
	const FVector Feet = GetFeetLocation();
	if (CarriedCoal > 0 && Train->CanReachFire(Feet, Settings.ReachCm))
	{
		return ENTHeroAction::FeedFire;
	}
	FNTLadder Ladder;
	if (Train->FindLadder(Feet, Settings.ReachCm, Ladder))
	{
		return Train->FindPlatformUnder(Feet) == INDEX_NONE ? ENTHeroAction::ClimbUp : ENTHeroAction::ClimbDown;
	}
	return ENTHeroAction::None;
}

void ANTHeroCharacter::UseAction()
{
	switch (GetAvailableAction())
	{
	case ENTHeroAction::FeedFire:
		if (Train->AddCoal())
		{
			--CarriedCoal;
			++FedCoal;
		}
		break;
	case ENTHeroAction::ClimbUp:
	case ENTHeroAction::ClimbDown:
	{
		FNTLadder Ladder;
		Train->FindLadder(GetFeetLocation(), Settings.ReachCm, Ladder);
		HeroMovement->StartClimb(Ladder);
		break;
	}
	default:
		break;
	}
}

void ANTHeroCharacter::JumpOrLetGo()
{
	if (IsClimbing())
	{
		HeroMovement->LetGo();
	}
	else
	{
		Jump();
	}
}

void ANTHeroCharacter::ReturnToTrain()
{
	if (!Train || Train->GetCarCount() == 0)
	{
		return;
	}
	const FTransform Platform = Train->GetPlatformTransform(Train->GetCarCount() - 1);
	HeroMovement->SetMovementMode(MOVE_Falling);
	SetActorLocation(Platform.TransformPosition(FVector(0.0f, 0.0f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 5.0f)));
	HeroMovement->Velocity = Train->GetCarVelocity(Train->GetCarCount() - 1);
}

bool ANTHeroCharacter::TakeCoal()
{
	if (CarriedCoal >= Settings.MaxCarriedCoal)
	{
		return false;
	}
	++CarriedCoal;
	return true;
}

int32 ANTHeroCharacter::GetCarStoodOn() const
{
	return Train && HeroMovement->IsWalking() ? Train->FindPlatformUnder(GetFeetLocation()) : INDEX_NONE;
}

bool ANTHeroCharacter::IsOnGround() const
{
	// Bridges belong to no car, so check the height too.
	const bool bHigh = Train && Train->GetCarCount() > 0
		&& GetFeetLocation().Z > Train->GetCarTransform(0).GetLocation().Z + Train->GetCarSettings().PlatformHeightCm * 0.5f;
	return HeroMovement->IsWalking() && !bHigh;
}

bool ANTHeroCharacter::IsClimbing() const
{
	return HeroMovement->IsClimbing();
}

FVector ANTHeroCharacter::GetFeetLocation() const
{
	return GetActorLocation() - FVector(0.0f, 0.0f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
}

void ANTHeroCharacter::ApplySettings()
{
	if (!SettingsRow.IsNull())
	{
		if (const FNTHeroSettings* Row = SettingsRow.GetRow<FNTHeroSettings>(TEXT("ANTHeroCharacter")))
		{
			Settings = *Row;
		}
	}
	HeroMovement->MaxWalkSpeed = Settings.RunCmPerSecond;
	HeroMovement->MaxCustomMovementSpeed = Settings.ClimbCmPerSecond;
	HeroMovement->JumpZVelocity = Settings.JumpCmPerSecond;
}

void ANTHeroCharacter::BuildLooks()
{
	if (Looks || !LooksClass)
	{
		return;
	}
	Looks = NewObject<UNTHeroLooks>(this, LooksClass);
	Looks->SetupAttachment(GetCapsuleComponent());
	Looks->SetRelativeLocation(FVector(0.0f, 0.0f, -GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
	Looks->RegisterComponent();
	Looks->Build();
}

void ANTHeroCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	AddInputMapping();
}

void ANTHeroCharacter::AddInputMapping()
{
	// The keys are made in code until 2.6 decides the real controls. Then they become Input Action assets.
	if (!InputMapping)
	{
		const auto MakeAction = [this](EInputActionValueType Type)
		{
			UInputAction* Action = NewObject<UInputAction>(this);
			Action->ValueType = Type;
			return Action;
		};
		MoveAction = MakeAction(EInputActionValueType::Axis2D);
		ZoomAction = MakeAction(EInputActionValueType::Axis1D);
		JumpAction = MakeAction(EInputActionValueType::Boolean);
		UseInputAction = MakeAction(EInputActionValueType::Boolean);
		ReturnAction = MakeAction(EInputActionValueType::Boolean);

		InputMapping = NewObject<UInputMappingContext>(this);
		const auto MapMove = [this](FKey Key, bool bUpDown, bool bNegative)
		{
			FEnhancedActionKeyMapping& Mapping = InputMapping->MapKey(MoveAction, Key);
			if (bNegative)
			{
				Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(InputMapping));
			}
			if (bUpDown)
			{
				Mapping.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(InputMapping));
			}
		};
		MapMove(EKeys::D, false, false);
		MapMove(EKeys::A, false, true);
		MapMove(EKeys::W, true, false);
		MapMove(EKeys::S, true, true);
		MapMove(EKeys::Right, false, false);
		MapMove(EKeys::Left, false, true);
		MapMove(EKeys::Up, true, false);
		MapMove(EKeys::Down, true, true);
		FEnhancedActionKeyMapping& Stick = InputMapping->MapKey(MoveAction, EKeys::Gamepad_Left2D);
		Stick.Modifiers.Add(NewObject<UInputModifierDeadZone>(InputMapping));

		InputMapping->MapKey(ZoomAction, EKeys::MouseWheelAxis);
		InputMapping->MapKey(JumpAction, EKeys::SpaceBar);
		InputMapping->MapKey(JumpAction, EKeys::Gamepad_FaceButton_Bottom);
		InputMapping->MapKey(UseInputAction, EKeys::E);
		InputMapping->MapKey(UseInputAction, EKeys::Gamepad_FaceButton_Left);
		InputMapping->MapKey(ReturnAction, EKeys::R);
		InputMapping->MapKey(ReturnAction, EKeys::Gamepad_FaceButton_Top);
	}

	const APlayerController* Player = Cast<APlayerController>(GetController());
	if (UEnhancedInputLocalPlayerSubsystem* Input = Player ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()) : nullptr)
	{
		Input->AddMappingContext(InputMapping, 0);
	}
}

void ANTHeroCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	AddInputMapping();
	if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ANTHeroCharacter::OnMoveInput);
		Input->BindAction(ZoomAction, ETriggerEvent::Triggered, this, &ANTHeroCharacter::OnZoomInput);
		Input->BindAction(JumpAction, ETriggerEvent::Started, this, &ANTHeroCharacter::JumpOrLetGo);
		Input->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
		Input->BindAction(UseInputAction, ETriggerEvent::Started, this, &ANTHeroCharacter::UseAction);
		Input->BindAction(ReturnAction, ETriggerEvent::Started, this, &ANTHeroCharacter::ReturnToTrain);
	}
}

void ANTHeroCharacter::OnMoveInput(const FInputActionValue& Value)
{
	const APlayerController* Player = Cast<APlayerController>(GetController());
	if (!Player || !Player->PlayerCameraManager)
	{
		return;
	}
	// "Up" is away from the camera, whichever way the train goes.
	const FVector2D Input = Value.Get<FVector2D>();
	const FRotationMatrix View(FRotator(0.0f, Player->PlayerCameraManager->GetCameraRotation().Yaw, 0.0f));
	RunToward(View.GetScaledAxis(EAxis::X) * Input.Y + View.GetScaledAxis(EAxis::Y) * Input.X);
}

void ANTHeroCharacter::OnZoomInput(const FInputActionValue& Value)
{
	const APlayerController* Player = Cast<APlayerController>(GetController());
	if (ANTTrainCamera* Camera = Player ? Cast<ANTTrainCamera>(Player->GetViewTarget()) : nullptr)
	{
		Camera->ZoomIn(Value.Get<float>(), this);
	}
}

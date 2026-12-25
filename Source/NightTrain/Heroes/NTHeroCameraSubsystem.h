#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "NTHeroCameraSubsystem.generated.h"

class ANTHeroCamera;

/**
 * Gives players the hero camera as soon as they control a character, in every level that has a train camera.
 * Without a character, the level keeps showing the whole train. Levels don't need any setup.
 */
UCLASS()
class NIGHTTRAIN_API UNTHeroCameraSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaSeconds) override;
	virtual TStatId GetStatId() const override;

	/** Finds the players' characters and gives those players the hero camera. Does nothing if nobody has a character. */
	void UpdatePlayers();

	/** Returns the camera, or null if no player has had a character yet. */
	ANTHeroCamera* GetHeroCamera() const { return HeroCamera; }

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	UPROPERTY(Transient)
	TObjectPtr<ANTHeroCamera> HeroCamera;
};

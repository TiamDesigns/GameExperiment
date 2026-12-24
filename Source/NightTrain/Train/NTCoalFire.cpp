#include "NTCoalFire.h"

namespace
{
	// Long frames are cut into steps of this size, so a slow PC plays by the same rules as a fast one.
	constexpr float MaxStepSeconds = 1.0f / 60.0f;
}

void FNTCoalFire::Reset(const FNTCoalSettings& NewSettings, float NewTopSpeedCmPerSecond)
{
	*this = FNTCoalFire();
	Settings = NewSettings;
	TopSpeedCmPerSecond = NewTopSpeedCmPerSecond;
}

bool FNTCoalFire::AddCoal()
{
	if (Coal + 1.0f > Settings.MaxCoal)
	{
		return false;
	}
	Coal += 1.0f;
	// Update now, so the fire changes in the same frame as the button press.
	UpdateState(0.0f);
	return true;
}

float FNTCoalFire::Advance(float DeltaSeconds)
{
	float DistanceCm = 0.0f;
	while (DeltaSeconds > 0.0f)
	{
		const float StepSeconds = FMath::Min(DeltaSeconds, MaxStepSeconds);
		DistanceCm += AdvanceStep(StepSeconds);
		DeltaSeconds -= StepSeconds;
	}
	return DistanceCm;
}

void FNTCoalFire::StopMoving()
{
	SpeedCmPerSecond = 0.0f;
	ExtraMomentumSeconds = 0.0f;
}

float FNTCoalFire::GetPeakProgress() const
{
	if (State == ENTFireState::Peak)
	{
		return 1.0f;
	}
	return Settings.PeakBuildSeconds > 0.0f ? FMath::Clamp(PeakBuiltSeconds / Settings.PeakBuildSeconds, 0.0f, 1.0f) : 0.0f;
}

float FNTCoalFire::AdvanceStep(float StepSeconds)
{
	const float StartSpeed = SpeedCmPerSecond;
	if (State != ENTFireState::Out)
	{
		SpeedCmPerSecond += TopSpeedCmPerSecond / Settings.SpeedUpSeconds * StepSeconds;
	}
	else
	{
		float SlowDown = TopSpeedCmPerSecond / Settings.CoastSeconds;
		if (ExtraMomentumSeconds > 0.0f)
		{
			SlowDown /= Settings.ExtraMomentumTimes;
			ExtraMomentumSeconds = FMath::Max(0.0f, ExtraMomentumSeconds - StepSeconds);
		}
		SpeedCmPerSecond -= SlowDown * StepSeconds;
	}
	SpeedCmPerSecond = FMath::Clamp(SpeedCmPerSecond, 0.0f, TopSpeedCmPerSecond);

	const bool bPeak = State == ENTFireState::Peak;
	if (bPeak)
	{
		ExtraMomentumSeconds = FMath::Min(ExtraMomentumSeconds + Settings.ExtraMomentumPerSecond * StepSeconds, Settings.MaxExtraMomentumSeconds);
	}
	Coal = FMath::Max(0.0f, Coal - StepSeconds / (bPeak ? Settings.PeakSecondsPerCoal : Settings.SecondsPerCoal));
	UpdateState(StepSeconds);

	return (StartSpeed + SpeedCmPerSecond) * 0.5f * StepSeconds;
}

void FNTCoalFire::UpdateState(float StepSeconds)
{
	if (Coal > Settings.PeakMaxCoal)
	{
		State = ENTFireState::Smothered;
		PeakBuiltSeconds = 0.0f;
	}
	else if (Coal < Settings.PeakMinCoal || Coal <= 0.0f)
	{
		State = Coal > 0.0f ? ENTFireState::Burning : ENTFireState::Out;
		PeakBuiltSeconds = 0.0f;
	}
	else if (State != ENTFireState::Smothered)
	{
		PeakBuiltSeconds += StepSeconds;
		State = PeakBuiltSeconds >= Settings.PeakBuildSeconds ? ENTFireState::Peak : ENTFireState::Burning;
	}
}

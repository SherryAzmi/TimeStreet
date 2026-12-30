#include "TSTrafficController.h"
#include "TSAudio.h"

ATSTrafficController::ATSTrafficController()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

float ATSTrafficController::DurationOf(ETSLightState S) const
{
	return S == ETSLightState::CarGreen ? GreenTime : (S == ETSLightState::CarYellow ? YellowTime : RedTime);
}

void ATSTrafficController::Enter(ETSLightState S, float Left)
{
	State = S; TimeLeft = Left;
	RedElapsed = (S == ETSLightState::CarRed) ? DurationOf(S) - Left : 0.f;
	Apply();
}

void ATSTrafficController::Apply()
{
	const TCHAR* Fn = State == ETSLightState::CarGreen ? TEXT("SetCarGreen") : (State == ETSLightState::CarYellow ? TEXT("SetCarYellow") : TEXT("SetCarRed"));
	for (AActor* L : Lights)
	{
		if (!L) continue;
		if (UFunction* F = L->FindFunction(Fn)) L->ProcessEvent(F, nullptr);
	}
	if (HasActorBegunPlay())
		for (AActor* L : Lights) if (L) TSAudio::At(this, TEXT("SW_LightChange"), L->GetActorLocation() + FVector(0, 0, 250), 0.55f);
	OnStateChanged.Broadcast(State);
}

void ATSTrafficController::BeginPlay()
{
	Super::BeginPlay();
	if (!bAligned)
	{
		const float D = DurationOf(StartState);
		Enter(StartState, FMath::Clamp(D - StartOffset, 0.1f, D));
	}
	else Apply();
}

void ATSTrafficController::Tick(float DT)
{
	Super::Tick(DT);
	TimeLeft -= DT;
	if (State == ETSLightState::CarRed)
	{
		RedElapsed += DT;
		// (no walk-signal chirp: it sounded like birds)
	}
	int32 Guard = 0;
	while (TimeLeft <= 0.f && Guard++ < 8)
	{
		const float Over = -TimeLeft;
		ETSLightState Next = State == ETSLightState::CarGreen ? ETSLightState::CarYellow : (State == ETSLightState::CarYellow ? ETSLightState::CarRed : ETSLightState::CarGreen);
		Enter(Next, FMath::Max(DurationOf(Next) - Over, 0.01f));
	}
}

void ATSTrafficController::RequestWalk()
{
	if (State == ETSLightState::CarGreen)
	{
		if (TimeLeft > GreenCutTo) TimeLeft = GreenCutTo;
	}
	else if (State == ETSLightState::CarRed)
	{
		const float TotalRed = RedElapsed + TimeLeft;
		TimeLeft += FMath::Clamp(MaxRedTime - TotalRed, 0.f, WalkExtension);
	}
	OnWalkRequested.Broadcast();
}

void ATSTrafficController::AlignGreenTo(float Seconds)
{
	bAligned = true;
	const float C = GetCycleLength();
	float T = 0.f; // position inside the cycle right now
	if (Seconds > 0.f) { const float M = FMath::Fmod(Seconds, C); T = (M < KINDA_SMALL_NUMBER) ? 0.f : C - M; }
	if (T < GreenTime) Enter(ETSLightState::CarGreen, GreenTime - T);
	else if (T < GreenTime + YellowTime) Enter(ETSLightState::CarYellow, GreenTime + YellowTime - T);
	else Enter(ETSLightState::CarRed, C - T);
}

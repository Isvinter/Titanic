#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TitanicAir.generated.h"
class UInstancedStaticMeshComponent; class ATitanicShip; class UShipSim;
/** What hangs in the still, freezing air: steam blown off at the funnels, smoke, spray where things go into the sea, breath. Soft cards turned to the camera, moved on the CPU. */
UCLASS()
class TITANIC_API ATitanicAir : public AActor
{
	GENERATED_BODY()
public:
	ATitanicAir(); virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	/** Light of a bursting rocket: place and candela, set by the events actor. */
	FVector FlashAt = FVector::ZeroVector; double FlashCd = 0;
	void Add(const FVector& P, const FVector& V, float Life, float R0, float R1, float Alpha, float Drag, float Rise, float White = 1);
private:
	struct FPuff { FVector P, V; float Age, Life, R0, R1, Alpha, Drag, Rise, Seed, White; };    // Rise: speed it settles to along the vertical, or for spray (Drag < .5) ignored in favour of gravity
	int32 Count(double PerSecond, double Dt) const;
	TArray<FPuff> Puffs; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Ism; UPROPERTY() TObjectPtr<UShipSim> Sim; UPROPERTY() TObjectPtr<ATitanicShip> Ship; int32 Seen = 0; double Breath = 2, HB = 0, HS = 0, VB = 0, VS = 0, LastT = -1e9;
};

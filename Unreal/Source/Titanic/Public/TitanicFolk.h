#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TitanicFolk.generated.h"
class UShipSim; class ATitanicShip; class UStaticMesh; class UStaticMeshComponent;

/** The people aboard, from Data/folk.json. They stand upright while the deck tilts, breathe and look about, and are gone when their time is over, the water comes or the deck gets too steep.
 *  Nobody appears or vanishes before the player's eyes as long as it can be avoided. */
UCLASS()
class TITANIC_API ATitanicFolk : public AActor
{
	GENERATED_BODY()
public:
	ATitanicFolk();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** How many are shown now. */
	int32 Shown = 0;
	/** How much talk there is round the player: people awake nearby, each weighted by distance. */
	double Talk = 0;
	/** Where the band plays at the moment (false: it does not). */
	bool BandAt(FVector& P) const;
private:
	struct FOne { int32 Fig = 0; FVector L; double Yaw = 0, T0 = 0, T1 = 0, Phase = 0; int32 Part = 0, Room = -1; TArray<TPair<FName, FString>> Swap; UStaticMeshComponent* C = nullptr; double Look = 0, Nod = 0; bool bDone = false; TArray<FVector> Way; TArray<double> Mile; double Speed = 0, Hold = 0, Amp = 0, LastStep = 0; bool bHeld = false; };    // Way: a walker goes along it and back
	struct FFig { FString Name; UStaticMesh* Mesh = nullptr; FVector Neck = FVector(0, 0, 150), Head = FVector(1, 0, 0); double Hip = 90, Hem = 78, Turn = .85; bool bSit = false, bLie = false, bAsked = false; };
	bool Hidden(const FVector& P, const FVector& Eye, const FVector& View) const; void Show(FOne& O); void Load(FFig& F); double Walk(FOne& O, double Now); void Drop(FOne& O);
	UPROPERTY() TObjectPtr<UShipSim> Sim; UPROPERTY() TObjectPtr<ATitanicShip> Ship; UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Keep; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Pool;
	TArray<FOne> Folk; TArray<FFig> Figs; int32 Cursor = 0; double LastT = -1e9; FVector LastEye = FVector(1e9); bool bOff = false;
};

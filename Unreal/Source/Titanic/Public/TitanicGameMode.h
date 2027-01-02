#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "TitanicGameMode.generated.h"
/** Spawns ship and sea. Command line: -t=<minutes> -at=<room type or x,y,z in m> -shots=<file> -walktest -free (no goals) -role= -seed= -runtest */
UCLASS()
class TITANIC_API ATitanicGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ATitanicGameMode(); virtual void InitGame(const FString&, const FString&, FString&) override; virtual void StartPlay() override; virtual void Tick(float Dt) override; virtual AActor* ChoosePlayerStart_Implementation(AController*) override; virtual void RestartPlayer(AController*) override;
	FVector StartPoint(const FString& Where) const;
	UPROPERTY() TObjectPtr<class ATitanicShip> Ship; UPROPERTY() TObjectPtr<class ATitanicSea> Sea; UPROPERTY() TObjectPtr<class ATitanicEvents> Events; UPROPERTY() TObjectPtr<class ATitanicRun> Run;
private:
	struct FShot { FString Name; double T; FVector P; float Yaw, Pitch, Fov; TArray<int32> Open; }; TArray<FShot> Shots; int32 Cur = -1; int32 Wait = 0, Snap = 8; double FrameMs = 0; FString OutDir; void NextShot();
	struct FWalker { class ATitanicCharacter* C; FString Name; TArray<FVector2D> Way; int32 At = 0; double Z1 = 0, Best = 1e9; bool bLadder = false, bDone = false; double Push = 0; FVector2D Hole; }; TArray<FWalker> Walkers; double WalkClock = -1; void StartWalkTest(); void TickWalkTest(float Dt); void Explore(const FString& File); FString ExploreFile; int32 ExploreWait = -1; struct FStairWay { FString Name; TArray<FVector> Way; bool bOk = false; }; void Gallery(const FString& File); void StairWays(TArray<FStairWay>& Out) const;
};

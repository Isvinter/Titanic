#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TitanicEvents.generated.h"
class UAudioComponent; class USoundBase; class UPointLightComponent; class UStaticMeshComponent; class ATitanicCharacter; class UShipSim;
/** Course of the night around the player: sounds by place and water, contact with the ice, distress rockets, steam, rafts. */
UCLASS()
class TITANIC_API ATitanicEvents : public AActor
{
	GENERATED_BODY()
public:
	ATitanicEvents(); virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	/** What the floor of a room sounds like: wood, carpet, tile, steel. */
	FString Floor(int32 Room) const;
	void Play(const TCHAR* Name, float Volume = 1, const FVector* At = nullptr, float Pitch = 1);
	/** Collapsibles A (awash) and B (keel up) drift where the ship went down; true if one is within reach. */
	bool RaftAt(const FVector& P) const;
	UPROPERTY() TObjectPtr<class ATitanicAir> Air;
private:
	UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> IceOnDeck;
	USoundBase* Sound(const FString& Name); void Loop(const TCHAR* Name, float Volume, float Dt, const FVector* At = nullptr); void Steps(ATitanicCharacter*); void Ice(bool bLying); void Rocket(float Dt); bool Passed(double T) const { return Last < T && Now >= T; }
	UPROPERTY() TMap<FString, TObjectPtr<USoundBase>> Sounds; UPROPERTY() TMap<FString, TObjectPtr<UAudioComponent>> Loops; UPROPERTY() TObjectPtr<UPointLightComponent> Flash; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Stars; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Rafts; UPROPERTY() TObjectPtr<UShipSim> Sim;
	TArray<FVector> StarV; double Last = -1e9, Now = -1e9, Burst = -1, Creak = 5, Stride = 0; bool bUnder = false, bBroke = false; float RushPhase = 0; int32 Fallen = 0, Plunged = 0;
};

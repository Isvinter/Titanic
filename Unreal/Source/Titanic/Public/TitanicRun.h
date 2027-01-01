#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/HUD.h"
#include "GameFramework/SaveGame.h"
#include "TitanicRun.generated.h"
class ATitanicCharacter; class ATitanicEvents; class ATitanicShip; class UShipSim; class UStaticMeshComponent;
UCLASS()
class TITANIC_API UTitanicSave : public USaveGame { GENERATED_BODY() public: UPROPERTY() int32 Runs = 0; UPROPERTY() int32 Wins = 0; UPROPERTY() TMap<FString, int32> WinsByRole; };
/** One run: a role from Data/runs.json with its own start, time and list of goals; ends in rescue or death. -role=<id> -seed=<n> choose, -runtest plays all roles by teleport. */
UCLASS()
class TITANIC_API ATitanicRun : public AActor
{
	GENERATED_BODY()
public:
	ATitanicRun() { PrimaryActorTick.bCanEverTick = true; }
	struct FStep { FString Do, Room, Alt, Item, Deck, Text; double By = -1, Minutes = 0, XMax = 1e9; int32 Count = 1; };
	struct FMark { FVector P; int32 Room = -1; bool bDone = false; UStaticMeshComponent* C = nullptr; };
	enum class EPhase { Idle, Intro, Live, Over };
	virtual void Tick(float Dt) override;
	bool Begin(ATitanicShip*, ATitanicEvents*);
	EPhase Phase = EPhase::Idle; FString RoleName, Title, Body, Note, Carry; TArray<FStep> Steps; TArray<FMark> Marks; int32 At = 0; double Stay = 0; float NoteTime = 0; bool bMan = true, bWon = false;
	FString Clock() const; FString Place() const; FString Hint() const;
	UPROPERTY() TObjectPtr<ATitanicCharacter> P; UPROPERTY() TObjectPtr<UShipSim> Sim; UPROPERTY() TObjectPtr<ATitanicShip> Ship; UPROPERTY() TObjectPtr<ATitanicEvents> Events;
private:
	void Load(const TSharedPtr<class FJsonObject>& Role, int32 Seed); void Prepare(); void Next(); void End(bool bWin, const FString& T, const FString& B); bool OnUse(); bool OnConfirm(); bool Standing(const FString& Room, const FString& Deck, double XMax = 1e9) const; void Say(const FString& S) { Note = S; NoteTime = 6; }
	TArray<int32> Find(const FString& Room, const FString& Deck) const; FVector Spot(int32 Room); void TestTick(float Dt); void Place(const FVector&);
	TArray<TSharedPtr<class FJsonValue>> Roles; FRandomStream Rnd; UPROPERTY() TObjectPtr<UTitanicSave> Save; FString RoleId; bool bTest = false; int32 TestRole = 0, TestFirst = 0, TestWins = 0; double TestClock = 0;
};
UCLASS()
class TITANIC_API ATitanicHUD : public AHUD { GENERATED_BODY() public: virtual void DrawHUD() override; private: void Text(const FString& S, float X, float Y, float Size, const FLinearColor& C, bool bCentre = false, bool bBold = false); UPROPERTY() TObjectPtr<ATitanicRun> Run; UPROPERTY() TObjectPtr<class UFont> Face; };

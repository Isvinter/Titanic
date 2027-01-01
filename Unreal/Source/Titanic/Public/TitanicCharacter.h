#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "TitanicCharacter.generated.h"
class UCameraComponent; class UInputAction; class UInputMappingContext; class USpotLightComponent; class UShipSim; class ATitanicShip; struct FInputActionValue;
/** First-person passenger. Stands along gravity, so a listing ship looks tilted; walks, swims, climbs ladders, uses doors. */
UCLASS()
class TITANIC_API ATitanicCharacter : public ACharacter
{
	GENERATED_BODY()
public:
	ATitanicCharacter(const FObjectInitializer& OI);
	virtual void BeginPlay() override; virtual void Tick(float Dt) override; virtual void SetupPlayerInputComponent(UInputComponent*) override;
	void SetView(float InYaw, float InPitch) { Yaw = InYaw; Pitch = InPitch; }
	bool IsUnder() const { return EyeDepth > 0; }
	double EyeDepth = -1e9, FeetDepth = -1e9; float Breath = 1, Warmth = 1; int32 Room = -1; bool bClimbing = false, bGhost = false;
	UPROPERTY() TObjectPtr<UCameraComponent> Cam; UPROPERTY() TObjectPtr<USpotLightComponent> Torch;
	/** Scripted input for automatic play tests: desired walk direction in Unreal space. */
	FVector AutoMove = FVector::ZeroVector;
	bool TryUse(); FString Hint() const;                         // what the use key would do here
	virtual void Landed(const FHitResult& H) override; bool bFell = false, bRunHeld = false; double Stride = 0; bool bLocked = false;   // bLocked: menus
	TFunction<void()> OnLight; TFunction<bool()> OnUse, OnConfirm;                          // set by the run: first right to the use key; any key on the text cards
private:
	int32 LadderAt(bool& bTop) const; void Move(const FInputActionValue&); void Look(const FInputActionValue&); void Use(); void ToggleTorch(); void Light(); void Ghost(); void Lapse(); void LapseOff(); void Run(); void Walk(); void RiseOn(); void RiseOff();
	UInputAction* Action(const TCHAR* N, int32 Axis); FQuat Upright() const;
	UPROPERTY() TArray<TObjectPtr<UInputAction>> Actions; UPROPERTY() TObjectPtr<UInputMappingContext> Map; UPROPERTY() TObjectPtr<UShipSim> Sim; UPROPERTY() TObjectPtr<ATitanicShip> Ship;
	float Yaw = 0, Pitch = 0, Bob = 0; int32 Ladder = -1; bool bRise = false; FVector2D Wish = FVector2D::ZeroVector; double StepClock = 0;
};

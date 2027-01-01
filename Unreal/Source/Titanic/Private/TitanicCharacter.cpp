#include "TitanicCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SpotLightComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "ShipSim.h"
#include "TitanicShip.h"
ATitanicCharacter::ATitanicCharacter(const FObjectInitializer& OI) : Super(OI)
{
	PrimaryActorTick.bCanEverTick = true; bUseControllerRotationYaw = false;
	GetCapsuleComponent()->InitCapsuleSize(26, 88);
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Cam")); Cam->SetupAttachment(GetCapsuleComponent()); Cam->SetRelativeLocation(FVector(0, 0, 76)); Cam->SetUsingAbsoluteRotation(true); Cam->FieldOfView = 82; Cam->bUsePawnControlRotation = false;
	Torch = CreateDefaultSubobject<USpotLightComponent>(TEXT("Torch")); Torch->SetupAttachment(Cam); Torch->SetRelativeLocation(FVector(10, 14, -18)); Torch->SetIntensityUnits(ELightUnits::Lumens); Torch->SetIntensity(320); Torch->SetLightColor(FLinearColor(1, .78f, .52f)); Torch->SetOuterConeAngle(30); Torch->SetInnerConeAngle(8); Torch->SetAttenuationRadius(3000); Torch->SetVisibility(false);
	UCharacterMovementComponent* M = GetCharacterMovement(); M->MaxWalkSpeed = 190; M->MaxStepHeight = 42; M->SetWalkableFloorAngle(54); M->MaxSwimSpeed = 110; M->MaxFlySpeed = 120; M->BrakingDecelerationFlying = 900; M->BrakingDecelerationSwimming = 260; M->AirControl = .12f; M->JumpZVelocity = 330; M->bPushForceScaledToMass = true; M->PushForceFactor = 90000; M->InitialPushForceFactor = 200; M->NavAgentProps.bCanSwim = true; M->bUseControllerDesiredRotation = false; M->bOrientRotationToMovement = false; M->PerchRadiusThreshold = 10;
}
UInputAction* ATitanicCharacter::Action(const TCHAR* N, int32 Axis) { UInputAction* A = NewObject<UInputAction>(this, *(FString(TEXT("IA_")) + N)); A->ValueType = Axis == 2 ? EInputActionValueType::Axis2D : EInputActionValueType::Boolean; Actions.Add(A); return A; }
void ATitanicCharacter::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>(); for (TActorIterator<ATitanicShip> I(GetWorld()); I; ++I) Ship = *I;
}
void ATitanicCharacter::SetupPlayerInputComponent(UInputComponent* C)
{
	Super::SetupPlayerInputComponent(C); UEnhancedInputComponent* E = Cast<UEnhancedInputComponent>(C); if (!E) return;
	UInputAction* Mv = Action(TEXT("Move"), 2), * Lk = Action(TEXT("Look"), 2), * Us = Action(TEXT("Use"), 0), * Tc = Action(TEXT("Torch"), 0), * Gh = Action(TEXT("Ghost"), 0), * Rn = Action(TEXT("Run"), 0), * Jp = Action(TEXT("Jump"), 0), * Cr = Action(TEXT("Crouch"), 0), * La = Action(TEXT("Lapse"), 0), * Li = Action(TEXT("Light"), 0);
	Map = NewObject<UInputMappingContext>(this, TEXT("Map"));
	auto Key = [this](UInputAction* A, FKey K, bool bSwizzle = false, bool bNeg = false) { FEnhancedActionKeyMapping& M = Map->MapKey(A, K); if (bSwizzle) M.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Map)); if (bNeg) M.Modifiers.Add(NewObject<UInputModifierNegate>(Map)); };
	Key(Mv, EKeys::W, true); Key(Mv, EKeys::S, true, true); Key(Mv, EKeys::D); Key(Mv, EKeys::A, false, true); Key(Mv, EKeys::Up, true); Key(Mv, EKeys::Down, true, true); Key(Mv, EKeys::Right); Key(Mv, EKeys::Left, false, true); Key(Mv, EKeys::Gamepad_Left2D);
	Key(Lk, EKeys::Mouse2D); Key(Us, EKeys::E); Key(Us, EKeys::Gamepad_FaceButton_Left); Key(Tc, EKeys::F); Key(Gh, EKeys::V); Key(Rn, EKeys::LeftShift); Key(Jp, EKeys::SpaceBar); Key(Cr, EKeys::LeftControl); Key(La, EKeys::T); Key(Us, EKeys::Enter); Key(Li, EKeys::L); Key(Li, EKeys::Gamepad_FaceButton_Top); E->BindAction(Li, ETriggerEvent::Started, this, &ATitanicCharacter::Light);
	E->BindAction(La, ETriggerEvent::Started, this, &ATitanicCharacter::Lapse); E->BindAction(La, ETriggerEvent::Completed, this, &ATitanicCharacter::LapseOff);
	E->BindAction(Mv, ETriggerEvent::Triggered, this, &ATitanicCharacter::Move); E->BindAction(Lk, ETriggerEvent::Triggered, this, &ATitanicCharacter::Look); E->BindAction(Us, ETriggerEvent::Started, this, &ATitanicCharacter::Use); E->BindAction(Tc, ETriggerEvent::Started, this, &ATitanicCharacter::ToggleTorch); E->BindAction(Gh, ETriggerEvent::Started, this, &ATitanicCharacter::Ghost);
	E->BindAction(Rn, ETriggerEvent::Started, this, &ATitanicCharacter::Run); E->BindAction(Rn, ETriggerEvent::Completed, this, &ATitanicCharacter::Walk); E->BindAction(Jp, ETriggerEvent::Started, this, &ATitanicCharacter::RiseOn); E->BindAction(Jp, ETriggerEvent::Completed, this, &ATitanicCharacter::RiseOff);
	if (APlayerController* PC = Cast<APlayerController>(Controller)) if (UEnhancedInputLocalPlayerSubsystem* S = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) S->AddMappingContext(Map, 0);
}
FQuat ATitanicCharacter::Upright() const { return Sim ? FQuat::FindBetweenNormals(FVector::UpVector, Sim->Up()) : FQuat::Identity; }
void ATitanicCharacter::Move(const FInputActionValue& V) { if (!bLocked) Wish = V.Get<FVector2D>(); }
void ATitanicCharacter::Look(const FInputActionValue& V) { const FVector2D D = V.Get<FVector2D>(); Yaw += D.X * .07f * 1.6f; Pitch = FMath::Clamp(Pitch + D.Y * .07f * 1.6f, -86.f, 86.f); }
void ATitanicCharacter::Run() { GetCharacterMovement()->MaxWalkSpeed = 430; GetCharacterMovement()->MaxSwimSpeed = 150; GetCharacterMovement()->MaxFlySpeed = bGhost ? 2500 : 120; }
void ATitanicCharacter::Walk() { GetCharacterMovement()->MaxWalkSpeed = 190; GetCharacterMovement()->MaxSwimSpeed = 110; GetCharacterMovement()->MaxFlySpeed = bGhost ? 600 : 120; }
void ATitanicCharacter::RiseOn() { bRise = true; if (bClimbing) { bClimbing = false; Ladder = -1; GetCharacterMovement()->SetMovementMode(MOVE_Falling); } else if (GetCharacterMovement()->IsMovingOnGround()) Jump(); }
void ATitanicCharacter::RiseOff() { bRise = false; StopJumping(); }
void ATitanicCharacter::ToggleTorch() { Torch->SetVisibility(!Torch->IsVisible()); }
void ATitanicCharacter::Light()                                // the switch by the door, in cabins and other small rooms
{
	if (bLocked || !Ship || !Sim || !Sim->Rooms.IsValidIndex(Room)) return; const FShipRoom& R = Sim->Rooms[Room]; if (R.bOut || (R.X1 - R.X0) * (R.Y1 - R.Y0) > 90) return; Ship->Switch(Room, Ship->Dark(Room)); if (OnLight) OnLight();
}
void ATitanicCharacter::Ghost() { bGhost = !bGhost; SetActorEnableCollision(!bGhost); GetCharacterMovement()->SetMovementMode(bGhost ? MOVE_Flying : MOVE_Falling); Walk(); }
void ATitanicCharacter::Use() { if (bLocked) { if (OnConfirm) OnConfirm(); return; } if (OnUse && OnUse()) return; TryUse(); }
void ATitanicCharacter::Lapse() { if (Sim && !bLocked) Sim->TimeScale = 20; }
void ATitanicCharacter::LapseOff() { if (Sim) Sim->TimeScale = 1; }
void ATitanicCharacter::Landed(const FHitResult& H) { Super::Landed(H); if (!bGhost && FVector::DotProduct(GetCharacterMovement()->Velocity, Sim ? Sim->Up() : FVector::UpVector) < -1250) bFell = true; }   // eight metres of free fall
FString ATitanicCharacter::Hint() const
{
	if (!Sim || !Sim->bReady || bLocked) return FString();
	if (bClimbing) return TEXT("W/S – hinauf/hinab   E – loslassen");
	bool bTop = false; if (LadderAt(bTop) >= 0) return bTop ? TEXT("E – Leiter hinab") : TEXT("E – Leiter hinauf");
	const int32 D = Ship ? Ship->DoorAt(Cam->GetComponentLocation(), Cam->GetForwardVector()) : -1; if (D < 0) return Ship && Ship->Dark(Room) && Sim->Power > .1 ? TEXT("L – Licht machen") : FString();
	if (const int32 H = Ship->DoorHeld(D)) return H == 1 ? TEXT("Schott, von der Brücke verriegelt") : TEXT("Wasser drückt gegen die Tür");
	return Sim->Doors[D].bOpen ? TEXT("E – schließen") : TEXT("E – öffnen");
}
int32 ATitanicCharacter::LadderAt(bool& bAtTop) const
{
	const FVector P = GetActorLocation();
	// Two ladders of a shaft meet at a landing: the upper one is taken unless the player looks down.
	int32 Best = -1; double Score = 1e9;
	for (int32 i = 0; i < Sim->Ladders.Num(); ++i)
	{
		const FShipLadder& L = Sim->Ladders[i]; const double Feet = P.Z - 88; if (Feet < L.Z0 - 40 || Feet > L.Z1 + 60) continue;
		const bool bTop = Feet > L.Z1 - 60; const double Ds = FMath::Min(FVector2D::Distance(FVector2D(P), L.At(Feet)), FVector2D::Distance(FVector2D(P), bTop ? L.Exit : L.Foot) + 40); if (Ds > 150) continue;
		const double Sc = Ds + ((Pitch < -20) == bTop ? 0 : 500); if (Sc < Score) { Score = Sc; Best = i; bAtTop = bTop; }
	}
	return Best;
}
bool ATitanicCharacter::TryUse()
{
	if (bClimbing) { bClimbing = false; Ladder = -1; GetCharacterMovement()->SetMovementMode(MOVE_Falling); return true; }
	if (!Sim) return false; bool bTop = false; const int32 Best = LadderAt(bTop);
	if (Best >= 0) { Ladder = Best; bClimbing = true; GetCharacterMovement()->SetMovementMode(MOVE_Flying); GetCharacterMovement()->Velocity = FVector::ZeroVector; return true; }
	return Ship && Ship->UseDoor(Cam->GetComponentLocation(), Cam->GetForwardVector());
}
void ATitanicCharacter::Tick(float Dt)
{
	Super::Tick(Dt); if (!Sim || !Sim->bReady) return;
	UCharacterMovementComponent* M = GetCharacterMovement(); const FVector U = Sim->Up(); const FQuat Q = Upright();
	if (!M->GetGravityDirection().Equals(-U, 1e-4)) M->SetGravityDirection(-U);
	SetActorRotation(Q * FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw)));
	const FQuat View = Q * FRotator(Pitch, Yaw, 0).Quaternion(); Cam->SetWorldRotation(View);
	const FVector Fw = Q.RotateVector(FRotator(0, Yaw, 0).Vector()), Rt = Q.RotateVector(FRotator(0, Yaw + 90, 0).Vector()); const bool bIn = !Wish.IsNearlyZero();
	const double Lv = Sim->WaterLevelAt(GetActorLocation(), &Room); EyeDepth = Lv - Sim->Height(Cam->GetComponentLocation()); FeetDepth = Lv - Sim->Height(GetActorLocation() - U * 88);
	if (Room < 0 && FeetDepth > .9 && !bGhost && !bClimbing) SetActorLocation(Sim->SeaDrift.TransformPosition(GetActorLocation()));   // afloat beside the ship
	if (bClimbing && Sim->Ladders.IsValidIndex(Ladder))
	{
		const FShipLadder& L = Sim->Ladders[Ladder]; const FVector P = GetActorLocation(); FVector T(L.At(P.Z - 88).X - 42, L.Pos.Y, P.Z + Wish.Y * 95 * Dt * (Pitch < -35 ? -1 : 1) + AutoMove.Z * 95 * Dt); T.Z = FMath::Clamp(T.Z, L.Z0 + 90, L.Z1 + 100);
		const FVector2D XY = FMath::Vector2DInterpTo(FVector2D(P), FVector2D(T), Dt, 14); SetActorLocation(FVector(XY, T.Z)); M->Velocity = FVector::ZeroVector;
		if (T.Z <= L.Z0 + 91 && (Wish.Y * (Pitch < -35 ? -1 : 1) < 0 || AutoMove.Z < 0)) { bClimbing = false; Ladder = -1; SetActorLocation(FVector(L.Foot, L.Z0 + 92)); M->SetMovementMode(MOVE_Falling); }
		else if (T.Z >= L.Z1 + 98) { bClimbing = false; Ladder = -1; SetActorLocation(FVector(L.Exit, L.Z1 + 96)); Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Exit.Y - L.Pos.Y, L.Exit.X - L.At(L.Z1).X));   // off the ladder with the back to the hatch
			 M->SetMovementMode(MOVE_Falling); }
	}
	else if (bGhost) { if (bIn) AddMovementInput(View.GetForwardVector() * Wish.Y + View.GetRightVector() * Wish.X); }
	else
	{
		const bool bSwim = FeetDepth > 1.25; if (bSwim && M->MovementMode != MOVE_Flying) M->SetMovementMode(MOVE_Flying); if (!bSwim && M->MovementMode == MOVE_Flying) M->SetMovementMode(MOVE_Falling);
		if (bSwim)
		{
			M->MaxFlySpeed = M->MaxSwimSpeed; const FVector D = EyeDepth > -.05 ? View.GetForwardVector() : Fw; if (bIn) AddMovementInput(D * Wish.Y + Rt * Wish.X);
			const double Float = 1.52 - FeetDepth; if (bRise || (!bIn && EyeDepth > -.12)) AddMovementInput(U, 1); else if (EyeDepth < -.2) AddMovementInput(U, Float * 1.5);
		}
		else { M->MaxWalkSpeed = FMath::Min(M->MaxWalkSpeed, FeetDepth > 0 ? FMath::Lerp(430.f, 90.f, float(FMath::Clamp(FeetDepth / 1.2, 0., 1.))) : 430.f); if (bIn) AddMovementInput(Fw * Wish.Y + Rt * Wish.X); }
		if (!AutoMove.IsNearlyZero()) AddMovementInput(AutoMove);
	}
	Wish = FVector2D::ZeroVector;
	// eyes follow the stride a little; cold water (-2 C) drains warmth within minutes
	const double Sp = M->IsMovingOnGround() ? FVector::VectorPlaneProject(M->Velocity, U).Size() : 0; Bob += Sp * Dt * .034; Stride += Sp * Dt;
	const double Sh = Sim->Shock(), Tm = GetWorld()->GetTimeSeconds(); const FVector Jolt = Sh > 0 ? FVector(0, FMath::PerlinNoise1D(Tm * 13), FMath::PerlinNoise1D(Tm * 17 + 40)) * Sh * 3 : FVector::ZeroVector;
	Cam->SetRelativeLocation(FVector(0, 0, 76 + (Sp > 20 ? 1.3 * FMath::Sin(Bob * 2) : 0)) + Jolt);
	if (Sim->Time > 0 || FeetDepth > 0) { Breath = FMath::Clamp(Breath + (EyeDepth > 0 ? -Dt / 45 : Dt / 6), 0.f, 1.f); Warmth = FMath::Clamp(Warmth + (FeetDepth > .9 ? -Dt / 420 : FeetDepth > .1 ? -Dt / 1800 : Dt / 900), 0.f, 1.f); }
}

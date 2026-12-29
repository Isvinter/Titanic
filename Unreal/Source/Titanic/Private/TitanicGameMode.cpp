#include "TitanicGameMode.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "ShipSim.h"
#include "TitanicCharacter.h"
#include "TitanicSea.h"
#include "TitanicShip.h"
#include "UnrealClient.h"
ATitanicGameMode::ATitanicGameMode() { DefaultPawnClass = ATitanicCharacter::StaticClass(); PrimaryActorTick.bCanEverTick = true; }
void ATitanicGameMode::InitGame(const FString& Map, const FString& Opt, FString& Err)
{
	Super::InitGame(Map, Opt, Err); Sea = GetWorld()->SpawnActor<ATitanicSea>(); Ship = GetWorld()->SpawnActor<ATitanicShip>(); GetWorld()->SpawnActor<APlayerStart>(StartPoint(TEXT("BOAT:deck")), FRotator::ZeroRotator);
}
AActor* ATitanicGameMode::ChoosePlayerStart_Implementation(AController* C) { return UGameplayStatics::GetActorOfClass(this, APlayerStart::StaticClass()); }
FVector ATitanicGameMode::StartPoint(const FString& W) const
{
	const UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); TArray<FString> P; if (W.ParseIntoArray(P, TEXT(",")) == 3) return FVector(FCString::Atod(*P[0]), FCString::Atod(*P[1]), FCString::Atod(*P[2])) * 100;
	FString Dk, Ty = W; W.Split(TEXT(":"), &Dk, &Ty);
	for (const FShipRoom& R : S->Rooms) if (R.Type == FName(*Ty) && (Dk.IsEmpty() || R.Deck == FName(*Dk))) return FVector((R.X0 + R.X1) / 2, FMath::Clamp((R.Y0 + R.Y1) / 2, -12., 12.), R.Z0 + 1.0) * 100;
	return FVector(3000, 1200, 2950);
}
void ATitanicGameMode::RestartPlayer(AController* C)
{
	Super::RestartPlayer(C); FString At; float T = 0; UShipSim* S = GetWorld()->GetSubsystem<UShipSim>();
	if (ATitanicCharacter* P = C ? Cast<ATitanicCharacter>(C->GetPawn()) : nullptr) if (FParse::Value(FCommandLine::Get(), TEXT("at="), At, false)) P->SetActorLocation(StartPoint(At), false, nullptr, ETeleportType::TeleportPhysics);
	if (FParse::Value(FCommandLine::Get(), TEXT("t="), T)) S->AdvanceTo(T * 60);
}
void ATitanicGameMode::StartPlay()
{
	Super::StartPlay(); FString F; if (!FParse::Value(FCommandLine::Get(), TEXT("shots="), F)) return;
	TArray<FString> L; FFileHelper::LoadFileToStringArray(L, *F); OutDir = FPaths::GetPath(F);
	for (const FString& Line : L)                                                                // name minutes x y z yaw pitch fov
	{
		TArray<FString> P; if (Line.ParseIntoArrayWS(P) < 7 || Line.StartsWith(TEXT("#"))) continue; auto D = [&P](int32 i) { return FCString::Atod(*P[i]); };
		Shots.Add({ P[0], D(1), FVector(D(2), D(3), D(4)) * 100, float(D(5)), float(D(6)), P.Num() > 7 ? float(D(7)) : 82.f });
	}
	UE_LOG(LogTitanic, Display, TEXT("TITANIC %d shots"), Shots.Num());
}
void ATitanicGameMode::NextShot()
{
	if (++Cur >= Shots.Num()) { UE_LOG(LogTitanic, Display, TEXT("TITANIC shots done")); FPlatformMisc::RequestExit(false); return; }
	const FShot& S = Shots[Cur]; UShipSim* Sim = GetWorld()->GetSubsystem<UShipSim>(); Sim->TimeScale = 1; if (S.T * 60 > Sim->Time || S.T < 0) Sim->AdvanceTo(S.T * 60); Sim->bPaused = false;
	if (ATitanicCharacter* P = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		if (!P->bGhost) { P->bGhost = true; P->SetActorEnableCollision(false); P->GetCharacterMovement()->SetMovementMode(MOVE_Flying); }
		P->SetActorLocation(S.P - Sim->Up() * 76, false, nullptr, ETeleportType::TeleportPhysics); P->SetView(S.Yaw, S.Pitch); P->Cam->SetFieldOfView(S.Fov); P->GetCharacterMovement()->Velocity = FVector::ZeroVector;
	}
	Wait = Cur ? 110 : 260;
}
void ATitanicGameMode::Tick(float Dt)
{
	Super::Tick(Dt); if (!Shots.Num()) return;
	if (Cur < 0) { NextShot(); return; } FrameMs = FMath::Lerp(FrameMs, FApp::GetDeltaTime() * 1000, .1);
	if (--Wait == 8) { FScreenshotRequest::RequestScreenshot(OutDir / Shots[Cur].Name + TEXT(".png"), false, false); const UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); UE_LOG(LogTitanic, Display, TEXT("TITANIC shot %s t=%.1f trim=%.2f heel=%.2f frame=%.1f ms"), *Shots[Cur].Name, S->Time / 60, S->TrimDeg(), S->HeelDeg(), FrameMs); }
	else if (Wait <= 0) NextShot();
}

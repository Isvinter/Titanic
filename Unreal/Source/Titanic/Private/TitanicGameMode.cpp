#include "TitanicGameMode.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/OverlapResult.h"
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
#include "TitanicAir.h"
#include "TitanicFolk.h"
#include "TitanicEvents.h"
#include "TitanicRun.h"
#include "TitanicSea.h"
#include "TitanicShip.h"
#include "UnrealClient.h"
ATitanicGameMode::ATitanicGameMode() { DefaultPawnClass = ATitanicCharacter::StaticClass(); HUDClass = ATitanicHUD::StaticClass(); PrimaryActorTick.bCanEverTick = true; }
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
	Super::StartPlay(); GAreScreenMessagesEnabled = FParse::Param(FCommandLine::Get(), TEXT("messages")); if (FParse::Param(FCommandLine::Get(), TEXT("walktest"))) { WalkClock = 0; return; }
	if (FParse::Value(FCommandLine::Get(), TEXT("explore="), ExploreFile)) { UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); S->bPaused = true; for (int32 i = 0; i < S->Doors.Num(); ++i) Ship->SetDoor(i, true, true); ExploreWait = 40; return; }
	Events = GetWorld()->SpawnActor<ATitanicEvents>(); Events->Air = GetWorld()->SpawnActor<ATitanicAir>(); GetWorld()->SpawnActor<ATitanicFolk>(); FString F; if (FString W; FParse::Value(FCommandLine::Get(), TEXT("gallery="), W)) Gallery(W);
	if (FString W; FParse::Value(FCommandLine::Get(), TEXT("waterdump="), W))
	{
		// Water depth over the floor of every room, one line per two minutes: input of Tools/routes.py.
		UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); FString Out; for (int32 M = 0; M <= 150; M += 2) { S->AdvanceTo(M * 60); Out += FString::FromInt(M); for (const FShipRoom& R : S->Rooms) Out += FString::Printf(TEXT(" %.2f"), R.Node < 0 ? FMath::Max(0., -S->Height(FVector(R.X0 + R.X1, R.Y0 + R.Y1, R.Z0 * 2) * 50)) : FMath::Clamp(R.Level - S->Height(FVector(R.X0 + R.X1, R.Y0 + R.Y1, R.Z0 * 2) * 50), 0., 99.)); Out += TEXT("\n"); }
		FFileHelper::SaveStringToFile(Out, *W); UE_LOG(LogTitanic, Display, TEXT("TITANIC water written")); FPlatformMisc::RequestExit(false); return;
	}
	double HelmAt; if (FParse::Value(FCommandLine::Get(), TEXT("lead="), HelmAt)) { double Turn = -1; FParse::Value(FCommandLine::Get(), TEXT("turn="), Turn); GetWorld()->GetSubsystem<UShipSim>()->Strike(HelmAt, Turn); }   // other helm orders than the historical one
	if (FParse::Param(FCommandLine::Get(), TEXT("runtest")) || !FParse::Value(FCommandLine::Get(), TEXT("shots="), F)) { if (!FParse::Value(FCommandLine::Get(), TEXT("at="), F) && !FParse::Param(FCommandLine::Get(), TEXT("free"))) { Run = GetWorld()->SpawnActor<ATitanicRun>(); Run->Begin(Ship, Events); } return; }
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
	const bool bSea = S.Name.StartsWith(TEXT("sea_")); Sim->PickPart(bSea ? FVector(-6000, 0, 0) : S.P); const FVector Pos = bSea ? Sim->SeaOrigin() + Sim->SeaFrame().RotateVector(S.P) : S.P;   // sea_*: metres from the point above the centre of gravity, z above the water
	if (ATitanicCharacter* P = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		if (!P->bGhost) { P->bGhost = true; P->SetActorEnableCollision(false); P->GetCharacterMovement()->SetMovementMode(MOVE_Flying); }
		P->SetActorLocation(Pos - Sim->Up() * 76, false, nullptr, ETeleportType::TeleportPhysics); P->SetView(S.Yaw, S.Pitch); P->Cam->SetFieldOfView(S.Fov); P->GetCharacterMovement()->Velocity = FVector::ZeroVector;
	}
	static int32 Settle = 0; if (!Settle && !FParse::Value(FCommandLine::Get(), TEXT("wait="), Settle)) Settle = 110; Wait = Cur ? Settle : Settle + 110; Snap = FMath::Min(8, Wait - 1);
	if (int32 i; S.Name.FindLastChar(TEXT('~'), i)) { Wait = FMath::Max(2, FCString::Atoi(*S.Name.Mid(i + 1))); Snap = 1; }      // name~n: n frames after the step from the previous view, for what the eye does meanwhile
}
void ATitanicGameMode::Tick(float Dt)
{
	Super::Tick(Dt); if (WalkClock >= 0) { TickWalkTest(Dt); return; } if (ExploreWait >= 0) { if (ExploreWait-- == 0) { Explore(ExploreFile); FPlatformMisc::RequestExit(false); } return; } if (!Shots.Num()) return;
	if (Cur < 0) { NextShot(); return; }
	if (Cur < Shots.Num() && Shots[Cur].Name.StartsWith(TEXT("sea_"))) if (ATitanicCharacter* P = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) { const UShipSim* Q = GetWorld()->GetSubsystem<UShipSim>(); P->SetActorLocation(Q->SeaOrigin() + Q->SeaFrame().RotateVector(Shots[Cur].P) - Q->Up() * 76); P->SetView(Shots[Cur].Yaw, Shots[Cur].Pitch); }
	FrameMs = FMath::Lerp(FrameMs, FApp::GetDeltaTime() * 1000, .1);
	if (--Wait == Snap) { int32 Aw = 0, Mv = 0; if (Ship) Ship->LooseState(Aw, Mv); FScreenshotRequest::RequestScreenshot(OutDir / Shots[Cur].Name + TEXT(".png"), FParse::Param(FCommandLine::Get(), TEXT("hud")), false); const UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); UE_LOG(LogTitanic, Display, TEXT("TITANIC shot %s t=%.1f trim=%.2f heel=%.2f loose=%d moved=%d frame=%.1f ms"), *Shots[Cur].Name, S->Time / 60, S->TrimDeg(), S->HeelDeg(), Aw, Mv, FrameMs); }
	else if (Wait <= 0) NextShot();
}

void ATitanicGameMode::StartWalkTest()
{
	UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); S->bPaused = true; int32 Bad = 0, Num = 0; for (int32 i = 0; i < S->Doors.Num(); ++i) Ship->SetDoor(i, true, i + 1 == S->Doors.Num());
	// 1. every door: a person-sized capsule must fit through the open doorway
	for (int32 i = 0; i < S->Doors.Num(); ++i)
	{
		const FShipDoor& D = S->Doors[i]; const FVector N = D.bAxisX ? FVector(1, 0, 0) : FVector(0, 1, 0), P = D.Pos + FVector(0, 0, 97); FHitResult H; ++Num; const FVector Al = D.bAxisX ? FVector(0, 1, 0) : FVector(1, 0, 0); bool bHit = true;
		FCollisionQueryParams Q; Q.bTraceComplex = false; FCollisionObjectQueryParams O(ECC_WorldStatic); O.AddObjectTypesToQuery(ECC_WorldDynamic);
		for (int32 k = 0; k < 5 && bHit; ++k) { const FVector Of = Al * (k == 0 ? 0 : (k - 3 + (k > 2 ? 1 : 0)) * .5) * FMath::Max(0., D.W * 50 - 30); bHit = GetWorld()->SweepSingleByObjectType(H, P + Of - N * 55, P + Of + N * 55, FQuat::Identity, O, FCollisionShape::MakeCapsule(24, 82), Q); }
		if (bHit)
		{
			const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent()); ++Bad; UE_LOG(LogTitanic, Display, TEXT("TITANIC door %d %s %s/%s at %s blocked by %s at %s"), i, *D.Deck.ToString(), *S->Rooms[D.A].Type.ToString(), *S->Rooms[D.B].Type.ToString(), *(D.Pos / 100).ToString(), C && C->GetStaticMesh() ? *C->GetStaticMesh()->GetName() : TEXT("?"), C ? *(C->GetComponentLocation() / 100).ToString() : TEXT(""));
		}
	}
	UE_LOG(LogTitanic, Display, TEXT("TITANIC doors: %d of %d passable"), Num - Bad, Num);
	// 2. every flight of stairs and ladder gets its own walker
	FActorSpawnParameters SP; SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	auto Spawn = [&](const FVector& P) { ATitanicCharacter* C = GetWorld()->SpawnActor<ATitanicCharacter>(P, FRotator::ZeroRotator, SP); C->GetCharacterMovement()->bRunPhysicsWithNoController = true; C->GetCharacterMovement()->SetMovementMode(MOVE_Falling); C->GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); return C; };
	TArray<FStairWay> SW; StairWays(SW);
	for (const FStairWay& Q : SW)
	{
		if (!Q.bOk) { UE_LOG(LogTitanic, Display, TEXT("TITANIC no way door to door: %s"), *Q.Name); FWalker W; W.Name = Q.Name; W.C = nullptr; W.bDone = false; Walkers.Add(W); continue; }
		double Len = 0; for (int32 k = 1; k < Q.Way.Num(); ++k) Len += FVector::Dist(Q.Way[k], Q.Way[k - 1]); if (Len > 4000) UE_LOG(LogTitanic, Display, TEXT("TITANIC long way %s: %.0f m"), *Q.Name, Len / 100);
		for (int32 d = 0; d < 2; ++d) { FWalker W; W.Name = Q.Name + (d ? TEXT(" down") : TEXT(" up")); const int32 N = Q.Way.Num(); for (int32 k = 0; k < N; ++k) W.Way.Add(FVector2D(Q.Way[d ? N - 1 - k : k])); W.Z1 = Q.Way[d ? 0 : N - 1].Z - 88; W.C = Spawn(Q.Way[d ? N - 1 : 0] + FVector(0, 0, 4)); W.C->GetCharacterMovement()->MaxWalkSpeed = 300; Walkers.Add(W); }
	}
	for (const FShipLadder& L : S->Ladders) { FWalker W; W.bLadder = true; W.Hole = L.At(L.Z1); W.Name = FString::Printf(TEXT("ladder %s"), *(L.Pos / 100).ToString()); W.Z1 = L.Z1; W.C = Spawn(FVector(L.Foot, L.Z0 + 92)); Walkers.Add(W); }
	WalkClock = .001;
}
void ATitanicGameMode::TickWalkTest(float Dt)
{
	static int32 Warm = 0; if (++Warm < 30) return; if (WalkClock == 0) { StartWalkTest(); return; } WalkClock += Dt; int32 Open = 0;
	for (FWalker& W : Walkers) if (!W.bDone)
	{
		++Open; if (!W.C) continue; const FVector P = W.C->GetActorLocation();
		if (W.bLadder) { if (WalkClock > .6 && !W.C->bClimbing && W.At == 0) { W.C->TryUse(); W.At = 1; } W.C->AutoMove = FVector(0, 0, 1); if (!W.C->bClimbing && W.At == 1 && WalkClock > 1.2 && P.Z > W.Z1 + 60 && W.C->GetCharacterMovement()->IsMovingOnGround()) { W.Push += Dt; W.C->AutoMove = FVector(W.Push < 1 ? FVector2D(W.C->GetActorRotation().Vector()) : (W.Hole - FVector2D(P)).GetSafeNormal(), 0); if (W.Push > 3) { W.bDone = true; W.C->AutoMove = FVector::ZeroVector; } } else if (W.Push > .3 && P.Z < W.Z1 + 20) { UE_LOG(LogTitanic, Display, TEXT("TITANIC fell back down: %s"), *W.Name); W.At = 9; W.Push = 0; } continue; }
		if (W.At >= W.Way.Num()) { W.C->AutoMove = FVector::ZeroVector; if (FMath::Abs(P.Z - 88 - W.Z1) < 35) W.bDone = true; continue; }
		const FVector2D D = W.Way[W.At] - FVector2D(P); if (D.Size() < 22) { ++W.At; continue; } W.C->AutoMove = FVector(D.GetSafeNormal(), 0);
	}
	if (Open && WalkClock < 45) return;
	for (const FWalker& W : Walkers) if (!W.bDone && W.C)
	{
		const FVector P = W.C->GetActorLocation(); const FVector D = W.bLadder || W.At >= W.Way.Num() ? FVector(0, 0, 1) : FVector((W.Way[W.At] - FVector2D(P)).GetSafeNormal(), 0); FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(W.C); FString By;
		if (GetWorld()->SweepSingleByChannel(H, P + FVector(0, 0, 22), P + FVector(0, 0, 22) + D * 40, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(25, 66), Q)) { const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent()); By = (C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : GetNameSafe(H.GetComponent())) + TEXT(" ") + (H.ImpactPoint / 100).ToString(); }
		UE_LOG(LogTitanic, Display, TEXT("TITANIC stuck: %s at %s, waypoint %d of %d, feet %.2f target %.2f, against %s"), *W.Name, *(W.C->GetActorLocation() / 100).ToString(), W.At, W.Way.Num(), W.C->GetActorLocation().Z / 100 - .88, W.Z1 / 100, *By);
	}
	UE_LOG(LogTitanic, Display, TEXT("TITANIC walk test: %d of %d flights and ladders climbed in %.0f s"), Walkers.Num() - Open, Walkers.Num(), WalkClock); WalkClock = -1; Shots.Reset(); FPlatformMisc::RequestExit(false);
}

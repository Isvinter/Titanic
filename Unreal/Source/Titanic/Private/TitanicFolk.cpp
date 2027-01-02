#include "TitanicFolk.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ShipSim.h"
#include "TitanicAir.h"
#include "TitanicCharacter.h"
#include "TitanicEvents.h"
#include "TitanicShip.h"
ATitanicFolk::ATitanicFolk() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostPhysics; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
void ATitanicFolk::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>(); bOff = FParse::Param(FCommandLine::Get(), TEXT("nofolk")); FString S; TSharedPtr<FJsonObject> J; if (bOff || !FFileHelper::LoadFileToString(S, *(UShipSim::DataDir() / TEXT("folk.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J) || !J) return;
	TMap<FString, int32> Id; for (const auto& KV : J->GetObjectField(TEXT("figures"))->Values) { const auto O = KV.Value->AsObject(); FFig F; F.Name = FString(KV.Key); const auto& N = O->GetArrayField(TEXT("neck")); F.Neck = FVector(N[0]->AsNumber(), N[1]->AsNumber(), N[2]->AsNumber()) * 100; if (const TArray<TSharedPtr<FJsonValue>>* H = nullptr; O->TryGetArrayField(TEXT("head"), H) && H->Num() > 2) F.Head = FVector((*H)[0]->AsNumber(), (*H)[1]->AsNumber(), (*H)[2]->AsNumber()).GetSafeNormal(); O->TryGetNumberField(TEXT("turn"), F.Turn); O->TryGetBoolField(TEXT("sleep"), F.bLie); F.bSit = F.bLie || O->GetBoolField(TEXT("sit")); F.Hip = O->GetNumberField(TEXT("hip")) * 100; F.Hem = O->GetNumberField(TEXT("hem")) * 100; Id.Add(F.Name, Figs.Add(F)); }
	FRandomStream R(1912);
	for (const auto& V : J->GetArrayField(TEXT("at")))
	{
		const auto& A = V->AsArray(); const int32* I = Id.Find(A[0]->AsString()); if (!I) continue; FOne O; O.Fig = *I; O.L = FVector(A[1]->AsNumber(), A[2]->AsNumber(), A[3]->AsNumber()) * 100; O.Yaw = A[4]->AsNumber(); O.T0 = A[5]->AsNumber() * 60; O.T1 = A[6]->AsNumber() * 60; O.Phase = R.FRandRange(0, 1000); O.Part = O.L.X / 100 >= ATitanicShip::BreakX() ? 0 : 1;
		if (A.Num() > 7) for (const auto& KV : A[7]->AsObject()->Values) O.Swap.Emplace(FName(*FString(KV.Key)), KV.Value->AsString());
		Folk.Add(MoveTemp(O));
	}
	const TArray<TSharedPtr<FJsonValue>>* Ws = nullptr; int32 Walkers = 0;
	if (J->TryGetArrayField(TEXT("walk"), Ws)) for (const auto& V : *Ws)
	{
		const auto& A = V->AsArray(); const int32* I = Id.Find(A[0]->AsString()); if (!I) continue; FOne O; O.Fig = *I; O.T0 = A[1]->AsNumber() * 60; O.T1 = A[2]->AsNumber() * 60; O.Speed = A[3]->AsNumber() * 100; O.Phase = R.FRandRange(0, 1000); const auto& W = A[4]->AsArray(); double M = 0;
		for (int32 k = 0; k + 2 < W.Num(); k += 3) { const FVector P = FVector(W[k]->AsNumber(), W[k + 1]->AsNumber(), W[k + 2]->AsNumber()) * 100; if (O.Way.Num()) M += FVector::Dist(P, O.Way.Last()); O.Way.Add(P); O.Mile.Add(M); } if (O.Way.Num() < 2 || M < 100) continue;
		O.L = O.Way[0]; O.Part = O.L.X / 100 >= ATitanicShip::BreakX() ? 0 : 1; if (A.Num() > 5) for (const auto& KV : A[5]->AsObject()->Values) O.Swap.Emplace(FName(*FString(KV.Key)), KV.Value->AsString()); Folk.Add(MoveTemp(O)); ++Walkers;
	}
	if (!Ship) Ship = Cast<ATitanicShip>(UGameplayStatics::GetActorOfClass(this, ATitanicShip::StaticClass())); const TArray<TSharedPtr<FJsonValue>>* Nt = nullptr;
	if (Ship && J->TryGetArrayField(TEXT("night"), Nt)) for (const auto& V : *Nt) { const auto& A = V->AsArray(); const int32 Rm = Sim->FindRoom(FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()) * 100); if (Rm >= 0) Ship->SleepIn(Rm, A[3]->AsNumber() * 60); }
	const double Before = FPlatformTime::Seconds(); for (FFig& F : Figs) Load(F); UE_LOG(LogTitanic, Display, TEXT("TITANIC figures loaded in %.1f s"), FPlatformTime::Seconds() - Before); UE_LOG(LogTitanic, Display, TEXT("TITANIC %d of them walk"), Walkers); UE_LOG(LogTitanic, Display, TEXT("TITANIC people: %d figures, %d appearances"), Figs.Num(), Folk.Num());
}
bool ATitanicFolk::Hidden(const FVector& P, const FVector& Eye, const FVector& View) const
{
	const FVector D = P - Eye; if (FVector::DotProduct(D.GetSafeNormal(), View) < .45 && D.SizeSquared() > 120 * 120) return true;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(Folk), false, UGameplayStatics::GetPlayerPawn(this, 0)); FHitResult H; for (const double Z : { 40., 110., 165. }) if (!GetWorld()->LineTraceTestByChannel(Eye, P + Sim->Up() * Z, ECC_Visibility, Q)) return false; return true;
}
void ATitanicFolk::Load(FFig& F)
{
	if (!F.bAsked) { F.bAsked = true; F.Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_folk_%s.SM_folk_%s"), *F.Name, *F.Name), nullptr, LOAD_NoWarn | LOAD_Quiet); if (F.Mesh) Keep.Add(F.Mesh); else UE_LOG(LogTitanic, Warning, TEXT("TITANIC figure %s has no mesh"), *F.Name); }
}
// Along the way and back with a rest at either end, as a function of the clock: a walker is where it should be even when nobody has watched. Returns how much of a step is being taken.
double ATitanicFolk::Walk(FOne& O, double Now)
{
	static const bool bPose = FParse::Param(FCommandLine::Get(), TEXT("folkpose"));    // for pictures: everybody halfway along, caught in mid-stride
	const double Len = O.Mile.Last(), Go = Len / O.Speed, Rest = 5, U = bPose ? Go / 2 : FMath::Fmod(Now - O.Hold + O.Phase, 2 * (Go + Rest)); const bool bBack = U >= Go + Rest; const double V = bBack ? U - Go - Rest : U; double S = FMath::Min(V * O.Speed, Len), Amp = V < Go ? FMath::Clamp(FMath::Min(V, Go - V) / .45, 0., 1.) : 0; if (bBack) S = Len - S;
	int32 k = 0; while (k + 2 < O.Mile.Num() && O.Mile[k + 1] < S) ++k; const double F = (S - O.Mile[k]) / FMath::Max(1., O.Mile[k + 1] - O.Mile[k]); O.L = FMath::Lerp(O.Way[k], O.Way[k + 1], F); auto Dir = [&](int32 i) { const FVector D = O.Way[i + 1] - O.Way[i]; return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); };
	O.Yaw = Dir(k); if (F > .5 && k + 2 < O.Way.Num()) { const double D = (O.Mile[k + 1] - S) / 40; if (D < 1) O.Yaw += FMath::FindDeltaAngleDegrees(Dir(k), Dir(k + 1)) * .5 * (1 - D); } else if (F < .5 && k > 0) { const double D = (S - O.Mile[k]) / 40; if (D < 1) O.Yaw += FMath::FindDeltaAngleDegrees(Dir(k), Dir(k - 1)) * .5 * (1 - D); }
	const double Turn = V < Go ? 0 : FMath::SmoothStep(.35, .6, (V - Go) / Rest); O.Yaw += 180 * ((bBack ? 1 : 0) + Turn); if (Turn > 0 && Turn < 1) Amp = .35; return Amp;
}
void ATitanicFolk::Show(FOne& O)
{
	FFig& F = Figs[O.Fig]; Load(F);
	if (!F.Mesh) { O.bDone = true; return; }
	if (F.bLie) Ship->Cover(O.L, F.Neck.Z > 130, false);
	UStaticMeshComponent* C = nullptr; if (Pool.Num()) C = Pool.Pop(EAllowShrinking::No); else { C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetWorldPositionOffsetDisableDistance(3500); C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false; C->RegisterComponent(); }
	C->EmptyOverrideMaterials(); C->SetStaticMesh(F.Mesh); C->AttachToComponent(Ship->Part[O.Part], FAttachmentTransformRules::KeepRelativeTransform); C->SetRelativeLocationAndRotation(O.L, FRotator(0, O.Yaw, 0));
	for (const auto& W : O.Swap) { const int32 I = C->GetMaterialIndex(W.Key); if (I != INDEX_NONE) if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Mat/MI_%s.MI_%s"), *W.Value, *W.Value), nullptr, LOAD_NoWarn | LOAD_Quiet)) C->SetMaterial(I, M); }
	C->SetCustomPrimitiveDataVector4(0, FVector4(F.Neck.X, F.Neck.Y, F.Neck.Z, 0)); C->SetCustomPrimitiveDataVector4(12, FVector4(F.Head, 0)); C->SetCustomPrimitiveDataVector4(4, FVector4(0, O.Phase, F.bLie ? .0 : F.bSit ? .25 : 1, F.bLie ? .8 : 1)); C->SetVisibility(true); O.C = C; O.Look = O.Nod = 0; O.Amp = 0; C->SetCustomPrimitiveDataVector4(8, FVector4(0, 0, 0, 0)); C->SetWorldPositionOffsetDisableDistance(O.Way.Num() ? 7000 : 3500);
}
bool ATitanicFolk::BandAt(FVector& P) const
{
	if (!Sim || !Ship || !Ship->Part[0]) return false; int32 N = 0; P = FVector::ZeroVector; for (const FOne& O : Folk) if (Figs[O.Fig].Name.StartsWith(TEXT("band_")) && Sim->Time >= O.T0 && Sim->Time < O.T1 && !O.bDone) { P += Ship->PartWorld(O.Part, O.L + FVector(0, 0, 140)); ++N; } if (N) P /= N; return N > 0;
}
void ATitanicFolk::Drop(FOne& O) { if (!O.C) return; if (Figs[O.Fig].bLie) Ship->Cover(O.L, Figs[O.Fig].Neck.Z > 130, true); O.C->SetVisibility(false); Pool.Add(O.C); O.C = nullptr; }
void ATitanicFolk::Tick(float Dt)
{
	Super::Tick(Dt); const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0); if (bOff || !Sim || !Sim->bReady || !Cam || !Folk.Num()) return;
	if (!Ship) Ship = Cast<ATitanicShip>(UGameplayStatics::GetActorOfClass(this, ATitanicShip::StaticClass())); if (!Ship || !Ship->Part[0]) return;
	ATitanicCharacter* Pl = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); const double T = Sim->Time; const bool bFar = FVector::Dist(Cam->GetCameraLocation(), LastEye) > 1500, bJump = bFar || FMath::Abs(T - LastT) > 20; LastEye = Cam->GetCameraLocation(); if (bJump) for (FOne& O : Folk) O.bDone = false; LastT = T;
	const FVector Eye = Cam->GetCameraLocation(), View = Cam->GetCameraRotation().Vector(), Up = Sim->Up(); static ATitanicEvents* Ev = nullptr; if (!IsValid(Ev)) Ev = Cast<ATitanicEvents>(UGameplayStatics::GetActorOfClass(this, ATitanicEvents::StaticClass())); static ATitanicAir* Air = nullptr; if (!IsValid(Air)) Air = Cast<ATitanicAir>(UGameplayStatics::GetActorOfClass(this, ATitanicAir::StaticClass()));
	const double Clock = GetWorld()->GetTimeSeconds();
	// come and go: a slice of the list per frame, all of it after a jump in time
	const int32 N = Folk.Num(), Some = bJump ? N : FMath::Min(N, 90);
	for (int32 k = 0; k < Some; ++k)
	{
		FOne& O = Folk[Cursor]; Cursor = (Cursor + 1) % N; if (O.Way.Num() && !O.C) Walk(O, Clock); const FVector P = Ship->PartWorld(O.Part, O.L); const double D = FVector::Dist(P, Eye); const bool bLie = Figs[O.Fig].bLie; if (bLie && O.Room < 0 && D < 4000) O.Room = Sim->FindRoom(Ship->Part[O.Part]->GetUpVector() * 80 + P); const double Far = bLie ? (O.C ? 3800 : 3200) : O.C ? 9500 : 8500;   // behind cabin doors: only from close by
		bool bWant = !O.bDone && T >= O.T0 && (bLie ? Ship->Dark(O.Room) : T < O.T1) && D < Far; double Dep = -1;
		if (bWant || O.C) { const FVector Z = Ship->Part[O.Part]->GetUpVector(); const double Tilt = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(Z, Up), -1., 1.))); Dep = Sim->DepthAt(P + Up * 10); if (Tilt > (Figs[O.Fig].bSit ? 8.5 : 14) || Dep > .25) { bWant = false; if (Dep > .25 || Tilt > 14) O.bDone = true; } }
		if (bWant && !O.C && (bJump || D > (bLie ? 2600 : 6000) || Hidden(P, Eye, View))) Show(O); else if (!bWant && O.C && (bJump || D > (bLie ? 2600 : 6000) || Dep > .85 || Hidden(P, Eye, View))) Drop(O);
	}
	static const bool bPose = FParse::Param(FCommandLine::Get(), TEXT("folkpose"));
	// stand, look, breathe
	Shown = 0; double Near = 0;
	for (FOne& O : Folk)
	{
		if (!O.C) continue; ++Shown; double Amp = 0;
		if (O.Way.Num()) { if (O.bHeld) O.Hold += Dt; Amp = O.bHeld ? 0 : Walk(O, Clock); O.Amp = FMath::FInterpConstantTo(O.Amp, Amp, Dt, 3.5f); }
		const FTransform W = Ship->Part[O.Part]->GetComponentTransform(); const FVector P = W.TransformPosition(O.L); const double D = FVector::Dist(P, Eye); if (D < 2000 && !Figs[O.Fig].bLie && FMath::Abs(FVector::DotProduct(P - Eye, Up)) < 260) Near += 1 / (1 + FMath::Square(D / 450)); if (D > 5000 && !bJump && (GFrameCounter + int32(O.Phase)) % 8) continue; const FFig& F = Figs[O.Fig];
		const FQuat B = W.GetRotation() * FQuat(FVector::UpVector, FMath::DegreesToRadians(O.Yaw)); const FQuat Q = F.bSit ? B : FQuat::FindBetweenNormals(B.GetUpVector(), Up) * B; O.C->SetWorldLocationAndRotation(P, Q); if (O.Way.Num())
		{
			// one cycle carries a man 1.46 and a woman in a long skirt 1.02 times the height of the hip
			const double Om = 2 * UE_DOUBLE_PI * O.Speed / ((F.Hem < 15 ? 1.02 : 1.46) * F.Hip); O.C->SetCustomPrimitiveDataVector4(8, FVector4(bPose ? 0 : Om, O.Phase, F.Hem, FMath::FloorToDouble(F.Hip) + .985 * O.Amp));
			const FVector To = Eye - P, Fwd = Q.GetForwardVector(); const double Ahead = FVector::DotProduct(To, Fwd), Side = FMath::Abs(FVector::DotProduct(To, Q.GetRightVector())); O.bHeld = Pl && !Pl->bGhost && Ahead > 0 && Ahead < (O.bHeld ? 130 : 105) && Side < 42 && FMath::Abs(FVector::DotProduct(To, Up)) < 250;
			const double Half = FMath::FloorToDouble((Clock * Om + O.Phase) / UE_DOUBLE_PI - .5); if (Half != O.LastStep && O.Amp > .5 && D < 1100 && Ev) Ev->Play(*FString::Printf(TEXT("step_%s_%d"), *Ev->Floor(O.Room >= 0 ? O.Room : (O.Room = Sim->FindRoom(P + Up * 80))), FMath::RandRange(0, 3)), F.Hem < 15 ? .16f : .24f, &P, FMath::FRandRange(.9f, 1.12f)); O.LastStep = Half;
		}
		if (D > 3500 || F.bLie) continue;
		const FVector H = P + Q.RotateVector(F.Neck + FVector(0, 0, 10)), To = Q.UnrotateVector(Eye - H); const double A = FMath::Atan2(To.Y, To.X), Time = GetWorld()->GetTimeSeconds() + O.Phase; double Yaw = .30 * FMath::PerlinNoise1D(Time * .11) + .10 * FMath::PerlinNoise1D(Time * .7), Nod = -.05 + .10 * FMath::PerlinNoise1D(Time * .17 + 50);
		static const bool bLook = FParse::Param(FCommandLine::Get(), TEXT("folklook"));    // for pictures: everybody looks into the camera
		if (Pl && (bLook || !Pl->bGhost) && To.Size() < 330 && FMath::Abs(A) < 1.5 && (bLook || FMath::PerlinNoise1D(Time * .09 + 9) > -.35)) { Yaw = FMath::Clamp(A, -F.Turn, F.Turn); Nod = FMath::Clamp(-FMath::Atan2(To.Z, To.Size2D()), -.35, .35) - .03; }
		O.Look = FMath::FInterpTo(O.Look, Yaw, Dt, 3.2f); O.Nod = FMath::FInterpTo(O.Nod, Nod, Dt, 3.2f); O.C->SetCustomPrimitiveDataFloat(3, O.Look); O.C->SetCustomPrimitiveDataFloat(4, O.Nod);
		if (Pl && !Pl->bGhost && !F.bSit) { FVector Df = Pl->GetActorLocation() - (P + Up * 88); if (FMath::Abs(FVector::DotProduct(Df, Up)) < 120) { Df = FVector::VectorPlaneProject(Df, Up); const double S = Df.Size(); if (S < 44 && S > 1) Pl->AddActorWorldOffset(Df / S * FMath::Min(44 - S, 110. * Dt), true); } }   // one gets past, but not through
		if (Air && D < 1400) { const int32 Rm = O.Room >= 0 ? O.Room : (O.Room = Sim->FindRoom(P + Up * 80)); if (Sim->Rooms.IsValidIndex(Rm) && Sim->Rooms[Rm].bOut) { const double Ph = FMath::Fmod(Time, 3.6); if (Ph < .55 && FMath::FRand() < Dt * 15) { const FVector Fw = Q.RotateVector(FVector(FMath::Cos(O.Look), FMath::Sin(O.Look), -.1)); Air->Add(H + Fw * 15 + Q.GetUpVector() * 1, Fw * FMath::FRandRange(35.f, 60.f) + FMath::VRand() * 7, FMath::FRandRange(.8f, 1.5f), 2.2f, FMath::FRandRange(10.f, 18.f), .085f, 2.2f, 12); } } }
	}
	Talk = Near;
}

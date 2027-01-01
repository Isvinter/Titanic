#include "TitanicAir.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "ShipSim.h"
#include "TitanicCharacter.h"
#include "TitanicShip.h"
ATitanicAir::ATitanicAir() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
void ATitanicAir::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>();
	Ism = NewObject<UInstancedStaticMeshComponent>(this); Ism->SetupAttachment(RootComponent); Ism->SetMobility(EComponentMobility::Movable); Ism->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))); Ism->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Mat/M_Puff.M_Puff")));
	Ism->NumCustomDataFloats = 4; Ism->SetCollisionEnabled(ECollisionEnabled::NoCollision); Ism->SetCastShadow(false); Ism->SetVisibleInRayTracing(false); Ism->bAffectDistanceFieldLighting = false; Ism->RegisterComponent();
}
void ATitanicAir::Add(const FVector& P, const FVector& V, float Life, float R0, float R1, float Alpha, float Drag, float Rise, float White) { if (Puffs.Num() < 2600) Puffs.Add({ P, V, 0, Life, R0, R1, Alpha, Drag, Rise, FMath::FRand(), White }); }
int32 ATitanicAir::Count(double PerSecond, double Dt) const { const double N = PerSecond * Dt; return FMath::FloorToInt32(N) + (FMath::FRand() < FMath::Frac(N)); }
void ATitanicAir::Tick(float Dt)
{
	Super::Tick(Dt); const ATitanicCharacter* Pl = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0); if (!Sim || !Sim->bReady || !Pl || !Cam || Sim->bPaused) return;
	if (!Ship) Ship = Cast<ATitanicShip>(UGameplayStatics::GetActorOfClass(this, ATitanicShip::StaticClass())); if (!Ship) return;
	const double T = Sim->Time, Real = FMath::Min(Dt, .1f), Way = T < 0 ? 1 : Sim->bHit ? FMath::Exp(-T / 210) : 1; if (FMath::Abs(T - LastT) > 30 && LastT > -1e8) { Puffs.Reset(); Seen = Ship->Splashes; } const double Gone = FMath::Clamp(T - LastT, 0., 1.); LastT = T;
	const FVector Up = Sim->Up(), Wind = FVector(-1160 * Way, 0, 0), Eye = Cam->GetCameraLocation(); auto R = [](double A, double B) { return FMath::FRandRange(A, B); };
	// Boilers 2 to 6 stood under full pressure when the engines stopped: for the better part of an hour the steam roared out of the pipes beside the three forward funnels.
	const double Steam = T > 90 && T < 3300 ? FMath::Clamp((3300 - T) / 300, 0., 1.) * FMath::Clamp((T - 90) / 8, 0., 1.) : 0, Smoke = T < 5400 ? FMath::Clamp((5400 - T) / 2400, .25, 1.) : 0;
	for (int32 i = 0; i < 4; ++i)
	{
		FTransform F; if (!Ship->FunnelAt(i, F) || FVector::Dist(F.GetLocation(), Eye) > 45000) continue; const bool bBoilers = F.GetLocation().X > -4000; const FVector U = F.GetUnitAxis(EAxis::Z);
		if (bBoilers && Steam > 0) for (int32 k = Count(30 * Steam, Real); k > 0; --k) { const double S = FMath::RandBool() ? 1 : -1; Add(F.TransformPosition(FVector(S * 401 - 302, 0, 1950)) + FMath::VRand() * 12, U * R(1700, 2600) + FMath::VRand() * 170 + Wind * .15, R(5.5, 10), 30, R(330, 720), .40f * Steam, 1.15f, R(140, 300)); }
		if (Smoke > 0) for (int32 k = Count(bBoilers ? 5 : 1.2, Real); k > 0; --k) { const double A = R(0, 2 * PI), Q = FMath::Sqrt(FMath::FRand()); Add(F.TransformPosition(FVector(300 * Q * FMath::Cos(A) - 297, 230 * Q * FMath::Sin(A), 1900)), U * R(250, 420) + FMath::VRand() * 50, R(9, 14), 170, R(520, 900), (bBoilers ? .20f : .08f) * Smoke, .5f, R(150, 260), .16f); }
	}
	// a funnel strikes the water: columns of spray along its length, then a low drifting mist
	if (Ship->Splashes > Seen)
	{
		Seen = Ship->Splashes; const FVector A = Ship->SplashA, B = Ship->SplashB; const FVector Side = FVector::CrossProduct(B - A, Up).GetSafeNormal();
		for (int32 j = 0; j < 11; ++j)                                          // ragged jets, the tallest towards the upper end that hits hardest
		{
			const double C = R(0, 1), H = R(700, 1500) + 900 * C * FMath::FRand(), Ln = R(-.25, .25); const FVector Foot = FMath::Lerp(A, B, C) + Side * R(-330, 330), Ax = (Up + Side * Ln + (B - A).GetSafeNormal() * R(-.15, .25)).GetSafeNormal();
			for (int32 i = 0; i < 52; ++i) { const double U = FMath::FRand(); FVector P = Foot + FMath::VRand() * 110; P -= Up * Sim->Height(P) * 100; Add(P, Ax * H * (.15 + 1.0 * U) + FMath::VRand() * (330 * (1.15 - U)), R(1.6, 2.4) + U * 1.5, 32, R(90, 190) + 170 * (1 - U), float(.62 - .30 * U), .22f, 0); }
		}
		for (int32 i = 0; i < 110; ++i) { FVector P = FMath::Lerp(A, B, R(-.1, 1.1)) + Side * (R(-700, 700) + R(-700, 700)); P -= Up * (Sim->Height(P) * 100 - 60); Add(P, Side * R(-160, 160) + Up * R(20, 130), R(5, 13), 130, R(330, 800), .13f, .6f, 10); }
	}
	// decks going under fast: air and water boil along the edge
	{
		const double B = Sim->Height(Ship->PartWorld(0, FVector(9000, 0, 2500))), S = Sim->Height(Ship->PartWorld(1, FVector(-9000, 0, 2500))); if (Gone > 0) { VB = FMath::Lerp(VB, (HB - B) / Gone, .1); VS = FMath::Lerp(VS, (HS - S) / Gone, .1); } HB = B; HS = S;
		if (T > 7800) for (int32 i = 0; i < 90; ++i)
		{
			const double X = R(-13200, 12600), V = FMath::Lerp(VS, VB, FMath::Clamp((X + 9000) / 18000, 0., 1.)); if (FMath::FRand() > (V - .02) * 3) continue; static const double Deck[] = { 2030, 2290, 2560, 2850 }; const double W = 1390 * FMath::Sqrt(FMath::Clamp((13600 - FMath::Abs(X)) / 5200, .1, 1.));
			FVector P = Ship->PartWorld(X / 100 > Ship->BreakX() ? 0 : 1, FVector(X, FMath::RandBool() ? R(W - 220, W + 60) * (FMath::RandBool() ? 1 : -1) : R(-W, W), Deck[FMath::RandRange(0, 3)] + Sim->Sheer(X / 100) * 100)); const double H = Sim->Height(P); if (FMath::Abs(H) > 1.1 || FVector::DistSquared(P, Eye) > 2.5e8) continue;
			P -= Up * (H * 100 - 10); Add(P, Up * R(80, 420) + FMath::VRand() * 130, R(1.2, 3.2), 25, R(90, 240), .34f, .7f, 20);
		}
	}
	// two degrees below freezing: breath shows out of doors
	static const bool bShow = FParse::Param(FCommandLine::Get(), TEXT("breath"));      // test pictures are taken by a ghost
	const bool bOut = !Sim->Rooms.IsValidIndex(Pl->Room) || Sim->Rooms[Pl->Room].bOut;
	if (bOut && !Pl->IsUnder() && (!Pl->bGhost || bShow) && (Breath -= Real * (Pl->GetVelocity().Size() > 300 ? 2. : 1.)) < 0)
	{
		if (Breath < -.55) Breath = R(2.6, 3.4); else for (int32 k = Count(26, Real); k > 0; --k) { const FVector D = Cam->GetCameraRotation().Vector(); Add(Eye + D * 18 - Cam->GetActorUpVector() * 7, D * R(50, 95) + Pl->GetVelocity() * .8 - Up * 5 + FMath::VRand() * 9, R(.9, 1.7), 2.5, R(13, 24), .10f, 2.2f, 14); }
	}
	// move, light and show
	const double Lamps = Sim->Power; TArray<FTransform> X; TArray<float> D; const FVector CUp = Cam->GetActorUpVector();
	for (int32 i = Puffs.Num() - 1; i >= 0; --i)
	{
		FPuff& Q = Puffs[i]; Q.Age += Real; if (Q.Age >= Q.Life) { Puffs.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const double K = FMath::Exp(-Q.Drag * Real); if (Q.Rise == 0) { Q.V = Q.V * K - Up * 981 * Real; if (Sim->Height(Q.P) < -.6) Q.Age = Q.Life; } else Q.V = FMath::Lerp(Wind + Up * Q.Rise, Q.V, K); Q.P = Sim->SeaDrift.TransformPosition(Q.P + Q.V * Real);
	}
	Puffs.Sort([&](const FPuff& A, const FPuff& B) { return FVector::DistSquared(A.P, Eye) > FVector::DistSquared(B.P, Eye); }); X.Reserve(Puffs.Num()); D.Reserve(Puffs.Num() * 4);
	for (const FPuff& Q : Puffs)
	{
		const double L = Q.Age / Q.Life, Rad = Q.R0 + (Q.R1 - Q.R0) * (1 - FMath::Exp(-3.2 * L)) / .96, Fl = FlashCd > 0 ? FlashCd / FMath::Max(1., FVector::DistSquared(Q.P, FlashAt) / 1e4) * .25 : 0;
		const FVector N = (Eye - Q.P).GetSafeNormal(); X.Add(FTransform(FRotationMatrix::MakeFromZX(N, CUp.RotateAngleAxis(Q.Seed * 360 + (Q.Seed - .5) * 40 * L, N)).ToQuat(), Q.P, FVector(Rad / 50)));
		const double Low = FMath::Exp(-FMath::Max(0., Q.P.Z - 2900) / 1500) * FMath::Exp(-FMath::Max(0., FMath::Abs(Q.P.Y) - 1300) / 900) * .6; D.Append({ float(Q.Alpha * FMath::Min(1., L * 12) * FMath::Pow(1 - L, 1.3)), Q.Seed, float(Q.White * (1 + Fl / .05)), float(Q.White * Lamps * Low) });
	}
	const int32 Have = Ism->GetInstanceCount(); if (Have > X.Num()) { TArray<int32> Rm; for (int32 i = X.Num(); i < Have; ++i) Rm.Add(i); Ism->RemoveInstances(Rm); } else if (Have < X.Num()) { TArray<FTransform> N(X.GetData() + Have, X.Num() - Have); Ism->AddInstances(N, false, true, false); }
	if (!X.Num()) return; Ism->BatchUpdateInstancesTransforms(0, X, true, false, true); for (int32 i = 0; i < X.Num(); ++i) Ism->SetCustomData(i, MakeArrayView(D.GetData() + i * 4, 4), false); Ism->MarkRenderStateDirty();
}

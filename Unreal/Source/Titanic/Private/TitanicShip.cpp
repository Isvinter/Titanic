#include "TitanicShip.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "PBDRigidsSolver.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "ProceduralMeshComponent.h"
#include "ShipSim.h"

static constexpr double XBreak = -5;                        // metres, equals XB in Tools/gen_mesh.py
static constexpr int32 NumLights = 288;
ATitanicShip::ATitanicShip()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PrePhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	for (int32 i = 0; i < 2; ++i) { Part[i] = CreateDefaultSubobject<USceneComponent>(i ? TEXT("Stern") : TEXT("Bow")); Part[i]->SetupAttachment(RootComponent); }
	Water = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("RoomWater")); Water->SetupAttachment(RootComponent); Water->SetCollisionEnabled(ECollisionEnabled::NoCollision); Water->SetCastShadow(false);
}
UStaticMesh* ATitanicShip::Mesh(const FString& N)
{
	if (TObjectPtr<UStaticMesh>* M = Meshes.Find(N)) return *M;
	UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_%s.SM_%s"), *N, *N), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S) UE_LOG(LogTitanic, Warning, TEXT("TITANIC mesh missing: %s"), *N);
	Meshes.Add(N, S); return S;
}
UStaticMeshComponent* ATitanicShip::AddMesh(UStaticMesh* M, int32 P, const FTransform& T, bool bCollide)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(Part[P]); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetRelativeTransform(T);
	if (!bCollide) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent(); return C;
}
void ATitanicShip::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>(); if (!Sim || !Sim->bReady) return;
	MPC = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Mat/MPC_Ship.MPC_Ship"));
	const double T0 = FPlatformTime::Seconds();
	BuildStructure(); BuildDoors(); BuildProps(); BuildLamps(); BuildBoats();
	UE_LOG(LogTitanic, Display, TEXT("TITANIC ship built in %.1f s: %d leaves, %d loose, %d lamps"), FPlatformTime::Seconds() - T0, Leaves.Num(), Loose.Num(), Lamps.Num());
}
void ATitanicShip::TickGlow()
{
	if (!RoomGlow) return; TArray<uint8> Now; Now.Init(0, 64 * 32); for (const FLamp& L : Lamps) if (Now.IsValidIndex(L.Room) && !Now[L.Room] && !Drowned(L.Pos, L.Room, L.PartIdx)) Now[L.Room] = Dark(L.Room) ? 0 : 255;
	if (Now == Glow) return; Glow = Now; FTexture2DMipMap& M = RoomGlow->GetPlatformData()->Mips[0]; uint8* D = static_cast<uint8*>(M.BulkData.Lock(LOCK_READ_WRITE)); for (int32 i = 0; i < Glow.Num(); ++i) { D[4 * i] = D[4 * i + 1] = D[4 * i + 2] = Glow[i]; D[4 * i + 3] = 255; } M.BulkData.Unlock(); RoomGlow->UpdateResource();
}
void ATitanicShip::BuildStructure()
{
	UMaterialInstanceDynamic* Ports = nullptr;
	for (const TSharedPtr<FJsonValue>& J : Sim->Level->GetArrayField(TEXT("meshes")))
		if (UStaticMesh* M = Mesh(J->AsString()))
		{
			UStaticMeshComponent* C = AddMesh(M, J->AsString().StartsWith(TEXT("st_stern")) ? 1 : 0, FTransform::Identity, !J->AsString().EndsWith(TEXT("_tread")) && !J->AsString().EndsWith(TEXT("_pipe")) && !J->AsString().EndsWith(TEXT("_tear")));
			if (const int32 Slot = C->GetMaterialIndex(TEXT("port_room")); Slot != INDEX_NONE)                     // all ports of the ship share one material that knows the rooms
			{
				if (!Ports) { RoomGlow = UTexture2D::CreateTransient(64, 32, PF_B8G8R8A8); RoomGlow->Filter = TF_Nearest; RoomGlow->SRGB = false; Glow.Init(255, 64 * 32); Ports = C->CreateDynamicMaterialInstance(Slot); Ports->SetTextureParameterValue(TEXT("Rooms"), RoomGlow); }
				C->SetMaterial(Slot, Ports);
			}
			if (J->AsString().EndsWith(TEXT("_tear"))) { C->SetVisibility(false); Torn.Add(C); }                      // only once the ship has broken
			if (J->AsString().EndsWith(TEXT("_ramp"))) { C->SetVisibility(false); C->SetVisibleInRayTracing(false); }   // walking surfaces over the steps
		}
}
void ATitanicShip::BuildDoors()
{
	for (int32 i = 0; i < Sim->Doors.Num(); ++i)
	{
		FShipDoor& D = Sim->Doors[i]; const bool bDouble = D.W > 1.3 && D.Class != TEXT("wtd"); const int32 N = bDouble ? 2 : 1; const double LW = D.W / N;
		UStaticMesh* M = Mesh(FString::Printf(TEXT("door_%s_%d"), *D.Class.ToString(), FMath::RoundToInt32(LW * 1000))); if (!M) continue;
		const int32 P = D.Pos.X / 100 >= XBreak ? 0 : 1;
		// Leaves swing away from corridors and staircases; sliding doors run to the side without a neighbour.
		auto Rank = [&](int32 R) { const FString T = Sim->Rooms[R].Type.ToString(); return T.Contains(TEXT("spiral")) ? 4 : T.Contains(TEXT("stair")) || T.StartsWith(TEXT("hall")) ? 2 : T == TEXT("corr") || T == TEXT("scotland_road") ? 3 : 1; };
		const FShipRoom& RA = Sim->Rooms[D.A]; const double Mid = D.bAxisX ? (RA.X0 + RA.X1) / 2 : (RA.Y0 + RA.Y1) / 2, At = (D.bAxisX ? D.Pos.X : D.Pos.Y) / 100;
		const bool bALow = Mid < At, bToLow = Rank(D.A) == Rank(D.B) ? D.bAxisX : (Rank(D.A) < Rank(D.B)) == bALow; const float Flip = bToLow == D.bAxisX ? 1 : -1; float Slide = 1;
		if (D.Class == TEXT("wtd") && D.Face) Slide = D.Slide; else if (D.Class == TEXT("wtd")) for (const FShipDoor& O : Sim->Doors) if (&O != &D && O.Deck == D.Deck && FVector::Dist2D(O.Pos, D.Pos + (D.bAxisX ? FVector(0, 1, 0) : FVector(1, 0, 0)) * D.W * 100) < 50 + O.W * 50) Slide = -1;
		for (int32 k = 0; k < N; ++k)
		{
			const float Sg = k ? -1 : 1; const FVector Along = D.bAxisX ? FVector(0, 1, 0) : FVector(1, 0, 0);
			FDoorLeaf L; L.Door = i; L.Base = D.Pos - Along * Sg * D.W * 50 + (D.bAxisX ? FVector(1, 0, 0) : FVector(0, 1, 0)) * D.Face * 10.3; L.Closed = (D.bAxisX ? 90 : 0) + (k ? 180 : 0); L.Swing = (D.Class == TEXT("wtd") ? Slide : 95.f * Flip) * (k ? -1 : 1); L.Cur = 0;
			L.C = AddMesh(M, P, FTransform(FRotator(0, L.Closed, 0), L.Base)); L.C->ComponentTags.Add(TEXT("Door")); Leaves.Add(L);
		}
		// Public rooms stood open that night; cabins, stores and the bulkhead doors on the tank top were shut.
		const FName A = Sim->Rooms[D.A].Type, B = Sim->Rooms[D.B].Type; static const TSet<FName> Shut = { "cab1","cab2","cab3","suite","crew","bath","lav","store","office","cold_store","officer","captain","marconi","engineer","purser","mail_room","linen" };
		const bool bShut = Shut.Contains(A) || Shut.Contains(B) || (D.Class == TEXT("wtd") && D.Deck == TEXT("TT")) || Sim->Rooms[D.A].bOut || Sim->Rooms[D.B].bOut;
		D.bOpen = !bShut;
	}
	for (FDoorLeaf& L : Leaves) L.Cur = Sim->Doors[L.Door].bOpen ? 0 : 1;   // forces a first update
	TickDoors(1000);
}
void ATitanicShip::TickDoors(float Dt)
{
	for (FDoorLeaf& L : Leaves)
	{
		const FShipDoor& D = Sim->Doors[L.Door]; const float To = D.bOpen ? 1 : 0; if (L.Cur == To) continue;
		L.Cur = FMath::FInterpConstantTo(L.Cur, To, Dt, 1.4f); const float S = FMath::SmoothStep(0.f, 1.f, L.Cur);
		if (D.Class == TEXT("wtd")) { const FVector Along = D.bAxisX ? FVector(0, 1, 0) : FVector(1, 0, 0); L.C->SetRelativeLocation(L.Base + (D.Deck == TEXT("TT") ? FVector(0, 0, S * (D.H * 100 - 3)) : Along * S * L.Swing * D.W * 98)); }
		else L.C->SetRelativeRotation(FRotator(0, L.Closed + S * L.Swing, 0));
	}
}
void ATitanicShip::SetDoor(int32 I, bool bOpen, bool bSnap) { if (Sim->Doors.IsValidIndex(I)) { Sim->Doors[I].bOpen = bOpen; if (bSnap) TickDoors(1000); } }
int32 ATitanicShip::DoorAt(const FVector& Eye, const FVector& Dir) const
{
	int32 Best = -1; double BD = 1e9;
	for (int32 i = 0; i < Sim->Doors.Num(); ++i)
	{
		const FShipDoor& D = Sim->Doors[i]; if (FMath::Abs(D.Pos.X - Eye.X) > 260 || FMath::Abs(D.Pos.Y - Eye.Y) > 260) continue; const FVector C = D.Pos + FVector(0, 0, D.H * 50), To = C - Eye; const double L = To.Size();
		if (L < 260 && L < BD && FVector::DotProduct(To / FMath::Max(L, 1.), Dir) > .45) { BD = L; Best = i; }
	}
	return Best;
}
int32 ATitanicShip::DoorHeld(int32 i) const
{
	const FShipDoor& D = Sim->Doors[i]; if (D.Class == TEXT("wtd")) return D.Deck == TEXT("TT") && Sim->Time > 0 ? 1 : 0;
	return !D.bOpen && Sim->DoorHead(i) > .35 ? 2 : 0;   // more than a man can push
}
bool ATitanicShip::UseDoor(const FVector& Eye, const FVector& Dir)
{
	const int32 i = DoorAt(Eye, Dir); if (i < 0) return false;
	if (!DoorHeld(i)) Sim->Doors[i].bOpen = !Sim->Doors[i].bOpen; return true;
}
void ATitanicShip::BuildProps()
{
	const TSharedPtr<FJsonObject>* Pr; if (!Sim->Level->TryGetObjectField(TEXT("props"), Pr)) return;
	for (const auto& KV : (*Pr)->Values)
	{
		const FString Key(KV.Key); UStaticMesh* M = Mesh(Key); if (!M) continue; const bool bFunnel = Key.StartsWith(TEXT("funnel")) && Key != TEXT("funnel_base");
		const TSharedPtr<FJsonObject> O = KV.Value->AsObject(); const float Mass = O->GetNumberField(TEXT("mass")), Vol = O->GetNumberField(TEXT("vol")); const bool bColl = O->GetBoolField(TEXT("coll"));
		TArray<FTransform> T[2];
		for (const TSharedPtr<FJsonValue>& J : O->GetArrayField(TEXT("at")))                      // flat [x,y,z,yaw(,pitch,roll,scale)]
		{
			const TArray<TSharedPtr<FJsonValue>>& A = J->AsArray(); auto G = [&A](int32 i, double Def) { return A.IsValidIndex(i) ? A[i]->AsNumber() : Def; };
			T[G(0, 0) >= XBreak ? 0 : 1].Add(FTransform(FRotator(G(4, 0), G(3, 0), G(5, 0)), FVector(G(0, 0), G(1, 0), G(2, 0)) * 100, FVector(G(6, 1))));
		}
		for (int32 P = 0; P < 2; ++P) if (bFunnel) for (const FTransform& E : T[P]) { FFunnel F; F.C = AddMesh(M, P, E); F.PartIdx = P; F.Home = F.Base = E.GetLocation(); Funnels.Add(F); } else if (T[P].Num())
		{
			UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(this); I->SetupAttachment(Part[P]); I->SetMobility(EComponentMobility::Movable); I->SetStaticMesh(M);
			if (!bColl) I->SetCollisionEnabled(ECollisionEnabled::NoCollision); else if (Mass > 0 && Mass < 3) I->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);   // nobody stumbles over a pair of boots
			if (Key.EndsWith(TEXT("_water"))) I->SetCastShadow(false);
			I->SetCullDistances(0, bColl && Mass <= 0 ? 0 : 9000); static const TSet<FString> Lit = { "lamp_bowl", "lamp_bulkhead", "lamp_crystal", "sconce", "sconce1", "table_lamp" }; const bool bLit = Lit.Contains(Key); if (bLit) I->NumCustomDataFloats = 1;
			I->RegisterComponent(); I->AddInstances(T[P], false, false); if (Key == TEXT("aerial")) Aerial = I; if (Key.StartsWith(TEXT("cover_"))) for (int32 k = 0; k < T[P].Num(); ++k) Covers.Add({ I, k, T[P][k], M->GetBoundingBox().Min.Z > 90 });
			if (bLit) for (int32 k = 0; k < T[P].Num(); ++k) Fixtures.Add({ I, k, Sim->FindRoom(T[P][k].TransformPosition(FVector(20, 0, -20))) });
			if (Key == TEXT("shaft") || Key == TEXT("dynamo")) for (const FTransform& E : T[P])
			{
				const bool bShaft = Key == TEXT("shaft"); const FVector B = E.GetLocation() + E.GetRotation().RotateVector(FVector(0, 0, bShaft ? 130 : 125)); UStaticMeshComponent* C = AddMesh(Mesh(bShaft ? TEXT("shaft_rot") : TEXT("dyn_rot")), P, FTransform(E.GetRotation(), B), false); C->SetCullDistance(9000);
				Spins.Add({ C, B, E.GetRotation(), !bShaft ? 2 : FMath::Abs(B.Y) < 100 ? 1 : 0 });
			}
			if (Key == TEXT("engine")) for (const FTransform& E : T[P]) AddEngine(E, P);
			if (Key.StartsWith(TEXT("furnace_fire"))) { I->SetCastShadow(false); for (int32 k = 0; k < T[P].Num(); ++k) Fires.Add({ I, k, Sim->FindRoom(T[P][k].GetLocation() + FVector(0, 0, 100)), P, T[P][k] }); }
			if (Mass > 0) for (int32 k = 0; k < T[P].Num(); ++k) { Loose.Add({ I, k, M, T[P][k], Mass, P, Vol }); Loose.Last().bLamp = bLit; }
		}
	}
}
// The funnels were thin plate held up by wire stays. Each goes when the sea reaches its foot, when the hull tears next to it or when it leans too far, and it falls the way gravity points on the listing deck.
static constexpr double FunnelH = 1920, FunnelR = 330;
double ATitanicShip::BreakX() { return XBreak; }
bool ATitanicShip::FunnelAt(int32 i, FTransform& Out) const { if (!Funnels.IsValidIndex(i) || Funnels[i].Phase) return false; Out = Funnels[i].C->GetComponentTransform(); return true; }
FVector ATitanicShip::PartWorld(int32 P, const FVector& L) const { return Part[P]->GetComponentTransform().TransformPosition(L); }
void ATitanicShip::TickFunnels()
{
	const double Gone = Sim->Time - FunnelClock; FunnelClock = Sim->Time; if (Gone == 0 || !Funnels.Num()) return; const FVector Up = Sim->Up(); const bool bJump = Gone > 8;
	if (Gone < 0) { for (FFunnel& F : Funnels) { F = FFunnel{ F.C, F.PartIdx, F.Home, F.Home }; F.C->AttachToComponent(Part[F.PartIdx], FAttachmentTransformRules::KeepRelativeTransform); F.C->SetRelativeLocationAndRotation(F.Home, FQuat::Identity); F.C->SetVisibility(true); F.C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); } FunnelsDown = 0; return; }
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Gone / .02), 1, 400); const double D = FMath::Min(Gone, 8.) / N;
	for (FFunnel& F : Funnels)
	{
		if (F.Phase == 4) continue; const FTransform PT = Part[F.PartIdx]->GetComponentTransform(); const FVector G = -PT.InverseTransformVectorNoScale(Up); auto H = [&](const FVector& L) { return Sim->Height(PT.TransformPosition(L)); };
		if (F.Phase == 0)
		{
			const double Since = Sim->IsBroken() ? Sim->Time - Sim->Sim.breakTime : -1; const bool bNear = FMath::Abs(F.Home.X / 100 - XBreak) < 17;
			if (H(F.Home) > .5 && !(bNear && Since > 1.5) && -G.Z > .78) continue;
			F.C->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (bJump) { F.Phase = 4; F.C->SetVisibility(false); continue; }
			F.Phase = 1; F.W = FVector::CrossProduct(FVector::UpVector, G) * .4; ++FunnelsDown; LastFunnel = PT.TransformPosition(F.Home); UE_LOG(LogTitanic, Display, TEXT("TITANIC funnel at x=%.0f m falls, min %.2f, towards (%.2f, %.2f)"), F.Home.X / 100, Sim->Time / 60, G.X, G.Y);
		}
		if (bJump) { F.Phase = 4; F.C->SetVisibility(false); continue; }
		for (int32 k = 0; k < N && F.Phase < 3; ++k)
		{
			const FVector A = F.Q.GetUpVector(), Mid = F.Base + A * FunnelH * .5; const bool bWet = H(Mid) < 0;
			if (F.Phase == 1)
			{
				F.W += FVector::CrossProduct(A, G) * (1.5 * 981 / FunnelH * D); if (bWet) F.W *= FMath::Exp(-1.6 * D); F.Q = FQuat(F.W.GetSafeNormal(), F.W.Size() * D) * F.Q; F.Q.Normalize();
				if (A.Z < .10 && !bWet) { F.Phase = 2; F.W = FVector::ZeroVector; }
			}
			else
			{
				const FVector S(G.X, G.Y, 0); const double Hold = .35 * FMath::Max(0., -G.Z) * 981 * D; F.V += S * 981 * D; const double Sp = F.V.Size(); F.V = Sp > Hold ? F.V * (1 - Hold / Sp) : FVector::ZeroVector; F.Base += F.V * D;   // steel on wood
			}
			if (H(Mid) < -2 || FMath::Abs(Mid.Y) > 1500 || (F.PartIdx ? Mid.X > XBreak * 100 : Mid.X < XBreak * 100 && Sim->IsBroken()))
			{
				F.V = PT.TransformVectorNoScale(F.V + FVector::CrossProduct(F.W, A * FunnelH * .5)); F.W = PT.TransformVectorNoScale(F.W); F.Phase = 3;
			}
		}
		if (F.Phase < 3) { F.C->SetRelativeLocationAndRotation(F.Base, F.Q); continue; }
		if (F.C->GetAttachParent()) { F.C->SetRelativeLocationAndRotation(F.Base, F.Q); F.C->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); } else { F.C->SetWorldTransform(F.C->GetComponentTransform() * Sim->SeaDrift); F.V = Sim->SeaDrift.TransformVectorNoScale(F.V); F.W = Sim->SeaDrift.TransformVectorNoScale(F.W); }
		const FVector Mid = F.C->GetComponentLocation() + F.C->GetUpVector() * FunnelH * .5; const double Z = Sim->Height(Mid), T = N * D;
		if (Z <= 0 && !F.bSplash) { F.bSplash = true; SplashA = F.C->GetComponentLocation(); SplashB = SplashA + F.C->GetUpVector() * FunnelH; ++Splashes; }
		if (Z > 0) F.V -= Up * 981 * T; else { F.V = FMath::Lerp(-Up * 350, F.V, FMath::Exp(-.9 * T)); F.W *= FMath::Exp(-.7 * T); }
		const FQuat Q = FQuat(F.W.GetSafeNormal(), F.W.Size() * T) * F.C->GetComponentQuat(); F.C->SetWorldLocationAndRotation(Mid + F.V * T - Q.GetUpVector() * FunnelH * .5, Q); if (Z < -80) { F.Phase = 4; F.C->SetVisibility(false); }
	}
}
bool ATitanicShip::Crushed(const FVector& P) const
{
	for (const FFunnel& F : Funnels) if (F.Phase == 1 || F.Phase == 3) { const FVector B = F.C->GetComponentLocation(), T = B + F.C->GetUpVector() * FunnelH; if (F.W.Size() > .3 && F.C->GetUpVector().Dot(Sim->Up()) < .8 && FMath::PointDistToSegment(P, B, T) < FunnelR && Sim->Height(P) > -1) return true; } return false;
}
// Moving parts of the main engines; dimensions as in Tools/machines.py (metres there, centimetres here).
static constexpr double EngShaft = 160, EngCrank = 95, EngRod = 335, EngEcc = 12, EngVRod = 300;
void ATitanicShip::AddEngine(const FTransform& T, int32 P)
{
	static const double X[] = { -700, -240, 220, 700 }, XV[] = { -498, -442, -10, 460 };
	auto Add = [&](const TCHAR* N) { UStaticMeshComponent* C = AddMesh(Mesh(N), P, T, false); C->SetCullDistance(9000); return C; };
	for (int32 i = 0; i < 4; ++i) Throws.Add({ Add(TEXT("eng_crank")), Add(TEXT("eng_rod")), Add(TEXT("eng_cross")), Add(TEXT("eng_vrod")), Add(TEXT("eng_vtop")), T.GetLocation(), T.GetRotation(), X[i], XV[i], i * HALF_PI + (T.GetLocation().Y > 0 ? PI / 4 : 0) });
}
void ATitanicShip::TickEngines(float Dt)
{
	// wing shafts turn with the engines, the centre shaft with the turbine (ahead and at speed only), the dynamos until the steam or the current fails
	DynamoRpm = FMath::FInterpTo(DynamoRpm, Sim->Power > .02f ? 325. : 0., Dt, .12); const double Main = Sim->EngineRpm(), Speed[3] = { Main, Main > 50 ? Main * 2.2 : 0, DynamoRpm };
	if (!Sim->bPaused) for (int32 k = 0; k < 3; ++k) SpinAngle[k] = FMath::Fmod(SpinAngle[k] + Speed[k] / 60 * TWO_PI * Dt, TWO_PI);
	for (const FSpin& S : Spins) if (FMath::Abs(Speed[S.Kind]) > .5 && FVector::DistSquared(ViewPoint(), S.Base) < FMath::Square(5000.)) S.C->SetRelativeRotation(S.Turn * FQuat(FVector::ForwardVector, SpinAngle[S.Kind]));
	const double Rpm = Sim->EngineRpm(); if (bPosed && (FMath::Abs(Rpm) < .01 || Sim->bPaused || !Throws.Num() || FVector::DistSquared(ViewPoint(), Throws[0].Base) > FMath::Square(9000.))) return;
	CrankAngle = FMath::Fmod(CrankAngle + Rpm / 60 * TWO_PI * Dt, TWO_PI); bPosed = true;
	for (const FThrow& W : Throws)
	{
		// lower pin on a circle about the shaft, upper pin guided on the centre line
		auto Pose = [&W](UStaticMeshComponent* Low, UStaticMeshComponent* Top, double At, double R, double L, double A)
		{
			const FVector P(At, R * FMath::Sin(A), EngShaft + R * FMath::Cos(A)), Q(At, 0, P.Z + FMath::Sqrt(L * L - P.Y * P.Y));
			Low->SetRelativeLocationAndRotation(W.Base + W.Turn.RotateVector(P), W.Turn * FRotationMatrix::MakeFromZX(Q - P, FVector::ForwardVector).ToQuat()); Top->SetRelativeLocationAndRotation(W.Base + W.Turn.RotateVector(Q), W.Turn);
		};
		const double A = W.Phase + CrankAngle; Pose(W.Rod, W.Cross, W.X, EngCrank, EngRod, A); Pose(W.VRod, W.VTop, W.XV, EngEcc, EngVRod, A + 2.1);
		W.Crank->SetRelativeLocationAndRotation(W.Base + W.Turn.RotateVector(FVector(W.X, 0, EngShaft)), W.Turn * FRotationMatrix::MakeFromZX(FVector(0, FMath::Sin(A), FMath::Cos(A)), FVector::ForwardVector).ToQuat());
	}
}
FVector ATitanicShip::ViewPoint() const
{
	FVector L = FVector::ZeroVector; FRotator R; if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(L, R); return L;
}
void ATitanicShip::TickLoose(float Dt)
{
	if (!Loose.Num()) return;
	const FVector View = ViewPoint(); const FVector U = Sim->Up(); const double Rho = 1.025, G = 981;
	static const float Near = 1400, Far = 2000; static const int32 MaxBodies = 700;
	int32 Active = 0; for (const FLoose& L : Loose) Active += L.Body != nullptr;
	for (int32 n = 0; n < FMath::Min(Loose.Num(), 1500); ++n)                                          // wake and release in slices
	{
		LooseCursor = (LooseCursor + 1) % Loose.Num(); FLoose& L = Loose[LooseCursor]; if (L.PartIdx != Sim->RefPart && Sim->IsBroken()) continue;
		if (!L.Body)
		{
			if (Active >= MaxBodies || FVector::DistSquared(L.Home.GetLocation(), View) > FMath::Square(L.Mass < 3 ? .65 * Near : Near)) continue;
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(L.Mesh); C->SetWorldTransform(L.Home); C->SetCollisionProfileName(TEXT("PhysicsActor")); if (L.Mass < 3) C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); C->RegisterComponent();
			C->SetMassOverrideInKg(NAME_None, L.Mass, true); if (!Slip) { Slip = NewObject<UPhysicalMaterial>(this); Slip->Friction = .35f; Slip->StaticFriction = .4f; Slip->Restitution = .1f; Slip->bOverrideFrictionCombineMode = true; Slip->FrictionCombineMode = EFrictionCombineMode::Min; } C->SetPhysMaterialOverride(Slip); C->SetSimulatePhysics(true); C->BodyInstance.SetGravityGroupIndex(1); C->SetLinearDamping(.05f); C->SetAngularDamping(.15f); C->BodyInstance.SetUseCCD(false); C->PutAllRigidBodiesToSleep();
			if (L.bLamp && Dark(Sim->FindRoom(L.Home.GetLocation() + FVector(0, 0, 10)))) Unlit(C, true);
			L.Body = C; ++Active; FTransform Z = L.Home; Z.SetScale3D(FVector(.0001)); L.Ism->UpdateInstanceTransform(L.Index, Z, true, true, true);
		}
		else if (FVector::DistSquared(L.Body->GetComponentLocation(), View) > Far * Far)
		{
			L.Home = L.Body->GetComponentTransform(); L.Ism->UpdateInstanceTransform(L.Index, L.Home, true, true, true); L.Body->DestroyComponent(); L.Body = nullptr; --Active;
		}
	}
	const bool bDrift = Sim->IsBroken() || FMath::Abs(Sim->SeaDrift.GetRotation().W) < .99999999;
	for (FLoose& L : Loose) if (L.Body)
	{
		if (bDrift && (Sim->FindRoom(L.Body->GetComponentLocation()) < 0) && Sim->DepthAt(L.Body->GetComponentLocation()) > -.5) L.Body->SetWorldTransform(L.Body->GetComponentTransform() * Sim->SeaDrift, false, nullptr, ETeleportType::TeleportPhysics);   // flotsam stays with the sea
		const FBoxSphereBounds B = L.Body->Bounds; const FVector C = B.Origin; const double Dep = Sim->DepthAt(C) * 100, HalfH = FMath::Max(4., FMath::Abs(FVector::DotProduct(B.BoxExtent, U.GetAbs())));
		const double Tilt = FMath::Acos(FMath::Clamp(U.Z, -1., 1.));
		if (Dep > -HalfH || Tilt > .03) if (!L.Body->IsAnyRigidBodyAwake() && (Dep > -HalfH || Tilt - L.Asleep > .004)) { L.Body->WakeAllRigidBodies(); L.Asleep = Tilt; }
		if (Dep > -HalfH)
		{
			const double F = FMath::Clamp((Dep + HalfH) / (2 * HalfH), 0., 1.); const FVector Vel = L.Body->GetPhysicsLinearVelocity();
			const double Up = Rho * 1000 * L.Volume * F * G;                                        // kg cm / s^2
			L.Body->AddForce(U * Up - Vel * L.Mass * F * 1.6, NAME_None, false); L.Body->AddTorqueInRadians(-L.Body->GetPhysicsAngularVelocityInRadians() * L.Mass * F * 900, NAME_None, false);
		}
	}
}
void ATitanicShip::BuildLamps()
{
	const TArray<TSharedPtr<FJsonValue>>* A; if (Sim->Level->TryGetArrayField(TEXT("lamps"), A))
		for (const TSharedPtr<FJsonValue>& J : *A)
		{
			const TArray<TSharedPtr<FJsonValue>>& P = J->AsArray(); FLamp L; L.Pos = FVector(P[0]->AsNumber(), P[1]->AsNumber(), P[2]->AsNumber()) * 100; L.Lumen = P[3]->AsNumber(); L.Radius = P[4]->AsNumber() * 100; L.Color = FLinearColor(1, .75f, .48f);
			if (P.Num() > 5 && P[5]->AsNumber() > 0) { L.Color = FLinearColor(1, .32f, .07f); L.bFire = true; }   // furnace glow
			L.Room = Sim->FindRoom(L.Pos - FVector(0, 0, 20)); L.PartIdx = L.Pos.X / 100 >= XBreak ? 0 : 1; Lamps.Add(L);
		}
	for (int32 i = 0; i < NumLights; ++i)
	{
		UPointLightComponent* C = NewObject<UPointLightComponent>(this); C->SetupAttachment(Part[0]); C->SetMobility(EComponentMobility::Movable); C->SetIntensityUnits(ELightUnits::Lumens); C->SetIntensity(0); C->SetSourceRadius(5); C->SetSoftSourceRadius(6); C->SetVisibility(false); C->RegisterComponent(); LightPool.Add(C); SlotLamp.Add(-1);
	}
	TMap<FIntVector, TArray<int32>> Groups; for (int32 i = 0; i < Lamps.Num(); ++i) if (const FLamp& L = Lamps[i]; !L.bFire && Sim->Rooms.IsValidIndex(L.Room) && Sim->Rooms[L.Room].bOut) Groups.FindOrAdd(FIntVector(FMath::FloorToInt(L.Pos.X / 1200), FMath::RoundToInt(L.Pos.Y / 900), FMath::RoundToInt(L.Pos.Z / 300) * 2 + L.PartIdx)).Add(i);
	for (const auto& G : Groups)
	{
		FVector M = FVector::ZeroVector; for (int32 i : G.Value) M += Lamps[i].Pos / G.Value.Num(); const FLamp& L = Lamps[G.Value[0]];
		USpotLightComponent* C = NewObject<USpotLightComponent>(this); C->SetOuterConeAngle(80); C->SetInnerConeAngle(50); C->SetRelativeRotation(FRotator(-90, 0, 0)); C->SetupAttachment(Part[L.PartIdx]);      // down only: without shadows it would shine through the deck above
	 C->SetMobility(EComponentMobility::Movable); C->SetIntensityUnits(ELightUnits::Lumens); C->SetIntensity(0); C->SetCastShadows(false); C->SetSourceRadius(40); C->SetSoftSourceRadius(60); C->SetAttenuationRadius(950); C->SetLightColor(L.Color); C->SetRelativeLocation(M - FVector(0, 0, 40)); C->SetLightingChannels(true, true, false); C->SetVisibility(false); C->RegisterComponent(); FarPool.Add(C); FarLights.Add({ C, G.Value });
	}
}
bool ATitanicShip::Drowned(const FVector& P, int32 Room, int32 PartIdx) const
{
	return Sim->Rooms.IsValidIndex(Room) && Sim->Rooms[Room].Node >= 0 && Sim->Rooms[Room].Level > Sim->Height(P) + .4 && PartIdx == (Sim->IsBroken() ? Sim->RefPart : PartIdx);
}
void ATitanicShip::Cover(const FVector& L, bool bUpper, bool bThere)
{
	for (const FCover& C : Covers) if (C.bUpper == bUpper && FVector::DistSquared(C.Home.GetLocation(), L) < 400) { FTransform Z = C.Home; if (!bThere) Z.SetScale3D(FVector(.0001)); C.Ism->UpdateInstanceTransform(C.Index, Z, false, true, true); return; }
}
bool ATitanicShip::Dark(int32 Room) const { const FNight* N = Night.Find(Room); return N && (N->Hand >= 0 ? !N->Hand : Sim->Time < N->Until); }
void ATitanicShip::Unlit(UStaticMeshComponent* C, bool bOut)      // a lamp standing free has no instance data, it gets other glass
{
	if (!bOut) { C->EmptyOverrideMaterials(); return; } UMaterialInterface* Off = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Mat/MI_lamp_off.MI_lamp_off")); for (const TCHAR* N : { TEXT("lamp"), TEXT("lamp_dim") }) { const int32 I = C->GetMaterialIndex(N); if (I != INDEX_NONE && Off) C->SetMaterial(I, Off); }
}
void ATitanicShip::TickLamps(float Dt)
{
	const float P = Sim->Power; if (MPC) UKismetMaterialLibrary::SetScalarParameterValue(this, MPC, TEXT("Power"), P);
	if (MPC) UKismetMaterialLibrary::SetScalarParameterValue(this, MPC, TEXT("Time"), float(FMath::Fmod(23 * 60 + 40 + Sim->Time / 60, 720.)));   // ship's clocks, minutes on the dial
	LampClock -= Dt;
	if (LampClock <= 0)
	{
		TickGlow(); LampClock = .25; const FVector View = ViewPoint(); TArray<TPair<double, int32>> Q;
		for (int32 i = 0; i < Lamps.Num(); ++i) { const FVector D = Lamps[i].Pos - View; const bool bRow = FMath::Abs(D.Z) < 260; const double Kx = bRow && FMath::Abs(D.Y) < 260 ? .22 : 1, Ky = bRow && FMath::Abs(D.X) < 260 ? .4 : 1;   // lamps down the same passage stay lit much further away
			const double K = D.X * D.X * Kx + D.Y * D.Y * Ky + D.Z * D.Z * (bRow ? 5 : 12); if (K < 4500. * 4500) Q.Add({ K - (LampSlot.Contains(i) ? 200. * 200 : 0), i }); }
		Q.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; }); if (Q.Num() > NumLights) Q.SetNum(NumLights);
		TSet<int32> Want; for (const auto& K : Q) Want.Add(K.Value);
		TArray<int32> Free; for (int32 s = 0; s < NumLights; ++s) if (SlotLamp[s] < 0 || !Want.Contains(SlotLamp[s])) { if (SlotLamp[s] >= 0) LampSlot.Remove(SlotLamp[s]); SlotLamp[s] = -1; Free.Add(s); }
		for (const auto& K : Q) if (!LampSlot.Contains(K.Value) && Free.Num())
		{
			const int32 s = Free.Pop(); const FLamp& L = Lamps[K.Value]; UPointLightComponent* C = LightPool[s]; if (C->GetAttachParent() != Part[L.PartIdx]) C->AttachToComponent(Part[L.PartIdx], FAttachmentTransformRules::KeepRelativeTransform);
			C->SetRelativeLocation(L.Pos); C->SetAttenuationRadius(L.Radius); C->SetLightColor(L.Color); C->SetIntensity(L.bFire ? L.Lumen : L.Lumen * P); C->SetLightingChannels(true, Sim->Rooms.IsValidIndex(L.Room) && Sim->Rooms[L.Room].bOut, false); C->SetVisibility(true); SlotLamp[s] = K.Value; LampSlot.Add(K.Value, s);
		}
		for (int32 s : Free) if (LightPool[s]->IsVisible()) LightPool[s]->SetVisibility(false);
		const int32 Here = Sim->FindRoom(View); const bool bOutside = !Sim->Rooms.IsValidIndex(Here) || Sim->Rooms[Here].bOut;
		for (FFar& F : FarLights)
		{
			float Sum = 0; if (bOutside) for (int32 i : F.Lamps) if (!LampSlot.Contains(i) && !Drowned(Lamps[i].Pos, Lamps[i].Room, Lamps[i].PartIdx)) Sum += Lamps[i].Lumen * P;
			if (F.C->IsVisible() != (Sum > 1)) F.C->SetVisibility(Sum > 1); if (Sum > 1) { F.C->SetIntensity(Sum * .4f); F.C->SetLightColor(FMath::Lerp(Lamps[F.Lamps[0]].Color * FLinearColor(1, .55f, .3f), Lamps[F.Lamps[0]].Color, FMath::Clamp(P, 0.f, 1.f))); }
		}
		LastPower = -1; for (auto& K : Night) if (const bool bOut = Dark(K.Key); bOut != K.Value.bOut) { K.Value.bOut = bOut; for (const FFixture& F : Fixtures) if (F.Room == K.Key) F.Ism->SetCustomDataValue(F.Index, 0, bOut ? 1 : 0, true); for (const FLoose& L : Loose) if (L.bLamp && L.Body && Sim->FindRoom(L.Body->GetComponentLocation()) == K.Key) Unlit(L.Body, bOut); }
		for (FFire& F : Fires) if (const bool bOut = Drowned(F.Home.GetLocation() + FVector(0, 0, 150), F.Room, F.PartIdx); bOut != F.bOut)      // water over the grates puts the fires out
		{
			F.bOut = bOut; FTransform Z = F.Home; if (bOut) Z.SetScale3D(FVector(.0001)); F.Ism->UpdateInstanceTransform(F.Index, Z, false, true, true);
		}
	}
	for (int32 s = 0; s < NumLights; ++s) if (SlotLamp[s] >= 0 && Lamps[SlotLamp[s]].bFire)
	{
		const FLamp& L = Lamps[SlotLamp[s]]; const float T = float(Sim->Time) * 3 + SlotLamp[s] * 7.3f; LightPool[s]->SetIntensity(Drowned(L.Pos, L.Room, L.PartIdx) ? 0 : L.Lumen * (1 + .14f * FMath::PerlinNoise1D(T) + .08f * FMath::PerlinNoise1D(T * 3.1f)));
	}
	if (FMath::Abs(P - LastPower) > .01f)
	{
		for (int32 s = 0; s < NumLights; ++s) if (SlotLamp[s] >= 0 && !Lamps[SlotLamp[s]].bFire)
		{
			const FLamp& L = Lamps[SlotLamp[s]];
			LightPool[s]->SetIntensity(Drowned(L.Pos, L.Room, L.PartIdx) ? 0 : L.Lumen * P * (Dark(L.Room) ? .006f : 1)); LightPool[s]->SetLightColor(Dark(L.Room) ? FLinearColor(.55f, .68f, 1) : FMath::Lerp(L.Color * FLinearColor(1, .55f, .3f), L.Color, FMath::Clamp(P, 0.f, 1.f)));   // in the dark the eye finds just enough to go by
		}
		LastPower = P;
	}
}
void ATitanicShip::TickWater(float Dt)
{
	const FVector U = Sim->Up(), View = ViewPoint(); TArray<FVector> Vt, Nm; TArray<int32> Tr; TArray<FVector2D> Uv; const FQuat Inv = Sim->SeaFrame().Inverse();
	for (const FShipRoom& R : Sim->Rooms)
	{
		if (R.bOut || R.Node < -1 || (R.Level < -1e8 && R.End[0] < -1e8 && R.End[1] < -1e8) || (R.Node == -1 && (R.Deck == TEXT("A") || R.Deck == TEXT("BOAT")))) continue;
		if (Sim->IsBroken() && ((R.X0 + R.X1) / 2 >= XBreak ? 0 : 1) != Sim->RefPart) continue;
		const double Xm = (R.X0 + R.X1) / 2; const FVector C(Xm * 100, 0, (R.Z0 + 1) * 100); if (FMath::Abs(C.X - View.X) > 7000 + (R.X1 - R.X0) * 50 || FMath::Abs(C.Z - View.Z) > 1800) continue;
		const int32 Seg = FMath::CeilToInt32((R.X1 - R.X0) / 4); for (int32 q = 0; q < Seg; ++q)               // short lengths follow the sheer of the deck
		{
		const double XA = FMath::Lerp(R.X0, R.X1, double(q) / Seg), XB = FMath::Lerp(R.X0, R.X1, double(q + 1) / Seg), S0 = Sim->Sheer(XA) - Sim->Sheer(Xm), S1 = Sim->Sheer(XB) - Sim->Sheer(Xm), Zt = R.Z0 + R.Height + .28;
		const double Y0 = R.bHullP ? -14.2 : R.Y0, Y1 = R.bHullS ? 14.2 : R.Y1;
		const FVector K[8] = { {XA,Y0,R.Z0 + S0},{XB,Y0,R.Z0 + S1},{XB,Y1,R.Z0 + S1},{XA,Y1,R.Z0 + S0},{XA,Y0,Zt + S0},{XB,Y0,Zt + S1},{XB,Y1,Zt + S1},{XA,Y1,Zt + S0} };
		double H[8]; int32 Below = 0; for (int32 i = 0; i < 8; ++i) { const double Z = Sim->Height(K[i] * 100); H[i] = Z - R.LevelAt(K[i].X, Z - K[i].Z + K[i % 4].Z); Below += H[i] < 0; } if (Below == 0 || Below == 8) continue;
		static const int32 E[12][2] = { {0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},{0,4},{1,5},{2,6},{3,7} }; TArray<FVector, TInlineAllocator<8>> P;
		for (auto& e : E) if ((H[e[0]] < 0) != (H[e[1]] < 0)) P.Add(FMath::Lerp(K[e[0]], K[e[1]], H[e[0]] / (H[e[0]] - H[e[1]])) * 100);
		if (P.Num() < 3) continue;
		FVector M = FVector::ZeroVector; for (const FVector& p : P) M += p; M /= P.Num(); const FVector Ax = Sim->SeaFrame().GetAxisX(), Ay = Sim->SeaFrame().GetAxisY();
		P.Sort([&](const FVector& a, const FVector& b) { return FMath::Atan2((a - M) | Ay, (a - M) | Ax) < FMath::Atan2((b - M) | Ay, (b - M) | Ax); });
		const int32 B = Vt.Num(); for (const FVector& p : P) { Vt.Add(p); Nm.Add(U); const FVector S = Inv.RotateVector(p); Uv.Add(FVector2D(S.X, S.Y) / 100); }
		for (int32 i = 1; i + 1 < P.Num(); ++i) { Tr.Add(B); Tr.Add(B + i + 1); Tr.Add(B + i); }
		}
	}
	if (Vt.Num() == 0) { if (Water->GetNumSections()) Water->ClearAllMeshSections(); return; }
	Water->CreateMeshSection(0, Vt, Tr, Nm, Uv, TArray<FColor>(), TArray<FProcMeshTangent>(), false);
	if (!Water->GetMaterial(0)) Water->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Mat/MI_room_water.MI_room_water")));
}
void ATitanicShip::BuildBoats()
{
	const TArray<TSharedPtr<FJsonValue>>* A; if (!Sim->Level->TryGetArrayField(TEXT("boats"), A)) return;
	for (const TSharedPtr<FJsonValue>& J : *A)
	{
		const TSharedPtr<FJsonObject> O = J->AsObject(); FBoat B; B.No = O->GetIntegerField(TEXT("no")); B.P = FVector(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), O->GetNumberField(TEXT("z"))) * 100; B.Side = O->GetNumberField(TEXT("side")); B.T = O->GetNumberField(TEXT("t")) * 60; B.PartIdx = B.P.X / 100 >= XBreak ? 0 : 1;
		const FString Kind = O->GetStringField(TEXT("mesh")); const bool bCutter = Kind == TEXT("cutter"); const FQuat Out(FVector::UpVector, B.Side > 0 ? 0 : PI);
		auto Free = [&](const FString& N, bool bHit) { UStaticMeshComponent* C = AddMesh(Mesh(N), B.PartIdx, FTransform(B.P), bHit); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); return C; };
		B.C = Free(Kind, true);
		for (int32 i = 0; i < 2; ++i)
		{
			const TArray<TSharedPtr<FJsonValue>>& D = O->GetArrayField(TEXT("dv"))[i]->AsArray(); B.Foot[i] = FVector(D[0]->AsNumber() * 100, B.Side * 1220, D[1]->AsNumber() * 100);
			B.Arm[i] = AddMesh(Mesh(TEXT("davit_arm")), B.PartIdx, FTransform(Out, B.Foot[i]), false); B.Fall[i] = Free(TEXT("fall"), false); B.Block[i] = Free(TEXT("fall_block"), false);
		}
		for (int32 i = 0; i < (bCutter ? 2 : 4); ++i) { UStaticMeshComponent* C = AddMesh(Mesh(FString::Printf(TEXT("crowd_%s%d"), *Kind, i)), B.PartIdx, FTransform::Identity, false); C->AttachToComponent(B.C, FAttachmentTransformRules::KeepRelativeTransform); C->SetRelativeTransform(FTransform::Identity); C->SetVisibility(false); C->SetCustomPrimitiveDataVector4(0, FVector4(0, 0, 1e6, 0)); C->SetCustomPrimitiveDataVector4(4, FVector4(0, 0, 0, 0)); B.Crowd.Add(C); }
		for (int32 i = 0; i < 6; ++i)
		{
			const double X = (i / 2 - 1) * 175 - 40, S = i % 2 ? 1 : -1; const FVector L(X, S * (bCutter ? 100 : 130), 130); UStaticMeshComponent* C = AddMesh(Mesh(TEXT("oar")), B.PartIdx, FTransform::Identity, false);
			C->AttachToComponent(B.C, FAttachmentTransformRules::KeepRelativeTransform); C->SetRelativeTransform(FTransform(FQuat(FVector::UpVector, S > 0 ? 0 : PI), L)); C->SetVisibility(false); B.Oars.Add(C); B.Lock.Add(L);
		}
		Boats.Add(B);
	}
}
bool ATitanicShip::Watched(const FVector& P, double Near) const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return false;
	const FVector D = P - PC->PlayerCameraManager->GetCameraLocation(); return D.SizeSquared() < Near * Near && FVector::DotProduct(D.GetSafeNormal(), PC->PlayerCameraManager->GetCameraRotation().Vector()) > .35;
}
void ATitanicShip::TickBoats()
{
	// T is the moment the boat touches the water: swung out for a minute, lowered for four, then rowed clear.
	const FQuat Sea = Sim->SeaFrame(); const FVector U = Sim->Up();
	for (FBoat& B : Boats)
	{
		const double T = Sim->Time - B.T; const double Swing = FMath::SmoothStep(0., 1., (T + 300) / 60), Low = FMath::Clamp((T + 240) / 240, 0., 1.), Away = FMath::Max(0., T - 20);
		const FTransform Pt = Sim->PartTransform(B.PartIdx); FVector P = Pt.TransformPosition(B.P + FVector(0, B.Side * 290 * Swing, 70 * FMath::Sin(Swing * UE_PI))); FQuat R = Pt.GetRotation();
		if (Low > 0) { const double H = Sim->Height(P) * 100 + 45; P -= U * H * Low; R = FQuat::Slerp(R, Sea, Low); }
		// davit arms lean out on their quadrants, the tackles reach from the arm heads down to the boat
		const double Lean = Swing * FMath::DegreesToRadians(43.5); const FQuat Out(FVector::UpVector, B.Side > 0 ? 0 : PI), Turn = Out * FQuat(FVector::ForwardVector, -Lean);
		for (int32 i = 0; i < 2; ++i)
		{
			const FVector Pivot = B.Foot[i] + FVector(0, B.Side * (-35 + 55 * Lean), 55), Head = Pt.TransformPosition(Pivot + Turn.RotateVector(FVector(0, 60, 382))); B.Arm[i]->SetRelativeLocationAndRotation(Pivot, Turn);
			FVector Ring = P + R.RotateVector(FVector(B.Foot[i].X - B.P.X, 0, 165)); if (Away > 0) Ring = Head - U * B.Hang; else B.Hang = FVector::Dist(Head, Ring);
			const FVector D = Head - Ring; const FQuat Q = FRotationMatrix::MakeFromZX(D, Pt.GetRotation().GetForwardVector()).ToQuat(); const double Len = FMath::Max(D.Size(), 1.);
			B.Fall[i]->SetWorldTransform(FTransform(Q, Head, FVector(1, 1, Len / 100))); B.Block[i]->SetWorldLocationAndRotation(Ring + D / Len * 36, Q);
		}
		if (Away > 0)
		{
			const double D = FMath::Min(Away * .55, 380.) * 100, Yaw = B.Side * FMath::Min(1.2, Away / 60); P += Sea.RotateVector(FVector(D * .25 * FMath::Sin(B.No * 1.7), B.Side * D, 0)); R = Sea * FQuat(FVector::UpVector, Yaw);
			const double S = Sim->Time * TWO_PI / 3.2 + B.No, Row = D < 38000 ? 1 : 0;
			for (int32 k = 0; k < B.Oars.Num(); ++k) { const double Sd = B.Lock[k].Y > 0 ? 1 : -1; B.Oars[k]->SetRelativeRotation(FQuat(FVector::UpVector, (Sd > 0 ? 0 : PI) + Sd * .5 * Row * FMath::Sin(S)) * FQuat(FVector::ForwardVector, Row * (.05 + .10 * FMath::Cos(S)))); }
		}
		B.C->SetWorldLocationAndRotation(P, R);
		// cover off a quarter of an hour before, people climb in while nobody looks, oars out once clear
		if (!B.bOpen && T > -900 && (T > -330 || !Watched(P, 6000))) { B.bOpen = true; if (B.C->GetStaticMesh() == Mesh(TEXT("boat"))) B.C->SetStaticMesh(Mesh(TEXT("boat_open"))); else B.C->SetStaticMesh(Mesh(TEXT("cutter_open"))); }
		const int32 Due = FMath::Clamp(FMath::FloorToInt((T + 540) / 300 * B.Crowd.Num()) + 1, 0, B.Crowd.Num()); if (B.Aboard < Due && (T > -240 || !Watched(P, 2500))) { B.Crowd[B.Aboard]->SetVisibility(true); ++B.Aboard; }
		if (B.Oars.Num() && B.Oars[0]->IsVisible() != (Away > 0)) for (UStaticMeshComponent* C : B.Oars) C->SetVisibility(Away > 0);
	}
}
int32 ATitanicShip::BoatAt(const FVector& P, double& Side, double& Left) const
{
	for (const FBoat& B : Boats) { Left = B.T - 240 - Sim->Time; Side = B.Side; if (Left > 0 && Left < 1500 && FVector::Dist2D(P, B.P) < 560 && FMath::Abs(P.Z - B.P.Z) < 300 && !Sim->IsBroken()) return B.No; } return 0;
}
bool ATitanicShip::NextBoat(int32 W, FVector& P, int32& No, double& Left) const
{
	double Best = 1e9; for (const FBoat& B : Boats) { const double L = B.T - 240 - Sim->Time; if (L > 0 && L < Best && (W == 0 || W * B.Side > 0)) { Best = L; P = B.P; No = B.No; Left = L; } } return Best < 1e9;
}
void ATitanicShip::SyncParts() { for (int32 i = 0; i < 2; ++i) Part[i]->SetRelativeTransform(Sim->PartTransform(i)); }
void ATitanicShip::ApplyGravity()
{
	if (FPhysScene* S = GetWorld()->GetPhysicsScene()) if (Chaos::FPhysicsSolver* Sv = S->GetSolver())
		Sv->EnqueueCommandImmediate([Sv, G = Chaos::FVec3(-Sim->Up() * 981)]() { Sv->GetEvolution()->GetGravityForces().SetAcceleration(G, 1); });   // group 1 = loose objects; group 0 stays with UWorld
}
void ATitanicShip::Tick(float Dt)
{
	Super::Tick(Dt); if (!Sim || !Sim->bReady) return;
	ApplyGravity(); TickDoors(Dt); TickLoose(Dt); TickLamps(Dt); TickBoats(); TickEngines(Dt); WaterClock -= Dt; if (WaterClock <= 0) { WaterClock = .05; TickWater(Dt); }
	if (Aerial && Aerial->IsVisible() == (Sim->IsBroken() || FunnelsDown > 0)) Aerial->SetVisibility(!Aerial->IsVisible());      // the wires between the masts part with the hull
	if (Sim->IsBroken()) SyncParts(); TickFunnels(); if (Torn.Num() && Torn[0]->IsVisible() != Sim->IsBroken()) for (UStaticMeshComponent* C : Torn) C->SetVisibility(Sim->IsBroken());
}

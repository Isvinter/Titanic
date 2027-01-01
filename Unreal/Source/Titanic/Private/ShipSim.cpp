#include "ShipSim.h"
#include "IcebergCollision.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include <sstream>
DEFINE_LOG_CATEGORY(LogTitanic);

static FVector V(const tsim::Vec3& a) { return FVector(a.x, a.y, a.z); }
FString UShipSim::DataDir()
{
	const FString Dev = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../Data"));
	return FPaths::DirectoryExists(Dev) ? Dev : FPaths::ProjectContentDir() / TEXT("Data");
}
void UShipSim::Initialize(FSubsystemCollectionBase& C)
{
	Super::Initialize(C);
	FString Hull, Ship, Json; std::string Err;
	const FString D = DataDir();
	if (!FFileHelper::LoadFileToString(Hull, *(D / TEXT("hull.txt"))) || !FFileHelper::LoadFileToString(Ship, *(D / TEXT("ship.txt"))) || !FFileHelper::LoadFileToString(Json, *(D / TEXT("level.json"))))
	{ UE_LOG(LogTitanic, Error, TEXT("TITANIC data missing in %s"), *D); return; }
	std::istringstream H(TCHAR_TO_UTF8(*Hull)), S(TCHAR_TO_UTF8(*Ship));
	if (!Sim.loadHull(H) || !Sim.loadShip(S, &Err)) { UE_LOG(LogTitanic, Error, TEXT("TITANIC ship data: %s"), UTF8_TO_TCHAR(Err.c_str())); return; }
	Sim.initialise();
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Level) || !Level) { UE_LOG(LogTitanic, Error, TEXT("TITANIC level.json unreadable")); return; }
	for (const TSharedPtr<FJsonValue>& J : Level->GetArrayField(TEXT("rooms")))
	{
		const TSharedPtr<FJsonObject> O = J->AsObject(); FShipRoom R;
		R.Id = O->GetIntegerField(TEXT("id")); R.Deck = *O->GetStringField(TEXT("deck")); R.Type = *O->GetStringField(TEXT("type"));
		FString N; if (O->TryGetStringField(TEXT("node"), N)) R.Node = N == TEXT("SEA") ? -1 : Sim.nodeIndex(TCHAR_TO_UTF8(*N));
		R.X0 = O->GetNumberField(TEXT("x0")); R.X1 = O->GetNumberField(TEXT("x1")); R.Y0 = O->GetNumberField(TEXT("y0")); R.Y1 = O->GetNumberField(TEXT("y1")); R.Z0 = O->GetNumberField(TEXT("z")); R.Height = O->GetNumberField(TEXT("h"));
		R.bHullP = O->GetBoolField(TEXT("hullP")); R.bHullS = O->GetBoolField(TEXT("hullS")); R.bOut = O->GetBoolField(TEXT("out")); R.bOpen = O->GetBoolField(TEXT("open"));
		const int32 I = Rooms.Add(R);
		for (int32 X = FMath::FloorToInt32(R.X0 / 8); X <= FMath::FloorToInt32(R.X1 / 8); ++X)
			for (int32 Z = FMath::FloorToInt32((R.Z0 - 1.5) / 4); Z <= FMath::FloorToInt32((R.Z0 + R.Height + 1.5) / 4); ++Z) Cells.FindOrAdd(FIntVector(X, 0, Z)).Add(I);
	}
	for (const TSharedPtr<FJsonValue>& J : Level->GetArrayField(TEXT("doors")))
	{
		const TSharedPtr<FJsonObject> O = J->AsObject(); FShipDoor X; FString B;
		X.Id = O->GetIntegerField(TEXT("id")); X.A = O->GetIntegerField(TEXT("a")); X.B = O->GetIntegerField(TEXT("b")); X.Pos = FVector(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), O->GetNumberField(TEXT("z"))) * 100;
		X.bAxisX = O->GetStringField(TEXT("axis")) == TEXT("x"); X.W = O->GetNumberField(TEXT("w")); X.H = O->GetNumberField(TEXT("h")); X.Class = *O->GetStringField(TEXT("cls")); X.Deck = *O->GetStringField(TEXT("deck")); if (O->TryGetStringField(TEXT("bulkhead"), B)) X.Bulkhead = *B; O->TryGetNumberField(TEXT("face"), X.Face); O->TryGetNumberField(TEXT("slide"), X.Slide);
		const int32 I = Doors.Add(X); Rooms[X.A].Doors.Add(I); Rooms[X.B].Doors.Add(I);
	}
	for (const TSharedPtr<FJsonValue>& J : Level->GetArrayField(TEXT("ladders")))
	{
		const TSharedPtr<FJsonObject> O = J->AsObject(); Ladders.Add({ FVector(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), O->GetNumberField(TEXT("z0"))) * 100, O->GetNumberField(TEXT("z0")) * 100, O->GetNumberField(TEXT("z1")) * 100, FVector2D(O->GetNumberField(TEXT("fx")), O->GetNumberField(TEXT("fy"))) * 100, FVector2D(O->GetNumberField(TEXT("ex")), O->GetNumberField(TEXT("ey"))) * 100 }); O->TryGetNumberField(TEXT("rk"), Ladders.Last().Rake);
	}
	Fresh = Sim; BuildFlow();
	bReady = true; UpdateFrame(); UpdateRooms();
	UE_LOG(LogTitanic, Display, TEXT("TITANIC sim ready: %d rooms, %d doors, %d nodes"), Rooms.Num(), Doors.Num(), int32(Sim.nodes.size()));
}
void UShipSim::Restart()
{
	Sim = Fresh; Time = -60; TimeScale = 1; RefPart = 0; bPicked = false; bHit = true; bHeadOn = false; Lead = HelmLead; FlowDebt = 0; for (const FBulkLink& B : BulkLinks) Sim.links[B.Link].width = B.Width; Flow.build(Sim); UpdateFrame(); LastSea = FTransform(SeaQuat, SeaPoint); UpdateRooms();
}
void UShipSim::AdvanceTo(double T)
{
	const double Clock = FPlatformTime::Seconds(), From = Sim.time;
	while (Sim.time < T && !Sim.gone()) { const double T0 = Sim.time; Sim.step(); UpdateFlow(Sim.time - T0); }
	if (Sim.time - From > 60)
	{
		double Worst = 0; int32 Wet = 0, At = 0; for (int32 i = 0; i < Rooms.Num(); ++i) if (Flow.rooms[i].node >= 0 && Flow.rooms[i].volume > .5 && Flow.rooms[i].volume < Flow.rooms[i].cap * .99) { ++Wet; const double D = FMath::Abs(Flow.rooms[i].level - Sim.nodes[Flow.rooms[i].node].level); if (D > Worst) { Worst = D; At = i; } }
		UE_LOG(LogTitanic, Display, TEXT("TITANIC advanced to %.1f min in %.2f s: %d wet rooms, largest level difference %.2f m in %s %s"), T / 60, FPlatformTime::Seconds() - Clock, Wet, Worst, *Rooms[At].Deck.ToString(), *Rooms[At].Type.ToString());
	}
	Time = T; UpdateFrame(); LastSea = FTransform(SeaQuat, SeaPoint); SeaDrift = FTransform::Identity; UpdateRooms(); UpdatePower(0);
}
void UShipSim::Tick(float Dt)
{
	if (!bReady) return;
	if (!bPaused)
	{
		Time += Dt * TimeScale;
		for (int32 i = 0; i < 400 && Time > Sim.time + .0 && Time > 0 && !Sim.gone(); ++i) Sim.step();
		if (Time > 0) UpdateFlow(Dt * TimeScale);
	}
	if (IsBroken() && !bPicked) { FVector P(0); FRotator R; if (APlayerController* C = GetWorld()->GetFirstPlayerController()) C->GetPlayerViewPoint(P, R); PickPart(P); }
	UpdateFrame(); const FTransform Now(SeaQuat, SeaPoint); SeaDrift = LastSea.Inverse() * Now; LastSea = Now; UpdateRooms(); UpdatePower(Dt);
}
void UShipSim::Strike(double InLead, double Turn)
{
	// Link widths in ship.txt are the calibrated historical damage; other encounters scale them with the leak areas of the contact model.
	static const char* Names[] = { "FP", "H1", "H2", "H3", "BR6", "BR5", "BR4", "BR3" }; static const double Ft[] = { 46, 91, 142, 193, 247, 304, 361, 418 };
	std::vector<double> Bounds{ 130.7 }; for (double F : Ft) Bounds.push_back((425 - F) * .3048);
	tsim::CollisionSetup C; const tsim::CollisionResult R0 = tsim::collide(Sim.hull, C, Bounds); Lead = InLead; C.distance += (InLead - HelmLead) * C.speed; C.turnDir = Turn; if (Turn == 0) C.offset = 0;
	const tsim::CollisionResult R = tsim::collide(Sim.hull, C, Bounds); bHit = R.hit || R.headOn; bHeadOn = R.headOn; StrikeSeconds = FMath::Clamp(R.duration, .5, 9.); FString Log;
	for (int32 i = 0; i < 8; ++i)
	{
		const std::string N = std::string("breach_") + Names[i]; int32 L = -1; for (int32 l = 0; l < int32(Sim.links.size()); ++l) if (Sim.links[l].name == N) L = l;
		if (L < 0 && R.area[i] > 0) { const int32 Node = Sim.nodeIndex(std::string(Names[i]) + "_L"); if (Node < 0) continue; tsim::Link K; K.name = N; K.a = -1; K.b = Node; K.pos = { (Bounds[i] + Bounds[i + 1]) / 2, i < 2 ? 3. : 11., 2.7432 }; K.height = .3; K.cd = .485; K.width = 0; Sim.links.push_back(K); L = Sim.links.size() - 1; }
		if (L < 0) continue; const double Base = BaseWidth.FindOrAdd(L, Sim.links[L].width), PerArea = 1.3 / .3; double W = R.headOn ? R.area[i] : R.area[i] * PerArea;
		if (R0.area[i] > 0) W = Base * R.area[i] / R0.area[i]; else if (i == 0) W = FMath::Max(W, Base * R.area[1] / R0.area[1]); else if (i == 5 || i == 6) W = FMath::Max(W, Base * R.area[4] / R0.area[4]);   // sprung rivets next to the main damage
		Sim.links[L].width = W; if (R.headOn) Sim.links[L].height = 1; Log += FString::Printf(TEXT(" %s %.2f"), UTF8_TO_TCHAR(Names[i]), W * Sim.links[L].height);
	}
	UE_LOG(LogTitanic, Display, TEXT("TITANIC helm %.1f s ahead, turn %.0f: %s, leaks m2%s"), InLead, Turn, bHeadOn ? TEXT("head-on") : bHit ? TEXT("hit") : TEXT("missed"), *Log); Flow.build(Sim);
}
double UShipSim::Shock() const
{
	double S = Time < 20 ? .035 : 0; if (bHit && Time >= 0 && Time < StrikeSeconds + 1) S = FMath::Max(S, (bHeadOn ? 1. : .4) * FMath::Min(1., (StrikeSeconds + 1 - Time) / 1.5) * FMath::Min(1., Time / .4 + .2));
	if (Sim.breakTime > 0) { const double T = Time - Sim.breakTime; if (T > -4 && T < 25) S = FMath::Max(S, FMath::Min(1., (T + 4) / 4) * FMath::Exp(-FMath::Max(0., T) / 9)); } return S;
}
void UShipSim::BuildFlow()
{
	static const TSet<FName> Shaft = { "grand_stair", "aft_grand_stair", "hall2", "hall3", "hall_baths", "spiral_hall" }; static const TSet<FName> Closed = { "casing", "roof", "hatch" };
	Flow.rooms.clear(); Flow.doors.clear(); TSet<int32> Inlets;
	for (const TSharedPtr<FJsonValue>& J : Level->GetArrayField(TEXT("stairs"))) { Inlets.Add(J->AsObject()->GetIntegerField(TEXT("a"))); Inlets.Add(J->AsObject()->GetIntegerField(TEXT("b"))); }
	for (const FShipRoom& R : Rooms) { tsim::FlowRoom F{ R.X0, R.X1, R.Y0, R.Y1, R.Z0 - Sheer((R.X0 + R.X1) / 2), FMath::Max(R.Height, 2.2) }; F.node = Closed.Contains(R.Type) ? -1 : FMath::Max(-1, R.Node); F.inlet = Shaft.Contains(R.Type) || Inlets.Contains(R.Id); Flow.rooms.push_back(F); }
	for (const FShipDoor& D : Doors) Flow.doors.push_back({ D.A, D.B, { D.Pos.X / 100, D.Pos.Y / 100, D.Pos.Z / 100 }, D.W, D.H, D.bOpen });
	const TArray<TSharedPtr<FJsonValue>>* A; if (Level->TryGetArrayField(TEXT("openings"), A)) for (const TSharedPtr<FJsonValue>& J : *A)
		{ const TSharedPtr<FJsonObject> O = J->AsObject(); Flow.doors.push_back({ O->GetIntegerField(TEXT("a")), O->GetIntegerField(TEXT("b")), { O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), O->GetNumberField(TEXT("z")) }, O->GetNumberField(TEXT("w")), 2.2, true }); }
	Flow.build(Sim);
}
void UShipSim::UpdateFlow(double Dt)
{
	if (BulkLinks.Num() == 0)                                  // first call after the doors got their opening state: tie bulkhead doors to the links between compartments
		for (int32 l = 0; l < int32(Sim.links.size()); ++l)
		{
			FBulkLink B{ l, Sim.links[l].width, 0 }; const FString N(UTF8_TO_TCHAR(Sim.links[l].name.c_str()));
			for (int32 i = 0; i < Doors.Num(); ++i) if (!Doors[i].Bulkhead.IsNone() && N == Doors[i].Deck.ToString() + TEXT("_") + Doors[i].Bulkhead.ToString()) { B.Doors.Add(i); B.OpenAtStart += Doors[i].bOpen; }
			if (B.OpenAtStart) BulkLinks.Add(B);
		}
	for (const FBulkLink& B : BulkLinks) { int32 Now = 0; for (int32 i : B.Doors) Now += Doors[i].bOpen; Sim.links[B.Link].width = B.Width * FMath::Max(.015, double(Now) / B.OpenAtStart); }
	for (int32 i = 0; i < Doors.Num(); ++i) Flow.doors[i].open = Doors[i].bOpen;
	FlowDebt += Dt; if (FlowDebt > 20) { Flow.settle(Sim); FlowDebt = 0; }
	while (FlowDebt >= .2) { const double D = FMath::Min(1., FlowDebt); Flow.step(Sim, D); FlowDebt -= D; }
}
double UShipSim::EngineRpm() const
{
	// Full ahead, stopped by the bridge's order, a short spell astern, half ahead for some minutes, then stopped for good. The exact orders are disputed.
	if (!bHit) return 75; static const double K[][2] = { { -22, 75 }, { -6, 20 }, { 2, 0 }, { 12, -35 }, { 38, -35 }, { 52, 0 }, { 150, 0 }, { 170, 32 }, { 560, 32 }, { 585, 0 } }; constexpr int32 N = UE_ARRAY_COUNT(K); if (Time <= K[0][0]) return K[0][1];
	for (int32 i = 1; i < N; ++i) if (Time < K[i][0]) return FMath::Lerp(K[i - 1][1], K[i][1], (Time - K[i - 1][0]) / (K[i][0] - K[i - 1][0])); return 0;
}
double UShipSim::DoorHead(int32 I) const
{
	const FShipDoor& D = Doors[I]; const double Sill = Height(D.Pos); auto L = [&](int32 R) { return FMath::Max(Sill, Rooms[R].Node == -1 ? 0. : Rooms[R].Level); }; return FMath::Abs(L(D.A) - L(D.B));
}
void UShipSim::UpdateFrame()
{
	const tsim::Body& B = Body(RefPart);
	const FVector U = V(B.up()), F = V(B.fwd()), S = V(B.stb());
	UpDir = U.GetSafeNormal(); SeaPoint = (V(B.G) - U * B.pose.heave) * 100;
	SeaQuat = FQuat(FMatrix(F, S, U, FVector::ZeroVector)); SeaQuat.Normalize();
	if (LastRef != RefPart) { LastRef = RefPart; LastSea = FTransform(SeaQuat, SeaPoint); }
}
FTransform UShipSim::PartTransform(int32 Part) const
{
	if (!IsBroken() || Part == RefPart) return FTransform::Identity;
	auto ToSea = [](const tsim::Body& B) {                    // ship cm -> sea cm
		const FMatrix M(V(B.fwd()), V(B.stb()), V(B.up()), FVector::ZeroVector); const FQuat Q = FQuat(M).Inverse();
		const FVector G = V(B.G) * 100; return FTransform(Q, FVector(G.X, 0, B.pose.heave * 100) - Q.RotateVector(G)); };
	return ToSea(Body(Part)) * ToSea(Body(RefPart)).Inverse();
}
int32 UShipSim::FindRoom(const FVector& P, int32 Hint) const
{
	const double X = P.X / 100, Y = P.Y / 100, Z = P.Z / 100;
	auto In = [&](const FShipRoom& R, double Pad) {
		if (X < R.X0 - Pad || X > R.X1 + Pad) return false;
		if (!(R.bHullP || Y >= R.Y0 - Pad) || !(R.bHullS || Y <= R.Y1 + Pad)) return false;
		const double F = R.Z0 + Sheer(X) - Sheer((R.X0 + R.X1) / 2); return Z >= F - .3 && Z <= F + FMath::Max(R.Height, 2.2) + .3; };
	if (Rooms.IsValidIndex(Hint) && In(Rooms[Hint], -.01)) return Hint;
	if (FMath::Abs(Y) > 15) return -1;
	if (const TArray<int32>* C = Cells.Find(FIntVector(FMath::FloorToInt32(X / 8), 0, FMath::FloorToInt32(Z / 4))))
	{
		int32 Best = -1;
		for (int32 I : *C) if (In(Rooms[I], 0) && (Best < 0 || Rooms[I].Z0 > Rooms[Best].Z0)) Best = I;
		return Best;
	}
	return -1;
}
double UShipSim::WaterLevelAt(const FVector& P, int32* OutRoom) const
{
	const int32 I = FindRoom(P); if (OutRoom) *OutRoom = I;
	return I < 0 || Rooms[I].Node == -1 ? 0 : Rooms[I].Node < -1 ? -1e9 : Rooms[I].LevelAt(P.X / 100, Height(P) - P.Z / 100 + Rooms[I].Z0 + Sheer(P.X / 100) - Sheer((Rooms[I].X0 + Rooms[I].X1) / 2));
}
double FShipRoom::LevelAt(double X, double Floor) const
{
	double L = Level; const double Run = FMath::Min(8., (X1 - X0) * .8);
	for (int32 e = 0; e < 2; ++e) if (End[e] > -1e8) { const double D = FMath::Abs(X - (e ? X1 : X0)); if (D < Run) { const double T = D / Run, B = FMath::Max(Level, Floor - .02); L = FMath::Max(e ? L : -1e9, End[e] + (B - End[e]) * T * (2 - T)); } }
	return L;
}
void UShipSim::UpdateRooms()
{
	for (int32 i = 0; i < Rooms.Num(); ++i)
	{
		FShipRoom& R = Rooms[i]; if (R.Node == -1) { R.Level = 0; continue; } if (R.Node < 0) continue;
		const tsim::Node& N = Sim.nodes[R.Node]; const tsim::FlowRoom& F = Flow.rooms[i];
		R.Level = F.node < 0 || N.fill() > .995 ? (N.volume > .5 ? N.level : -1e9) : F.volume > F.area * .004 ? F.level : -1e9;
	}
	for (size_t k = Doors.Num(); k < Flow.doors.size(); ++k)       // permanent openings across the ship: surface at the passage, falling over the sill when the far side is lower
	{
		const tsim::FlowDoor& D = Flow.doors[k]; FShipRoom &A = Rooms[D.a], &B = Rooms[D.b]; if (FMath::Min(FMath::Abs(D.pos.x - A.X0), FMath::Abs(D.pos.x - A.X1)) > .2 || FMath::Min(FMath::Abs(D.pos.x - B.X0), FMath::Abs(D.pos.x - B.X1)) > .2) continue;
		const int32 Ea = FMath::Abs(D.pos.x - A.X0) < .2 ? 0 : 1; double& Pa = A.End[Ea]; double& Pb = B.End[1 - Ea]; Pa = Pb = -1e9; if (A.Node < 0 || B.Node < 0) continue;
		const double Sill = Height(FVector(D.pos.x, D.pos.y, D.pos.z) * 100), Hi = FMath::Max(A.Level, B.Level), Lo = FMath::Max(Sill, FMath::Min(A.Level, B.Level)); if (Hi < Sill + .01 || Hi - Lo < .01) continue;
		Pa = Pb = FMath::Max(Sill + (Hi - Sill) * 2 / 3, (Hi + Lo) / 2);
	}
}
void UShipSim::UpdatePower(float Dt)
{
	// Lights burned until about two minutes before the end, then a flicker, a flash and darkness (Lightoller, Joughin, Beesley).
	const double End = Sim.breakTime > 0 ? Sim.breakTime + 5 : 1e9; const double T = Time - End;
	double Base = 1;
	if (Time > 9000) Base = FMath::GetMappedRangeValueClamped(FVector2D(9000, 9300), FVector2D(1, .55), Time);   // reddish glow late in the night
	if (T > -8 && T < 0) Base *= FMath::PerlinNoise1D(Time * 9) > -.1 ? 1 : .08;
	else if (T >= 0 && T < 1.2) Base = 1.3; else if (T >= 1.2) Base = 0;
	static const bool bLit = FParse::Param(FCommandLine::Get(), TEXT("lit")); Power = bLit ? 1 : Base;   // -lit: light for test pictures
}

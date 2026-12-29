#include "ShipSim.h"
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
		X.bAxisX = O->GetStringField(TEXT("axis")) == TEXT("x"); X.W = O->GetNumberField(TEXT("w")); X.H = O->GetNumberField(TEXT("h")); X.Class = *O->GetStringField(TEXT("cls")); X.Deck = *O->GetStringField(TEXT("deck")); if (O->TryGetStringField(TEXT("bulkhead"), B)) X.Bulkhead = *B;
		const int32 I = Doors.Add(X); Rooms[X.A].Doors.Add(I); Rooms[X.B].Doors.Add(I);
	}
	for (const TSharedPtr<FJsonValue>& J : Level->GetArrayField(TEXT("ladders")))
	{
		const TSharedPtr<FJsonObject> O = J->AsObject(); Ladders.Add({ FVector(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), O->GetNumberField(TEXT("z0"))) * 100, O->GetNumberField(TEXT("z0")) * 100, O->GetNumberField(TEXT("z1")) * 100, FVector2D(O->GetNumberField(TEXT("fx")), O->GetNumberField(TEXT("fy"))) * 100, FVector2D(O->GetNumberField(TEXT("ex")), O->GetNumberField(TEXT("ey"))) * 100 });
	}
	bReady = true; UpdateFrame(); UpdateRooms();
	UE_LOG(LogTitanic, Display, TEXT("TITANIC sim ready: %d rooms, %d doors, %d nodes"), Rooms.Num(), Doors.Num(), int32(Sim.nodes.size()));
}
void UShipSim::AdvanceTo(double T)
{
	while (Sim.time < T && !Sim.gone()) Sim.step();
	Time = T; UpdateFrame(); UpdateRooms(); UpdatePower(0);
}
void UShipSim::Tick(float Dt)
{
	if (!bReady) return;
	if (!bPaused)
	{
		Time += Dt * TimeScale;
		for (int32 i = 0; i < 400 && Time > Sim.time + .0 && Time > 0 && !Sim.gone(); ++i) Sim.step();
	}
	UpdateFrame(); UpdateRooms(); UpdatePower(Dt);
}
void UShipSim::UpdateFrame()
{
	const tsim::Body& B = Body(RefPart);
	const FVector U = V(B.up()), F = V(B.fwd()), S = V(B.stb());
	UpDir = U.GetSafeNormal(); SeaPoint = (V(B.G) - U * B.pose.heave) * 100;
	SeaQuat = FQuat(FMatrix(F, S, U, FVector::ZeroVector)); SeaQuat.Normalize();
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
	return I < 0 || Rooms[I].Node == -1 ? 0 : Rooms[I].Node < -1 ? -1e9 : Rooms[I].Level;
}
void UShipSim::UpdateRooms()
{
	for (FShipRoom& R : Rooms) if (R.Node >= 0) { const tsim::Node& N = Sim.nodes[R.Node]; R.Level = N.volume > .5 ? N.level : -1e9; } else if (R.Node == -1) R.Level = 0;
}
void UShipSim::UpdatePower(float Dt)
{
	// Lights burned until about two minutes before the end, then a flicker, a flash and darkness (Lightoller, Joughin, Beesley).
	const double End = Sim.breakTime > 0 ? Sim.breakTime + 5 : 1e9; const double T = Time - End;
	double Base = 1;
	if (Time > 9000) Base = FMath::GetMappedRangeValueClamped(FVector2D(9000, 9300), FVector2D(1, .55), Time);   // reddish glow late in the night
	if (T > -8 && T < 0) Base *= FMath::PerlinNoise1D(Time * 9) > -.1 ? 1 : .08;
	else if (T >= 0 && T < 1.2) Base = 1.3; else if (T >= 1.2) Base = 0;
	Power = Base;
}

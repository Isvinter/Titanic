// -explore=<file>: finds every place a player can get to on foot from the boat deck, with the collision the player meets.
// Grid of 15 cm, capsule sweeps for step, floor and headroom; ladders join their two ends. Writes cells, falls and a verdict per flight.
#include "Async/ParallelFor.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "ShipSim.h"
#include "TitanicGameMode.h"
#include "PhysicsEngine/BodySetup.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "TitanicShip.h"
namespace
{
const double Cell = 15; const FCollisionShape Cap = FCollisionShape::MakeCapsule(25, 86); const FCollisionQueryParams Simple(NAME_None, false);   // the engine's default asks the render triangles: every leaf of a palm
struct FExplorer
{
	UWorld* W; double MaxLift = 36; struct FMove { FVector P; int8 Kind; };                                              // 0 step, 1 fall
	static FIntVector Key(const FVector& P) { return FIntVector(FMath::RoundToInt32(P.X / Cell), FMath::RoundToInt32(P.Y / Cell), FMath::RoundToInt32(P.Z / 40)); }
	bool Land(FVector A, double Down, FVector& Out) const
	{
		FHitResult H; if (!W->SweepSingleByChannel(H, A, A - FVector(0, 0, Down), FQuat::Identity, ECC_Pawn, Cap, Simple) || H.bStartPenetrating) return false;
		if (H.ImpactNormal.Z < .58 && H.Normal.Z < .58) return false; Out = H.Location + FVector(0, 0, 1.5); return true;
	}
	bool Fits(const FVector& P) const { return !W->OverlapAnyTestByChannel(P, FQuat::Identity, ECC_Pawn, Cap, Simple); }
	void Moves(const FVector& P, TArray<FMove>& Out) const
	{
		static const int32 DX[] = { 1, -1, 0, 0 }, DY[] = { 0, 0, 1, -1 };
		for (int32 d = 0; d < 4; ++d)
		{
			const FVector N((FMath::RoundToInt32(P.X / Cell) + DX[d]) * Cell, (FMath::RoundToInt32(P.Y / Cell) + DY[d]) * Cell, P.Z);
			for (double Lift : { 4., 10., 16., 22., 29., 36. })
			{
				if (Lift > MaxLift) break; FHitResult H; const FVector A = P + FVector(0, 0, Lift), B(N.X, N.Y, P.Z + Lift); if (Lift > 5 && W->SweepSingleByChannel(H, P, A, FQuat::Identity, ECC_Pawn, Cap, Simple)) break;
				if (W->SweepSingleByChannel(H, A, B, FQuat::Identity, ECC_Pawn, Cap, Simple)) continue;
				FVector L; if (Land(B, Lift + 48, L)) { Out.Add({ L, 0 }); break; }
				if (Lift < 5 && !W->SweepSingleByChannel(H, B, B - FVector(0, 0, 60), FQuat::Identity, ECC_Pawn, Cap, Simple)) { Out.Add({ B, 1 }); break; }
			}
		}
	}
	/** Shortest way on foot between two places, only through a box around them. */
	bool Path(const FVector& A, const FVector& B, const FBox& In, TArray<FVector>& Out) const
	{
		TMap<FIntVector, int32> Seen; TArray<FVector> Q{ A }; TArray<int32> Par{ -1 }; Seen.Add(Key(A), 0);
		for (int32 i = 0; i < Q.Num() && Q.Num() < 90000; ++i)
		{
			if (FVector::Dist2D(Q[i], B) < 25 && FMath::Abs(Q[i].Z - B.Z) < 40) { for (int32 k = i; k >= 0; k = Par[k]) Out.Insert(Q[k], 0); return true; }
			TArray<FMove> M; Moves(Q[i], M); for (const FMove& m : M) if (!m.Kind && In.IsInsideOrOn(m.P) && !Seen.Contains(Key(m.P))) { Seen.Add(Key(m.P), Q.Num()); Q.Add(m.P); Par.Add(i); }
		}
		if (Q.Num()) { double Best = 1e9; int32 b = 0; for (int32 i = 0; i < Q.Num(); ++i) if (const double D = FVector::Dist(Q[i], B); D < Best) { Best = D; b = i; } UE_LOG(LogTitanic, Display, TEXT("TITANIC way ends: from %s to %s, %d cells, nearest %s"), *(A / 100).ToString(), *(B / 100).ToString(), Q.Num(), *(Q[b] / 100).ToString()); }
		return false;
	}
	/** Area in m2 within reach of P, at most MaxR away, staying between two heights. */
	double Around(const FVector& S, double MaxR, double Z0, double Z1) const
	{
		TSet<FIntVector> Seen; TArray<FVector> Q{ S }; Seen.Add(Key(S)); TSet<FIntPoint> Flat; for (int32 i = 0; i < Q.Num() && Q.Num() < 6000; ++i) { Flat.Add({ Key(Q[i]).X, Key(Q[i]).Y }); TArray<FMove> M; Moves(Q[i], M); for (const FMove& m : M) if (!m.Kind && m.P.Z > Z0 && m.P.Z < Z1 && FVector::Dist2D(m.P, S) < MaxR && !Seen.Contains(Key(m.P))) { Seen.Add(Key(m.P)); Q.Add(m.P); } } return Flat.Num() * Cell * Cell / 1e4;
	}
};
}
void ATitanicGameMode::StairWays(TArray<FStairWay>& Out) const
{
	// From the nearest door of the lower hall up the flight to the nearest door of the upper one.
	UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); const TArray<TSharedPtr<FJsonValue>>& A = S->Level->GetArrayField(TEXT("stairs")); Out.SetNum(A.Num()); FExplorer X{ GetWorld() }, Low{ GetWorld(), 24 };   // prefer ways without high steps
	ParallelFor(A.Num(), [&](int32 i)
	{
		const TSharedPtr<FJsonObject> St = A[i]->AsObject(); FStairWay& W = Out[i]; W.Name = St->GetStringField(TEXT("name")) + TEXT(" ") + St->GetStringField(TEXT("lo")) + TEXT("-") + St->GetStringField(TEXT("hi")); const TArray<TSharedPtr<FJsonValue>>& Way = St->GetArrayField(TEXT("way"));
		FVector End[2]; bool bOk = true; for (int32 e = 0; e < 2; ++e)
		{
			const TArray<TSharedPtr<FJsonValue>>& P = Way[e ? Way.Num() - 1 : 0]->AsArray(); const FVector C(P[0]->AsNumber() * 100, P[1]->AsNumber() * 100, St->GetNumberField(e ? TEXT("z1") : TEXT("z0")) * 100); const int32 Room = St->GetIntegerField(e ? TEXT("b") : TEXT("a")); TArray<TPair<double, FVector>> D;
			for (const FShipDoor& Q : S->Doors) if (Q.A == Room || Q.B == Room) D.Add({ FVector::Dist(Q.Pos, C), Q.Pos }); D.Sort([](const TPair<double, FVector>& a, const TPair<double, FVector>& b) { return a.Key < b.Key; });
			bool bIn = false; for (int32 k = 0; k < D.Num() && !bIn; ++k) bIn = X.Land(D[k].Value + FVector(0, 0, 100), 60, End[e]); if (!bIn) bIn = X.Land(C + FVector(0, 0, 98), 60, End[e]); bOk &= bIn;
		}
		if (!bOk) return; FBox Box(ForceInit); Box += End[0]; Box += End[1]; Box = Box.ExpandBy(FVector(1300, 1000, 60)); W.bOk = Low.Path(End[0], End[1], Box, W.Way) || X.Path(End[0], End[1], Box, W.Way);
	});
}
void ATitanicGameMode::Explore(const FString& File)
{
	UShipSim* S = GetWorld()->GetSubsystem<UShipSim>(); FExplorer X{ GetWorld() }; const double T0 = FPlatformTime::Seconds(); TArray<FVector> All, Front; TSet<FIntVector> Seen; TArray<FVector> Falls; TArray<uint8> Top, Bot; Top.SetNumZeroed(S->Ladders.Num()); Bot.SetNumZeroed(S->Ladders.Num()); FString Log;
	auto Add = [&](const FVector& P, TArray<FVector>& To) { bool bIn = false; for (int32 k = -1; k <= 1 && !bIn; ++k) { const FIntVector K = FExplorer::Key(P + FVector(0, 0, k * 14)); bIn = Seen.Contains(K); } if (bIn) return; Seen.Add(FExplorer::Key(P)); To.Add(P); };
	FVector Start; if (!X.Land(FVector(4200, 1000, 3000), 400, Start)) UE_LOG(LogTitanic, Error, TEXT("TITANIC explore: no floor at the start")); Add(Start, Front);
	while (Front.Num())
	{
		TArray<TArray<FExplorer::FMove>> R; R.SetNum(Front.Num()); ParallelFor(Front.Num(), [&](int32 i) { X.Moves(Front[i], R[i]); }); All.Append(Front); TArray<FVector> NextF;
		for (const TArray<FExplorer::FMove>& M : R) for (const FExplorer::FMove& m : M) if (m.Kind) Falls.Add(m.P); else Add(m.P, NextF);
		for (const FVector& P : Front) for (int32 i = 0; i < S->Ladders.Num(); ++i)
		{
			const FShipLadder& L = S->Ladders[i]; const double Feet = P.Z - 88; if (FMath::Min(FVector2D::Distance(FVector2D(P), L.At(Feet)), FMath::Min(FVector2D::Distance(FVector2D(P), L.Exit), FVector2D::Distance(FVector2D(P), L.Foot))) > 110) continue; FVector Q;
			if (FMath::Abs(Feet - L.Z0) < 40 && !Bot[i]) { Bot[i] = 1; if (X.Land(FVector(L.Exit, L.Z1 + 100), 60, Q)) Add(Q, NextF); else Log += FString::Printf(TEXT("ladder %d top blocked %s\n"), i, *(L.Pos / 100).ToString()); }
			if (FMath::Abs(Feet - L.Z1) < 40 && !Top[i]) { Top[i] = 1; if (X.Land(FVector(L.Foot, L.Z0 + 100), 60, Q)) Add(Q, NextF); else Log += FString::Printf(TEXT("ladder %d foot blocked %s foot %s\n"), i, *(L.Pos / 100).ToString(), *(L.Foot / 100).ToString()); }
		}
		Front = MoveTemp(NextF);
	}
	FString O; for (const FVector& P : All) O += FString::Printf(TEXT("c %.2f %.2f %.2f\n"), P.X / 100, P.Y / 100, P.Z / 100 - .88);
	{ TSet<FIntVector> F; for (const FVector& P : Falls) { const FIntVector K(FMath::RoundToInt32(P.X / 50), FMath::RoundToInt32(P.Y / 50), FMath::RoundToInt32(P.Z / 100)); if (F.Contains(K)) continue; F.Add(K); FHitResult H; const double D = GetWorld()->SweepSingleByChannel(H, P, P - FVector(0, 0, 3000), FQuat::Identity, ECC_Pawn, Cap, Simple) ? H.Distance : 3000.; O += FString::Printf(TEXT("f %.2f %.2f %.2f %.2f\n"), P.X / 100, P.Y / 100, P.Z / 100 - .88, D / 100); } }
	// doors reached from one side only: what stands in the way
	for (int32 i = 0; i < S->Doors.Num(); ++i)
	{
		const FShipDoor& D = S->Doors[i]; const FVector N = D.bAxisX ? FVector(1, 0, 0) : FVector(0, 1, 0); int32 Lo = 0, Hi = 0; FVector From; double Best = 1e9;
		for (const FVector& P : All) { const FVector V = P - (D.Pos + FVector(0, 0, 88)); if (FMath::Abs(V.Z) > 50 || V.Size2D() > 110) continue; ((V | N) > 0 ? Hi : Lo)++; if (V.Size2D() < Best) { Best = V.Size2D(); From = P; } }
		if ((Lo > 1) == (Hi > 1)) continue; const double Sd = Hi > 1 ? 1 : -1; const FVector Fr(D.Pos.X + N.X * Sd * 50, D.Pos.Y + N.Y * Sd * 50, From.Z + 8), To = Fr - N * Sd * 120; TArray<FHitResult> Hits; FString By;
		GetWorld()->SweepMultiByObjectType(Hits, Fr, To, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), FCollisionShape::MakeCapsule(25, 86), Simple);
		for (const FHitResult& H : Hits) { const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent()); By += (C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : GetNameSafe(H.GetComponent())) + TEXT(" ") + (H.ImpactPoint / 100).ToString() + TEXT("; "); if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetBodySetup()) { const UBodySetup* B = C->GetStaticMesh()->GetBodySetup(); By += FString::Printf(TEXT("(%d boxes %d hulls flag %d) "), B->AggGeom.BoxElems.Num(), B->AggGeom.ConvexElems.Num(), int32(B->CollisionTraceFlag)); } }
		UE_LOG(LogTitanic, Display, TEXT("TITANIC foot: door %d %s %s/%s at %s reached from one side, nearest %s, in the way: %s"), i, *D.Deck.ToString(), *S->Rooms[D.A].Type.ToString(), *S->Rooms[D.B].Type.ToString(), *(D.Pos / 100).ToString(), *(From / 100).ToString(), *By);
	}
	int32 Bad = 0, Num = 0;
	for (const TSharedPtr<FJsonValue>& J : S->Level->GetArrayField(TEXT("stairs")))
	{
		const TSharedPtr<FJsonObject> St = J->AsObject(); const TArray<TSharedPtr<FJsonValue>>& Way = St->GetArrayField(TEXT("way")); auto Pt = [&](int32 k) { return FVector(Way[k]->AsArray()[0]->AsNumber(), Way[k]->AsArray()[1]->AsNumber(), 0) * 100; }; const double Z0 = St->GetNumberField(TEXT("z0")) * 100, Z1 = St->GetNumberField(TEXT("z1")) * 100; FVector A, B;
		const bool bA = X.Land(Pt(0) + FVector(0, 0, Z0 + 98), 60, A), bB = X.Land(Pt(Way.Num() - 1) + FVector(0, 0, Z1 + 98), 60, B); const double Aa = bA ? X.Around(A, 700, Z0 + 40, Z0 + 88 + 45) : 0, Ab = bB ? X.Around(B, 700, Z1 + 88 - 45, Z1 + 88 + 45) : 0; int32 Mid = 0; double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (int32 k = 0; k < Way.Num(); ++k) { x0 = FMath::Min(x0, Pt(k).X); x1 = FMath::Max(x1, Pt(k).X); y0 = FMath::Min(y0, Pt(k).Y); y1 = FMath::Max(y1, Pt(k).Y); }
		for (const FVector& P : All) if (P.X > x0 - 40 && P.X < x1 + 40 && P.Y > y0 - 60 && P.Y < y1 + 60 && P.Z - 88 > Z0 + (Z1 - Z0) * .35 && P.Z - 88 < Z0 + (Z1 - Z0) * .65) ++Mid;
		const bool bOk = Aa > 6 && Ab > 6 && Mid > 3; ++Num; Bad += !bOk; O += FString::Printf(TEXT("s %s %s %s foot %.1f head %.1f mid %d %s\n"), *St->GetStringField(TEXT("name")), *St->GetStringField(TEXT("lo")), *St->GetStringField(TEXT("hi")), Aa, Ab, Mid, bOk ? TEXT("ok") : TEXT("BAD"));
		auto Who = [&](const FVector& P0, double Z) { FString N; TArray<FOverlapResult> Ov; GetWorld()->OverlapMultiByChannel(Ov, FVector(P0.X, P0.Y, Z + 100), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(27, 86), Simple); for (const FOverlapResult& o : Ov) { const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(o.GetComponent()); N += (C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : GetNameSafe(o.GetComponent())) + TEXT(" "); } return N; };
		if (!bOk) UE_LOG(LogTitanic, Display, TEXT("TITANIC   foot %s [%s] head %s [%s]"), *(Pt(0) / 100).ToString(), *Who(Pt(0), Z0), *(Pt(Way.Num() - 1) / 100).ToString(), *Who(Pt(Way.Num() - 1), Z1));
		if (!bOk) UE_LOG(LogTitanic, Display, TEXT("TITANIC flight %s %s-%s: free floor at the foot %.1f m2, at the head %.1f m2, cells half way %d"), *St->GetStringField(TEXT("name")), *St->GetStringField(TEXT("lo")), *St->GetStringField(TEXT("hi")), Aa, Ab, Mid);
	}
	int32 Lb = 0; for (int32 i = 0; i < S->Ladders.Num(); ++i) { Lb += !(Top[i] && Bot[i]); O += FString::Printf(TEXT("l %d top %d foot %d %.2f %.2f %.2f %.2f\n"), i, Top[i], Bot[i], S->Ladders[i].Pos.X / 100, S->Ladders[i].Pos.Y / 100, S->Ladders[i].Z0 / 100, S->Ladders[i].Z1 / 100); }
	TArray<FString> LL; Log.ParseIntoArrayLines(LL); for (const FString& L : LL) UE_LOG(LogTitanic, Display, TEXT("TITANIC %s"), *L);
	FFileHelper::SaveStringToFile(O, *File); UE_LOG(LogTitanic, Display, TEXT("TITANIC explore: %d cells = %.0f m2 floor, %d of %d flights usable, %d of %d ladders reached at both ends, %.0f s"), All.Num(), All.Num() * Cell * Cell / 1e4, Num - Bad, Num, S->Ladders.Num() - Lb, S->Ladders.Num(), FPlatformTime::Seconds() - T0);
}

void ATitanicGameMode::Gallery(const FString& File)
{
	// Fittings side by side under neutral light, high above the ship. Line: mesh x y z yaw [pitch]; "light x y z candela".
	TArray<FString> L; FFileHelper::LoadFileToStringArray(L, *File); AActor* A = GetWorld()->SpawnActor<AActor>(); USceneComponent* Root = NewObject<USceneComponent>(A); A->SetRootComponent(Root); Root->RegisterComponent();
	for (const FString& Line : L)
	{
		TArray<FString> P; if (Line.ParseIntoArrayWS(P) < 5) continue; const FVector At(FCString::Atod(*P[1]) * 100, FCString::Atod(*P[2]) * 100, FCString::Atod(*P[3]) * 100); const float V = FCString::Atof(*P[4]);
		if (P[0] == TEXT("light")) { UPointLightComponent* C = NewObject<UPointLightComponent>(A); C->SetupAttachment(Root); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(V); C->SetLightColor(FLinearColor(1, .86f, .68f)); C->SetAttenuationRadius(3000); C->SetSourceRadius(12); C->SetWorldLocation(At); C->RegisterComponent(); continue; }
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_%s"), *P[0])); if (!M) { UE_LOG(LogTitanic, Display, TEXT("TITANIC gallery: no %s"), *P[0]); continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(A); C->SetupAttachment(Root); C->SetStaticMesh(M); C->SetWorldTransform(FTransform(FRotator(P.Num() > 5 ? FCString::Atof(*P[5]) : 0, V, 0), At)); C->RegisterComponent();
	}
}

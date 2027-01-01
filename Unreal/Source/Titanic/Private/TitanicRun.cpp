#include "TitanicRun.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Canvas.h"
#include "Engine/Font.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ShipSim.h"
#include "Styling/CoreStyle.h"
#include "TitanicCharacter.h"
#include "TitanicEvents.h"
#include "TitanicShip.h"
#include "UnrealClient.h"
static const TCHAR* Slot = TEXT("Titanic");
FString ATitanicRun::Clock() const { const int32 S = FMath::FloorToInt32(23 * 3600 + 40 * 60 + Sim->Time); const int32 D = ((S % 86400) + 86400) % 86400; return FString::Printf(TEXT("%02d:%02d"), D / 3600, D / 60 % 60); }   // ship's time, impact 23:40
FString ATitanicRun::Place() const
{
	if (!Sim->Rooms.IsValidIndex(P->Room)) return P->FeetDepth > 0 ? TEXT("im Wasser") : TEXT("im Freien"); const FString D = Sim->Rooms[P->Room].Deck.ToString();
	return D == TEXT("BOAT") ? TEXT("Bootsdeck") : D == TEXT("TT") ? TEXT("Tankdecke") : D == TEXT("O") ? TEXT("Orlopdeck") : D + TEXT("-Deck");
}
TArray<int32> ATitanicRun::Find(const FString& Room, const FString& Deck) const { TArray<int32> R; for (int32 i = 0; i < Sim->Rooms.Num(); ++i) if (Sim->Rooms[i].Type == FName(*Room) && (Deck.IsEmpty() || Sim->Rooms[i].Deck == FName(*Deck))) R.Add(i); return R; }
FVector ATitanicRun::Spot(int32 I)
{
	// A free standing place: random points until a person fits.
	const FShipRoom& R = Sim->Rooms[I]; FCollisionQueryParams Q; if (P) Q.AddIgnoredActor(P); Q.bTraceComplex = true; FVector Best((R.X0 + R.X1) * 50, (FMath::Max(R.Y0, -12.) + FMath::Min(R.Y1, 12.)) * 50, R.Z0 * 100 + 95);
	for (int32 k = 0; k < 60; ++k)
	{
		const double X = Rnd.FRandRange(R.X0 + .5, R.X1 - .5), Z = R.Z0 + Sim->Sheer(X) - Sim->Sheer((R.X0 + R.X1) / 2), Hw = Sim->HullHalf(X, Z + .3) - .8; const double Y = Rnd.FRandRange(FMath::Max(R.Y0 + .5, -Hw), FMath::Max(FMath::Min(R.Y1 - .5, Hw), FMath::Max(R.Y0 + .5, -Hw) + .01)); const FVector C = FVector(X, Y, Z) * 100;
		FHitResult H; if (GetWorld()->OverlapAnyTestByChannel(C + FVector(0, 0, 105), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(28, 90), Q)) continue;
		if (!GetWorld()->LineTraceSingleByChannel(H, C + FVector(0, 0, 60), C - FVector(0, 0, 60), ECC_Pawn, Q)) continue; return FVector(C.X, C.Y, H.ImpactPoint.Z + 92);
	}
	return Best;
}
bool ATitanicRun::Begin(ATitanicShip* InShip, ATitanicEvents* E)
{
	Sim = GetWorld()->GetSubsystem<UShipSim>(); Ship = InShip; Events = E; P = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return false;
	FString J; TSharedPtr<FJsonObject> O; if (!FFileHelper::LoadFileToString(J, *(UShipSim::DataDir() / TEXT("runs.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(J), O)) { UE_LOG(LogTitanic, Error, TEXT("TITANIC runs.json unreadable")); return false; }
	Roles = O->GetArrayField(TEXT("roles")); bTest = FParse::Param(FCommandLine::Get(), TEXT("runtest")); Save = bTest ? nullptr : Cast<UTitanicSave>(UGameplayStatics::LoadGameFromSlot(Slot, 0)); if (!Save) Save = Cast<UTitanicSave>(UGameplayStatics::CreateSaveGameObject(UTitanicSave::StaticClass()));
	int32 Seed = int32(FDateTime::Now().GetTicks() & 0x7fffffff); FParse::Value(FCommandLine::Get(), TEXT("seed="), Seed); FString Want; FParse::Value(FCommandLine::Get(), TEXT("role="), Want); Rnd.Initialize(Seed); TArray<TSharedPtr<FJsonObject>> Open;
	for (const auto& V : Roles) { const TSharedPtr<FJsonObject> R = V->AsObject(); if (R->GetStringField(TEXT("id")) == Want) { Open = { R }; break; } if (Want.IsEmpty() && R->GetIntegerField(TEXT("unlock")) <= Save->Wins) Open.Add(R); }
	if (!Open.Num()) return false; P->OnUse = [this] { return OnUse(); }; P->OnConfirm = [this] { return OnConfirm(); }; if (bTest) { FParse::Value(FCommandLine::Get(), TEXT("from="), TestRole); TestRole = FMath::Clamp(TestRole, 0, Roles.Num() - 1); TestFirst = TestRole; } Load(bTest ? Roles[TestRole]->AsObject() : Open[Rnd.RandHelper(Open.Num())], Seed); return true;
}
void ATitanicRun::Place(const FVector& V) { P->SetActorLocation(V, false, nullptr, ETeleportType::TeleportPhysics); P->GetCharacterMovement()->Velocity = FVector::ZeroVector; }
void ATitanicRun::Load(const TSharedPtr<FJsonObject>& R, int32 Seed)
{
	RoleId = R->GetStringField(TEXT("id")); RoleName = R->GetStringField(TEXT("name")); Body = R->GetStringField(TEXT("intro")); bMan = R->GetBoolField(TEXT("man")); Steps.Reset(); At = 0; Carry.Empty();
	for (const TSharedPtr<FJsonValue>& V : R->GetArrayField(TEXT("steps")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject(); FStep S; O->TryGetStringField(TEXT("do"), S.Do); O->TryGetStringField(TEXT("room"), S.Room); O->TryGetStringField(TEXT("alt"), S.Alt); O->TryGetStringField(TEXT("item"), S.Item); O->TryGetStringField(TEXT("deck"), S.Deck); O->TryGetStringField(TEXT("text"), S.Text);
		O->TryGetNumberField(TEXT("by"), S.By); O->TryGetNumberField(TEXT("minutes"), S.Minutes); O->TryGetNumberField(TEXT("xmax"), S.XMax); O->TryGetNumberField(TEXT("count"), S.Count); Steps.Add(S);
	}
	const TArray<TSharedPtr<FJsonValue>>& T = R->GetArrayField(TEXT("t")); Sim->AdvanceTo(Rnd.FRandRange(T[0]->AsNumber(), T[1]->AsNumber()) * 60); const TArray<TSharedPtr<FJsonValue>>& St = R->GetArrayField(TEXT("start")); FString Dk, Ty; St[Rnd.RandHelper(St.Num())]->AsString().Split(TEXT(":"), &Dk, &Ty);
	TArray<int32> C = Find(Ty, Dk).FilterByPredicate([this](int32 I) { return Sim->Rooms[I].Level < Sim->Height(FVector((Sim->Rooms[I].X0 + Sim->Rooms[I].X1) * 50, 0, Sim->Rooms[I].Z0 * 100)) + .5; });
	const int32 Room = C.Num() ? C[Rnd.RandHelper(C.Num())] : Find(Ty, Dk)[0]; const FVector V = Spot(Room); Place(V); {
		// Look where the view is longest, not at a wall.
		double Best = -1, Yaw = 0; const double Off = Rnd.FRandRange(0., 30.); FCollisionQueryParams Q; Q.AddIgnoredActor(P); for (int32 k = 0; k < 12; ++k) { const FVector A = V + FVector(0, 0, 70), D = FRotator(0, Off + k * 30, 0).Vector(); FHitResult H; const double L = GetWorld()->LineTraceSingleByChannel(H, A, A + D * 3000, ECC_Visibility, Q) ? H.Distance : 3000.; if (L > Best) { Best = L; Yaw = Off + k * 30; } } P->SetView(Yaw, 0);
	} P->Breath = P->Warmth = 1; P->bFell = false;
	Title = RoleName; Phase = EPhase::Intro; P->bLocked = true; Sim->bPaused = true; Prepare(); UE_LOG(LogTitanic, Display, TEXT("TITANIC run %s seed %d t=%.1f min start %s:%s %s"), *RoleId, Seed, Sim->Time / 60, *Dk, *Ty, *(V / 100).ToString());
}
void ATitanicRun::Prepare()
{
	for (FMark& M : Marks) if (M.C) M.C->DestroyComponent(); Marks.Reset(); Stay = 0; if (!Steps.IsValidIndex(At)) return; const FStep& S = Steps[At];
	if (S.Do == TEXT("take") || S.Do == TEXT("wake"))
	{
		// Targets within reach of the start, on floors that will stay dry long enough to get there.
		TArray<int32> C = Find(S.Room, S.Deck).FilterByPredicate([this](int32 I) { const FShipRoom& R = Sim->Rooms[I]; const FVector M((R.X0 + R.X1) * 50, (R.Y0 + R.Y1) * 50, R.Z0 * 100); return FMath::Abs(M.Z - P->GetActorLocation().Z) < 900 && FMath::Abs(M.X - P->GetActorLocation().X) < 9000 && R.Level < Sim->Height(M) + .4; });
		if (!C.Num()) C = Find(S.Room, S.Deck); if (S.Do == TEXT("wake")) { const TArray<int32> Z = C.FilterByPredicate([this](int32 I) { return Ship->Dark(I); }); if (Z.Num() >= S.Count) C = Z; } if (!C.Num()) { UE_LOG(LogTitanic, Error, TEXT("TITANIC run: no room %s"), *S.Room); return; }
		for (int32 k = 0; k < S.Count && C.Num(); ++k)
		{
			const int32 j = Rnd.RandHelper(C.Num()); FMark M; M.P = Spot(C[j]) - FVector(0, 0, 88); M.Room = C[j]; if (S.Do == TEXT("wake") && Ship->Dark(M.Room)) Ship->SleepIn(M.Room, S.By * 60); C.RemoveAtSwap(j);   // they sleep until you come
			if (S.Do == TEXT("take")) { M.C = NewObject<UStaticMeshComponent>(this); M.C->SetMobility(EComponentMobility::Movable); M.C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_%s.SM_%s"), *S.Item, *S.Item))); M.C->SetCollisionEnabled(ECollisionEnabled::NoCollision); M.C->RegisterComponent(); M.C->SetWorldLocation(M.P); }
			Marks.Add(M);
		}
	}
}
bool ATitanicRun::Standing(const FString& Room, const FString& Deck, double XMax) const { if (!Sim->Rooms.IsValidIndex(P->Room)) return false; const FShipRoom& R = Sim->Rooms[P->Room]; return R.Type == FName(*Room) && (Deck.IsEmpty() || R.Deck == FName(*Deck)) && P->GetActorLocation().X < XMax * 100; }
void ATitanicRun::Next() { ++At; Events->Play(TEXT("bell_small"), .35f); Prepare(); if (At >= Steps.Num()) End(true, TEXT("Aufgabe erfüllt"), TEXT("Mehr konnte in dieser Nacht niemand von dir verlangen.")); }
void ATitanicRun::End(bool bWin, const FString& T, const FString& B)
{
	Phase = EPhase::Over; bWon = bWin; Title = T; Body = B; P->bLocked = true; Sim->bPaused = true; Sim->TimeScale = 1; ++Save->Runs; if (bWin) { ++Save->Wins; ++Save->WinsByRole.FindOrAdd(RoleId); } if (!bTest && !FParse::Param(FCommandLine::Get(), TEXT("hudtest"))) UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
	UE_LOG(LogTitanic, Display, TEXT("TITANIC run %s %s: %s (step %d of %d, t=%.1f min)"), *RoleId, bWin ? TEXT("won") : TEXT("lost"), *T, FMath::Min(At + 1, Steps.Num()), Steps.Num(), Sim->Time / 60);
}
bool ATitanicRun::OnConfirm()
{
	if (Phase == EPhase::Intro) { Phase = EPhase::Live; P->bLocked = false; Sim->bPaused = false; return true; }
	if (Phase == EPhase::Over && !bTest) UGameplayStatics::OpenLevel(this, FName(TEXT("/Engine/Maps/Entry"))); return true;
}
bool ATitanicRun::OnUse()
{
	if (Phase != EPhase::Live || !Steps.IsValidIndex(At)) return false; FStep& S = Steps[At]; const FVector L = P->GetActorLocation(); const double T = Sim->Time;
	if (S.Do == TEXT("take") || S.Do == TEXT("wake")) for (FMark& M : Marks) if (!M.bDone && FVector::Dist(M.P + FVector(0, 0, 60), L) < 190)
	{
		M.bDone = true; if (M.C) { M.C->DestroyComponent(); M.C = nullptr; Carry = S.Item; Events->Play(TEXT("pickup"), .8f); } else { Ship->Switch(M.Room, true); Events->Play(TEXT("thud"), .5f); Say(TEXT("»Ziehen Sie sich warm an. Nur eine Vorsichtsmaßnahme.«")); }
		if (!Marks.ContainsByPredicate([](const FMark& K) { return !K.bDone; })) Next(); return true;
	}
	if (S.Do == TEXT("helm") && Standing(TEXT("wheelhouse"), TEXT("BOAT")))
	{
		if (T > -5) return false; Events->Play(TEXT("telegraph"), .9f); Sim->Strike(FMath::Max(UShipSim::HelmLead, -T)); Say(FString::Printf(TEXT("»Hart Steuerbord! Maschinen volle Kraft zurück!« — %.0f Sekunden vor dem Berg"), -T)); Next(); return true;
	}
	if (S.Do == TEXT("boat") || S.Do == TEXT("leave"))
	{
		double Side, Left; if (const int32 No = Ship->BoatAt(L, Side, Left))
		{
			if (bMan && Side < 0) { Say(FString::Printf(TEXT("Boot %d, Backbord. Lightoller hält dich zurück: »Nur Frauen und Kinder!«"), No)); return true; }
			if (bMan && Left > 420) { Say(FString::Printf(TEXT("Boot %d, Steuerbord. »Erst die Damen. Kommen Sie in %d Minuten wieder, wenn noch Platz ist.«"), No, int32(Left / 60) - 6)); return true; }
			End(true, FString::Printf(TEXT("Gerettet in Boot %d"), No), FString::Printf(TEXT("Um %s Uhr wird das Boot gefiert. Vier Stunden später nimmt euch die Carpathia auf."), *Clock())); return true;
		}
	}
	if ((S.Do == TEXT("raft") || S.Do == TEXT("leave")) && Events->RaftAt(L)) { End(true, TEXT("Auf dem kieloben treibenden Faltboot"), TEXT("Du stehst bis zum Morgen auf dem glatten Rumpf, im Gleichgewicht mit dreißig anderen.")); return true; }
	return false;
}
FString ATitanicRun::Hint() const
{
	if (Phase != EPhase::Live || !Steps.IsValidIndex(At)) return FString(); const FStep& S = Steps[At]; const FVector L = P->GetActorLocation(); double Side, Left;
	if (S.Do == TEXT("take") || S.Do == TEXT("wake")) for (const FMark& M : Marks) if (!M.bDone && FVector::Dist(M.P + FVector(0, 0, 60), L) < 190) return S.Do == TEXT("take") ? TEXT("E – nehmen") : TEXT("E – wecken");
	if (S.Do == TEXT("helm") && Sim->Time <= -5 && Standing(TEXT("wheelhouse"), TEXT("BOAT"))) return TEXT("E – hart Steuerbord");
	if (S.Do == TEXT("boat") || S.Do == TEXT("leave")) if (const int32 No = Ship->BoatAt(L, Side, Left)) return FString::Printf(TEXT("E – in Boot %d steigen"), No);
	if ((S.Do == TEXT("raft") || S.Do == TEXT("leave")) && Events->RaftAt(L)) return TEXT("E – auf das Faltboot ziehen");
	return FString();
}
void ATitanicRun::Tick(float Dt)
{
	Super::Tick(Dt); NoteTime -= Dt; if (bTest) TestTick(Dt);
	if (static const bool bHud = FParse::Param(FCommandLine::Get(), TEXT("hudtest")); bHud)   // pictures of the cards and the display
	{
		const double Old = TestClock; TestClock += Dt; auto Is = [&](double T) { return Old < T && TestClock >= T; }; auto Shot = [](const TCHAR* N) { FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../build") / N), true, false); };
		if (Is(8)) Shot(TEXT("hud1.png")); if (Is(9)) OnConfirm(); if (Is(10)) { P->Breath = .55f; P->Warmth = .25f; Carry = TEXT("suitcase"); Say(TEXT("Boot 7, Steuerbord. »Erst die Damen. Kommen Sie in 12 Minuten wieder, wenn noch Platz ist.«")); } if (Is(10.5)) Shot(TEXT("hud2.png")); if (Is(12)) End(false, TEXT("Ertrunken"), Clock() + TEXT(" Uhr, ") + Place() + TEXT(".")); if (Is(13)) Shot(TEXT("hud3.png")); if (Is(14)) { static int32 Nights = 0; if (++Nights < 2) OnConfirm(); else FPlatformMisc::RequestExit(false); }
	} if (Phase != EPhase::Live || !P) return; const double M = Sim->Time / 60; const FStep S = Steps.IsValidIndex(At) ? Steps[At] : FStep();
	if (S.Do == TEXT("reach") && (Standing(S.Room, S.Deck, S.XMax) || (!S.Alt.IsEmpty() && Standing(S.Alt, S.Deck, S.XMax)))) Next();
	else if (S.Do == TEXT("stay") && Standing(S.Room, FString())) { Stay += Dt * Sim->TimeScale / 60; if (Stay >= S.Minutes) Next(); }
	else if (S.Do == TEXT("stern")) { if (Sim->Sim.gone()) Next(); }
	else if (S.Do == TEXT("helm") && M > -.02) { At = Steps.Num() - 1; Steps[At] = FStep(); Steps[At].Do = TEXT("leave"); Steps[At].Text = TEXT("Zu spät. Der Traum nimmt seinen Lauf: verlass das Schiff"); Prepare(); }
	else if (S.Do == TEXT("judge") && M > .3)
	{
		if (!Sim->bHit) End(true, TEXT("Der Berg zieht vorbei"), TEXT("Zwanzig Meter Wasser zwischen Eis und Eisen. Am Mittwochmorgen macht das Schiff in New York fest, und niemand wird sich je an diese Nacht erinnern."));
		else { Steps[At].Do = TEXT("leave"); Steps[At].Text = TEXT("Es hat nicht gereicht. Verlass das Schiff"); Say(TEXT("Früher gedreht, und doch getroffen.")); }
	}
	if (Phase != EPhase::Live) return;
	if (S.By > 0 && M > S.By && At < Steps.Num() && Steps[At].By == S.By) { End(false, TEXT("Zu spät"), S.Text + FString::Printf(TEXT(" – bis %d Minuten nach dem Aufprall."), int32(S.By))); return; }
	if (Ship && !bTest && Ship->Crushed(P->GetActorLocation())) { End(false, TEXT("Erschlagen"), TEXT("Die Abspannung riss, und der Schornstein kam über das Deck.")); return; }
	if (P->bFell) End(false, TEXT("Gestürzt"), TEXT("Das Deck war steiler, als du dachtest.")); else if (P->Breath <= 0) End(false, TEXT("Ertrunken"), FString::Printf(TEXT("%s Uhr, %s."), *Clock(), *Place())); else if (P->Warmth <= 0) End(false, TEXT("Erfroren"), TEXT("Zwei Grad unter null hat das Meer in dieser Nacht."));
	else if (M > 215) End(false, TEXT("Stille"), TEXT("Die Boote kehren nicht um."));
}
void ATitanicRun::TestTick(float Dt)
{
	// Plays every role the short way: jump to each goal, use the same rules as the player.
	TestClock += Dt; P->Breath = P->Warmth = 1; P->bFell = false; if (TestClock < .6) return; TestClock = 0;
	if (Phase == EPhase::Intro) { const FVector L = P->GetActorLocation(); const bool bFloor = P->GetCharacterMovement()->IsMovingOnGround() || P->FeetDepth > .5; if (!bFloor) UE_LOG(LogTitanic, Warning, TEXT("TITANIC run %s: start %s has no floor"), *RoleId, *(L / 100).ToString()); OnConfirm(); return; }
	if (Phase == EPhase::Over) { TestWins += bWon; if (++TestRole >= Roles.Num()) { UE_LOG(LogTitanic, Display, TEXT("TITANIC run test: goal logic of %d of %d roles completes (by teleport, not walked)"), TestWins, Roles.Num() - TestFirst); bTest = false; FPlatformMisc::RequestExit(false); return; } Sim->Restart(); Ship->SyncParts(); Load(Roles[TestRole]->AsObject(), 7 + TestRole); return; }
	if (!Steps.IsValidIndex(At)) return; const FStep S = Steps[At];
	if (S.Do == TEXT("reach") || S.Do == TEXT("stay") || S.Do == TEXT("helm")) { TArray<int32> C = Find(S.Do == TEXT("helm") ? TEXT("wheelhouse") : S.Room, S.Deck); if (!C.Num() && !S.Alt.IsEmpty()) C = Find(S.Alt, S.Deck); if (S.XMax < 1e8) C = C.FilterByPredicate([&](int32 I) { return Sim->Rooms[I].X1 < S.XMax + 6; }); if (C.Num()) Place(Spot(C.Last())); if (S.Do == TEXT("stay")) Sim->TimeScale = 600; else { Sim->TimeScale = 1; if (S.Do == TEXT("helm") && Standing(TEXT("wheelhouse"), TEXT("BOAT"))) OnUse(); } }
	else if (S.Do == TEXT("take") || S.Do == TEXT("wake")) { for (const FMark& M : Marks) if (!M.bDone) { Place(M.P + FVector(0, 0, 90)); OnUse(); break; } }
	else if (S.Do == TEXT("boat") || S.Do == TEXT("leave")) { FVector B; int32 No; double Left; if (Ship->NextBoat(bMan ? 1 : 0, B, No, Left)) { if (Left > 400) Sim->AdvanceTo(Sim->Time + Left - 300); Place(B + FVector(0, B.Y > 0 ? -260 : 260, 100)); OnUse(); } else if (Sim->Time < 9400) Sim->AdvanceTo(9600); }
	else if (S.Do == TEXT("stern")) Sim->AdvanceTo(Sim->Time + 400); else if (S.Do == TEXT("judge")) Sim->AdvanceTo(30);
	if ((S.Do == TEXT("raft") || S.Do == TEXT("leave")) && Sim->Time > 9300) { for (TActorIterator<ATitanicEvents> I(GetWorld()); I; ++I) { TArray<UStaticMeshComponent*> C; I->GetComponents(C); for (UStaticMeshComponent* K : C) if (K->GetStaticMesh() && K->GetStaticMesh()->GetName().Contains(TEXT("collapsible"))) { Place(K->GetComponentLocation() + Sim->Up() * 120); OnUse(); break; } } }
}
void ATitanicHUD::Text(const FString& S, float X, float Y, float Size, const FLinearColor& C, bool bCentre, bool bBold)
{
	if (!Face) Face = LoadObject<UFont>(nullptr, TEXT("/Engine/EngineFonts/Roboto.Roboto")); if (!Face) return;
	FCanvasTextItem I(FVector2D(X, Y), FText::FromString(S), Face, C); I.SlateFontInfo = FSlateFontInfo(Face, FMath::RoundToInt32((Size < 25 ? Size * 1.15f + 1 : Size) * Canvas->SizeY / 1080), bBold ? FName("Bold") : FName("Regular")); I.bCentreX = bCentre; I.EnableShadow(FLinearColor(0, 0, 0, C.A * .8f)); Canvas->DrawItem(I);
}
void ATitanicHUD::DrawHUD()
{
	Super::DrawHUD(); if (!Run) for (TActorIterator<ATitanicRun> I(GetWorld()); I; ++I) Run = *I;
	static const bool bQuiet = FString(FCommandLine::Get()).Contains(TEXT("-shots=")) && !FParse::Param(FCommandLine::Get(), TEXT("hud")) && !FParse::Param(FCommandLine::Get(), TEXT("runtest")); if (bQuiet) return;   // pictures without the display
	const float W = Canvas->SizeX, H = Canvas->SizeY, U = H / 1080; const bool bRun = Run && Run->Phase != ATitanicRun::EPhase::Idle && Run->P;
	if (const ATitanicCharacter* C = Cast<ATitanicCharacter>(GetOwningPawn()))
	{
		FString S = bRun ? Run->Hint() : FString(); if (S.IsEmpty()) S = C->Hint(); if (!S.IsEmpty()) Text(S, W / 2, H * .60f, 17, FLinearColor(.93f, .88f, .74f, .8f), true);
		if (!bRun && GetWorld()->GetTimeSeconds() < 25 && !C->bLocked) Text(TEXT("WASD gehen · Umschalt laufen · E benutzen · F Lampe · Leertaste springen/auftauchen · T Zeit raffen"), W / 2, H * .92f, 15, FLinearColor(.8f, .77f, .68f, .7f), true);
	}
	if (!bRun) return;
	 const FLinearColor Ivory(.93f, .88f, .74f, .95f), Dim(.8f, .77f, .68f, .7f), Red(.95f, .35f, .25f, .95f); const ATitanicCharacter* P = Run->P;
	auto Wrap = [&](const FString& S, int32 N) { TArray<FString> Wd, Ln; S.ParseIntoArray(Wd, TEXT(" ")); FString L; for (const FString& w : Wd) { if (L.Len() + w.Len() > N) { Ln.Add(L); L.Empty(); } L += (L.IsEmpty() ? TEXT("") : TEXT(" ")) + w; } if (!L.IsEmpty()) Ln.Add(L); return Ln; };
	if (Run->Phase != ATitanicRun::EPhase::Live)
	{
		DrawRect(FLinearColor(0, 0, 0, Run->Phase == ATitanicRun::EPhase::Intro ? .72f : .82f), 0, 0, W, H); Text(Run->Clock() + TEXT(" Uhr"), W / 2, H * .24f, 22, Dim, true); Text(Run->Title, W / 2, H * .30f, 46, Ivory, true, true); float Y = H * .42f; for (const FString& L : Wrap(Run->Body, 74)) { Text(L, W / 2, Y, 22, Ivory, true); Y += 36 * U; }
		if (Run->Phase == ATitanicRun::EPhase::Intro) { Y += 26 * U; for (const auto& S : Run->Steps) { Text(TEXT("–  ") + S.Text, W / 2, Y, 17, Dim, true); Y += 30 * U; } Text(TEXT("WASD gehen · Umschalt laufen · E benutzen · F Lampe · Leertaste springen/auftauchen · T Zeit raffen"), W / 2, H * .88f, 15, Dim, true); }
		Text(Run->Phase == ATitanicRun::EPhase::Intro ? TEXT("E – beginnen") : TEXT("E – nächste Nacht"), W / 2, H * .82f, 20, Ivory, true, true); return;
	}
	Text(Run->Clock(), 40 * U, 32 * U, 30, Ivory, false, true); Text(Run->Place(), 40 * U, 76 * U, 16, Dim);
	if (Run->Steps.IsValidIndex(Run->At))
	{
		const auto& S = Run->Steps[Run->At]; FString T = S.Text; if (S.Do == TEXT("wake")) { int32 N = 0; for (const auto& M : Run->Marks) N += M.bDone; T += FString::Printf(TEXT("  (%d/%d)"), N, Run->Marks.Num()); } if (S.Do == TEXT("stay")) T += FString::Printf(TEXT("  (%d/%d min)"), int32(Run->Stay), int32(S.Minutes)); float Y = 32 * U; for (const FString& L : Wrap(T, 62)) { Text(L, W / 2, Y, 19, Ivory, true); Y += 30 * U; }
		if (S.By > 0) { const double Left = S.By - Run->Sim->Time / 60; Text(FString::Printf(TEXT("noch %d min"), FMath::Max(0, int32(Left))), W / 2, Y, 15, Left < 5 ? Red : Dim, true); }
		for (const auto& M : Run->Marks) if (!M.bDone) { const FVector Q = Project(M.P + FVector(0, 0, 110)); if (Q.Z > 0 && Q.X > 0 && Q.X < W && Q.Y > 0 && Q.Y < H) { const double D = FVector::Dist(M.P, P->GetActorLocation()) / 100; DrawRect(FLinearColor(0, 0, 0, .5f), Q.X - 7 * U, Q.Y - 7 * U, 14 * U, 14 * U); DrawRect(FLinearColor(1, .62f, .16f, 1), Q.X - 5 * U, Q.Y - 5 * U, 10 * U, 10 * U); Text(FString::Printf(TEXT("%d m"), int32(D)), Q.X, Q.Y + 10 * U, 14, Ivory, true); } }
	}
	auto Bar = [&](const TCHAR* N, float V, float Y, const FLinearColor& C) { if (V > .985f) return; Text(N, 40 * U, H - Y * U - 8 * U, 14, Dim); DrawRect(FLinearColor(0, 0, 0, .5f), 130 * U, H - Y * U, 220 * U, 8 * U); DrawRect(V < .3f ? Red : C, 130 * U, H - Y * U, 220 * U * V, 8 * U); };
	Bar(TEXT("Atem"), P->Breath, 60, FLinearColor(.55f, .75f, .85f, .9f)); Bar(TEXT("Wärme"), P->Warmth, 90, FLinearColor(.9f, .62f, .3f, .9f)); if (!Run->Carry.IsEmpty()) Text(TEXT("trägst: ") + (Run->Carry == TEXT("vest") ? FString(TEXT("Rettungsweste")) : Run->Carry == TEXT("sack") ? FString(TEXT("Postsack")) : FString(TEXT("Koffer"))), 40 * U, 104 * U, 15, Dim);
	if (Run->NoteTime > 0) { float Y = H * .74f; for (const FString& L : Wrap(Run->Note, 70)) { Text(L, W / 2, Y, 20, FLinearColor(1, .96f, .85f, FMath::Min(1.f, Run->NoteTime)), true); Y += 32 * U; } } Text(TEXT("·"), W / 2, H / 2 - 14 * U, 18, FLinearColor(1, 1, 1, .5f), true);
}

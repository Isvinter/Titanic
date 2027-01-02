#include "TitanicEvents.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ShipSim.h"
#include "TitanicAir.h"
#include "TitanicFolk.h"
#include "Sound/SoundBase.h"
#include "TitanicCharacter.h"
#include "TitanicShip.h"
static const double Rockets[] = { 67, 72, 77, 82, 88, 94, 100, 106 };                       // eight between about 0:47 and 1:26 ship's time
ATitanicEvents::ATitanicEvents() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
USoundBase* ATitanicEvents::Sound(const FString& N) { if (TObjectPtr<USoundBase>* S = Sounds.Find(N)) return *S; USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Snd/%s.%s"), *N, *N)); Sounds.Add(N, S); return S; }
void ATitanicEvents::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>();
	Flash = NewObject<UPointLightComponent>(this); Flash->SetupAttachment(RootComponent); Flash->SetMobility(EComponentMobility::Movable); Flash->SetIntensityUnits(ELightUnits::Candelas); Flash->SetAttenuationRadius(90000); Flash->SetIntensity(0); Flash->SetLightColor(FLinearColor(.95f, .97f, 1)); Flash->SetVisibility(false); Flash->RegisterComponent();
}
void ATitanicEvents::Play(const TCHAR* N, float V, const FVector* At, float Pitch)
{
	USoundBase* S = Sound(N); if (!S || V < .01f) return; if (bUnder) { V *= .4f; Pitch *= .8f; }
	if (!At) { UGameplayStatics::PlaySound2D(this, S, V, Pitch); return; }
	APlayerCameraManager* C = UGameplayStatics::GetPlayerCameraManager(this, 0); const double D = C ? FVector::Dist(C->GetCameraLocation(), *At) / 100 : 0; if (V / (1 + D / 6) < .01) return;
	UGameplayStatics::PlaySound2D(this, S, V / (1 + D / 6), Pitch);
}
void ATitanicEvents::Loop(const TCHAR* N, float V, float Dt, const FVector*)
{
	TObjectPtr<UAudioComponent>& C = Loops.FindOrAdd(N); if (!C) { if (V < .005f) return; C = UGameplayStatics::CreateSound2D(this, Sound(N), 1, 1, 0, nullptr, false, false); if (!C) return; C->SetVolumeMultiplier(.001f); C->Play(FMath::FRand() * 3); C->ComponentTags.Add(TEXT("0")); }
	const float Cur = FCString::Atof(*C->ComponentTags[0].ToString()), New = FMath::FInterpTo(Cur, V, Dt, 2.5f); C->ComponentTags[0] = *FString::SanitizeFloat(New); C->SetVolumeMultiplier(FMath::Max(.001f, New)); C->SetPitchMultiplier(bUnder ? .75f : 1.f);
}
FString ATitanicEvents::Floor(int32 Room) const
{
	if (!Sim->Rooms.IsValidIndex(Room)) return TEXT("wood");
	const FShipRoom& R = Sim->Rooms[Room]; const FString T = R.Type.ToString();
	if (T.StartsWith(TEXT("boiler")) || T.Contains(TEXT("engine")) || T.Contains(TEXT("tunnel")) || T.Contains(TEXT("turbine")) || T.StartsWith(TEXT("casing")) || T == TEXT("spiral_hall") || T == TEXT("steering_gear")) return TEXT("steel");
	if (T.Contains(TEXT("grand_stair")) || T.StartsWith(TEXT("turkish")) || T.StartsWith(TEXT("galley")) || T.StartsWith(TEXT("dining1")) || T == TEXT("lav") || T == TEXT("bath") || T == TEXT("swimming_bath") || T.StartsWith(TEXT("pantry"))) return TEXT("tile");
	if (T == TEXT("cab1") || T == TEXT("suite") || T == TEXT("reception") || T == TEXT("lounge") || T == TEXT("reading_room") || T.StartsWith(TEXT("restaurant")) || (T == TEXT("corr") && (R.Deck == TEXT("A") || R.Deck == TEXT("B") || R.Deck == TEXT("C")))) return TEXT("carpet");
	return TEXT("wood");
}
void ATitanicEvents::Steps(ATitanicCharacter* P)
{
	const bool bRun = P->GetVelocity().Size() > 300; if (P->Stride - Stride < (bRun ? 125 : 78)) return; Stride = P->Stride; const FString K = P->FeetDepth > .04 ? FString(TEXT("water")) : Floor(P->Room);
	Play(*FString::Printf(TEXT("step_%s_%d"), *K, FMath::RandRange(0, 3)), bRun ? .55f : .32f, nullptr, FMath::FRandRange(.92f, 1.08f));
}
void ATitanicEvents::Ice(bool bLying)      // bLying: whoever joins later finds it on the deck
{
	for (UStaticMeshComponent* C : IceOnDeck) if (C) C->DestroyComponent(); IceOnDeck.Reset();
	// "Tons of ice" came down on the forward well deck, starboard side.
	auto Mesh = [](const TCHAR* K, int32 i) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_%s%d.SM_%s%d"), K, i, K, i)); }; auto Deck = [this](double X) { return 1980 + Sim->Sheer(X / 100) * 100; };
	for (int32 i = 0; i < 54; ++i)
	{
		static const float R[] = { .30f, .22f, .15f, .38f }; const int32 k = i % 9 == 0 ? 4 : 1 + i % 3; UStaticMesh* M = Mesh(TEXT("ice_lump"), k); if (!M) return; const double S = FMath::FRandRange(.45, 1.25), X = FMath::FRandRange(7800., 9000.);
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetWorldTransform(FTransform(FMath::VRand().Rotation(), FVector(X, FMath::FRandRange(700., 1230.), Deck(X) + (bLying ? 45 : 350 + FMath::FRand() * 500)), FVector(S)));
		C->SetCollisionProfileName(TEXT("PhysicsActor")); C->RegisterComponent(); C->SetSimulatePhysics(true); C->BodyInstance.SetGravityGroupIndex(1); C->SetMassOverrideInKg(NAME_None, FMath::Max(.4, 2400 * FMath::Cube(R[k - 1] * S)), true); if (!bLying) C->SetPhysicsLinearVelocity(FVector(-150, -120, 0) + FMath::VRand() * 60); IceOnDeck.Add(C);
	}
	for (int32 i = 0; i < 9; ++i) if (UStaticMesh* M = Mesh(TEXT("ice_grit"), 1 + i % 2))      // slush and splinters between them
	{
		const double X = 7880 + i * 125; UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetWorldTransform(FTransform(FRotator(0, i * 77, 0), FVector(X, FMath::FRandRange(800., 1130.), Deck(X) + .5))); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->RegisterComponent(); IceOnDeck.Add(C);
	}
}
void ATitanicEvents::Rocket(float Dt)
{
	for (double M : Rockets) if (Passed(M * 60)) { Burst = 5.2; Play(TEXT("rocket"), .8f); }
	if (Burst < -9) return; Burst -= Dt; const FVector U = Sim->Up();
	if (Burst <= 0 && Burst + Dt > 0)
	{
		const FVector At = FVector(6600, 1200, 3000) + U * 21000; UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); UMaterialInterface* Mt = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Mat/MI_rocket.MI_rocket"));
		Flash->SetWorldLocation(At); Flash->SetVisibility(true); StarV.Reset();
		for (int32 i = 0; i < 28; ++i) { if (Stars.Num() <= i) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetMaterial(0, Mt); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetVisibleInRayTracing(false); C->RegisterComponent(); Stars.Add(C); } Stars[i]->SetWorldLocation(At); Stars[i]->SetVisibility(true); StarV.Add(FMath::VRand() * FMath::FRandRange(900., 2100.)); }
	}
	if (Burst <= 0 && Stars.Num())
	{
		const double A = -Burst, F = FMath::Clamp(1 - A / 7, 0., 1.); Flash->SetIntensity(120000 * F * F * FMath::Min(1., A / .1)); if (Air) { Air->FlashAt = Flash->GetComponentLocation(); Air->FlashCd = F > 0 ? Flash->Intensity : 0; }
		for (int32 i = 0; i < Stars.Num(); ++i) { StarV[i] = StarV[i] * FMath::Exp(-Dt * .9) - U * 260 * Dt; Stars[i]->AddWorldOffset(StarV[i] * Dt); Stars[i]->SetWorldScale3D(FVector(.55 * F + .001)); if (F <= 0) Stars[i]->SetVisibility(false); }
		if (F <= 0) { Flash->SetVisibility(false); Burst = -10; }
	}
}
bool ATitanicEvents::RaftAt(const FVector& P) const { for (const UStaticMeshComponent* R : Rafts) if (FVector::Dist(R->GetComponentLocation(), P) < 420) return true; return false; }
void ATitanicEvents::Tick(float Dt)
{
	Super::Tick(Dt); ATitanicCharacter* P = Cast<ATitanicCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!Sim || !Sim->bReady || !P) return; if (!P->OnLight) P->OnLight = [this] { Play(TEXT("switch"), .45f); };
	if (Now < -1e8) Now = Sim->Time; Last = Now; Now = Sim->Time; if (Now - Last > 30) Last = Now; if (Sim->bPaused) return;
	const FVector E = P->GetActorLocation(); const FShipRoom* R = Sim->Rooms.IsValidIndex(P->Room) ? &Sim->Rooms[P->Room] : nullptr; const bool bIn = R && !R->bOut; const FString Ty = R ? R->Type.ToString() : FString(); bUnder = P->IsUnder();
	const double T = Now, Way = T < 0 ? 1 : Sim->bHit ? FMath::Exp(-T / 210) : 1, Hi = FMath::Clamp((E.Z - 1900) / 900, 0., 1.), Engine = FMath::Clamp(FMath::Abs(Sim->EngineRpm()) / 60, 0., 1.), End = Sim->Sim.breakTime > 0 ? Sim->Sim.breakTime : 1e9;
	const double Near = FMath::Clamp(1 - FVector::Dist(E, FVector(-3700, 0, 700)) / 16000, .08, 1.), Dry = bUnder ? .2 : 1;
	Loop(TEXT("engine_lp"), Engine * Near * Near * Dry, Dt); Loop(TEXT("dynamo_lp"), Sim->Power * FMath::Clamp(1 - FVector::Dist(E, FVector(-7500, 0, 400)) / 3500, 0., 1.) * .8 * Dry, Dt);
	Loop(TEXT("vent_lp"), bIn ? .5 * Sim->Power * Dry : 0, Dt); Loop(TEXT("wind_lp"), (bIn ? .05 : .9) * Way * Dry, Dt); Loop(TEXT("sea_lp"), (bIn ? .03 : .6) * Dry, Dt);
	Loop(TEXT("steam_lp"), T > 90 && T < 3300 ? (bIn ? .10 * Hi : .85) * FMath::Clamp((3300 - T) / 300, 0., 1.) * Dry : 0, Dt);
	Loop(TEXT("fire_lp"), Ty.StartsWith(TEXT("boiler_room")) && P->FeetDepth < 1 ? .8 * Dry : 0, Dt); Loop(TEXT("crowd_lp"), T > 2700 ? (T < End + 30 ? (bIn ? .10 : .5) * Hi : .55 * FMath::Exp(-(T - End - 30) / 500)) * Dry : T < 0 && (Ty.StartsWith(TEXT("dining")) || Ty == TEXT("smoking_room") || Ty == TEXT("general3")) ? .3 : 0, Dt);
	{   // the band: waltzes, at the very end the hymn
		static ATitanicFolk* Band = nullptr; if (!IsValid(Band)) Band = Cast<ATitanicFolk>(UGameplayStatics::GetActorOfClass(this, ATitanicFolk::StaticClass())); FVector B; double V = 0;
		if (Band && Band->BandAt(B)) { const double D = FVector::Dist(E, B) / 100; const int32 A = Sim->FindRoom(B); const bool bBandOut = !Sim->Rooms.IsValidIndex(A) || Sim->Rooms[A].bOut; V = (P->Room == A || (bBandOut && !bIn) ? 1. : D < 30 ? .35 : .15) / (1 + FMath::Square(D / 11)) * Dry; if (V < .004) V = 0; }
		Loop(TEXT("talk_lp"), Band && Band->Talk > 1.2 ? FMath::Min(.5, .13 * FMath::Sqrt(Band->Talk - 1)) * (bIn ? 1 : .7) * Dry : 0, Dt);
		Loop(TEXT("band_waltz_lp"), T < 8280 ? V : 0, Dt); Loop(TEXT("band_hymn_lp"), T >= 8280 ? V : 0, Dt);
	}
	Loop(TEXT("under_lp"), bUnder ? 1 : 0, Dt); Loop(TEXT("gurgle_lp"), P->FeetDepth > -.3 && bIn ? .6 : 0, Dt); Loop(TEXT("breath_lp"), !bUnder && (P->Breath < .7 || P->Warmth < .8) ? 1.2 * FMath::Max(1 - P->Breath, 1 - P->Warmth) : 0, Dt);
	double Rush = 0; for (const tsim::Link& L : Sim->Sim.links) if (FMath::Abs(L.flow) > .02 && T > 0) { const double D = FVector::Dist(E, FVector(L.pos.x, L.pos.y, L.pos.z) * 100) / 100; if (D < 45) Rush += FMath::Sqrt(FMath::Abs(L.flow)) / (1 + D * D / 30); } Loop(TEXT("rush_lp"), FMath::Min(1.2, Rush * .8) * (bUnder ? .5 : 1), Dt);
	if (P->GetCharacterMovement()->IsMovingOnGround()) Steps(P); else Stride = P->Stride;
	if (Passed(-37)) for (int32 i = 0; i < 1; ++i) Play(TEXT("bell"), .7f, nullptr); if (Passed(-36.2)) Play(TEXT("bell"), .7f); if (Passed(-35.4)) Play(TEXT("bell"), .7f); if (Passed(-24)) { const FVector B(7000, 0, 3000); Play(TEXT("telegraph"), 1, &B); }
	if (Sim->bHit && Passed(.05)) { Play(TEXT("grind"), Sim->bHeadOn ? 1.3f : float(FMath::Clamp(1.1 - FMath::Abs(E.X - 8500) / 22000, .25, 1.))); if (Sim->bHeadOn) Play(TEXT("break"), 1); Ice(false); } else if (Sim->bHit && !IceOnDeck.Num() && Now > 1 && Now < 4800) Ice(true); if (Now < 0 && IceOnDeck.Num()) { for (UStaticMeshComponent* C : IceOnDeck) if (C) C->DestroyComponent(); IceOnDeck.Reset(); } if (Sim->bHit && Passed(9)) { const FVector B(0, 0, 200); Play(TEXT("wtdoor"), 1.5f, &B); }
	if (!bBroke && Sim->IsBroken()) { bBroke = true; if (T - End < 20) Play(TEXT("break"), 1.2f); }
	if (const ATitanicShip* S = Cast<ATitanicShip>(UGameplayStatics::GetActorOfClass(this, ATitanicShip::StaticClass())); S && S->FunnelsDown != Fallen) { if (S->FunnelsDown > Fallen) Play(TEXT("break"), 1.1f, &S->LastFunnel, .8f); Fallen = S->FunnelsDown; } else if (S && S->Splashes != Plunged) { if (S->Splashes > Plunged) { const FVector M = (S->SplashA + S->SplashB) / 2; Play(TEXT("plunge"), 3.f, &M); } Plunged = S->Splashes; }
	const double Stress = FMath::Clamp((T - 1500) / 7500, 0., 1.); Creak -= Dt * (.3 + 3 * Stress);
	if (Creak < 0) { Creak = FMath::FRandRange(6., 16.); const double V = FMath::FRand(); if (T < 1200) { if (bIn) Play(*FString::Printf(TEXT("creak%d"), FMath::RandRange(0, 4)), .16f, nullptr, FMath::FRandRange(.8f, 1.1f)); } else if (V < .45) Play(*FString::Printf(TEXT("groan%d"), FMath::RandRange(0, 3)), .25f + .6f * Stress, nullptr, FMath::FRandRange(.75f, 1.1f)); else if (V < .85 || Stress < .7) Play(*FString::Printf(TEXT("creak%d"), FMath::RandRange(0, 4)), .3f + .3f * Stress, nullptr, FMath::FRandRange(.7f, 1.1f)); else Play(V < .93 ? TEXT("crash") : TEXT("thud"), .5f, nullptr, FMath::FRandRange(.85f, 1.1f)); }
	Rocket(Dt);
	if (T > 9180 && !Rafts.Num() && (T < End + 1500)) for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Gen/SM_collapsible.SM_collapsible"))); C->SetCollisionProfileName(TEXT("BlockAllDynamic")); C->RegisterComponent();
		C->SetWorldLocationAndRotation(Sim->SeaOrigin() + Sim->SeaFrame().RotateVector(FVector(i ? -1500 : 2500, i ? 3400 : -3800, i ? -20 : 32)), Sim->SeaFrame() * FQuat(FVector::UpVector, i * 2.1) * FQuat(FVector::ForwardVector, i ? 0. : UE_DOUBLE_PI)); Rafts.Add(C);
	}
	if (Rafts.Num()) for (UStaticMeshComponent* C : Rafts) C->SetWorldTransform(C->GetComponentTransform() * Sim->SeaDrift);
}

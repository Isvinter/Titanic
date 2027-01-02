#include "TitanicSea.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "ShipSim.h"
ATitanicSea::ATitanicSea()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Frame = CreateDefaultSubobject<USceneComponent>(TEXT("Frame")); Frame->SetupAttachment(RootComponent);
	auto Mk = [this](const TCHAR* N) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetupAttachment(Frame); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetMobility(EComponentMobility::Movable); return C; };
	Sea = Mk(TEXT("Sea")); Sky = Mk(TEXT("Sky")); Berg = Mk(TEXT("Berg")); Firmament = Mk(TEXT("Firmament")); Sea->SetLightingChannels(false, true, false); Firmament->SetTranslucentSortPriority(-1000);      // behind smoke and steam
	Stars = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("Starlight")); Stars->SetupAttachment(Frame); Stars->SetRelativeRotation(FRotator(-62, 40, 0)); Stars->SetIntensity(.02f); Stars->SetLightColor(FLinearColor(.72f, .82f, 1)); Stars->SetMobility(EComponentMobility::Movable); Stars->SetLightingChannels(true, true, false);      // channel 1: what shines on the sea
	SkyLight = CreateDefaultSubobject<USkyLightComponent>(TEXT("SkyLight")); SkyLight->SetupAttachment(Frame); SkyLight->SetMobility(EComponentMobility::Movable); SkyLight->SourceType = SLS_CapturedScene; SkyLight->bRealTimeCapture = true; SkyLight->SetIntensity(3.0f); SkyLight->bLowerHemisphereIsBlack = false; SkyLight->LowerHemisphereColor = FLinearColor(.0006f, .0008f, .001f);
	// Sea water by night: lamps fade out within some fifteen metres.
	Fog = CreateDefaultSubobject<UExponentialHeightFogComponent>(TEXT("Murk")); Fog->SetupAttachment(RootComponent); Fog->FogDensity = 1.6f; Fog->FogHeightFalloff = .001f; Fog->SetFogInscatteringColor(FLinearColor(.002f, .009f, .010f)); Fog->FogMaxOpacity = 1; Fog->SkyAtmosphereAmbientContributionColorScale = FLinearColor::Black; Fog->SetVisibility(false);
	Post = CreateDefaultSubobject<UPostProcessComponent>(TEXT("Post")); Post->SetupAttachment(RootComponent); Post->bUnbound = true;
	FPostProcessSettings& S = Post->Settings;
	S.bOverride_AutoExposureMinBrightness = S.bOverride_AutoExposureMaxBrightness = S.bOverride_AutoExposureBias = S.bOverride_AutoExposureSpeedUp = S.bOverride_AutoExposureSpeedDown = S.bOverride_AutoExposureMethod = true;
	S.AutoExposureMethod = AEM_Histogram; S.AutoExposureMinBrightness = -3.5f; S.AutoExposureMaxBrightness = 10; S.AutoExposureBias = -.25f; S.AutoExposureSpeedUp = 2.5f; S.AutoExposureSpeedDown = .9f;
	S.bOverride_VignetteIntensity = true; S.VignetteIntensity = .35f; S.bOverride_BloomIntensity = true; S.BloomIntensity = .55f; S.bOverride_FilmGrainIntensity = true; S.FilmGrainIntensity = .12f; S.bOverride_MotionBlurAmount = true; S.MotionBlurAmount = 0;
	S.bOverride_LumenMaxTraceDistance = false;
}
void ATitanicSea::BeginPlay()
{
	Super::BeginPlay(); Sim = GetWorld()->GetSubsystem<UShipSim>();
	auto Load = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Gen/SM_%s.SM_%s"), N, N)); };
	Sea->SetStaticMesh(Load(TEXT("env_sea"))); Sky->SetStaticMesh(Load(TEXT("env_sky"))); Berg->SetStaticMesh(Load(TEXT("env_iceberg"))); Firmament->SetStaticMesh(Load(TEXT("env_stars"))); Firmament->SetVisibleInRayTracing(false);
	if (Sea->GetStaticMesh()) SeaMat = Sea->CreateAndSetMaterialInstanceDynamic(0);
	Sky->SetVisibleInRayTracing(false); Berg->SetCastShadow(true);
	if (float Sun = 0; FParse::Value(FCommandLine::Get(), TEXT("sun="), Sun)) { Stars->SetRelativeRotation(FRotator(-32, Sun, 0)); Stars->SetIntensity(6); Stars->SetLightColor(FLinearColor(1, .95f, .88f)); SkyLight->SetIntensity(400); }      // inspection light for pictures of the outside, heading in degrees
	Tick(0);
}
// The eye: unhurried while one stays in a place, but a step through a door, a lamp switched or a plunge under water is taken in within half a second.
void ATitanicSea::AdaptEye(const FVector& View, bool bWet, float Dt)
{
	static const bool bSlow = FParse::Param(FCommandLine::Get(), TEXT("oldeye"));      // for comparison: as it was before
	const int32 R = Sim->FindRoom(View, EyeRoom); const bool bOut = !Sim->Rooms.IsValidIndex(R) || Sim->Rooms[R].bOut; const int32 State = bWet ? 2 : bOut ? 1 : 0;
	if (State != EyeState || (R != EyeRoom && !bOut) || FVector::DistSquared(View, EyeAt) > 400. * 400 || FMath::Abs(Sim->Power - EyePower) > .25f) { Haste = State != EyeState ? 1.f : FMath::Max(Haste, .6f); EyePower = Sim->Power; }
	EyeState = State; EyeRoom = R; EyeAt = View; Haste = FMath::Max(0.f, Haste - Dt / 1.6f); if (bSlow) return; const float K = FMath::Min(1.f, Haste * 2.f);
	FPostProcessSettings& S = Post->Settings; S.AutoExposureSpeedUp = FMath::Lerp(3.5f, 16.f, K); S.AutoExposureSpeedDown = FMath::Lerp(3.f, 16.f, K);
	// out of doors the night stays night, and its shadows turn blue against the lamps
	Open = FMath::FInterpTo(Open, bOut && !bWet ? 1.f : 0.f, Dt, 6.f); S.bOverride_ColorGainShadows = S.bOverride_ColorSaturation = S.bOverride_FilmToe = true; S.AutoExposureMinBrightness = FMath::Lerp(-3.5f, -3.6f, Open); S.ColorGainShadows = FMath::Lerp(FVector4(1, 1, 1, 1), FVector4(.94, .99, 1.08, 1), Open); S.ColorSaturation = FVector4(1, 1, 1, 1 + .08 * Open); S.FilmToe = .55f;
}
double ATitanicSea::Course(double T) { return 266 - 22.5 * FMath::SmoothStep(-27., 12., T) + 116.5 * FMath::SmoothStep(40., 430., T); }
void ATitanicSea::Tick(float Dt)
{
	Super::Tick(Dt); if (!Sim || !Sim->bReady) return;
	const double T = Sim->Time, V0 = 22.5 * .5144;                                      // way before the impact, coasting afterwards
	Run = T < 0 ? V0 * T : 0; const double Tau = 210; if (T >= 0) Run = V0 * .92 * Tau * (1 - FMath::Exp(-T / Tau));
	SetActorLocationAndRotation(Sim->SeaOrigin(), Sim->SeaFrame());
	FVector View = FVector::ZeroVector; FRotator R; if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(View, R);
	const FVector L = GetActorTransform().InverseTransformPosition(View); Sky->SetRelativeLocation(FVector(L.X, L.Y, 0)); Sea->SetRelativeLocation(FVector(FMath::GridSnap(L.X, 3000.), FMath::GridSnap(L.Y, 3000.), 0));
	const double Bx = 88 - Run, By = Sim->bHeadOn ? 0 : 47 + 3 * FMath::Clamp(-T / 30, 0., 6.) + (Sim->bHit ? 0 : 25);
	// The stars of that night: the sphere in equatorial axes (gen_stars.py) turned by the sidereal time on board, the latitude and the course.
	const double Swing = T > 40 ? Course(T) - Course(40) : 0, Th = FMath::DegreesToRadians(192.943 + 360.98564736629 * T / 86400), Ph = FMath::DegreesToRadians(41.77), Hd = FMath::DegreesToRadians(Course(T)); const double Ct = FMath::Cos(Th), St = FMath::Sin(Th), Cp = FMath::Cos(Ph), Sp = FMath::Sin(Ph), Ch = FMath::Cos(Hd), Sh = FMath::Sin(Hd);
	auto Ship = [Ch, Sh](double N, double E, double U) { return FVector(N * Ch + E * Sh, -N * Sh + E * Ch, U); };
	const FQuat Q = FMatrix(Ship(-Sp * Ct, -St, Cp * Ct), Ship(Sp * St, -Ct, -Cp * St), Ship(Cp, 0, Sp), FVector::ZeroVector).ToQuat(); Firmament->SetRelativeLocationAndRotation(Sky->GetRelativeLocation(), Q); Firmament->SetCustomPrimitiveDataVector3(0, Q.UnrotateVector(FVector::UpVector));
	Berg->SetRelativeLocationAndRotation(FRotator(0, -Swing, 0).RotateVector(FVector(Bx * 100, By * 100, 0)), FRotator(0, -Swing, 0)); Berg->SetVisibility(FMath::Abs(Bx) < 9000);
	if (SeaMat)
	{
		const FQuat W = Firmament->GetComponentQuat(); SeaMat->SetVectorParameterValue(TEXT("StarX"), FLinearColor(W.GetAxisX())); SeaMat->SetVectorParameterValue(TEXT("StarY"), FLinearColor(W.GetAxisY())); SeaMat->SetVectorParameterValue(TEXT("StarZ"), FLinearColor(W.GetAxisZ())); SeaMat->SetVectorParameterValue(TEXT("StarU"), FLinearColor(GetActorQuat().GetUpVector()));
		SeaMat->SetScalarParameterValue(TEXT("Run"), float(FMath::Fmod(Run, 23000.))); const FVector At = Sea->GetRelativeLocation() / 100; const double Sw = FMath::DegreesToRadians(Swing); SeaMat->SetVectorParameterValue(TEXT("At"), FLinearColor(At.X, At.Y, FMath::Cos(Sw), FMath::Sin(Sw))); SeaMat->SetScalarParameterValue(TEXT("Way"), T < 0 || !Sim->bHit ? 1.f : float(FMath::Exp(-T / Tau)));
		const FTransform O = Sim->PartTransform(Sim->RefPart ^ 1).Inverse(); const FMatrix M = O.ToMatrixNoScale(); SeaMat->SetScalarParameterValue(TEXT("Broken"), Sim->IsBroken() ? 1.f : 0.f); SeaMat->SetScalarParameterValue(TEXT("Ref"), Sim->RefPart ? -1.f : 1.f);
		for (int32 i = 0; i < 3; ++i) SeaMat->SetVectorParameterValue(*FString::Printf(TEXT("Other%d"), i), FLinearColor(M.M[0][i], M.M[1][i], M.M[2][i], M.M[3][i]));
	}
	const bool bU = Sim->DepthAt(View) > 0; AdaptEye(View, bU, Dt);
	if (bU != bUnder)
	{
		bUnder = bU; FPostProcessSettings& S = Post->Settings; S.bOverride_SceneColorTint = S.bOverride_VignetteIntensity = true; S.SceneColorTint = bU ? FLinearColor(.45f, .85f, .85f) : FLinearColor::White; S.VignetteIntensity = bU ? 1.1f : .35f;
		Fog->SetVisibility(bU);
	}
}

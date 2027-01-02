#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TitanicSea.generated.h"
class UShipSim; class UStaticMeshComponent; class UMaterialInstanceDynamic; class UPostProcessComponent; class UDirectionalLightComponent; class USkyLightComponent; class UExponentialHeightFogComponent;
/** Flat calm sea, starlit sky and the iceberg. Everything outside the ship turns with the sea frame. */
UCLASS()
class TITANIC_API ATitanicSea : public AActor
{
	GENERATED_BODY()
public:
	ATitanicSea(); virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	/** Distance run along the ship's heading, metres; moves water pattern and iceberg. */
	double Run = 0;
	/** True course, degrees from north: west at 22 knots, two points to port before the berg, and once stopped she swung round until her head lay north (Rowe, Boxhall). */
	static double Course(double T);
	UPROPERTY() TObjectPtr<UPostProcessComponent> Post;
private:
	UPROPERTY() TObjectPtr<USceneComponent> Frame; UPROPERTY() TObjectPtr<UStaticMeshComponent> Sea; UPROPERTY() TObjectPtr<UStaticMeshComponent> Sky; UPROPERTY() TObjectPtr<UStaticMeshComponent> Berg; UPROPERTY() TObjectPtr<UStaticMeshComponent> Firmament;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> SeaMat; UPROPERTY() TObjectPtr<USkyLightComponent> SkyLight; UPROPERTY() TObjectPtr<UDirectionalLightComponent> Stars; UPROPERTY() TObjectPtr<UShipSim> Sim; bool bUnder = false;
	UPROPERTY() class UExponentialHeightFogComponent* Fog; int32 EyeState = -1, EyeRoom = -1; FVector EyeAt = FVector::ZeroVector; float EyePower = 1, Haste = 1, Open = 0; void AdaptEye(const FVector& View, bool bWet, float Dt);
};

#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TitanicShip.generated.h"
class UShipSim; class UStaticMesh; class UStaticMeshComponent; class UPointLightComponent; class UInstancedStaticMeshComponent; class UProceduralMeshComponent; class UMaterialParameterCollection;

/** Builds the ship from Data/level.json: structure, doors, fittings, lamps, loose objects, water in the rooms. */
UCLASS()
class TITANIC_API ATitanicShip : public AActor
{
	GENERATED_BODY()
public:
	ATitanicShip();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Toggle the door nearest to the view ray; false if none in reach. */
	bool UseDoor(const FVector& Eye, const FVector& Dir); int32 DoorAt(const FVector& Eye, const FVector& Dir) const; int32 DoorHeld(int32 Door) const;   // held: 0 free, 1 shut from the bridge, 2 water leans on it
	void SetDoor(int32 Door, bool bOpen, bool bSnap = false);
	UPROPERTY() TObjectPtr<USceneComponent> Part[2];
	/** Number of the lifeboat being filled within reach of P (0: none); Side -1 port, +1 starboard. */
	int32 BoatAt(const FVector& P, double& Side, double& SecondsLeft) const;
	/** First lifeboat still to leave: place on the boat deck in Unreal space. */
	bool NextBoat(int32 SideWanted, FVector& P, int32& No, double& SecondsLeft) const;
	/** Puts both hull parts where the simulation has them; also needed once after a restart. */
	void SyncParts();
	/** Loose objects simulated now and how many of them left their place by more than 30 cm. */
	UPROPERTY() TObjectPtr<class UPhysicalMaterial> Slip;   // wood and leather on linoleum: starts to slide at about 20 degrees
	void LooseState(int32& Awake, int32& Moved) const { Awake = Moved = 0; for (const FLoose& L : Loose) if (L.Body) { ++Awake; Moved += FVector::Dist(L.Body->GetComponentLocation(), L.Home.GetLocation()) > 30; } }
	int32 NumLoose() const { return Loose.Num(); }
	/** Under a falling funnel? And how many have come down so far, the last one where. */
	bool Crushed(const FVector& P) const; int32 FunnelsDown = 0, Splashes = 0; FVector LastFunnel = FVector::ZeroVector, SplashA = FVector::ZeroVector, SplashB = FVector::ZeroVector;
	/** World transform of funnel i while it still stands. */
	bool FunnelAt(int32 i, FTransform& Out) const; FVector PartWorld(int32 P, const FVector& Local) const; static double BreakX();
	/** Cabins whose people sleep: lamps out until the given second or until somebody throws the switch. */
	void SleepIn(int32 Room, double Until) { FNight& N = Night.FindOrAdd(Room); N.Until = Until; N.Hand = -1; LampClock = 0; } bool Dark(int32 Room) const; void Switch(int32 Room, bool bOn) { Night.FindOrAdd(Room).Hand = bOn; LampClock = 0; }
	/** The thrown-back blanket of the bed at L (ship space, cm) lies there or is away, because somebody sleeps under it. */
	void Cover(const FVector& L, bool bUpper, bool bThere);
private:
	struct FCover { UInstancedStaticMeshComponent* Ism; int32 Index; FTransform Home; bool bUpper; }; TArray<FCover> Covers;
	struct FNight { double Until = -1e9; int32 Hand = -1; bool bOut = false; }; TMap<int32, FNight> Night; struct FFixture { UInstancedStaticMeshComponent* Ism; int32 Index, Room; }; TArray<FFixture> Fixtures;
	struct FDoorLeaf { UStaticMeshComponent* C; int32 Door; FVector Base; float Closed, Swing, Cur; };
	struct FLoose { UInstancedStaticMeshComponent* Ism; int32 Index; UStaticMesh* Mesh; FTransform Home; float Mass; int32 PartIdx; float Volume; UStaticMeshComponent* Body = nullptr; double Asleep = 0; bool bLamp = false; }; void Unlit(UStaticMeshComponent* C, bool bOut);
	struct FSpin { UStaticMeshComponent* C; FVector Base; FQuat Turn; int32 Kind; };
	struct FThrow { UStaticMeshComponent* Crank, *Rod, *Cross, *VRod, *VTop; FVector Base; FQuat Turn; double X, XV, Phase; };
	struct FFunnel { UStaticMeshComponent* C; int32 PartIdx; FVector Home, Base; FQuat Q = FQuat::Identity; FVector W = FVector::ZeroVector, V = FVector::ZeroVector; int32 Phase = 0; bool bSplash = false; };   // 0 stands, 1 topples about its foot, 2 lies on the deck and slides, 3 in the sea, 4 gone
	struct FLamp { FVector Pos; float Lumen; FLinearColor Color; float Radius; int32 Room, PartIdx; bool bFire = false; };
	struct FFire { UInstancedStaticMeshComponent* Ism; int32 Index, Room, PartIdx; FTransform Home; bool bOut = false; };
	struct FBoat { UStaticMeshComponent* C; int32 No; FVector P; double Side, T; int32 PartIdx; FVector Foot[2]; UStaticMeshComponent* Arm[2], *Fall[2], *Block[2]; TArray<UStaticMeshComponent*> Crowd, Oars; TArray<FVector> Lock; int32 Aboard = 0; bool bOpen = false; double Hang = 0; };
	UStaticMesh* Mesh(const FString& Name); UStaticMeshComponent* AddMesh(UStaticMesh*, int32 PartIdx, const FTransform&, bool bCollide = true);
	UPROPERTY() TArray<UStaticMeshComponent*> Torn;            // ragged plating at the break
	void BuildStructure(); void BuildDoors(); void BuildProps(); void BuildLamps(); void BuildBoats(); bool Watched(const FVector& P, double Near) const; void TickBoats(); void AddEngine(const FTransform& T, int32 PartIdx); void TickEngines(float Dt);
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Aerial; TArray<FFunnel> Funnels; double FunnelClock = -1e9; void TickFunnels();
	void TickDoors(float Dt); void TickLoose(float Dt); void TickLamps(float Dt); void TickWater(float Dt); void ApplyGravity();
	FVector ViewPoint() const; TArray<uint8> Glow; UPROPERTY() TObjectPtr<class UTexture2D> RoomGlow; void TickGlow();      // one texel per room: what shines out of its ports
	UPROPERTY() TObjectPtr<UShipSim> Sim; UPROPERTY() TMap<FString, TObjectPtr<UStaticMesh>> Meshes; UPROPERTY() TObjectPtr<UProceduralMeshComponent> Water; UPROPERTY() TObjectPtr<UMaterialParameterCollection> MPC;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> LightPool;
	struct FFar { UPointLightComponent* C; TArray<int32> Lamps; }; TArray<FFar> FarLights; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> FarPool;      // lamps of the open decks seen from afar, a dozen metres to a light
	TArray<FDoorLeaf> Leaves; TArray<FLoose> Loose; TArray<FLamp> Lamps; TArray<FFire> Fires; bool Drowned(const FVector& P, int32 Room, int32 PartIdx) const; TArray<FBoat> Boats; TArray<FThrow> Throws; TArray<FSpin> Spins; double SpinAngle[3] = { 0, 0, 0 }, DynamoRpm = 325; double CrankAngle = 0; bool bPosed = false; TMap<int32, int32> LampSlot; TArray<int32> SlotLamp; int32 LooseCursor = 0; float LastPower = -1; double LampClock = 0, WaterClock = 0;
};

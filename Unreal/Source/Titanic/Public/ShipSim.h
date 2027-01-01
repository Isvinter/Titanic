#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "RoomFlow.h"
#include "TitanicSim.h"
#include "ShipSim.generated.h"

DECLARE_LOG_CATEGORY_EXTERN(LogTitanic, Log, All);

/** One room of the deck plan. Ship metres. */
struct FShipRoom
{
	int32 Id = 0, Node = -2;            // Node: -1 open to the sea, -2 none
	FName Deck, Type;
	double X0 = 0, X1 = 0, Y0 = 0, Y1 = 0, Z0 = 0, Height = 2.4;   // Z0 at the middle, sheer included
	bool bHullP = false, bHullS = false, bOut = false, bOpen = false;
	double End[2] = { -1e9, -1e9 };     // surface height where the room passes openly into its neighbour at X0 / X1; -1e9: closed end
	/** Water surface at length X (m): the room's level, drawn towards the passage where water runs over into the next compartment. */
	double LevelAt(double X, double Floor) const;
	double Level = -1e9;                // height of the water surface above the sea, metres
	TArray<int32> Doors;
};
struct FShipDoor { int32 Id = 0, A = 0, B = 0; FVector Pos; bool bAxisX = true; double W = 1, H = 2; FName Class, Deck, Bulkhead; bool bOpen = false; int32 Face = 0, Slide = 1; };   // Face/Slide: bulkhead door on rails, on which side of the bulkhead and which way it runs
struct FShipLadder { FVector Pos; double Z0 = 0, Z1 = 0; FVector2D Foot, Exit; double Rake = 0; FVector2D At(double Z) const { return FVector2D(Pos.X + Rake * (FMath::Clamp(Z, Z0, Z1) - Z0), Pos.Y); } };   // Foot/Exit: free standing places at the lower and upper end

/** Owns the flooding simulation and the ship-frame/sea-frame conversions. Unreal space = ship space x 100; the part the player is on rests. */
UCLASS()
class TITANIC_API UShipSim : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase&) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type T) const override { return T == EWorldType::Game || T == EWorldType::PIE; }
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UShipSim, STATGROUP_Tickables); }

	static FString DataDir();
	/** Seconds after the impact; negative while the ship is still under way. */
	double Time = -60;
	double TimeScale = 1;
	bool bPaused = false;
	void AdvanceTo(double Seconds);
	/** Back to the intact ship, one minute before the impact. */
	void Restart();

	/** Helm order in seconds before the historical impact (25.1 s is what happened); sets the damage from the collision model. turn 0 = hold the course. */
	void Strike(double Lead = 25.1, double Turn = -1);
	static constexpr double HelmLead = 25.1; double Lead = HelmLead; bool bHit = true, bHeadOn = false; double StrikeSeconds = 5.3;
	/** Shaking of the hull 0..1: engines, ice contact, break-up. */
	double Shock() const;
	int32 RefPart = 0;                                  // part at rest (0 bow or whole ship, 1 stern)
	/** Chooses the part that rests in Unreal space: the one carrying P. Called at the break and by the camera automation. */
	void PickPart(const FVector& P) { RefPart = IsBroken() && P.X < XBreakCm ? 1 : 0; bPicked = IsBroken(); UpdateFrame(); }
	static constexpr double XBreakCm = -500; bool bPicked = false;
	bool IsBroken() const { return Sim.bodies.size() > 1; }
	const tsim::Body& Body(int32 Part) const { return Sim.bodies[FMath::Min<int32>(Part, Sim.bodies.size() - 1)]; }
	FVector Up() const { return UpDir; }
	FVector SeaOrigin() const { return SeaPoint; }      // a point of the sea surface, Unreal space
	FQuat SeaFrame() const { return SeaQuat; }          // sea axes (x = heading) in Unreal space
	FTransform PartTransform(int32 Part) const;         // ship space of that part -> Unreal space
	double Height(const FVector& P) const { return FVector::DotProduct(P - SeaPoint, UpDir) / 100; }  // metres above the sea

	int32 FindRoom(const FVector& P, int32 Hint = -1) const;     // Unreal space, whole ship / resting part
	/** Water surface height (metres above the sea) valid at P: the room's own level or the open sea. */
	double WaterLevelAt(const FVector& P, int32* OutRoom = nullptr) const;
	double DepthAt(const FVector& P) const { return WaterLevelAt(P) - Height(P); }
	double HullHalf(double X, double Z) const { return Sim.hull.half(X, Z); }
	double Sheer(double X) const { return Sim.sheer(X); }

	float Power = 1;                                    // electric supply 0..1 incl. flicker
	double TrimDeg() const { return FMath::RadiansToDegrees(Body(RefPart).pose.pitch); }
	double HeelDeg() const { return FMath::RadiansToDegrees(Body(RefPart).pose.roll); }

	tsim::Simulation Sim; tsim::RoomFlow Flow;             // Flow: same indices as Rooms, doors in front of the permanent openings
	/** Moves a point that drifts with the sea (swimmers, flotsam) along with this frame's change of the resting part's attitude. */
	FTransform SeaDrift = FTransform::Identity;
	/** Difference of the water levels on both sides of a door above its sill, metres. */
	double DoorHead(int32 Door) const;
	double EngineRpm() const;                                   // reciprocating engines, ahead positive
	TArray<FShipRoom> Rooms; TArray<FShipDoor> Doors; TArray<FShipLadder> Ladders;
	TSharedPtr<class FJsonObject> Level;
	bool bReady = false;
private:
	struct FBulkLink { int32 Link; double Width; int32 OpenAtStart; TArray<int32> Doors; }; TArray<FBulkLink> BulkLinks; double FlowDebt = 0; FTransform LastSea = FTransform::Identity; int32 LastRef = 0;
	TMap<int32, double> BaseWidth; tsim::Simulation Fresh; void BuildFlow(); void UpdateFlow(double Dt); void UpdateFrame(); void UpdatePower(float Dt); void UpdateRooms();
	FVector UpDir = FVector::UpVector, SeaPoint = FVector::ZeroVector; FQuat SeaQuat = FQuat::Identity;
	TMap<FIntVector, TArray<int32>> Cells; double Debt = 0;
};

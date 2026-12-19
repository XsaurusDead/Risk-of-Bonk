#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "QZTypes.h"
#include "QZVisuals.h"
#include "QZBoard.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UTextRenderComponent;
class UPointLightComponent;

/** One space of a board. Paths are directed: Next holds where you can walk from here. */
struct FQZNode
{
	FVector Location = FVector::ZeroVector;
	TArray<int32> Next;
	EQZSpace Type = EQZSpace::Blue;
	int32 Partner = INDEX_NONE;   // wormhole partner
	int32 Zone = 0;               // 0 = main path, 1 = risky side path (more comets / black holes)
	bool bSunSide = false;        // board 3: hit by the solar eruption
	bool bFixedType = false;      // type set by the layout, not randomized
};

enum class EQZTheme : uint8
{
	Moon,
	Asteroids,
	BlackHole,
	Sun
};

struct FQZLayout
{
	FString Name;
	FString Description;
	FString EventName;
	FString EventDescription;
	int32 EventEvery = 3;     // board event every N rounds
	EQZTheme Theme = EQZTheme::Moon;
	int32 Start = 0;
	TArray<FQZNode> Nodes;
	FLinearColor Accent = FLinearColor::White;
};

/** Builds the (deterministic) layout of a board. Implemented in QZBoardLayouts.cpp. */
void QZBuildLayout(int32 BoardId, FQZLayout& Out);

/**
 * The game board. Server and clients build identical geometry from the replicated BoardId;
 * dynamic state (space types, traps, golden planet) is replicated on top.
 * Also builds the whole environment: lights, star field, planets, post process.
 */
UCLASS()
class QUIZMOS_API AQZBoard : public AActor
{
	GENERATED_BODY()

public:
	AQZBoard();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	// ---- server ----
	void InitBoard(int32 InBoardId);
	void SetSpaceType(int32 Index, EQZSpace Type);
	void SetGolden(int32 Index);
	void SetTrap(int32 Index, int32 OwnerSlot);
	void ClearTraps();
	void ResetTypes();

	// ---- queries (valid on server and clients once IsReady) ----
	bool IsReady() const { return Layout.Nodes.Num() > 0; }
	int32 Num() const { return Layout.Nodes.Num(); }
	bool IsValidSpace(int32 Index) const { return Layout.Nodes.IsValidIndex(Index); }
	FVector GetSpaceLocation(int32 Index) const;
	FVector GetStandLocation(int32 Index, int32 Slot) const;
	const TArray<int32>& GetNext(int32 Index) const;
	TArray<int32> GetPrev(int32 Index) const;
	EQZSpace GetType(int32 Index) const;
	int32 GetPartner(int32 Index) const;
	int32 GetTrap(int32 Index) const;
	bool IsSunSide(int32 Index) const;
	int32 GetStart() const { return Layout.Start; }
	int32 GetGolden() const { return GoldenSpace; }
	/** Steps along the directed graph (shops do not count). Large number if unreachable. */
	int32 Distance(int32 From, int32 To) const;
	const FQZLayout& GetLayout() const { return Layout; }
	FVector GetCenter() const { return BoundsCenter; }
	float GetRadius() const { return BoundsRadius; }
	int32 GetBuildVersion() const { return BuildVersion; }
	FVector GetGoldenPlanetLocation() const;

	UPROPERTY(ReplicatedUsing = OnRep_BoardId)
	int32 BoardId = -1;

	UPROPERTY(ReplicatedUsing = OnRep_Types)
	TArray<uint8> Types;

	UPROPERTY(ReplicatedUsing = OnRep_Traps)
	TArray<int8> Traps;

	UPROPERTY(ReplicatedUsing = OnRep_Golden)
	int32 GoldenSpace = INDEX_NONE;

	static constexpr float SpaceRadius = 75.f;
	static constexpr float StandHeight = 14.f;

protected:
	UFUNCTION() void OnRep_BoardId();
	UFUNCTION() void OnRep_Types();
	UFUNCTION() void OnRep_Traps();
	UFUNCTION() void OnRep_Golden();

private:
	struct FSpaceVisual
	{
		TObjectPtr<UStaticMeshComponent> Disc = nullptr;
		TObjectPtr<UStaticMeshComponent> Rim = nullptr;
		TObjectPtr<USceneComponent> Icon = nullptr;
		TObjectPtr<USceneComponent> Trap = nullptr;
		EQZSpace ShownType = EQZSpace::Start;
		int32 ShownTrap = -2;
	};

	struct FSpinner
	{
		TWeakObjectPtr<USceneComponent> Comp;
		FRotator Rate = FRotator::ZeroRotator;
		FVector BaseLocation = FVector::ZeroVector;
		float BobAmplitude = 0.f;
		float BobSpeed = 1.f;
		float Phase = 0.f;
	};

	void EnsureLayout();
	void RebuildVisuals();
	void ClearVisuals();
	void BuildEnvironment();
	void BuildThemeDecor();
	void BuildStars();
	void BuildPaths();
	void BuildSpaces();
	void RefreshSpace(int32 Index);
	void BuildSpaceIcon(int32 Index, EQZSpace Type, USceneComponent* Parent);
	void BuildGoldenPlanet();
	void UpdateGoldenPlanet(bool bSnap);
	void UpdatePathArrows();
	void AddSpinner(USceneComponent* Comp, const FRotator& Rate, float BobAmplitude = 0.f, float BobSpeed = 1.f);
	UStaticMeshComponent* AddPlanet(const FVector& Location, float Radius, const FLinearColor& Color, bool bRing,
		const FLinearColor& RingColor, float Glow = 0.f);
	void AddAsteroidCloud(const FVector& Center, float Radius, float Thickness, int32 Count, const FLinearColor& Color, int32 Seed);

	FQZLayout Layout;
	int32 LayoutBoardId = -1;
	int32 VisualBoardId = -1;
	int32 BuildVersion = 0;
	FVector BoundsCenter = FVector::ZeroVector;
	float BoundsRadius = 3000.f;

	UPROPERTY(Transient)
	FQZMatCache Mats;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UActorComponent>> Built;

	TArray<FSpaceVisual> SpaceVisuals;
	TArray<FSpinner> Spinners;

	UPROPERTY(Transient) TObjectPtr<USceneComponent> GoldenRoot;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> GoldenBeam;
	FVector GoldenCurrent = FVector::ZeroVector;
	bool bGoldenPlaced = false;

	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> PathArrows;
	int32 ShownArrowSerial = -1;

	float Time = 0.f;
};

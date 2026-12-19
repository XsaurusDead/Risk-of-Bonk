#include "QZBoard.h"

#include "QZGameState.h"
#include "QZPlayerState.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Net/UnrealNetwork.h"

namespace
{
	const FLinearColor Gold(1.f, 0.72f, 0.12f);
	const FLinearColor DarkMetal(0.06f, 0.065f, 0.08f);

	/** Rotation for a TextRender lying flat on a space, readable for someone walking along Dir. */
	FRotator FlatTextRotation(const FVector& Dir)
	{
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X)) + 180.f;
		return FRotator(90.f, Yaw, 0.f);
	}
}

AQZBoard::AQZBoard()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	bAlwaysRelevant = true;
	SetReplicatingMovement(false);

	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Movable);
	SetRootComponent(Root);
}

void AQZBoard::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AQZBoard, BoardId);
	DOREPLIFETIME(AQZBoard, Types);
	DOREPLIFETIME(AQZBoard, Traps);
	DOREPLIFETIME(AQZBoard, GoldenSpace);
}

void AQZBoard::BeginPlay()
{
	Super::BeginPlay();
	if (BoardId >= 0)
	{
		EnsureLayout();
		RebuildVisuals();
	}
}

// ---------------------------------------------------------------------------------------------
// Server API
// ---------------------------------------------------------------------------------------------

void AQZBoard::InitBoard(int32 InBoardId)
{
	BoardId = FMath::Clamp(InBoardId, 0, QZ::NumBoards - 1);
	EnsureLayout();
	Traps.Init(-1, Layout.Nodes.Num());
	GoldenSpace = INDEX_NONE;
	ResetTypes();      // only refreshes visuals that already belong to this board
	RebuildVisuals();  // builds them when the board changed
}

void AQZBoard::ResetTypes()
{
	Types.SetNum(Layout.Nodes.Num());
	for (int32 i = 0; i < Layout.Nodes.Num(); ++i)
	{
		Types[i] = static_cast<uint8>(Layout.Nodes[i].Type);
	}
	OnRep_Types();
}

void AQZBoard::SetSpaceType(int32 Index, EQZSpace Type)
{
	if (Types.IsValidIndex(Index))
	{
		Types[Index] = static_cast<uint8>(Type);
		RefreshSpace(Index);
	}
}

void AQZBoard::SetGolden(int32 Index)
{
	GoldenSpace = Index;
	OnRep_Golden();
}

void AQZBoard::SetTrap(int32 Index, int32 OwnerSlot)
{
	if (Traps.IsValidIndex(Index))
	{
		Traps[Index] = static_cast<int8>(OwnerSlot);
		RefreshSpace(Index);
	}
}

void AQZBoard::ClearTraps()
{
	Traps.Init(-1, Layout.Nodes.Num());
	OnRep_Traps();
}

// ---------------------------------------------------------------------------------------------
// Replication
// ---------------------------------------------------------------------------------------------

void AQZBoard::OnRep_BoardId()
{
	EnsureLayout();
	RebuildVisuals();
}

void AQZBoard::OnRep_Types()
{
	EnsureLayout();
	if (VisualBoardId != BoardId || SpaceVisuals.Num() != Layout.Nodes.Num())
	{
		return; // visuals of another board - RebuildVisuals takes care of it
	}
	for (int32 i = 0; i < SpaceVisuals.Num(); ++i)
	{
		RefreshSpace(i);
	}
}

void AQZBoard::OnRep_Traps()
{
	OnRep_Types();
}

void AQZBoard::OnRep_Golden()
{
	UpdateGoldenPlanet(!bGoldenPlaced);
}

// ---------------------------------------------------------------------------------------------
// Queries
// ---------------------------------------------------------------------------------------------

void AQZBoard::EnsureLayout()
{
	if (BoardId < 0 || LayoutBoardId == BoardId)
	{
		return;
	}
	QZBuildLayout(BoardId, Layout);
	LayoutBoardId = BoardId;

	FVector Sum = FVector::ZeroVector;
	for (const FQZNode& N : Layout.Nodes)
	{
		Sum += N.Location;
	}
	BoundsCenter = Layout.Nodes.Num() > 0 ? Sum / Layout.Nodes.Num() : FVector::ZeroVector;
	BoundsRadius = 500.f;
	for (const FQZNode& N : Layout.Nodes)
	{
		BoundsRadius = FMath::Max(BoundsRadius, FVector::Dist2D(N.Location, BoundsCenter));
	}
	BoundsCenter += GetActorLocation();
}

FVector AQZBoard::GetSpaceLocation(int32 Index) const
{
	return Layout.Nodes.IsValidIndex(Index) ? GetActorLocation() + Layout.Nodes[Index].Location : GetActorLocation();
}

FVector AQZBoard::GetStandLocation(int32 Index, int32 Slot) const
{
	const float Angle = FMath::DegreesToRadians(45.f + 90.f * (Slot % 4));
	return GetSpaceLocation(Index) + FVector(FMath::Cos(Angle) * 36.f, FMath::Sin(Angle) * 36.f, StandHeight);
}

const TArray<int32>& AQZBoard::GetNext(int32 Index) const
{
	static const TArray<int32> Empty;
	return Layout.Nodes.IsValidIndex(Index) ? Layout.Nodes[Index].Next : Empty;
}

TArray<int32> AQZBoard::GetPrev(int32 Index) const
{
	TArray<int32> Out;
	for (int32 i = 0; i < Layout.Nodes.Num(); ++i)
	{
		if (Layout.Nodes[i].Next.Contains(Index))
		{
			Out.Add(i);
		}
	}
	return Out;
}

EQZSpace AQZBoard::GetType(int32 Index) const
{
	if (Types.IsValidIndex(Index))
	{
		return static_cast<EQZSpace>(Types[Index]);
	}
	return Layout.Nodes.IsValidIndex(Index) ? Layout.Nodes[Index].Type : EQZSpace::Blue;
}

int32 AQZBoard::GetPartner(int32 Index) const
{
	return Layout.Nodes.IsValidIndex(Index) ? Layout.Nodes[Index].Partner : INDEX_NONE;
}

int32 AQZBoard::GetTrap(int32 Index) const
{
	return Traps.IsValidIndex(Index) ? Traps[Index] : -1;
}

bool AQZBoard::IsSunSide(int32 Index) const
{
	return Layout.Nodes.IsValidIndex(Index) && Layout.Nodes[Index].bSunSide;
}

int32 AQZBoard::Distance(int32 From, int32 To) const
{
	constexpr int32 Unreachable = 9999;
	if (!IsValidSpace(From) || !IsValidSpace(To))
	{
		return Unreachable;
	}
	if (From == To)
	{
		return 0;
	}
	// 0-1 BFS: entering a shop costs nothing, every other space costs one step.
	TArray<int32> Dist;
	Dist.Init(Unreachable, Layout.Nodes.Num());
	TArray<int32> Deque;
	Dist[From] = 0;
	Deque.Add(From);
	while (Deque.Num() > 0)
	{
		const int32 Cur = Deque[0];
		Deque.RemoveAt(0);
		for (int32 N : Layout.Nodes[Cur].Next)
		{
			const int32 Cost = QZ::SpaceCounts(GetType(N)) ? 1 : 0;
			if (Dist[Cur] + Cost < Dist[N])
			{
				Dist[N] = Dist[Cur] + Cost;
				if (Cost == 0)
				{
					Deque.Insert(N, 0);
				}
				else
				{
					Deque.Add(N);
				}
			}
		}
	}
	return Dist[To];
}

FVector AQZBoard::GetGoldenPlanetLocation() const
{
	return GoldenRoot ? GoldenRoot->GetComponentLocation() : GetSpaceLocation(GoldenSpace) + FVector(0, 0, 220.f);
}

// ---------------------------------------------------------------------------------------------
// Visual building
// ---------------------------------------------------------------------------------------------

void AQZBoard::ClearVisuals()
{
	for (UActorComponent* C : Built)
	{
		if (IsValid(C))
		{
			C->DestroyComponent();
		}
	}
	Built.Reset();
	SpaceVisuals.Reset();
	Spinners.Reset();
	PathArrows.Reset();
	GoldenRoot = nullptr;
	GoldenBeam = nullptr;
	bGoldenPlaced = false;
	ShownArrowSerial = -1;
	Mats.Map.Reset();
}

void AQZBoard::RebuildVisuals()
{
	if (GetNetMode() == NM_DedicatedServer || !IsReady() || VisualBoardId == BoardId)
	{
		return;
	}
	ClearVisuals();
	VisualBoardId = BoardId;
	++BuildVersion;

	BuildEnvironment();
	BuildStars();
	BuildThemeDecor();
	BuildPaths();
	BuildSpaces();
	BuildGoldenPlanet();
	UpdateGoldenPlanet(true);
}

void AQZBoard::AddSpinner(USceneComponent* Comp, const FRotator& Rate, float BobAmplitude, float BobSpeed)
{
	if (!Comp)
	{
		return;
	}
	FSpinner S;
	S.Comp = Comp;
	S.Rate = Rate;
	S.BaseLocation = Comp->GetRelativeLocation();
	S.BobAmplitude = BobAmplitude;
	S.BobSpeed = BobSpeed;
	S.Phase = FMath::FRand() * 6.28f;
	Spinners.Add(S);
}

void AQZBoard::BuildEnvironment()
{
	USceneComponent* Root = GetRootComponent();

	// Fixed exposure: space is mostly black, auto exposure would blow everything up.
	UPostProcessComponent* PP = NewObject<UPostProcessComponent>(this);
	PP->SetupAttachment(Root);
	PP->bUnbound = true;
	FPostProcessSettings& S = PP->Settings;
	S.bOverride_AutoExposureMethod = true;
	S.AutoExposureMethod = EAutoExposureMethod::AEM_Manual;
	S.bOverride_AutoExposureBias = true;
	S.AutoExposureBias = 0.f;
	S.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
	S.AutoExposureApplyPhysicalCameraExposure = 0;
	S.bOverride_BloomIntensity = true;
	S.BloomIntensity = 0.9f;
	S.bOverride_VignetteIntensity = true;
	S.VignetteIntensity = 0.5f;
	S.bOverride_ColorSaturation = true;
	S.ColorSaturation = FVector4(1.08f, 1.08f, 1.08f, 1.f);
	PP->RegisterComponent();
	AddInstanceComponent(PP);
	Built.Add(PP);

	const FLinearColor SunColor = Layout.Theme == EQZTheme::Sun ? FLinearColor(1.f, 0.78f, 0.55f) : FLinearColor(1.f, 0.95f, 0.88f);

	UDirectionalLightComponent* Sun = NewObject<UDirectionalLightComponent>(this);
	Sun->SetMobility(EComponentMobility::Movable);
	Sun->SetupAttachment(Root);
	Sun->SetIntensity(3.2f);
	Sun->SetLightColor(SunColor);
	Sun->SetCastShadows(true);
	Sun->SetWorldRotation(FRotator(-48.f, 35.f, 0.f));
	Sun->RegisterComponent();
	AddInstanceComponent(Sun);
	Built.Add(Sun);

	UDirectionalLightComponent* Fill = NewObject<UDirectionalLightComponent>(this);
	Fill->SetMobility(EComponentMobility::Movable);
	Fill->SetupAttachment(Root);
	Fill->SetIntensity(0.9f);
	Fill->SetLightColor(FLinearColor(0.45f, 0.55f, 1.f));
	Fill->SetCastShadows(false);
	Fill->SetWorldRotation(FRotator(-22.f, 215.f, 0.f));
	Fill->RegisterComponent();
	AddInstanceComponent(Fill);
	Built.Add(Fill);
}

void AQZBoard::BuildStars()
{
	FRandomStream Rng(424242);
	const FLinearColor StarColors[3] = { FLinearColor(1.f, 1.f, 1.f), FLinearColor(0.6f, 0.75f, 1.f), FLinearColor(1.f, 0.85f, 0.6f) };
	for (int32 c = 0; c < 3; ++c)
	{
		UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(this);
		ISM->SetMobility(EComponentMobility::Movable);
		ISM->SetStaticMesh(QZVis::Mesh(TEXT("Sphere")));
		ISM->SetMaterial(0, Mats.Glow(this, StarColors[c], 30.f));
		ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		ISM->SetCastShadow(false);
		ISM->SetupAttachment(GetRootComponent());
		ISM->RegisterComponent();
		AddInstanceComponent(ISM);
		Built.Add(ISM);
		const int32 Count = c == 0 ? 900 : 300;
		for (int32 i = 0; i < Count; ++i)
		{
			const FVector Dir = Rng.VRand();
			const float Dist = Rng.FRandRange(70000.f, 90000.f);
			const float Scale = Rng.FRandRange(2.5f, 7.5f) * (Rng.FRand() < 0.05f ? 2.2f : 1.f);
			ISM->AddInstance(FTransform(FRotator::ZeroRotator, Dir * Dist, FVector(Scale)));
		}
	}

	// faint colored nebula blobs behind the stars
	const FLinearColor Nebula = Layout.Accent * 0.35f;
	for (int32 i = 0; i < 7; ++i)
	{
		const FVector Dir = Rng.VRand();
		const float S = Rng.FRandRange(120.f, 260.f);
		UStaticMeshComponent* Blob = QZVis::AddMesh(this, nullptr, TEXT("Sphere"), Dir * 98000.f, FVector(S, S * 0.6f, S * 0.8f),
			Mats.Glow(this, (i % 2 == 0 ? Nebula : FLinearColor(0.35f, 0.1f, 0.45f)) , 0.25f), FRotator(Rng.FRandRange(0, 360), Rng.FRandRange(0, 360), 0), false);
		Built.Add(Blob);
	}
}

UStaticMeshComponent* AQZBoard::AddPlanet(const FVector& Location, float Radius, const FLinearColor& Color, bool bRing,
	const FLinearColor& RingColor, float Glow)
{
	const float S = Radius / 50.f;
	UMaterialInterface* Mat = Glow > 0.f ? Mats.Glow(this, Color, Glow) : Mats.Lit(this, Color, 0.85f, 0.f, Color * 0.03f);
	UStaticMeshComponent* Planet = QZVis::AddMesh(this, nullptr, TEXT("Sphere"), Location, FVector(S), Mat, FRotator::ZeroRotator, false);
	Built.Add(Planet);
	UStaticMeshComponent* Atmo = QZVis::AddMesh(this, nullptr, TEXT("Sphere"), Location, FVector(S * 1.06f), Mats.Glass(this, Color * 1.4f, 0.18f), FRotator::ZeroRotator, false);
	Built.Add(Atmo);
	if (bRing)
	{
		USceneComponent* RingRoot = QZVis::AddScene(this, nullptr, Location, FRotator(18.f, 0.f, 12.f));
		Built.Add(RingRoot);
		UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(this);
		ISM->SetMobility(EComponentMobility::Movable);
		ISM->SetStaticMesh(QZVis::Mesh(TEXT("Cube")));
		ISM->SetMaterial(0, Mats.Lit(this, RingColor, 0.9f, 0.f, RingColor * 0.15f));
		ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		ISM->SetCastShadow(false);
		ISM->SetupAttachment(RingRoot);
		ISM->RegisterComponent();
		AddInstanceComponent(ISM);
		Built.Add(ISM);
		FRandomStream Rng(static_cast<int32>(Location.X + Location.Y));
		for (int32 i = 0; i < 520; ++i)
		{
			const float A = Rng.FRandRange(0.f, 2.f * PI);
			const float R = Rng.FRandRange(1.45f, 2.3f) * Radius;
			const float Size = Rng.FRandRange(0.6f, 2.2f) * Radius / 1000.f;
			ISM->AddInstance(FTransform(FRotator(Rng.FRandRange(0, 360), Rng.FRandRange(0, 360), 0),
				FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, Rng.FRandRange(-0.02f, 0.02f) * Radius), FVector(Size)));
		}
		AddSpinner(RingRoot, FRotator(0.f, 1.5f, 0.f));
	}
	return Planet;
}

void AQZBoard::AddAsteroidCloud(const FVector& Center, float Radius, float Thickness, int32 Count, const FLinearColor& Color, int32 Seed)
{
	USceneComponent* CloudRoot = QZVis::AddScene(this, nullptr, Center);
	Built.Add(CloudRoot);
	UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(this);
	ISM->SetMobility(EComponentMobility::Movable);
	ISM->SetStaticMesh(QZVis::Mesh(TEXT("Sphere")));
	ISM->SetMaterial(0, Mats.Lit(this, Color, 0.95f));
	ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ISM->SetCastShadow(false);
	ISM->SetupAttachment(CloudRoot);
	ISM->RegisterComponent();
	AddInstanceComponent(ISM);
	Built.Add(ISM);
	FRandomStream Rng(Seed);
	for (int32 i = 0; i < Count; ++i)
	{
		const float A = Rng.FRandRange(0.f, 2.f * PI);
		const float R = Radius * Rng.FRandRange(0.82f, 1.25f);
		const float S = Rng.FRandRange(0.4f, 3.2f) * (Rng.FRand() < 0.06f ? 3.f : 1.f);
		ISM->AddInstance(FTransform(FRotator(Rng.FRandRange(0, 360), Rng.FRandRange(0, 360), Rng.FRandRange(0, 360)),
			FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, Rng.FRandRange(-Thickness, Thickness)),
			FVector(S * Rng.FRandRange(0.7f, 1.3f), S * Rng.FRandRange(0.6f, 1.2f), S * Rng.FRandRange(0.5f, 1.f))));
	}
	AddSpinner(CloudRoot, FRotator(0.f, 0.6f, 0.f));
}

void AQZBoard::BuildThemeDecor()
{
	FRandomStream Rng(9000 + BoardId);
	const FVector C = BoundsCenter - GetActorLocation();

	switch (Layout.Theme)
	{
	case EQZTheme::Moon:
	{
		// floating moon island
		const float R = BoundsRadius + 700.f;
		const FLinearColor Rock(0.33f, 0.33f, 0.36f);
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), C + FVector(0, 0, -260.f), FVector(R / 50.f, R / 50.f * 0.8f, 3.f), Mats.Lit(this, Rock, 0.95f)));
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cone"), C + FVector(0, 0, -1250.f), FVector(R / 50.f, R / 50.f * 0.8f, 17.f), Mats.Lit(this, Rock * 0.55f, 1.f), FRotator(180.f, 0.f, 0.f)));
		// craters
		for (int32 i = 0; i < 22; ++i)
		{
			const float A = Rng.FRandRange(0.f, 2.f * PI);
			const float D = Rng.FRandRange(0.f, 0.95f);
			const FVector P = C + FVector(FMath::Cos(A) * R * D, FMath::Sin(A) * R * 0.8f * D, -112.f);
			const float S = Rng.FRandRange(2.f, 7.f);
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P, FVector(S, S, 0.5f), Mats.Lit(this, Rock * 1.25f, 1.f), FRotator::ZeroRotator, false));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P + FVector(0, 0, 3.f), FVector(S * 0.72f, S * 0.72f, 0.48f), Mats.Lit(this, Rock * 0.6f, 1.f), FRotator::ZeroRotator, false));
		}
		// moon base domes
		for (int32 i = 0; i < 3; ++i)
		{
			const FVector P = C + FVector(-400.f + 650.f * i, (i % 2 == 0 ? 780.f : -820.f), -110.f);
			const float S = 4.5f + i;
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P, FVector(S), Mats.Glass(this, FLinearColor(0.5f, 0.8f, 1.f), 0.28f), FRotator::ZeroRotator, false));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, 10.f), FVector(S * 1.02f, S * 1.02f, 0.25f), Mats.Lit(this, FLinearColor(0.8f, 0.82f, 0.86f), 0.4f, 0.6f)));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P + FVector(0, 0, 80.f), FVector(S * 0.25f), Mats.Glow(this, FLinearColor(0.4f, 0.8f, 1.f), 6.f), FRotator::ZeroRotator, false));
			Built.Add(QZVis::AddLight(this, nullptr, P + FVector(0, 0, 120.f), FLinearColor(0.5f, 0.8f, 1.f), 6.f, 900.f));
		}
		// antenna
		{
			const FVector P = C + FVector(-1100.f, -500.f, -110.f);
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, 450.f), FVector(0.25f, 0.25f, 9.f), Mats.Lit(this, FLinearColor(0.8f, 0.8f, 0.85f), 0.3f, 0.8f)));
			USceneComponent* Dish = QZVis::AddScene(this, nullptr, P + FVector(0, 0, 900.f));
			Built.Add(Dish);
			Built.Add(QZVis::AddMesh(this, Dish, TEXT("Sphere"), FVector(40.f, 0, 0), FVector(2.4f, 2.4f, 0.6f), Mats.Lit(this, FLinearColor(0.9f, 0.9f, 0.95f), 0.3f, 0.5f), FRotator(0.f, 0.f, 90.f)));
			Built.Add(QZVis::AddMesh(this, Dish, TEXT("Sphere"), FVector(0, 0, 40.f), FVector(0.35f), Mats.Glow(this, FLinearColor(1.f, 0.2f, 0.2f), 10.f), FRotator::ZeroRotator, false));
			AddSpinner(Dish, FRotator(0.f, 12.f, 0.f));
		}
		// rocket next to the start
		{
			const FVector S = GetSpaceLocation(Layout.Start) - GetActorLocation();
			const FVector P = S + S.GetSafeNormal2D() * 520.f + FVector(0, 0, -110.f);
			const FLinearColor White(0.92f, 0.92f, 0.95f);
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, 330.f), FVector(1.3f, 1.3f, 5.f), Mats.Lit(this, White, 0.35f, 0.2f)));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cone"), P + FVector(0, 0, 920.f), FVector(1.3f, 1.3f, 1.8f), Mats.Lit(this, FLinearColor(1.f, 0.25f, 0.15f), 0.4f)));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P + FVector(62.f, 0, 600.f), FVector(0.45f, 0.45f, 0.45f), Mats.Glow(this, FLinearColor(0.4f, 0.8f, 1.f), 4.f)));
			for (int32 f = 0; f < 3; ++f)
			{
				const float A = f * 120.f;
				const FVector Dir = FRotator(0.f, A, 0.f).Vector();
				Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cube"), P + Dir * 80.f + FVector(0, 0, 120.f), FVector(0.9f, 0.12f, 1.8f), Mats.Lit(this, FLinearColor(1.f, 0.25f, 0.15f), 0.4f), FRotator(0.f, A, 0.f)));
			}
		}
		// Earth hanging in the sky
		AddPlanet(FVector(-32000.f, 21000.f, 9000.f), 4200.f, FLinearColor(0.08f, 0.3f, 0.9f), false, FLinearColor::White);
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), FVector(-32000.f, 21000.f, 9000.f), FVector(4200.f / 50.f * 1.015f), Mats.Glass(this, FLinearColor(1.f, 1.f, 1.f), 0.35f), FRotator(0, 30, 0), false));
		break;
	}
	case EQZTheme::Asteroids:
	{
		AddAsteroidCloud(C + FVector(0, 0, -300.f), BoundsRadius + 2200.f, 900.f, 320, FLinearColor(0.32f, 0.27f, 0.24f), 77);
		AddAsteroidCloud(C + FVector(0, 0, 600.f), 900.f, 400.f, 40, FLinearColor(0.4f, 0.33f, 0.28f), 78);
		AddPlanet(FVector(26000.f, -31000.f, -3000.f), 8500.f, FLinearColor(0.85f, 0.5f, 0.25f), true, FLinearColor(0.75f, 0.65f, 0.5f));
		AddPlanet(FVector(-18000.f, 22000.f, 6000.f), 1800.f, FLinearColor(0.6f, 0.62f, 0.66f), false, FLinearColor::White);
		break;
	}
	case EQZTheme::BlackHole:
	{
		const FVector Hole = C + FVector(0, 0, 60.f);
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), Hole, FVector(10.f), Mats.Lit(this, FLinearColor::Black, 1.f), FRotator::ZeroRotator, false));
		const FLinearColor DiskColors[3] = { FLinearColor(1.f, 0.55f, 0.15f), FLinearColor(1.f, 0.25f, 0.55f), FLinearColor(0.55f, 0.25f, 1.f) };
		for (int32 Ring = 0; Ring < 3; ++Ring)
		{
			USceneComponent* DiskRoot = QZVis::AddScene(this, nullptr, Hole, FRotator(0.f, 0.f, 8.f - Ring * 6.f));
			Built.Add(DiskRoot);
			UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(this);
			ISM->SetMobility(EComponentMobility::Movable);
			ISM->SetStaticMesh(QZVis::Mesh(TEXT("Sphere")));
			ISM->SetMaterial(0, Mats.Glow(this, DiskColors[Ring], 8.f - Ring * 2.f));
			ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			ISM->SetCastShadow(false);
			ISM->SetupAttachment(DiskRoot);
			ISM->RegisterComponent();
			AddInstanceComponent(ISM);
			Built.Add(ISM);
			for (int32 i = 0; i < 260; ++i)
			{
				const float A = Rng.FRandRange(0.f, 2.f * PI);
				const float R = Rng.FRandRange(560.f + Ring * 180.f, 760.f + Ring * 230.f);
				const float S = Rng.FRandRange(0.15f, 0.55f);
				ISM->AddInstance(FTransform(FRotator::ZeroRotator, FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, Rng.FRandRange(-18.f, 18.f)), FVector(S * 2.5f, S, S * 0.6f)));
			}
			AddSpinner(DiskRoot, FRotator(0.f, 40.f - Ring * 11.f, 0.f));
		}
		Built.Add(QZVis::AddLight(this, nullptr, Hole + FVector(0, 0, 300.f), FLinearColor(1.f, 0.5f, 0.3f), 900.f, 4500.f));
		// metal ring platforms under both rings
		for (const float RingRadius : { 2700.f, 1500.f })
		{
			UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(this);
			ISM->SetMobility(EComponentMobility::Movable);
			ISM->SetStaticMesh(QZVis::Mesh(TEXT("Cube")));
			ISM->SetMaterial(0, Mats.Lit(this, DarkMetal * 2.f, 0.35f, 0.9f));
			ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			ISM->SetupAttachment(GetRootComponent());
			ISM->RegisterComponent();
			AddInstanceComponent(ISM);
			Built.Add(ISM);
			const int32 Segs = FMath::RoundToInt(RingRadius / 40.f);
			for (int32 i = 0; i < Segs; ++i)
			{
				const float A = 2.f * PI * i / Segs;
				const float Z = RingRadius > 2000.f ? 60.f * FMath::Sin(3.f * A) : 160.f + 40.f * FMath::Sin(4.f * A);
				ISM->AddInstance(FTransform(FRotator(0.f, FMath::RadiansToDegrees(A) + 90.f, 0.f),
					C + FVector(FMath::Cos(A) * RingRadius, FMath::Sin(A) * RingRadius, Z - 45.f), FVector(1.45f, 1.1f, 0.3f)));
			}
		}
		AddPlanet(FVector(-24000.f, -26000.f, 7000.f), 3000.f, FLinearColor(0.45f, 0.2f, 0.7f), true, FLinearColor(0.6f, 0.45f, 0.9f));
		break;
	}
	case EQZTheme::Sun:
	{
		const FVector SunPos = C + FVector(0, 0, 260.f);
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), SunPos, FVector(14.f), Mats.Glow(this, FLinearColor(1.f, 0.55f, 0.12f), 22.f), FRotator::ZeroRotator, false));
		Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), SunPos, FVector(17.f), Mats.Glass(this, FLinearColor(1.f, 0.4f, 0.05f), 0.22f), FRotator::ZeroRotator, false));
		Built.Add(QZVis::AddLight(this, nullptr, SunPos, FLinearColor(1.f, 0.6f, 0.3f), 1600.f, 7000.f));
		// prominences
		for (int32 p = 0; p < 4; ++p)
		{
			USceneComponent* Arc = QZVis::AddScene(this, nullptr, SunPos, FRotator(Rng.FRandRange(-30, 30), p * 90.f, Rng.FRandRange(-20, 20)));
			Built.Add(Arc);
			for (int32 i = 0; i < 14; ++i)
			{
				const float T = static_cast<float>(i) / 13.f;
				const float A = PI * T;
				const FVector Pt(FMath::Cos(A) * 420.f, 0.f, 700.f + FMath::Sin(A) * 380.f);
				Built.Add(QZVis::AddMesh(this, Arc, TEXT("Sphere"), Pt, FVector(0.9f - 0.4f * FMath::Abs(T - 0.5f)), Mats.Glow(this, FLinearColor(1.f, 0.35f, 0.05f), 14.f), FRotator::ZeroRotator, false));
			}
			AddSpinner(Arc, FRotator(0.f, 6.f + p, 0.f));
		}
		// forge ring
		{
			USceneComponent* Forge = QZVis::AddScene(this, nullptr, SunPos, FRotator(0.f, 0.f, 0.f));
			Built.Add(Forge);
			for (int32 i = 0; i < 18; ++i)
			{
				const float A = 360.f * i / 18.f;
				const FVector Dir = FRotator(0.f, A, 0.f).Vector();
				Built.Add(QZVis::AddMesh(this, Forge, TEXT("Cube"), Dir * 1050.f, FVector(0.5f, 2.6f, 0.5f), Mats.Lit(this, DarkMetal * 3.f, 0.3f, 1.f), FRotator(0.f, A, 0.f)));
				Built.Add(QZVis::AddMesh(this, Forge, TEXT("Sphere"), Dir * 1050.f + FVector(0, 0, 32.f), FVector(0.22f), Mats.Glow(this, FLinearColor(1.f, 0.5f, 0.1f), 10.f), FRotator::ZeroRotator, false));
			}
			AddSpinner(Forge, FRotator(0.f, -5.f, 0.f));
		}
		AddPlanet(FVector(30000.f, 18000.f, 5000.f), 2400.f, FLinearColor(0.7f, 0.25f, 0.12f), false, FLinearColor::White);
		AddPlanet(FVector(-26000.f, -20000.f, -2000.f), 5200.f, FLinearColor(0.3f, 0.55f, 0.75f), true, FLinearColor(0.85f, 0.85f, 0.9f));
		break;
	}
	}
}

void AQZBoard::BuildPaths()
{
	UInstancedStaticMeshComponent* Dots = NewObject<UInstancedStaticMeshComponent>(this);
	Dots->SetMobility(EComponentMobility::Movable);
	Dots->SetStaticMesh(QZVis::Mesh(TEXT("Sphere")));
	Dots->SetMaterial(0, Mats.Glow(this, Layout.Accent, 3.5f));
	Dots->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Dots->SetCastShadow(false);
	Dots->SetupAttachment(GetRootComponent());
	Dots->RegisterComponent();
	AddInstanceComponent(Dots);
	Built.Add(Dots);

	UInstancedStaticMeshComponent* Arrows = NewObject<UInstancedStaticMeshComponent>(this);
	Arrows->SetMobility(EComponentMobility::Movable);
	Arrows->SetStaticMesh(QZVis::Mesh(TEXT("Cone")));
	Arrows->SetMaterial(0, Mats.Glow(this, Layout.Accent, 5.f));
	Arrows->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Arrows->SetCastShadow(false);
	Arrows->SetupAttachment(GetRootComponent());
	Arrows->RegisterComponent();
	AddInstanceComponent(Arrows);
	Built.Add(Arrows);

	UInstancedStaticMeshComponent* Rails = NewObject<UInstancedStaticMeshComponent>(this);
	Rails->SetMobility(EComponentMobility::Movable);
	Rails->SetStaticMesh(QZVis::Mesh(TEXT("Cube")));
	Rails->SetMaterial(0, Mats.Lit(this, DarkMetal * 2.5f, 0.35f, 0.8f));
	Rails->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Rails->SetupAttachment(GetRootComponent());
	Rails->RegisterComponent();
	AddInstanceComponent(Rails);
	Built.Add(Rails);

	for (int32 i = 0; i < Layout.Nodes.Num(); ++i)
	{
		for (int32 N : Layout.Nodes[i].Next)
		{
			const FVector A = Layout.Nodes[i].Location;
			const FVector B = Layout.Nodes[N].Location;
			const FVector D = B - A;
			const float Len = D.Size();
			if (Len < 1.f)
			{
				continue;
			}
			const FVector Dir = D / Len;
			const float Margin = SpaceRadius + 20.f;
			for (float d = Margin; d < Len - Margin; d += 55.f)
			{
				Dots->AddInstance(FTransform(FRotator::ZeroRotator, A + Dir * d + FVector(0, 0, 4.f), FVector(0.1f)));
			}
			Arrows->AddInstance(FTransform(QZVis::RotationFromZ(Dir), A + D * 0.5f + FVector(0, 0, 10.f), FVector(0.22f, 0.22f, 0.28f)));
			// a dark walkway under the dots
			const float WalkLen = FMath::Max(Len - 2.f * SpaceRadius, 10.f);
			Rails->AddInstance(FTransform(Dir.Rotation(), A + D * 0.5f + FVector(0, 0, -6.f), FVector(WalkLen / 100.f, 0.55f, 0.08f)));
		}
	}
}

void AQZBoard::BuildSpaces()
{
	SpaceVisuals.SetNum(Layout.Nodes.Num());
	FRandomStream Rng(31337 + BoardId);

	for (int32 i = 0; i < Layout.Nodes.Num(); ++i)
	{
		const FVector P = Layout.Nodes[i].Location;
		FSpaceVisual& V = SpaceVisuals[i];

		// base under the space, depending on the theme
		switch (Layout.Theme)
		{
		case EQZTheme::Moon:
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, -65.f), FVector(1.25f, 1.25f, 1.1f), Mats.Lit(this, FLinearColor(0.42f, 0.42f, 0.45f), 0.9f)));
			break;
		case EQZTheme::Asteroids:
		{
			const float S = Rng.FRandRange(2.1f, 2.8f);
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Sphere"), P + FVector(0, 0, -85.f), FVector(S, S * Rng.FRandRange(0.85f, 1.1f), 1.5f),
				Mats.Lit(this, FLinearColor(0.3f, 0.26f, 0.23f), 0.95f), FRotator(Rng.FRandRange(-8, 8), Rng.FRandRange(0, 360), Rng.FRandRange(-8, 8))));
			break;
		}
		case EQZTheme::BlackHole:
		case EQZTheme::Sun:
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, -22.f), FVector(1.95f, 1.95f, 0.3f), Mats.Lit(this, DarkMetal * 2.f, 0.3f, 0.9f)));
			Built.Add(QZVis::AddMesh(this, nullptr, TEXT("Cone"), P + FVector(0, 0, -95.f), FVector(1.9f, 1.9f, 1.2f), Mats.Lit(this, DarkMetal * 1.5f, 0.4f, 0.8f), FRotator(180.f, 0.f, 0.f)));
			break;
		}

		V.Disc = QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P, FVector(1.5f, 1.5f, 0.14f), nullptr);
		V.Rim = QZVis::AddMesh(this, nullptr, TEXT("Cylinder"), P + FVector(0, 0, -4.f), FVector(1.72f, 1.72f, 0.08f), nullptr, FRotator::ZeroRotator, false);
		Built.Add(V.Disc);
		Built.Add(V.Rim);
		V.ShownType = static_cast<EQZSpace>(255);
		V.ShownTrap = -2;
		RefreshSpace(i);
	}
}

void AQZBoard::RefreshSpace(int32 Index)
{
	if (!SpaceVisuals.IsValidIndex(Index) || !Layout.Nodes.IsValidIndex(Index) || VisualBoardId != BoardId)
	{
		return;
	}
	FSpaceVisual& V = SpaceVisuals[Index];
	const EQZSpace Type = GetType(Index);
	const int32 Trap = GetTrap(Index);

	if (V.ShownType != Type)
	{
		V.ShownType = Type;
		const FLinearColor Color = QZ::SpaceColor(Type);
		if (V.Disc)
		{
			V.Disc->SetMaterial(0, Mats.Lit(this, Color, 0.35f, 0.1f, Color * 0.35f));
		}
		if (V.Rim)
		{
			V.Rim->SetMaterial(0, Mats.Glow(this, Color, 3.f));
		}
		if (V.Icon)
		{
			TArray<USceneComponent*> Children;
			V.Icon->GetChildrenComponents(true, Children);
			for (USceneComponent* Child : Children)
			{
				Child->DestroyComponent();
			}
			V.Icon->DestroyComponent();
			V.Icon = nullptr;
		}
		V.Icon = QZVis::AddScene(this, nullptr, Layout.Nodes[Index].Location);
		Built.Add(V.Icon);
		BuildSpaceIcon(Index, Type, V.Icon);
	}

	if (V.ShownTrap != Trap)
	{
		V.ShownTrap = Trap;
		if (V.Trap)
		{
			TArray<USceneComponent*> Children;
			V.Trap->GetChildrenComponents(true, Children);
			for (USceneComponent* Child : Children)
			{
				Child->DestroyComponent();
			}
			V.Trap->DestroyComponent();
			V.Trap = nullptr;
		}
		if (Trap >= 0)
		{
			V.Trap = QZVis::AddScene(this, nullptr, Layout.Nodes[Index].Location + FVector(0, 0, 30.f));
			Built.Add(V.Trap);
			const FLinearColor Owner = QZ::SlotColor(Trap);
			for (int32 s = 0; s < 6; ++s)
			{
				const FVector Dir = FRotator(0.f, s * 60.f, 0.f).Vector();
				Built.Add(QZVis::AddMesh(this, V.Trap, TEXT("Cone"), Dir * 48.f, FVector(0.14f, 0.14f, 0.32f), Mats.Glow(this, FLinearColor(1.f, 0.1f, 0.05f), 6.f), FRotator::ZeroRotator, false));
			}
			Built.Add(QZVis::AddMesh(this, V.Trap, TEXT("Sphere"), FVector(0, 0, 8.f), FVector(0.28f), Mats.Glow(this, Owner, 8.f), FRotator::ZeroRotator, false));
			AddSpinner(V.Trap, FRotator(0.f, 45.f, 0.f), 4.f, 3.f);
		}
	}
}

void AQZBoard::BuildSpaceIcon(int32 Index, EQZSpace Type, USceneComponent* Parent)
{
	const FLinearColor Color = QZ::SpaceColor(Type);
	FVector Dir = FVector::ForwardVector;
	if (Layout.Nodes[Index].Next.Num() > 0)
	{
		Dir = (Layout.Nodes[Layout.Nodes[Index].Next[0]].Location - Layout.Nodes[Index].Location).GetSafeNormal2D();
	}
	const FRotator Flat = FlatTextRotation(Dir);
	const FString Symbol = QZ::SpaceSymbol(Type);
	if (!Symbol.IsEmpty())
	{
		const float Size = Symbol.Len() > 3 ? 34.f : (Symbol.Len() > 2 ? 44.f : 70.f);
		UTextRenderComponent* T = QZVis::AddText(this, Parent, Symbol, FVector(0, 0, 9.f), Flat, Size, FColor::White);
		Built.Add(T);
	}

	switch (Type)
	{
	case EQZSpace::Event:
	{
		USceneComponent* Orb = QZVis::AddScene(this, Parent, FVector(0, 0, 95.f));
		Built.Add(Orb);
		Built.Add(QZVis::AddMesh(this, Orb, TEXT("Cone"), FVector(0, 0, 14.f), FVector(0.32f, 0.32f, 0.28f), Mats.Glow(this, Color, 5.f), FRotator::ZeroRotator, false));
		Built.Add(QZVis::AddMesh(this, Orb, TEXT("Cone"), FVector(0, 0, -14.f), FVector(0.32f, 0.32f, 0.28f), Mats.Glow(this, Color, 5.f), FRotator(180.f, 0.f, 0.f), false));
		AddSpinner(Orb, FRotator(0.f, 70.f, 0.f), 10.f, 2.f);
		break;
	}
	case EQZSpace::Item:
	{
		USceneComponent* Crate = QZVis::AddScene(this, Parent, FVector(0, 0, 80.f));
		Built.Add(Crate);
		Built.Add(QZVis::AddMesh(this, Crate, TEXT("Cube"), FVector::ZeroVector, FVector(0.42f), Mats.Lit(this, Color, 0.5f, 0.3f, Color * 0.4f)));
		Built.Add(QZVis::AddMesh(this, Crate, TEXT("Cube"), FVector::ZeroVector, FVector(0.44f, 0.44f, 0.1f), Mats.Glow(this, FLinearColor::White, 4.f), FRotator::ZeroRotator, false));
		Built.Add(QZVis::AddMesh(this, Crate, TEXT("Cube"), FVector::ZeroVector, FVector(0.1f, 0.44f, 0.44f), Mats.Glow(this, FLinearColor::White, 4.f), FRotator::ZeroRotator, false));
		AddSpinner(Crate, FRotator(25.f, 60.f, 0.f), 8.f, 2.5f);
		break;
	}
	case EQZSpace::Lucky:
	{
		USceneComponent* Star = QZVis::AddScene(this, Parent, FVector(0, 0, 95.f));
		Built.Add(Star);
		for (int32 k = 0; k < 3; ++k)
		{
			Built.Add(QZVis::AddMesh(this, Star, TEXT("Cone"), FVector::ZeroVector, FVector(0.16f, 0.16f, 0.8f), Mats.Glow(this, Color, 7.f), FRotator(90.f, k * 60.f, 0.f), false));
		}
		Built.Add(QZVis::AddMesh(this, Star, TEXT("Sphere"), FVector::ZeroVector, FVector(0.3f), Mats.Glow(this, FLinearColor(1.f, 1.f, 0.8f), 12.f), FRotator::ZeroRotator, false));
		AddSpinner(Star, FRotator(0.f, 90.f, 0.f), 12.f, 2.f);
		Built.Add(QZVis::AddLight(this, Parent, FVector(0, 0, 100.f), Color, 3.f, 400.f));
		break;
	}
	case EQZSpace::BlackHole:
	{
		Built.Add(QZVis::AddMesh(this, Parent, TEXT("Sphere"), FVector(0, 0, 6.f), FVector(1.15f, 1.15f, 0.12f), Mats.Lit(this, FLinearColor::Black, 1.f), FRotator::ZeroRotator, false));
		USceneComponent* Swirl = QZVis::AddScene(this, Parent, FVector(0, 0, 16.f));
		Built.Add(Swirl);
		for (int32 k = 0; k < 10; ++k)
		{
			const float A = 2.f * PI * k / 10.f;
			const float R = 30.f + 3.f * k;
			Built.Add(QZVis::AddMesh(this, Swirl, TEXT("Sphere"), FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0.f), FVector(0.1f + 0.012f * k), Mats.Glow(this, FLinearColor(0.7f, 0.2f, 1.f), 8.f), FRotator::ZeroRotator, false));
		}
		AddSpinner(Swirl, FRotator(0.f, -140.f, 0.f));
		break;
	}
	case EQZSpace::Duel:
	{
		USceneComponent* Swords = QZVis::AddScene(this, Parent, FVector(0, 0, 95.f));
		Built.Add(Swords);
		Built.Add(QZVis::AddMesh(this, Swords, TEXT("Cube"), FVector::ZeroVector, FVector(0.08f, 0.08f, 0.8f), Mats.Glow(this, FLinearColor(1.f, 0.3f, 0.3f), 6.f), FRotator(0.f, 0.f, 35.f), false));
		Built.Add(QZVis::AddMesh(this, Swords, TEXT("Cube"), FVector::ZeroVector, FVector(0.08f, 0.08f, 0.8f), Mats.Glow(this, FLinearColor(0.3f, 0.6f, 1.f), 6.f), FRotator(0.f, 0.f, -35.f), false));
		AddSpinner(Swords, FRotator(0.f, 50.f, 0.f), 6.f, 2.f);
		break;
	}
	case EQZSpace::Shop:
	{
		USceneComponent* Station = QZVis::AddScene(this, Parent, FVector(0, 0, 150.f));
		Built.Add(Station);
		Built.Add(QZVis::AddMesh(this, Station, TEXT("Cylinder"), FVector::ZeroVector, FVector(0.5f, 0.5f, 0.45f), Mats.Lit(this, FLinearColor(0.85f, 0.88f, 0.92f), 0.3f, 0.7f)));
		Built.Add(QZVis::AddMesh(this, Station, TEXT("Sphere"), FVector(0, 0, 26.f), FVector(0.4f), Mats.Glow(this, Color, 6.f), FRotator::ZeroRotator, false));
		for (int32 k = 0; k < 6; ++k)
		{
			const FVector D = FRotator(0.f, k * 60.f, 0.f).Vector();
			Built.Add(QZVis::AddMesh(this, Station, TEXT("Cube"), D * 70.f, FVector(0.28f, 0.12f, 0.12f), Mats.Lit(this, FLinearColor(0.7f, 0.72f, 0.78f), 0.3f, 0.8f), D.Rotation()));
			Built.Add(QZVis::AddMesh(this, Station, TEXT("Cube"), D * 98.f, FVector(0.06f, 0.36f, 0.22f), Mats.Glow(this, Color, 4.f), D.Rotation(), false));
		}
		AddSpinner(Station, FRotator(0.f, 25.f, 0.f), 6.f, 1.f);
		Built.Add(QZVis::AddLight(this, Parent, FVector(0, 0, 160.f), Color, 4.f, 500.f));
		break;
	}
	case EQZSpace::Wormhole:
	{
		USceneComponent* Portal = QZVis::AddScene(this, Parent, FVector(0, 0, 18.f));
		Built.Add(Portal);
		for (int32 k = 0; k < 16; ++k)
		{
			const float A = 2.f * PI * k / 16.f;
			Built.Add(QZVis::AddMesh(this, Portal, TEXT("Sphere"), FVector(FMath::Cos(A) * 60.f, FMath::Sin(A) * 60.f, 6.f * FMath::Sin(3 * A)), FVector(0.14f), Mats.Glow(this, Color, 8.f), FRotator::ZeroRotator, false));
		}
		Built.Add(QZVis::AddMesh(this, Parent, TEXT("Sphere"), FVector(0, 0, 10.f), FVector(1.05f, 1.05f, 0.1f), Mats.Glow(this, FLinearColor(0.12f, 0.02f, 0.3f), 3.f), FRotator::ZeroRotator, false));
		AddSpinner(Portal, FRotator(0.f, 160.f, 0.f));
		Built.Add(QZVis::AddLight(this, Parent, FVector(0, 0, 80.f), Color, 3.f, 450.f));
		break;
	}
	case EQZSpace::Start:
	{
		for (int32 k = 0; k < 2; ++k)
		{
			const FVector Side = FVector::CrossProduct(Dir, FVector::UpVector) * (k == 0 ? 95.f : -95.f);
			Built.Add(QZVis::AddMesh(this, Parent, TEXT("Cylinder"), Side + FVector(0, 0, 70.f), FVector(0.12f, 0.12f, 1.4f), Mats.Lit(this, FLinearColor(0.85f, 0.85f, 0.9f), 0.3f, 0.8f)));
			Built.Add(QZVis::AddMesh(this, Parent, TEXT("Sphere"), Side + FVector(0, 0, 145.f), FVector(0.22f), Mats.Glow(this, FLinearColor(0.3f, 1.f, 0.4f), 10.f), FRotator::ZeroRotator, false));
		}
		break;
	}
	default:
		break;
	}
}

void AQZBoard::BuildGoldenPlanet()
{
	GoldenRoot = QZVis::AddScene(this, nullptr, FVector(0, 0, -100000.f));
	Built.Add(GoldenRoot);
	Built.Add(QZVis::AddMesh(this, GoldenRoot, TEXT("Sphere"), FVector::ZeroVector, FVector(1.15f), Mats.Lit(this, Gold, 0.18f, 1.f, Gold * 0.5f)));
	Built.Add(QZVis::AddMesh(this, GoldenRoot, TEXT("Sphere"), FVector::ZeroVector, FVector(1.3f), Mats.Glass(this, FLinearColor(1.f, 0.8f, 0.3f), 0.2f), FRotator::ZeroRotator, false));
	USceneComponent* Orbit = QZVis::AddScene(this, GoldenRoot, FVector::ZeroVector, FRotator(20.f, 0.f, 0.f));
	Built.Add(Orbit);
	for (int32 k = 0; k < 14; ++k)
	{
		const float A = 2.f * PI * k / 14.f;
		Built.Add(QZVis::AddMesh(this, Orbit, TEXT("Sphere"), FVector(FMath::Cos(A) * 95.f, FMath::Sin(A) * 95.f, 0.f), FVector(0.09f), Mats.Glow(this, FLinearColor(1.f, 0.85f, 0.4f), 12.f), FRotator::ZeroRotator, false));
	}
	AddSpinner(Orbit, FRotator(0.f, 120.f, 0.f));
	Built.Add(QZVis::AddLight(this, GoldenRoot, FVector(0, 0, 0), FLinearColor(1.f, 0.75f, 0.3f), 25.f, 900.f));

	// a tall beam of light so you always see where the planet is
	GoldenBeam = QZVis::AddScene(this, GoldenRoot, FVector::ZeroVector);
	Built.Add(GoldenBeam);
	Built.Add(QZVis::AddMesh(this, GoldenBeam, TEXT("Cylinder"), FVector(0, 0, 900.f), FVector(0.35f, 0.35f, 16.f), Mats.Glass(this, FLinearColor(1.f, 0.8f, 0.2f), 0.12f), FRotator::ZeroRotator, false));
	Built.Add(QZVis::AddMesh(this, GoldenBeam, TEXT("Cylinder"), FVector(0, 0, 900.f), FVector(0.1f, 0.1f, 16.f), Mats.Glow(this, FLinearColor(1.f, 0.85f, 0.4f), 4.f), FRotator::ZeroRotator, false));
}

void AQZBoard::UpdateGoldenPlanet(bool bSnap)
{
	if (!GoldenRoot)
	{
		return;
	}
	if (!IsValidSpace(GoldenSpace))
	{
		GoldenRoot->SetVisibility(false, true);
		bGoldenPlaced = false;
		return;
	}
	GoldenRoot->SetVisibility(true, true);
	if (bSnap)
	{
		GoldenCurrent = GetSpaceLocation(GoldenSpace) + FVector(0, 0, 210.f);
		GoldenRoot->SetWorldLocation(GoldenCurrent);
	}
	bGoldenPlaced = true;
}

void AQZBoard::UpdatePathArrows()
{
	const AQZGameState* GS = GetWorld() ? GetWorld()->GetGameState<AQZGameState>() : nullptr;
	const bool bShow = GS && GS->Phase == EQZPhase::Deciding && GS->Prompt.Kind == EQZPromptKind::Path;
	if (!bShow)
	{
		for (USceneComponent* A : PathArrows)
		{
			if (A)
			{
				A->SetVisibility(false, true);
			}
		}
		ShownArrowSerial = -1;
		return;
	}

	if (ShownArrowSerial != GS->Prompt.Serial)
	{
		ShownArrowSerial = GS->Prompt.Serial;
		const AQZPlayerState* Decider = Cast<AQZPlayerState>(GS->Prompt.Decider.Get());
		const FLinearColor Color = Decider ? QZ::SlotColor(Decider->Slot) : FLinearColor::White;
		while (PathArrows.Num() < GS->Prompt.Choices.Num())
		{
			USceneComponent* Arrow = QZVis::AddScene(this, nullptr);
			Built.Add(Arrow);
			Built.Add(QZVis::AddMesh(this, Arrow, TEXT("Cone"), FVector(0, 0, 0), FVector(0.55f, 0.55f, 0.7f), Mats.Glow(this, FLinearColor::White, 8.f), FRotator(180.f, 0.f, 0.f), false));
			UTextRenderComponent* Num = QZVis::AddText(this, Arrow, TEXT("1"), FVector(0, 0, 85.f), FRotator::ZeroRotator, 90.f, FColor::White);
			Built.Add(Num);
			PathArrows.Add(Arrow);
		}
		for (int32 i = 0; i < PathArrows.Num(); ++i)
		{
			USceneComponent* Arrow = PathArrows[i];
			const bool bUsed = GS->Prompt.Choices.IsValidIndex(i);
			Arrow->SetVisibility(bUsed, true);
			if (!bUsed)
			{
				continue;
			}
			const int32 Target = GS->Prompt.Choices[i].Value;
			Arrow->SetWorldLocation(GetSpaceLocation(Target) + FVector(0, 0, 170.f));
			TArray<USceneComponent*> Children;
			Arrow->GetChildrenComponents(false, Children);
			for (USceneComponent* Child : Children)
			{
				if (UTextRenderComponent* Text = Cast<UTextRenderComponent>(Child))
				{
					Text->SetText(FText::AsNumber(i + 1));
					Text->SetTextRenderColor(Color.ToFColor(true));
				}
				else if (UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Child))
				{
					Mesh->SetMaterial(0, Mats.Glow(this, Color, 8.f));
				}
			}
		}
	}

	// bob + make the numbers face the camera
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector CamLoc = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	for (int32 i = 0; i < PathArrows.Num() && i < GS->Prompt.Choices.Num(); ++i)
	{
		USceneComponent* Arrow = PathArrows[i];
		const int32 Target = GS->Prompt.Choices[i].Value;
		const FVector Base = GetSpaceLocation(Target) + FVector(0, 0, 170.f + 18.f * FMath::Sin(Time * 4.f + i));
		Arrow->SetWorldLocation(Base);
		const FVector ToCam = (CamLoc - Base).GetSafeNormal2D();
		Arrow->SetWorldRotation(FRotator(0.f, ToCam.Rotation().Yaw, 0.f));
	}
}

void AQZBoard::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Time += DeltaSeconds;

	for (int32 i = Spinners.Num() - 1; i >= 0; --i)
	{
		FSpinner& S = Spinners[i];
		USceneComponent* Comp = S.Comp.Get();
		if (!Comp)
		{
			Spinners.RemoveAtSwap(i);
			continue;
		}
		if (!S.Rate.IsZero())
		{
			Comp->AddRelativeRotation(S.Rate * DeltaSeconds);
		}
		if (S.BobAmplitude > 0.f)
		{
			Comp->SetRelativeLocation(S.BaseLocation + FVector(0, 0, S.BobAmplitude * FMath::Sin(Time * S.BobSpeed + S.Phase)));
		}
	}

	// golden planet: flies in an arc to its new space
	if (GoldenRoot && IsValidSpace(GoldenSpace))
	{
		const FVector Target = GetSpaceLocation(GoldenSpace) + FVector(0, 0, 210.f);
		const float Dist = FVector::Dist(GoldenCurrent, Target);
		if (Dist > 1.f)
		{
			const FVector Step = FMath::VInterpConstantTo(GoldenCurrent, Target, DeltaSeconds, FMath::Max(900.f, Dist * 1.2f));
			GoldenCurrent = Step;
		}
		const float Lift = FMath::Min(Dist * 0.25f, 900.f);
		GoldenRoot->SetWorldLocation(GoldenCurrent + FVector(0, 0, Lift + 15.f * FMath::Sin(Time * 2.f)));
		GoldenRoot->SetWorldRotation(FRotator(0.f, Time * 30.f, 0.f));
	}

	UpdatePathArrows();
}

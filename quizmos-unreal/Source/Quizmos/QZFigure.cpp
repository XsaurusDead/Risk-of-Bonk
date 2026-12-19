#include "QZFigure.h"

#include "QZBoard.h"
#include "QZGameState.h"
#include "QZPlayerState.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Net/UnrealNetwork.h"

namespace
{
	constexpr float TeleportHalf = 0.3f;
}

AQZFigure::AQZFigure()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	bAlwaysRelevant = true;
	SetReplicatingMovement(false);

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Movable);
	SetRootComponent(Root);

	Body = CreateDefaultSubobject<USceneComponent>(TEXT("Body"));
	Body->SetMobility(EComponentMobility::Movable);
	Body->SetupAttachment(Root);
}

void AQZFigure::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AQZFigure, CharacterId);
	DOREPLIFETIME(AQZFigure, Slot);
	DOREPLIFETIME(AQZFigure, DisplayName);
	DOREPLIFETIME(AQZFigure, Space);
	DOREPLIFETIME(AQZFigure, OwnerState);
}

void AQZFigure::BeginPlay()
{
	Super::BeginPlay();
	if (GetNetMode() != NM_DedicatedServer)
	{
		RebuildLook();
	}
	VisualSpace = Space;
	if (AQZBoard* Board = GetBoard())
	{
		if (Board->IsValidSpace(Space))
		{
			SetActorLocation(IdleLocation());
		}
	}
}

AQZBoard* AQZFigure::GetBoard() const
{
	if (const AQZGameState* GS = GetWorld() ? GetWorld()->GetGameState<AQZGameState>() : nullptr)
	{
		if (GS->Board)
		{
			return GS->Board;
		}
	}
	for (TActorIterator<AQZBoard> It(GetWorld()); It; ++It)
	{
		return *It;
	}
	return nullptr;
}

// ---------------------------------------------------------------------------------------------
// Server
// ---------------------------------------------------------------------------------------------

void AQZFigure::SetLook(int32 InCharacterId, int32 InSlot, const FString& InName)
{
	CharacterId = InCharacterId;
	Slot = InSlot;
	DisplayName = InName;
	OnRep_Look();
}

void AQZFigure::PlaceAt(int32 InSpace)
{
	Space = InSpace;
	VisualSpace = InSpace;
	bWalking = false;
	if (AQZBoard* Board = GetBoard())
	{
		if (Board->IsValidSpace(InSpace))
		{
			SetActorLocation(IdleLocation());
		}
	}
}

// ---------------------------------------------------------------------------------------------
// Replication / multicasts
// ---------------------------------------------------------------------------------------------

void AQZFigure::OnRep_Look()
{
	if (GetNetMode() != NM_DedicatedServer)
	{
		RebuildLook();
	}
}

void AQZFigure::OnRep_Space()
{
	if (bWalking || GetWorld()->GetTimeSeconds() - TeleportStart < TeleportHalf * 2.f)
	{
		return;
	}
	const bool bFar = VisualSpace == INDEX_NONE;
	VisualSpace = Space;
	if (AQZBoard* Board = GetBoard())
	{
		if (Board->IsValidSpace(Space) && (bFar || FVector::Dist(GetActorLocation(), IdleLocation()) > 900.f))
		{
			SetActorLocation(IdleLocation());
		}
	}
}

void AQZFigure::MulticastStep_Implementation(int32 To, float Duration)
{
	AQZBoard* Board = GetBoard();
	if (!Board || !Board->IsValidSpace(To))
	{
		return;
	}
	WalkFrom = GetActorLocation();
	WalkTo = Board->GetSpaceLocation(To) + FVector(0.f, 0.f, AQZBoard::StandHeight);
	WalkStart = GetWorld()->GetTimeSeconds();
	WalkDuration = FMath::Max(Duration, 0.05f);
	bWalking = true;
	VisualSpace = To;
	const FVector Dir = (WalkTo - WalkFrom).GetSafeNormal2D();
	if (!Dir.IsNearlyZero())
	{
		TargetYaw = Dir.Rotation().Yaw;
	}
}

void AQZFigure::MulticastTeleport_Implementation(int32 To)
{
	TeleportStart = GetWorld()->GetTimeSeconds();
	TeleportTarget = To;
	bTeleportMoved = false;
	bWalking = false;
	QZVis::PlaySfx(this, EQZSfx::Whoosh, 0.8f);
}

void AQZFigure::MulticastPopup_Implementation(const FString& Text, FLinearColor Color)
{
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}
	UTextRenderComponent* T = QZVis::AddText(this, Root, Text, FVector(0.f, 0.f, 210.f), FRotator::ZeroRotator, 60.f, Color.ToFColor(true));
	FPopup P;
	P.Text = T;
	Popups.Add(P);
}

void AQZFigure::MulticastCheer_Implementation()
{
	CheerStart = GetWorld()->GetTimeSeconds();
}

// ---------------------------------------------------------------------------------------------
// Look
// ---------------------------------------------------------------------------------------------

void AQZFigure::ClearLook()
{
	for (UActorComponent* C : LookParts)
	{
		if (IsValid(C))
		{
			C->DestroyComponent();
		}
	}
	LookParts.Reset();
	DiceTexts.Reset();
	Animated = nullptr;
	DiceRoot = nullptr;
	DiceCube = nullptr;
	NameTag = nullptr;
}

UStaticMeshComponent* AQZFigure::Part(const TCHAR* Shape, const FVector& Loc, const FVector& Scale, UMaterialInterface* Mat,
	const FRotator& Rot, USceneComponent* Parent)
{
	UStaticMeshComponent* C = QZVis::AddMesh(this, Parent ? Parent : Body.Get(), Shape, Loc, Scale, Mat, Rot, true);
	LookParts.Add(C);
	return C;
}

void AQZFigure::RebuildLook()
{
	if (BuiltCharacter == CharacterId && BuiltSlot == Slot && NameTag)
	{
		NameTag->SetText(FText::FromString(DisplayName));
		return;
	}
	ClearLook();
	BuiltCharacter = CharacterId;
	BuiltSlot = Slot;
	const FLinearColor Accent = QZ::SlotColor(Slot);
	FloatHeight = 0.f;

	// Optional: drop your own model (e.g. from Fab) at /Game/Quizmos/Characters/SM_Character0..3
	// and it replaces the built-in figure, scaled to 1.5 m with its feet on the space.
	const int32 CharIndex = ((CharacterId % QZ::NumCharacters) + QZ::NumCharacters) % QZ::NumCharacters;
	const FString OverridePath = FString::Printf(TEXT("/Game/Quizmos/Characters/SM_Character%d.SM_Character%d"), CharIndex, CharIndex);
	if (UStaticMesh* Override = LoadObject<UStaticMesh>(nullptr, *OverridePath, nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		const FBoxSphereBounds Bounds = Override->GetBounds();
		const float Scale = 150.f / FMath::Max(Bounds.BoxExtent.Z * 2.f, 1.f);
		UStaticMeshComponent* Mesh = NewObject<UStaticMeshComponent>(this);
		Mesh->SetMobility(EComponentMobility::Movable);
		Mesh->SetStaticMesh(Override);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetupAttachment(Body);
		Mesh->SetRelativeLocation(FVector(-Bounds.Origin.X, -Bounds.Origin.Y, Bounds.BoxExtent.Z - Bounds.Origin.Z) * Scale);
		Mesh->SetRelativeScale3D(FVector(Scale));
		Mesh->RegisterComponent();
		AddInstanceComponent(Mesh);
		LookParts.Add(Mesh);
		EyeOffset = FVector(30.f, 0.f, 135.f);
	}
	else
	{
		switch (CharIndex)
		{
		case 0: BuildAstronaut(Accent); break;
		case 1: BuildAlien(Accent); break;
		case 2: BuildRobot(Accent); break;
		default: BuildJelly(Accent); break;
		}
	}

	// slot ring on the ground
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 1.f), FVector(0.85f, 0.85f, 0.02f), Mats.Glow(this, Accent, 3.f), FRotator::ZeroRotator, Root);

	NameTag = QZVis::AddText(this, Root, DisplayName, FVector(0.f, 0.f, 190.f), FRotator::ZeroRotator, 26.f, Accent.ToFColor(true));
	LookParts.Add(NameTag);

	// dice block above the head
	DiceRoot = QZVis::AddScene(this, Root, FVector(0.f, 0.f, 270.f));
	LookParts.Add(DiceRoot);
	DiceCube = QZVis::AddScene(this, DiceRoot);
	LookParts.Add(DiceCube);
	LookParts.Add(QZVis::AddMesh(this, DiceCube, TEXT("Cube"), FVector::ZeroVector, FVector(0.7f), Mats.Lit(this, FLinearColor(0.95f, 0.95f, 1.f), 0.3f, 0.f, FLinearColor(0.25f, 0.25f, 0.3f)), FRotator::ZeroRotator, false));
	LookParts.Add(QZVis::AddMesh(this, DiceCube, TEXT("Cube"), FVector::ZeroVector, FVector(0.72f, 0.72f, 0.06f), Mats.Glow(this, Accent, 5.f), FRotator::ZeroRotator, false));
	const FRotator Faces[4] = { FRotator(0.f, 0.f, 0.f), FRotator(0.f, 90.f, 0.f), FRotator(0.f, 180.f, 0.f), FRotator(0.f, -90.f, 0.f) };
	for (const FRotator& F : Faces)
	{
		UTextRenderComponent* T = QZVis::AddText(this, DiceCube, TEXT("1"), F.Vector() * 36.f, F, 52.f, FColor(20, 30, 80));
		DiceTexts.Add(T);
		LookParts.Add(T);
	}
	DiceRoot->SetVisibility(false, true);

	if (bEgoHidden)
	{
		Body->SetVisibility(false, true);
	}
}

void AQZFigure::BuildAstronaut(const FLinearColor& Accent)
{
	UMaterialInterface* Suit = Mats.Lit(this, FLinearColor(0.92f, 0.92f, 0.95f), 0.55f);
	UMaterialInterface* Trim = Mats.Lit(this, Accent, 0.4f, 0.1f, Accent * 0.15f);
	UMaterialInterface* Dark = Mats.Lit(this, FLinearColor(0.08f, 0.08f, 0.1f), 0.6f);
	UMaterialInterface* Visor = Mats.Lit(this, FLinearColor(1.f, 0.7f, 0.15f), 0.08f, 1.f, FLinearColor(0.05f, 0.03f, 0.f));
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Cylinder"), FVector(0.f, 13.f * s, 24.f), FVector(0.2f, 0.2f, 0.42f), Suit);
		Part(TEXT("Cube"), FVector(5.f, 13.f * s, 6.f), FVector(0.32f, 0.22f, 0.12f), Dark);
		Part(TEXT("Cylinder"), FVector(0.f, 32.f * s, 66.f), FVector(0.15f, 0.15f, 0.42f), Suit, FRotator(0.f, 0.f, -12.f * s));
		Part(TEXT("Sphere"), FVector(0.f, 37.f * s, 44.f), FVector(0.17f), Trim);
	}
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 66.f), FVector(0.52f, 0.48f, 0.5f), Suit);
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 44.f), FVector(0.54f, 0.5f, 0.07f), Trim);
	Part(TEXT("Cube"), FVector(24.f, 0.f, 72.f), FVector(0.05f, 0.26f, 0.18f), Trim);
	Part(TEXT("Sphere"), FVector(27.f, -6.f, 75.f), FVector(0.05f), Mats.Glow(this, FLinearColor(0.2f, 1.f, 0.3f), 8.f));
	Part(TEXT("Sphere"), FVector(27.f, 6.f, 75.f), FVector(0.05f), Mats.Glow(this, FLinearColor(1.f, 0.2f, 0.2f), 8.f));
	Part(TEXT("Cube"), FVector(-30.f, 0.f, 72.f), FVector(0.24f, 0.42f, 0.48f), Mats.Lit(this, FLinearColor(0.75f, 0.76f, 0.8f), 0.5f, 0.3f));
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 118.f), FVector(0.62f), Suit);
	Part(TEXT("Sphere"), FVector(14.f, 0.f, 120.f), FVector(0.42f, 0.5f, 0.38f), Visor);
	Animated = QZVis::AddScene(this, Body, FVector(-8.f, 18.f, 145.f));
	LookParts.Add(Animated);
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 12.f), FVector(0.03f, 0.03f, 0.25f), Dark, FRotator::ZeroRotator, Animated);
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 26.f), FVector(0.08f), Mats.Glow(this, Accent, 10.f), FRotator::ZeroRotator, Animated);
	EyeOffset = FVector(42.f, 0.f, 120.f);
}

void AQZFigure::BuildAlien(const FLinearColor& Accent)
{
	const FLinearColor Green(0.28f, 0.85f, 0.25f);
	UMaterialInterface* Skin = Mats.Lit(this, Green, 0.45f, 0.f, Green * 0.05f);
	UMaterialInterface* Belly = Mats.Lit(this, FLinearColor(0.6f, 0.95f, 0.45f), 0.5f);
	UMaterialInterface* White = Mats.Lit(this, FLinearColor(0.97f, 0.97f, 0.97f), 0.2f);
	UMaterialInterface* Black = Mats.Lit(this, FLinearColor(0.01f, 0.01f, 0.01f), 0.1f);
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 45.f), FVector(0.72f, 0.68f, 0.78f), Skin);
	Part(TEXT("Sphere"), FVector(14.f, 0.f, 42.f), FVector(0.5f, 0.48f, 0.55f), Belly);
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 66.f), FVector(0.62f, 0.6f, 0.08f), Mats.Lit(this, Accent, 0.4f, 0.2f, Accent * 0.2f));
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Sphere"), FVector(8.f, 16.f * s, 6.f), FVector(0.3f, 0.22f, 0.14f), Skin);
		Part(TEXT("Cylinder"), FVector(0.f, 36.f * s, 52.f), FVector(0.12f, 0.12f, 0.38f), Skin, FRotator(0.f, 0.f, -35.f * s));
	}
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 110.f), FVector(0.9f, 0.85f, 0.75f), Skin);
	const float EyeY[3] = { -19.f, 0.f, 19.f };
	const float EyeZ[3] = { 114.f, 122.f, 114.f };
	for (int32 e = 0; e < 3; ++e)
	{
		Part(TEXT("Sphere"), FVector(33.f, EyeY[e], EyeZ[e]), FVector(0.2f), White);
		Part(TEXT("Sphere"), FVector(42.f, EyeY[e], EyeZ[e]), FVector(0.09f), Black);
	}
	Part(TEXT("Cube"), FVector(40.f, 0.f, 94.f), FVector(0.02f, 0.18f, 0.03f), Black);
	Animated = QZVis::AddScene(this, Body, FVector(0.f, 0.f, 140.f));
	LookParts.Add(Animated);
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Cylinder"), FVector(0.f, 16.f * s, 16.f), FVector(0.03f, 0.03f, 0.35f), Skin, FRotator(0.f, 0.f, -20.f * s), Animated);
		Part(TEXT("Sphere"), FVector(0.f, 23.f * s, 33.f), FVector(0.12f), Mats.Glow(this, Accent, 10.f), FRotator::ZeroRotator, Animated);
	}
	EyeOffset = FVector(46.f, 0.f, 118.f);
}

void AQZFigure::BuildRobot(const FLinearColor& Accent)
{
	UMaterialInterface* Metal = Mats.Lit(this, FLinearColor(0.7f, 0.72f, 0.76f), 0.28f, 0.85f);
	UMaterialInterface* Dark = Mats.Lit(this, FLinearColor(0.05f, 0.05f, 0.06f), 0.5f, 0.5f);
	UMaterialInterface* Paint = Mats.Lit(this, Accent, 0.35f, 0.3f, Accent * 0.1f);
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 22.f), FVector(0.45f, 0.45f, 0.22f), Dark, FRotator(0.f, 0.f, 90.f));
	Part(TEXT("Cube"), FVector(0.f, 0.f, 40.f), FVector(0.3f, 0.36f, 0.12f), Metal);
	Part(TEXT("Cube"), FVector(0.f, 0.f, 72.f), FVector(0.55f, 0.5f, 0.55f), Metal);
	Part(TEXT("Cube"), FVector(0.f, 0.f, 72.f), FVector(0.57f, 0.52f, 0.1f), Paint);
	Part(TEXT("Cube"), FVector(28.f, 0.f, 76.f), FVector(0.02f, 0.34f, 0.22f), Mats.Glow(this, Accent, 4.f));
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Cube"), FVector(0.f, 34.f * s, 70.f), FVector(0.12f, 0.12f, 0.4f), Metal);
		Part(TEXT("Sphere"), FVector(0.f, 34.f * s, 46.f), FVector(0.16f), Paint);
	}
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 105.f), FVector(0.12f, 0.12f, 0.14f), Dark);
	Part(TEXT("Cube"), FVector(0.f, 0.f, 126.f), FVector(0.5f, 0.48f, 0.36f), Metal);
	Part(TEXT("Cube"), FVector(24.f, 0.f, 128.f), FVector(0.03f, 0.4f, 0.16f), Dark);
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Sphere"), FVector(26.f, 10.f * s, 129.f), FVector(0.1f), Mats.Glow(this, FLinearColor(0.2f, 0.9f, 1.f), 12.f));
	}
	Animated = QZVis::AddScene(this, Body, FVector(0.f, 0.f, 145.f));
	LookParts.Add(Animated);
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 14.f), FVector(0.03f, 0.03f, 0.3f), Dark, FRotator::ZeroRotator, Animated);
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 31.f), FVector(0.1f), Mats.Glow(this, FLinearColor(1.f, 0.2f, 0.15f), 12.f), FRotator::ZeroRotator, Animated);
	EyeOffset = FVector(34.f, 0.f, 128.f);
}

void AQZFigure::BuildJelly(const FLinearColor& Accent)
{
	FloatHeight = 22.f;
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 110.f), FVector(0.95f, 0.95f, 0.75f), Mats.Glass(this, Accent, 0.45f));
	Part(TEXT("Sphere"), FVector(0.f, 0.f, 108.f), FVector(0.45f), Mats.Glow(this, Accent, 6.f));
	Part(TEXT("Cylinder"), FVector(0.f, 0.f, 82.f), FVector(0.9f, 0.9f, 0.06f), Mats.Glow(this, Accent, 2.f));
	UMaterialInterface* Black = Mats.Lit(this, FLinearColor(0.01f, 0.01f, 0.02f), 0.1f);
	for (int32 s = -1; s <= 1; s += 2)
	{
		Part(TEXT("Sphere"), FVector(42.f, 12.f * s, 116.f), FVector(0.09f), Black);
		Part(TEXT("Sphere"), FVector(45.f, 10.f * s, 119.f), FVector(0.03f), Mats.Glow(this, FLinearColor::White, 6.f));
	}
	Animated = QZVis::AddScene(this, Body, FVector(0.f, 0.f, 80.f));
	LookParts.Add(Animated);
	for (int32 t = 0; t < 7; ++t)
	{
		const float A = 2.f * PI * t / 7.f;
		const FVector Off(FMath::Cos(A) * 28.f, FMath::Sin(A) * 28.f, -32.f);
		Part(TEXT("Cylinder"), Off, FVector(0.05f, 0.05f, 0.6f), Mats.Glow(this, Accent * 0.8f, 3.f), FRotator(FMath::Cos(A) * 10.f, 0.f, FMath::Sin(A) * 10.f), Animated);
	}
	EyeOffset = FVector(48.f, 0.f, 112.f);
}

// ---------------------------------------------------------------------------------------------
// Local
// ---------------------------------------------------------------------------------------------

FVector AQZFigure::IdleLocation() const
{
	const AQZBoard* Board = GetBoard();
	if (!Board || !Board->IsValidSpace(VisualSpace))
	{
		return GetActorLocation();
	}
	return Board->GetStandLocation(VisualSpace, Slot);
}

FVector AQZFigure::GetEyeLocation() const
{
	return GetActorLocation() + GetFacing().RotateVector(EyeOffset) + FVector(0.f, 0.f, FloatHeight);
}

void AQZFigure::SetEgoHidden(bool bHidden)
{
	if (bEgoHidden == bHidden)
	{
		return;
	}
	bEgoHidden = bHidden;
	Body->SetVisibility(!bHidden, true);
	if (NameTag)
	{
		NameTag->SetVisibility(!bHidden);
	}
}

void AQZFigure::FaceCamera(USceneComponent* Comp) const
{
	if (!Comp)
	{
		return;
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager)
	{
		return;
	}
	const FVector ToCam = PC->PlayerCameraManager->GetCameraLocation() - Comp->GetComponentLocation();
	Comp->SetWorldRotation(FRotator(0.f, ToCam.Rotation().Yaw, 0.f));
}

void AQZFigure::UpdateDice(float DeltaSeconds)
{
	if (!DiceRoot)
	{
		return;
	}
	const AQZGameState* GS = GetWorld()->GetGameState<AQZGameState>();
	const bool bMine = GS && OwnerState && GS->ActivePlayer == OwnerState;
	const bool bRolling = bMine && GS->Phase == EQZPhase::Rolling;
	const bool bCounting = bMine && GS->StepsLeft > 0 &&
		(GS->Phase == EQZPhase::Moving || (GS->Phase == EQZPhase::Deciding && GS->Prompt.Kind != EQZPromptKind::TurnStart));
	const bool bShow = (bRolling || bCounting) && !bEgoHidden;
	DiceRoot->SetVisibility(bShow, true);
	if (!bShow)
	{
		return;
	}

	int32 Number = DiceShown;
	if (bRolling && GS->DiceResult <= 0)
	{
		DiceFlicker -= DeltaSeconds;
		if (DiceFlicker <= 0.f)
		{
			DiceFlicker = 0.07f;
			DiceShown = FMath::RandRange(1, 10);
			QZVis::PlaySfx(this, EQZSfx::Tick, 0.25f);
		}
		Number = DiceShown;
		DiceCube->AddRelativeRotation(FRotator(260.f, 410.f, 190.f) * DeltaSeconds);
		DiceRoot->SetRelativeLocation(FVector(0.f, 0.f, 270.f + 20.f * FMath::Abs(FMath::Sin(Time * 12.f))));
	}
	else
	{
		Number = bRolling ? GS->DiceResult : GS->StepsLeft;
		DiceCube->SetRelativeRotation(FMath::RInterpTo(DiceCube->GetRelativeRotation(), FRotator::ZeroRotator, DeltaSeconds, 12.f));
		DiceRoot->SetRelativeLocation(FVector(0.f, 0.f, 270.f));
		FaceCamera(DiceRoot);
	}
	for (UTextRenderComponent* T : DiceTexts)
	{
		if (T)
		{
			T->SetText(FText::AsNumber(Number));
		}
	}
}

void AQZFigure::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Time += DeltaSeconds;
	const float Now = GetWorld()->GetTimeSeconds();

	AQZBoard* Board = GetBoard();
	if (Board && Board->GetBuildVersion() != SeenBoardVersion && Board->IsReady())
	{
		SeenBoardVersion = Board->GetBuildVersion();
		VisualSpace = Space;
		if (Board->IsValidSpace(Space))
		{
			SetActorLocation(IdleLocation());
		}
	}

	// ---- position ----
	const float TeleportAge = Now - TeleportStart;
	if (TeleportAge < TeleportHalf * 2.f)
	{
		if (!bTeleportMoved && TeleportAge >= TeleportHalf)
		{
			bTeleportMoved = true;
			VisualSpace = TeleportTarget;
			SetActorLocation(IdleLocation());
		}
		const float S = TeleportAge < TeleportHalf ? 1.f - TeleportAge / TeleportHalf : (TeleportAge - TeleportHalf) / TeleportHalf;
		Body->SetRelativeScale3D(FVector(FMath::Max(S, 0.02f)));
		Body->AddRelativeRotation(FRotator(0.f, 900.f * DeltaSeconds, 0.f));
	}
	else
	{
		if (!bTeleportMoved)
		{
			bTeleportMoved = true;
			VisualSpace = TeleportTarget;
			SetActorLocation(IdleLocation());
		}
		Body->SetRelativeScale3D(FVector(1.f));
	}

	if (bWalking)
	{
		const float Alpha = FMath::Clamp((Now - WalkStart) / WalkDuration, 0.f, 1.f);
		const FVector P = FMath::Lerp(WalkFrom, WalkTo, Alpha) + FVector(0.f, 0.f, 28.f * FMath::Sin(Alpha * PI));
		SetActorLocation(P);
		if (Alpha >= 1.f)
		{
			bWalking = false;
			IdleTime = 0.f;
			QZVis::PlaySfx(this, EQZSfx::Step, 0.45f);
		}
	}
	else if (TeleportAge >= TeleportHalf * 2.f)
	{
		IdleTime += DeltaSeconds;
		if (IdleTime > 0.35f)
		{
			SetActorLocation(FMath::VInterpTo(GetActorLocation(), IdleLocation(), DeltaSeconds, 6.f));
		}
	}

	// ---- facing ----
	const AQZGameState* GS = GetWorld()->GetGameState<AQZGameState>();
	const bool bActive = GS && OwnerState && GS->ActivePlayer == OwnerState;
	if (!bWalking && !bActive && IdleTime > 0.5f && Board)
	{
		// idle figures look at the board center
		const FVector ToCenter = (Board->GetCenter() - GetActorLocation()).GetSafeNormal2D();
		if (!ToCenter.IsNearlyZero())
		{
			TargetYaw = ToCenter.Rotation().Yaw + 180.f; // look outward, like posing for the camera
		}
	}
	Yaw = FMath::FInterpTo(Yaw, Yaw + FMath::FindDeltaAngleDegrees(Yaw, TargetYaw), DeltaSeconds, 10.f);
	Yaw = FRotator::NormalizeAxis(Yaw);

	// ---- body animation ----
	float Bob = FloatHeight + (FloatHeight > 0.f ? 8.f * FMath::Sin(Time * 2.f + Slot) : 2.f * FMath::Sin(Time * 3.f + Slot));
	float Spin = 0.f;
	const float CheerAge = Now - CheerStart;
	if (CheerAge < 1.4f)
	{
		Bob += 55.f * FMath::Abs(FMath::Sin(CheerAge * PI * 2.2f));
		Spin = CheerAge / 1.4f * 360.f;
	}
	if (TeleportAge >= TeleportHalf * 2.f)
	{
		Body->SetRelativeRotation(FRotator(0.f, Yaw + Spin, bWalking ? 6.f * FMath::Sin(Time * 18.f) : 0.f));
	}
	Body->SetRelativeLocation(FVector(0.f, 0.f, Bob));
	if (Animated)
	{
		Animated->SetRelativeRotation(FRotator(6.f * FMath::Sin(Time * 2.5f + Slot), 0.f, 8.f * FMath::Sin(Time * 1.7f)));
	}

	// ---- tags, dice, popups ----
	if (NameTag)
	{
		FaceCamera(NameTag);
	}
	UpdateDice(DeltaSeconds);

	for (int32 i = Popups.Num() - 1; i >= 0; --i)
	{
		FPopup& P = Popups[i];
		UTextRenderComponent* T = P.Text.Get();
		P.Age += DeltaSeconds;
		if (!T || P.Age > 1.8f)
		{
			if (T)
			{
				T->DestroyComponent();
			}
			Popups.RemoveAt(i);
			continue;
		}
		T->SetRelativeLocation(FVector(0.f, 0.f, 210.f + 70.f * P.Age + 30.f * i));
		T->SetWorldSize(60.f * (P.Age < 0.15f ? P.Age / 0.15f * 1.3f : FMath::Lerp(1.3f, 0.9f, FMath::Min((P.Age - 0.15f) / 1.6f, 1.f))));
		FaceCamera(T);
	}
}

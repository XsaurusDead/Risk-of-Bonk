#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "QZTypes.h"
#include "QZVisuals.h"
#include "QZFigure.generated.h"

class AQZBoard;
class AQZPlayerState;
class UTextRenderComponent;

/**
 * A player's piece on the board (astronaut, alien, robot or star jelly), built from engine shapes.
 * The server decides where it walks; every machine animates the walk itself from the multicasts.
 */
UCLASS()
class QUIZMOS_API AQZFigure : public AActor
{
	GENERATED_BODY()

public:
	AQZFigure();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(ReplicatedUsing = OnRep_Look) int32 CharacterId = 0;
	UPROPERTY(ReplicatedUsing = OnRep_Look) int32 Slot = 0;
	UPROPERTY(ReplicatedUsing = OnRep_Look) FString DisplayName;
	UPROPERTY(ReplicatedUsing = OnRep_Space) int32 Space = INDEX_NONE;
	UPROPERTY(Replicated) TObjectPtr<AQZPlayerState> OwnerState;

	UFUNCTION(NetMulticast, Reliable) void MulticastStep(int32 To, float Duration);
	UFUNCTION(NetMulticast, Reliable) void MulticastTeleport(int32 To);
	UFUNCTION(NetMulticast, Unreliable) void MulticastPopup(const FString& Text, FLinearColor Color);
	UFUNCTION(NetMulticast, Unreliable) void MulticastCheer();

	// ---- server ----
	void SetLook(int32 InCharacterId, int32 InSlot, const FString& InName);
	void PlaceAt(int32 InSpace);

	// ---- local ----
	FVector GetEyeLocation() const;
	FRotator GetFacing() const { return FRotator(0.f, Yaw, 0.f); }
	bool IsWalking() const { return bWalking; }
	void SetEgoHidden(bool bHidden);

protected:
	UFUNCTION() void OnRep_Look();
	UFUNCTION() void OnRep_Space();

private:
	struct FPopup
	{
		TWeakObjectPtr<UTextRenderComponent> Text;
		float Age = 0.f;
	};

	AQZBoard* GetBoard() const;
	void RebuildLook();
	void ClearLook();
	void BuildAstronaut(const FLinearColor& Accent);
	void BuildAlien(const FLinearColor& Accent);
	void BuildRobot(const FLinearColor& Accent);
	void BuildJelly(const FLinearColor& Accent);
	UStaticMeshComponent* Part(const TCHAR* Shape, const FVector& Loc, const FVector& Scale, UMaterialInterface* Mat,
		const FRotator& Rot = FRotator::ZeroRotator, USceneComponent* Parent = nullptr);
	FVector IdleLocation() const;
	void UpdateDice(float DeltaSeconds);
	void FaceCamera(USceneComponent* Comp) const;

	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Root;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Body;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> Animated;   // tentacles / antenna wobble
	UPROPERTY(Transient) TObjectPtr<USceneComponent> DiceRoot;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> DiceCube;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextRenderComponent>> DiceTexts;
	UPROPERTY(Transient) TObjectPtr<UTextRenderComponent> NameTag;
	UPROPERTY(Transient) TArray<TObjectPtr<UActorComponent>> LookParts;
	UPROPERTY(Transient) FQZMatCache Mats;

	TArray<FPopup> Popups;

	int32 BuiltCharacter = -1;
	int32 BuiltSlot = -1;
	FVector EyeOffset = FVector(40.f, 0.f, 120.f);
	float FloatHeight = 0.f;

	int32 VisualSpace = INDEX_NONE;
	int32 SeenBoardVersion = -1;
	bool bWalking = false;
	FVector WalkFrom = FVector::ZeroVector;
	FVector WalkTo = FVector::ZeroVector;
	float WalkStart = 0.f;
	float WalkDuration = 0.35f;
	float IdleTime = 0.f;
	float Yaw = 0.f;
	float TargetYaw = 0.f;

	float TeleportStart = -100.f;
	int32 TeleportTarget = INDEX_NONE;
	bool bTeleportMoved = true;
	float CheerStart = -100.f;

	float DiceFlicker = 0.f;
	int32 DiceShown = 1;
	bool bEgoHidden = false;
	float Time = 0.f;
};

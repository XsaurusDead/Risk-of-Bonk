#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "QZTypes.h"
#include "QZGameState.generated.h"

class AQZBoard;
class AQZPlayerState;

DECLARE_MULTICAST_DELEGATE_FourParams(FQZOnAnnounce, const FString& /*Title*/, const FString& /*Text*/, FLinearColor /*Color*/, float /*Duration*/);
DECLARE_MULTICAST_DELEGATE_OneParam(FQZOnSfx, EQZSfx);

/** Everything the clients need to draw the game. Written only by AQZGameMode. */
UCLASS()
class QUIZMOS_API AQZGameState : public AGameStateBase
{
	GENERATED_BODY()

public:
	AQZGameState();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	UPROPERTY(Replicated) EQZPhase Phase = EQZPhase::Menu;
	UPROPERTY(Replicated) float PhaseStartTime = 0.f;
	UPROPERTY(Replicated) FQZLobbySettings Lobby;
	UPROPERTY(Replicated) TObjectPtr<AQZBoard> Board;
	UPROPERTY(Replicated) int32 Round = 0;
	UPROPERTY(Replicated) bool bFinalStretch = false;
	UPROPERTY(Replicated) TArray<TObjectPtr<AQZPlayerState>> TurnOrder;
	UPROPERTY(Replicated) TObjectPtr<AQZPlayerState> ActivePlayer;
	UPROPERTY(Replicated) int32 PlanetPrice = QZ::PlanetBasePrice;

	/** 0 while the dice are spinning. */
	UPROPERTY(Replicated) int32 DiceResult = 0;
	UPROPERTY(Replicated) int32 DiceCount = 1;
	UPROPERTY(Replicated) FString DiceText;
	UPROPERTY(Replicated) int32 StepsLeft = 0;

	/** Cameras look at this space when >= 0 (golden planet reveal, events). */
	UPROPERTY(Replicated) int32 FocusSpace = -1;

	UPROPERTY(Replicated) FQZPrompt Prompt;
	UPROPERTY(Replicated) FQZQuizView Quiz;
	UPROPERTY(Replicated) TArray<FString> Awards;

	UFUNCTION(NetMulticast, Reliable)
	void MulticastAnnounce(const FString& Title, const FString& Text, FLinearColor Color, float Duration);

	UFUNCTION(NetMulticast, Unreliable)
	void MulticastSfx(EQZSfx Sfx);

	FQZOnAnnounce OnAnnounce;
	FQZOnSfx OnSfx;

	float Now() const { return GetServerWorldTimeSeconds(); }

	/** All match players, best first (planets, then coins). */
	TArray<AQZPlayerState*> GetRanking() const;
	int32 GetRankOf(const AQZPlayerState* PS) const;
	TArray<AQZPlayerState*> GetMatchPlayers() const;
	AQZPlayerState* GetPlayerBySlot(int32 Slot) const;
	bool IsMatchRunning() const { return Phase != EQZPhase::Menu && Phase != EQZPhase::Lobby; }
};

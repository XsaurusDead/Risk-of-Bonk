#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "QZTypes.h"
#include "QZPlayerState.generated.h"

class AQZFigure;

UCLASS()
class QUIZMOS_API AQZPlayerState : public APlayerState
{
	GENERATED_BODY()

public:
	AQZPlayerState();

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	// ---- identity ----
	UPROPERTY(Replicated) int32 Slot = 0;
	UPROPERTY(Replicated) int32 CharacterId = 0;
	UPROPERTY(Replicated) bool bBot = false;
	UPROPERTY(Replicated) bool bHost = false;
	UPROPERTY(Replicated) TObjectPtr<AQZFigure> Figure;

	// ---- board ----
	UPROPERTY(Replicated) int32 Coins = QZ::StartCoins;
	UPROPERTY(Replicated) int32 Planets = 0;
	UPROPERTY(Replicated) TArray<EQZItem> Items;
	UPROPERTY(Replicated) int32 SkipTurns = 0;
	UPROPERTY(Replicated) int32 RollBonus = 0;

	// ---- quiz ----
	UPROPERTY(Replicated) bool bInQuiz = false;
	UPROPERTY(Replicated) int32 QuizPoints = 0;
	UPROPERTY(Replicated) int32 QuizCorrect = 0;
	UPROPERTY(Replicated) int32 Answer = -1;
	UPROPERTY(Replicated) float AnswerTime = 0.f;
	UPROPERTY(Replicated) int32 LastGain = 0;
	UPROPERTY(Replicated) uint8 HiddenMask = 0;   // 50:50 removed answers (bit per answer)
	UPROPERTY(Replicated) bool bGenius = false;
	UPROPERTY(Replicated) int32 QuizRank = 0;
	UPROPERTY(Replicated) int32 QuizCoins = 0;

	// ---- stats (bonus planets at the end) ----
	UPROPERTY(Replicated) int32 TotalCorrect = 0;
	UPROPERTY(Replicated) int32 TotalCoinsEarned = 0;
	UPROPERTY(Replicated) int32 SpacesWalked = 0;
	UPROPERTY(Replicated) int32 FinalRank = 0;

	/** Server only: how likely a bot answers right (0..1). */
	float BotSkill = 0.6f;

	// ---- helpers (server) ----
	/** Adds (or removes) coins, never below zero. Returns the real change. */
	int32 AddCoins(int32 Delta);
	bool HasItem(EQZItem Item) const { return Items.Contains(Item); }
	bool AddItem(EQZItem Item);
	bool RemoveItem(EQZItem Item);
	bool HasFreeItemSlot() const { return Items.Num() < QZ::MaxItems; }
	void ResetForMatch();
	void ResetQuiz(bool bParticipant);

	FString GetDisplayName() const { return GetPlayerName(); }
	FLinearColor GetColor() const { return QZ::SlotColor(Slot); }
	int32 GetSpace() const;
};

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "QZTypes.h"
#include "QZQuizDatabase.h"
#include "QZGameMode.generated.h"

class AQZBoard;
class AQZGameState;
class AQZPlayerState;
class AQZBotController;

/**
 * Server-side rules of Quizmos: lobby, turns, spaces, items, events, quizzes and the finale.
 * Everything runs as a chain of timed steps (Flow); clients only send requests through
 * AQZPlayerController and draw what AQZGameState tells them.
 */
UCLASS()
class QUIZMOS_API AQZGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AQZGameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual void BeginPlay() override;
	virtual void PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage) override;
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void Logout(AController* Exiting) override;
	virtual bool PlayerCanRestart_Implementation(APlayerController* Player) override;

	// ---- requests from players (sent through AQZPlayerController RPCs) ----
	void RequestLobbyFromMenu(AQZPlayerState* By);
	void RequestProfile(AQZPlayerState* By, const FString& Name, int32 CharacterId);
	void RequestLobbySettings(AQZPlayerState* By, const FQZLobbySettings& Settings);
	void RequestStart(AQZPlayerState* By);
	void RequestChoice(AQZPlayerState* By, int32 Serial, int32 Index);
	void RequestAnswer(AQZPlayerState* By, int32 Number, int32 Answer);
	void RequestQuizItem(AQZPlayerState* By, EQZItem Item);
	void RequestBackToLobby(AQZPlayerState* By);

private:
	// ---- setup ----
	AQZGameState* GS() const;
	void EnsureSetup();
	int32 FreeSlot(const AQZPlayerState* Except) const;
	void SpawnFigureFor(AQZPlayerState* PS);
	AQZPlayerState* SpawnBot();
	AQZPlayerState* ConvertToBot(AQZPlayerState* Old);
	void RemoveBots();
	TArray<AQZPlayerState*> GetHumans() const;
	FString NextBotName();

	// ---- flow helpers ----
	void Flow(float Delay, TFunction<void()> Fn);
	void SetPhase(EQZPhase Phase);
	void Ask(AQZPlayerState* Who, EQZPromptKind Kind, const FString& Title, const FString& Text, const TArray<FQZChoice>& Choices, int32 DefaultIndex);
	void ResolveChoice(int32 Index);
	void BotDecide();
	void Announce(const FString& Title, const FString& Text, const FLinearColor& Color, float Duration = 3.f);
	void Sfx(EQZSfx Sfx);
	void Popup(AQZPlayerState* PS, const FString& Text, const FLinearColor& Color);
	int32 ChangeCoins(AQZPlayerState* PS, int32 Delta);
	bool TryShield(AQZPlayerState* PS, const FString& What);
	void TeleportFigure(AQZPlayerState* PS, int32 Space);
	void SwapPlaces(AQZPlayerState* A, AQZPlayerState* B);
	EQZItem RandomItem(bool bRare) const;
	void GiveRandomItem(AQZPlayerState* PS, bool bRare);
	void PlaceGoldenPlanet(AQZPlayerState* AwayFrom);
	int32 SpaceBeforeGolden() const;
	int32 DistanceToGolden(const AQZPlayerState* PS) const;
	TArray<AQZPlayerState*> Others(const AQZPlayerState* PS) const;

	// ---- match ----
	void StartMatch();
	void BeginRound();
	void BeginTurn();
	void OfferTurnStart();
	bool CanUseItem(EQZItem Item, FString& OutWhyNot) const;
	void UseItem(int32 ItemIndex);
	void ApplyTargetItem(int32 TargetSlot);
	void Roll();
	void StartMove();
	void ContinueMove();
	void AskPath(int32 Current, const TArray<int32>& Next);
	void StepTo(int32 Space);
	void ArriveAt(int32 Space);
	void OfferPlanet();
	void BuyPlanet();
	void OfferShop();
	void BuyFromShop(int32 Value);
	void Land();
	void ResolveSpace();
	void DoEvent();
	void DoLucky();
	void DoBlackHole();
	void AskDuel();
	void EndTurn();
	void DoBoardEvent();
	void StartFinale();
	void GiveAward(int32 Index);
	void ShowFinalRanking();

	// ---- quiz ----
	int32 PickCategory();
	void BuildQueue(int32 Category, int32 Count);
	void StartQuiz();
	void StartMiniQuiz(EQZQuizMode Mode, const TArray<AQZPlayerState*>& Participants);
	void FillQuizView(int32 Category, EQZQuizMode Mode, int32 Count, int32 RouletteLength);
	void NextQuestion();
	void ScheduleBotAnswers();
	void ClearBotTimers();
	void RevealQuestion();
	void FinishQuiz();
	void EndMiniQuiz();
	void AfterFullQuiz();
	bool AllAnswered() const;
	void UseQuizItem(AQZPlayerState* PS, EQZItem Item);

	// ---- state ----
	bool bSetupDone = false;
	bool bStartInLobby = false;

	UPROPERTY(Transient) TObjectPtr<AQZBoard> Board;
	UPROPERTY(Transient) TObjectPtr<AQZPlayerState> Active;
	UPROPERTY(Transient) TArray<TObjectPtr<AQZPlayerState>> QuizParticipants;

	FTimerHandle FlowTimer;
	TArray<FTimerHandle> BotTimers;

	int32 TurnIndex = 0;
	int32 PromptSerial = 0;
	int32 DiceCount = 1;
	int32 FixedRoll = 0;
	bool bItemUsed = false;
	EQZItem PendingItem = EQZItem::None;
	FVector LastHeading = FVector::ForwardVector;
	TArray<int32> MeteorSpaces;
	TArray<FString> UsedBotNames;

	EQZQuizMode QuizMode = EQZQuizMode::Full;
	TArray<FQZQuestionData> QuizQueue;
	int32 QuizIndex = 0;
	int32 QuizCorrectIndex = 0;
	int32 QuizDifficulty = 2;
	float QuizDuration = QZ::QuizTime;
	int32 QuizCategory = 0;
	TArray<int32> RecentCategories;
	TSet<FString> UsedQuestions;

	static constexpr float StepTime = 0.36f;
};

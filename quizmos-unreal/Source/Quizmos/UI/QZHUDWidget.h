#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "QZTypes.h"
#include "QZHUDWidget.generated.h"

class UBorder;
class UCanvasPanel;
class UEditableTextBox;
class UHorizontalBox;
class UProgressBar;
class UScrollBox;
class UTextBlock;
class UUniformGridPanel;
class UVerticalBox;
class UWidget;
class AQZGameState;
class AQZPlayerState;
class AQZPlayerController;

/** A rounded button with a label (+ optional detail line) that calls a C++ lambda. */
UCLASS()
class QUIZMOS_API UQZButton : public UButton
{
	GENERATED_BODY()

public:
	void Setup(UTextBlock* InLabel, UTextBlock* InDetail, const FLinearColor& Color, TFunction<void()> InOnClick);
	void SetColor(const FLinearColor& Color);
	void SetLabel(const FString& Text);
	void SetDetail(const FString& Text);

	UPROPERTY(Transient) TObjectPtr<UTextBlock> Label;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> Detail;

private:
	UFUNCTION() void HandleClicked();

	TFunction<void()> OnClick;
	FLinearColor CurrentColor = FLinearColor::Transparent;
};

/**
 * The whole UI, built in C++ (no widget blueprints needed): main menu, lobby, player cards,
 * prompts, announcements, the quiz overlay, results and the end screen. It polls the replicated
 * game state every frame and only rebuilds button lists when they change.
 */
UCLASS()
class QUIZMOS_API UQZHUDWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void ToggleEscMenu();

protected:
	virtual void NativeOnInitialized() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	struct FCard
	{
		TObjectPtr<UBorder> Frame;
		TObjectPtr<UBorder> Stripe;
		TObjectPtr<UTextBlock> Name;
		TObjectPtr<UTextBlock> Coins;
		TObjectPtr<UTextBlock> Planets;
		TObjectPtr<UTextBlock> Items;
		TObjectPtr<UTextBlock> Rank;
		TObjectPtr<UTextBlock> Tag;
	};

	struct FAnnouncement
	{
		FString Title;
		FString Text;
		FLinearColor Color;
		float Duration = 3.f;
	};

	// building
	void Build();
	void BuildMenu();
	void BuildLobby();
	void BuildTopBar();
	void BuildPrompt();
	void BuildQuiz();
	void BuildGameOver();
	void BuildEscMenu();

	// updating
	void BindGameState(AQZGameState* GS);
	void UpdateMenu();
	void UpdateLobby(AQZGameState* GS);
	void UpdateCards(AQZGameState* GS);
	void UpdateRoundBox(AQZGameState* GS);
	void UpdatePrompt(AQZGameState* GS);
	void UpdateStatus(AQZGameState* GS);
	void UpdateQuiz(AQZGameState* GS, float DeltaTime);
	void UpdateGameOver(AQZGameState* GS);
	void UpdateAnnouncements(float DeltaTime);
	void UpdateLog(float DeltaTime);

	void OnAnnounce(const FString& Title, const FString& Text, FLinearColor Color, float Duration);
	void OnSfx(EQZSfx Sfx);
	void AddLog(const FString& Line, const FLinearColor& Color);

	AQZPlayerController* PC() const;
	AQZPlayerState* MyPS() const;

	// ---- widgets ----
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Root;

	// menu
	UPROPERTY(Transient) TObjectPtr<UWidget> MenuPanel;
	UPROPERTY(Transient) TObjectPtr<UEditableTextBox> NameBox;
	UPROPERTY(Transient) TObjectPtr<UEditableTextBox> AddressBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MenuStatus;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MenuCharacter;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> SessionList;
	int32 ShownFoundVersion = -1;

	// lobby
	UPROPERTY(Transient) TObjectPtr<UWidget> LobbyPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyInfo;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> LobbyPlayers;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyBoard;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyBoardDesc;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyTotal;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyRounds;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LobbyBots;
	UPROPERTY(Transient) TObjectPtr<UQZButton> StartButton;
	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> HostOnly;
	FString ShownLobbyPlayers;

	// in-game
	UPROPERTY(Transient) TObjectPtr<UWidget> TopBar;
	TArray<FCard> Cards;
	UPROPERTY(Transient) TObjectPtr<UWidget> RoundBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RoundText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RoundSub;
	UPROPERTY(Transient) TObjectPtr<UWidget> PromptPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PromptTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PromptText;
	UPROPERTY(Transient) TObjectPtr<UUniformGridPanel> PromptGrid;
	int32 ShownPromptSerial = -1;
	bool bShownPromptMine = false;
	UPROPERTY(Transient) TObjectPtr<UWidget> StatusPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> StatusText;
	UPROPERTY(Transient) TObjectPtr<UWidget> BannerPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> BannerBorder;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BannerTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BannerText;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> LogBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> HintText;

	// quiz
	UPROPERTY(Transient) TObjectPtr<UWidget> QuizPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> QuizHeader;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizCategory;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizTagline;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizProgress;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> QuizTimer;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizSeconds;
	UPROPERTY(Transient) TObjectPtr<UWidget> QuizQuestionBox;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizQuestion;
	UPROPERTY(Transient) TObjectPtr<UWidget> QuizAnswerGrid;
	UPROPERTY(Transient) TArray<TObjectPtr<UQZButton>> AnswerButtons;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> QuizFact;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> QuizPlayers;
	UPROPERTY(Transient) TObjectPtr<UHorizontalBox> QuizJokers;
	UPROPERTY(Transient) TObjectPtr<UQZButton> FiftyButton;
	UPROPERTY(Transient) TObjectPtr<UQZButton> GeniusButton;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> QuizResults;
	FString ShownQuizPlayers;
	FString ShownQuizResults;
	int32 LastTickSecond = -1;
	int32 RevealSoundFor = -1;

	// game over
	UPROPERTY(Transient) TObjectPtr<UWidget> GameOverPanel;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> GameOverList;
	UPROPERTY(Transient) TObjectPtr<UQZButton> AgainButton;
	FString ShownGameOver;

	// escape menu
	UPROPERTY(Transient) TObjectPtr<UWidget> EscPanel;
	bool bEscOpen = false;

	// announcements / log
	TArray<FAnnouncement> Queue;
	float BannerTime = 0.f;
	float BannerDuration = 0.f;
	bool bBannerActive = false;
	struct FLogLine
	{
		TObjectPtr<UTextBlock> Text;
		float Age = 0.f;
	};
	TArray<FLogLine> LogLines;

	TWeakObjectPtr<AQZGameState> BoundState;
	float Time = 0.f;
};

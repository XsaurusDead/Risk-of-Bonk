#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "Misc/EngineVersionComparison.h"
#include "QZTypes.generated.h"

// UE 5.5 made NetUpdateFrequency private.
#if UE_VERSION_OLDER_THAN(5, 5, 0)
#define QZ_SET_NET_FREQ(Frequency) NetUpdateFrequency = (Frequency)
#else
#define QZ_SET_NET_FREQ(Frequency) SetNetUpdateFrequency(Frequency)
#endif

/** The big phases of a match. Everything the clients show is derived from this + the prompt / quiz view. */
UENUM(BlueprintType)
enum class EQZPhase : uint8
{
	Menu,          // standalone main menu (attract mode)
	Lobby,         // waiting for players, host picks board / rounds / bots
	Intro,         // board introduction + golden planet reveal
	Deciding,      // a player has to pick something (see FQZPrompt)
	Rolling,       // dice are spinning
	Moving,        // a figure walks over the board (ego view for its owner)
	Resolving,     // the landed space / an event is being resolved
	QuizIntro,     // category roulette
	QuizQuestion,  // a question is open
	QuizReveal,    // correct answer is shown
	QuizResults,   // coins for the quiz ranking
	GameOver
};

UENUM(BlueprintType)
enum class EQZSpace : uint8
{
	Blue,       // Sternenstaub: +3 coins
	Red,        // Meteor: -3 coins
	Event,      // random event ("?")
	Item,       // cargo crate: random item
	Lucky,      // comet: good roulette
	BlackHole,  // black hole: bad roulette
	Duel,       // quiz duel against another player
	Shop,       // space station (pass-through, does not count as a step)
	Wormhole,   // teleports to its partner wormhole
	Start
};

UENUM(BlueprintType)
enum class EQZItem : uint8
{
	None,
	DoubleDice,
	TripleDice,
	NaviDice,
	TractorBeam,
	GravityClaw,
	WarpSwap,
	PlasmaShield,
	FiftyFifty,
	GeniusSerum,
	MeteorTrap,
	StarCompass,
	MAX UMETA(Hidden)
};

UENUM(BlueprintType)
enum class EQZPromptKind : uint8
{
	None,
	TurnStart,  // roll or use an item
	Path,       // junction
	Shop,       // space station
	Planet,     // buy the golden planet?
	Target,     // pick a player for an item
	Number,     // navi dice: pick 1-10
	Duel        // pick a duel opponent
};

UENUM(BlueprintType)
enum class EQZSfx : uint8
{
	Click, Dice, Step, CoinGain, CoinLoss, Correct, Wrong, Fanfare, Whoosh, Item, Tick, Event, Bad,
	MAX UMETA(Hidden)
};

UENUM(BlueprintType)
enum class EQZQuizMode : uint8
{
	Full,   // the 7-question quiz after every round
	Duel,   // one question, two players, coins at stake
	Blitz   // one bonus question for one player
};

USTRUCT(BlueprintType)
struct FQZChoice
{
	GENERATED_BODY()

	UPROPERTY() FString Label;
	UPROPERTY() FString Detail;
	UPROPERTY() int32 Value = 0;
	UPROPERTY() bool bEnabled = true;
	UPROPERTY() FLinearColor Color = FLinearColor(0.2f, 0.35f, 0.9f, 1.f);

	static FQZChoice Make(const FString& InLabel, const FString& InDetail, int32 InValue, bool bInEnabled = true,
		const FLinearColor& InColor = FLinearColor(0.2f, 0.35f, 0.9f, 1.f))
	{
		FQZChoice C;
		C.Label = InLabel;
		C.Detail = InDetail;
		C.Value = InValue;
		C.bEnabled = bInEnabled;
		C.Color = InColor;
		return C;
	}
};

/** A decision one player has to make. Replicated in the game state so every client can show who decides what. */
USTRUCT(BlueprintType)
struct FQZPrompt
{
	GENERATED_BODY()

	UPROPERTY() int32 Serial = 0;
	UPROPERTY() EQZPromptKind Kind = EQZPromptKind::None;
	UPROPERTY() TObjectPtr<APlayerState> Decider = nullptr;
	UPROPERTY() FString Title;
	UPROPERTY() FString Text;
	UPROPERTY() TArray<FQZChoice> Choices;
	UPROPERTY() int32 DefaultIndex = 0;
};

/** What the clients need to draw the quiz. */
USTRUCT(BlueprintType)
struct FQZQuizView
{
	GENERATED_BODY()

	UPROPERTY() EQZQuizMode Mode = EQZQuizMode::Full;
	UPROPERTY() FString Category;
	UPROPERTY() FString Tagline;
	UPROPERTY() FLinearColor Color = FLinearColor::White;
	UPROPERTY() TArray<FString> Roulette;
	UPROPERTY() int32 Number = 0;
	UPROPERTY() int32 Count = 7;
	UPROPERTY() FString Question;
	UPROPERTY() TArray<FString> Answers;
	UPROPERTY() int32 Correct = -1;
	UPROPERTY() FString Fact;
	UPROPERTY() float StartTime = 0.f;
	UPROPERTY() float EndTime = 0.f;
};

USTRUCT(BlueprintType)
struct FQZLobbySettings
{
	GENERATED_BODY()

	UPROPERTY() int32 BoardId = 0;
	UPROPERTY() int32 TotalPlayers = 4;  // humans + bots
	UPROPERTY() int32 Rounds = 12;
	UPROPERTY() int32 BotLevel = 1;      // 0 easy, 1 normal, 2 hard
};

/** Static game data (names, prices, colors). */
namespace QZ
{
	constexpr int32 MaxPlayers = 4;
	constexpr int32 MaxItems = 3;
	constexpr int32 NumCharacters = 4;
	constexpr int32 NumBoards = 4;
	constexpr int32 StartCoins = 10;
	constexpr int32 PlanetBasePrice = 20;
	constexpr int32 QuizQuestions = 7;
	constexpr float QuizTime = 15.f;
	constexpr float DuelTime = 12.f;

	FString ItemName(EQZItem Item);
	FString ItemDesc(EQZItem Item);
	int32 ItemPrice(EQZItem Item);
	int32 ItemWeight(EQZItem Item);
	FLinearColor ItemColor(EQZItem Item);
	bool ItemNeedsTarget(EQZItem Item);
	bool ItemIsQuizItem(EQZItem Item);
	bool ItemIsPassive(EQZItem Item);
	bool ItemUsableOnBoard(EQZItem Item);

	FString SpaceName(EQZSpace Space);
	FString SpaceSymbol(EQZSpace Space);
	FLinearColor SpaceColor(EQZSpace Space);
	/** Shops do not count as a step (you can never end your move on one). */
	bool SpaceCounts(EQZSpace Space);

	FLinearColor SlotColor(int32 Slot);
	FString SlotColorName(int32 Slot);
	FString CharacterName(int32 Id);
	FString CharacterDesc(int32 Id);

	FString BotLevelName(int32 Level);
	float BotSkill(int32 Level);
}

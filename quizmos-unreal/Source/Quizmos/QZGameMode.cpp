#include "QZGameMode.h"

#include "Quizmos.h"
#include "QZBoard.h"
#include "QZBotController.h"
#include "QZFigure.h"
#include "QZGameState.h"
#include "QZPlayerController.h"
#include "QZPlayerState.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

namespace
{
	const FLinearColor ColGold(1.f, 0.78f, 0.2f);
	const FLinearColor ColRed(1.f, 0.3f, 0.25f);
	const FLinearColor ColGreen(0.35f, 1.f, 0.45f);
	const FLinearColor ColBlue(0.4f, 0.65f, 1.f);
	const FLinearColor ColPurple(0.75f, 0.4f, 1.f);
	const FLinearColor ColWhite(0.95f, 0.95f, 1.f);
	const FLinearColor ColCyan(0.3f, 0.9f, 1.f);

	FString CoinText(int32 Amount)
	{
		return FString::Printf(TEXT("%d %s"), Amount, Amount == 1 ? TEXT("M\u00FCnze") : TEXT("M\u00FCnzen"));
	}

	template <typename T>
	void ShuffleArray(TArray<T>& Array)
	{
		for (int32 i = Array.Num() - 1; i > 0; --i)
		{
			Array.Swap(i, FMath::RandRange(0, i));
		}
	}

	FString JoinNames(const TArray<AQZPlayerState*>& Players)
	{
		FString Out;
		for (int32 i = 0; i < Players.Num(); ++i)
		{
			if (i > 0)
			{
				Out += (i == Players.Num() - 1) ? TEXT(" und ") : TEXT(", ");
			}
			Out += Players[i]->GetPlayerName();
		}
		return Out;
	}
}

AQZGameMode::AQZGameMode()
{
	GameStateClass = AQZGameState::StaticClass();
	PlayerStateClass = AQZPlayerState::StaticClass();
	PlayerControllerClass = AQZPlayerController::StaticClass();
	DefaultPawnClass = nullptr;
	SpectatorClass = nullptr;
	bUseSeamlessTravel = false;
}

AQZGameState* AQZGameMode::GS() const
{
	return GetGameState<AQZGameState>();
}

void AQZGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);
	bStartInLobby = UGameplayStatics::HasOption(Options, TEXT("lobby"));
}

void AQZGameMode::EnsureSetup()
{
	if (bSetupDone || !GS())
	{
		return;
	}
	bSetupDone = true;

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Board = GetWorld()->SpawnActor<AQZBoard>(AQZBoard::StaticClass(), FTransform::Identity, Params);
	GS()->Board = Board;
	GS()->Lobby = FQZLobbySettings();
	GS()->Lobby.BoardId = FMath::RandRange(0, QZ::NumBoards - 1);
	Board->InitBoard(GS()->Lobby.BoardId);

	const ENetMode NetMode = GetNetMode();
	const bool bServer = NetMode == NM_ListenServer || NetMode == NM_DedicatedServer;
	SetPhase((bStartInLobby || bServer) ? EQZPhase::Lobby : EQZPhase::Menu);
}

void AQZGameMode::BeginPlay()
{
	Super::BeginPlay();
	EnsureSetup();
	if (GS()->Phase == EQZPhase::Menu && GetNetMode() == NM_ListenServer)
	{
		SetPhase(EQZPhase::Lobby);
	}
}

bool AQZGameMode::PlayerCanRestart_Implementation(APlayerController* Player)
{
	return false; // no pawns: the board figures are separate actors
}

void AQZGameMode::PreLogin(const FString& Options, const FString& Address, const FUniqueNetIdRepl& UniqueId, FString& ErrorMessage)
{
	Super::PreLogin(Options, Address, UniqueId, ErrorMessage);
	if (!ErrorMessage.IsEmpty())
	{
		return;
	}
	if (GS() && GS()->IsMatchRunning())
	{
		ErrorMessage = TEXT("Das Spiel l\u00E4uft bereits.");
	}
	else if (GetHumans().Num() >= QZ::MaxPlayers)
	{
		ErrorMessage = TEXT("Die Lobby ist voll.");
	}
}

void AQZGameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	EnsureSetup();

	AQZPlayerState* PS = NewPlayer ? NewPlayer->GetPlayerState<AQZPlayerState>() : nullptr;
	if (!PS)
	{
		return;
	}
	PS->bBot = false;
	PS->bHost = NewPlayer->IsLocalController();
	PS->Slot = FreeSlot(PS);
	PS->CharacterId = PS->Slot % QZ::NumCharacters;
	PS->ResetForMatch();
	if (PS->GetPlayerName().IsEmpty() || PS->GetPlayerName().StartsWith(TEXT("Player")) || PS->GetPlayerName().StartsWith(TEXT("DESKTOP")))
	{
		PS->SetPlayerName(FString::Printf(TEXT("Spieler %d"), PS->Slot + 1));
	}
	SpawnFigureFor(PS);

	if (GS()->Phase == EQZPhase::Lobby && !PS->bHost)
	{
		Announce(TEXT("Neue Crew an Bord!"), FString::Printf(TEXT("%s ist der Lobby beigetreten."), *PS->GetPlayerName()), PS->GetColor(), 2.5f);
		Sfx(EQZSfx::Item);
	}
}

void AQZGameMode::Logout(AController* Exiting)
{
	AQZPlayerState* PS = Exiting ? Exiting->GetPlayerState<AQZPlayerState>() : nullptr;
	if (PS && !PS->bBot && GS())
	{
		if (GS()->IsMatchRunning() && GS()->TurnOrder.Contains(PS))
		{
			AQZPlayerState* Bot = ConvertToBot(PS);
			Announce(TEXT("Verbindung verloren"), FString::Printf(TEXT("%s hat das Spiel verlassen \u2013 ein Bot \u00FCbernimmt."), *PS->GetPlayerName()),
				ColRed, 3.f);
			(void)Bot;
		}
		else if (PS->Figure)
		{
			PS->Figure->Destroy();
			PS->Figure = nullptr;
		}
	}
	Super::Logout(Exiting);
}

int32 AQZGameMode::FreeSlot(const AQZPlayerState* Except) const
{
	TSet<int32> Used;
	for (APlayerState* P : GS()->PlayerArray)
	{
		const AQZPlayerState* Q = Cast<AQZPlayerState>(P);
		if (Q && Q != Except)
		{
			Used.Add(Q->Slot);
		}
	}
	for (int32 i = 0; i < QZ::MaxPlayers; ++i)
	{
		if (!Used.Contains(i))
		{
			return i;
		}
	}
	return 0;
}

TArray<AQZPlayerState*> AQZGameMode::GetHumans() const
{
	TArray<AQZPlayerState*> Out;
	if (!GS())
	{
		return Out;
	}
	for (APlayerState* P : GS()->PlayerArray)
	{
		AQZPlayerState* Q = Cast<AQZPlayerState>(P);
		if (Q && !Q->bBot && !Q->IsABot())
		{
			Out.Add(Q);
		}
	}
	return Out;
}

void AQZGameMode::SpawnFigureFor(AQZPlayerState* PS)
{
	if (!PS || PS->Figure || !Board)
	{
		return;
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AQZFigure* Fig = GetWorld()->SpawnActor<AQZFigure>(AQZFigure::StaticClass(), FTransform(Board->GetSpaceLocation(Board->GetStart())), Params);
	Fig->OwnerState = PS;
	Fig->SetLook(PS->CharacterId, PS->Slot, PS->GetPlayerName());
	Fig->PlaceAt(Board->GetStart());
	PS->Figure = Fig;
}

FString AQZGameMode::NextBotName()
{
	static const TCHAR* Names[] =
	{
		TEXT("Orbit-Olli"), TEXT("Nebula-Nina"), TEXT("Kommander Keks"), TEXT("Professor Pulsar"),
		TEXT("Astro-Anni"), TEXT("Kosmo-Kalle"), TEXT("Gala-Xia"), TEXT("Captain Krater"), TEXT("Luna Lexikon"), TEXT("Quasar-Quentin")
	};
	TArray<FString> Free;
	for (const TCHAR* N : Names)
	{
		if (!UsedBotNames.Contains(N))
		{
			Free.Add(N);
		}
	}
	if (Free.Num() == 0)
	{
		UsedBotNames.Reset();
		return Names[FMath::RandRange(0, static_cast<int32>(UE_ARRAY_COUNT(Names)) - 1)];
	}
	const FString Pick = Free[FMath::RandRange(0, Free.Num() - 1)];
	UsedBotNames.Add(Pick);
	return Pick;
}

AQZPlayerState* AQZGameMode::SpawnBot()
{
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AQZBotController* Bot = GetWorld()->SpawnActor<AQZBotController>(AQZBotController::StaticClass(), FTransform::Identity, Params);
	AQZPlayerState* PS = Bot ? Bot->GetPlayerState<AQZPlayerState>() : nullptr;
	if (PS)
	{
		PS->bBot = true;
		PS->SetIsABot(true);
		PS->BotSkill = FMath::Clamp(QZ::BotSkill(GS()->Lobby.BotLevel) + FMath::FRandRange(-0.05f, 0.05f), 0.2f, 0.95f);
	}
	return PS;
}

AQZPlayerState* AQZGameMode::ConvertToBot(AQZPlayerState* Old)
{
	AQZPlayerState* New = SpawnBot();
	if (!New)
	{
		return nullptr;
	}
	New->Slot = Old->Slot;
	New->CharacterId = Old->CharacterId;
	New->Coins = Old->Coins;
	New->Planets = Old->Planets;
	New->Items = Old->Items;
	New->SkipTurns = Old->SkipTurns;
	New->RollBonus = Old->RollBonus;
	New->bInQuiz = Old->bInQuiz;
	New->QuizPoints = Old->QuizPoints;
	New->QuizCorrect = Old->QuizCorrect;
	New->Answer = Old->Answer;
	New->bGenius = Old->bGenius;
	New->HiddenMask = Old->HiddenMask;
	New->TotalCorrect = Old->TotalCorrect;
	New->TotalCoinsEarned = Old->TotalCoinsEarned;
	New->SpacesWalked = Old->SpacesWalked;
	New->SetPlayerName(Old->GetPlayerName() + TEXT(" (Bot)"));
	New->Figure = Old->Figure;
	Old->Figure = nullptr;
	if (New->Figure)
	{
		New->Figure->OwnerState = New;
		New->Figure->SetLook(New->CharacterId, New->Slot, New->GetPlayerName());
	}

	const int32 Index = GS()->TurnOrder.Find(Old);
	if (Index != INDEX_NONE)
	{
		GS()->TurnOrder[Index] = New;
	}
	const int32 QuizIndexOf = QuizParticipants.Find(Old);
	if (QuizIndexOf != INDEX_NONE)
	{
		QuizParticipants[QuizIndexOf] = New;
	}
	if (Active.Get() == Old)
	{
		Active = New;
		GS()->ActivePlayer = New;
	}
	if (GS()->Prompt.Decider.Get() == Old)
	{
		GS()->Prompt.Decider = New;
		if (GS()->Phase == EQZPhase::Deciding)
		{
			Flow(1.2f, [this]() { BotDecide(); });
		}
	}
	return New;
}

void AQZGameMode::RemoveBots()
{
	TArray<AQZPlayerState*> Bots;
	for (APlayerState* P : GS()->PlayerArray)
	{
		AQZPlayerState* Q = Cast<AQZPlayerState>(P);
		if (Q && Q->bBot)
		{
			Bots.Add(Q);
		}
	}
	for (AQZPlayerState* Bot : Bots)
	{
		if (Bot->Figure)
		{
			Bot->Figure->Destroy();
			Bot->Figure = nullptr;
		}
		if (AController* C = Cast<AController>(Bot->GetOwner()))
		{
			C->Destroy();
		}
	}
	UsedBotNames.Reset();
}

// ---------------------------------------------------------------------------------------------
// Flow helpers
// ---------------------------------------------------------------------------------------------

void AQZGameMode::Flow(float Delay, TFunction<void()> Fn)
{
	FTimerManager& TM = GetWorldTimerManager();
	TM.ClearTimer(FlowTimer);
	TM.SetTimer(FlowTimer, FTimerDelegate::CreateWeakLambda(this, [Fn]() { Fn(); }), FMath::Max(Delay, 0.01f), false);
}

void AQZGameMode::SetPhase(EQZPhase Phase)
{
	AQZGameState* State = GS();
	State->Phase = Phase;
	State->PhaseStartTime = State->Now();
	if (Phase != EQZPhase::Deciding)
	{
		State->Prompt.Kind = EQZPromptKind::None;
		State->Prompt.Choices.Reset();
		State->Prompt.Decider = nullptr;
	}
}

void AQZGameMode::Ask(AQZPlayerState* Who, EQZPromptKind Kind, const FString& Title, const FString& Text, const TArray<FQZChoice>& Choices, int32 DefaultIndex)
{
	SetPhase(EQZPhase::Deciding);
	FQZPrompt P;
	P.Serial = ++PromptSerial;
	P.Kind = Kind;
	P.Decider = Who;
	P.Title = Title;
	P.Text = Text;
	P.Choices = Choices;
	P.DefaultIndex = FMath::Clamp(DefaultIndex, 0, FMath::Max(0, Choices.Num() - 1));
	GS()->Prompt = P;

	if (!Who || Who->bBot)
	{
		Flow(FMath::FRandRange(1.0f, 1.8f), [this]() { BotDecide(); });
	}
	else
	{
		// AFK safety: after 45 s the default is taken
		Flow(45.f, [this]() { ResolveChoice(GS()->Prompt.DefaultIndex); });
	}
}

void AQZGameMode::RequestChoice(AQZPlayerState* By, int32 Serial, int32 Index)
{
	const FQZPrompt& P = GS()->Prompt;
	if (GS()->Phase != EQZPhase::Deciding || P.Decider.Get() != By || P.Serial != Serial)
	{
		return;
	}
	if (!P.Choices.IsValidIndex(Index) || !P.Choices[Index].bEnabled)
	{
		return;
	}
	ResolveChoice(Index);
}

void AQZGameMode::ResolveChoice(int32 Index)
{
	const FQZPrompt P = GS()->Prompt;
	if (GS()->Phase != EQZPhase::Deciding || P.Choices.Num() == 0)
	{
		return;
	}
	if (!P.Choices.IsValidIndex(Index) || !P.Choices[Index].bEnabled)
	{
		Index = INDEX_NONE;
		for (int32 i = 0; i < P.Choices.Num(); ++i)
		{
			if (P.Choices[i].bEnabled)
			{
				Index = i;
				break;
			}
		}
		if (Index == INDEX_NONE)
		{
			return;
		}
	}
	GetWorldTimerManager().ClearTimer(FlowTimer);
	const int32 Value = P.Choices[Index].Value;
	SetPhase(EQZPhase::Resolving);

	switch (P.Kind)
	{
	case EQZPromptKind::TurnStart:
		if (Value < 0)
		{
			Roll();
		}
		else
		{
			UseItem(Value);
		}
		break;
	case EQZPromptKind::Path:
		StepTo(Value);
		break;
	case EQZPromptKind::Shop:
		BuyFromShop(Value);
		break;
	case EQZPromptKind::Planet:
		if (Value == 1)
		{
			BuyPlanet();
		}
		else
		{
			ContinueMove();
		}
		break;
	case EQZPromptKind::Target:
		ApplyTargetItem(Value);
		break;
	case EQZPromptKind::Number:
		FixedRoll = FMath::Clamp(Value, 1, 10);
		Roll();
		break;
	case EQZPromptKind::Duel:
	{
		AQZPlayerState* Opponent = GS()->GetPlayerBySlot(Value);
		if (Opponent && Opponent != Active)
		{
			StartMiniQuiz(EQZQuizMode::Duel, { Active.Get(), Opponent });
		}
		else
		{
			EndTurn();
		}
		break;
	}
	default:
		EndTurn();
		break;
	}
}

void AQZGameMode::Announce(const FString& Title, const FString& Text, const FLinearColor& Color, float Duration)
{
	GS()->MulticastAnnounce(Title, Text, Color, Duration);
}

void AQZGameMode::Sfx(EQZSfx InSfx)
{
	GS()->MulticastSfx(InSfx);
}

void AQZGameMode::Popup(AQZPlayerState* PS, const FString& Text, const FLinearColor& Color)
{
	if (PS && PS->Figure)
	{
		PS->Figure->MulticastPopup(Text, Color);
	}
}

int32 AQZGameMode::ChangeCoins(AQZPlayerState* PS, int32 Delta)
{
	if (!PS || Delta == 0)
	{
		return 0;
	}
	const int32 Real = PS->AddCoins(Delta);
	if (Real != 0)
	{
		Popup(PS, FString::Printf(TEXT("%+d"), Real), Real > 0 ? ColGold : ColRed);
	}
	return Real;
}

bool AQZGameMode::TryShield(AQZPlayerState* PS, const FString& What)
{
	if (PS && PS->RemoveItem(EQZItem::PlasmaShield))
	{
		Announce(TEXT("Plasma-Schild!"), FString::Printf(TEXT("%s blockt %s."), *PS->GetPlayerName(), *What), ColCyan, 2.5f);
		Popup(PS, TEXT("Schild!"), ColCyan);
		Sfx(EQZSfx::Item);
		return true;
	}
	return false;
}

void AQZGameMode::TeleportFigure(AQZPlayerState* PS, int32 Space)
{
	if (!PS || !PS->Figure || !Board->IsValidSpace(Space))
	{
		return;
	}
	PS->Figure->MulticastTeleport(Space);
	PS->Figure->Space = Space;
}

void AQZGameMode::SwapPlaces(AQZPlayerState* A, AQZPlayerState* B)
{
	if (!A || !B || A == B)
	{
		return;
	}
	const int32 SpaceA = A->GetSpace();
	const int32 SpaceB = B->GetSpace();
	TeleportFigure(A, SpaceB);
	TeleportFigure(B, SpaceA);
}

EQZItem AQZGameMode::RandomItem(bool bRare) const
{
	int32 Total = 0;
	TArray<TPair<EQZItem, int32>> Pool;
	for (int32 i = 1; i < static_cast<int32>(EQZItem::MAX); ++i)
	{
		const EQZItem It = static_cast<EQZItem>(i);
		int32 W = QZ::ItemWeight(It);
		if (bRare)
		{
			W = QZ::ItemPrice(It) >= 8 ? 10 : 0;
		}
		if (W > 0)
		{
			Pool.Add(TPair<EQZItem, int32>(It, W));
			Total += W;
		}
	}
	int32 Roll = FMath::RandRange(0, FMath::Max(Total - 1, 0));
	for (const TPair<EQZItem, int32>& P : Pool)
	{
		if (Roll < P.Value)
		{
			return P.Key;
		}
		Roll -= P.Value;
	}
	return EQZItem::DoubleDice;
}

void AQZGameMode::GiveRandomItem(AQZPlayerState* PS, bool bRare)
{
	if (!PS->HasFreeItemSlot())
	{
		ChangeCoins(PS, 5);
		Announce(TEXT("Frachtraum voll!"), FString::Printf(TEXT("%s verkauft die Fracht f\u00FCr 5 M\u00FCnzen."), *PS->GetPlayerName()), ColGold, 2.5f);
		Sfx(EQZSfx::CoinGain);
		return;
	}
	const EQZItem It = RandomItem(bRare);
	PS->AddItem(It);
	Popup(PS, QZ::ItemName(It), QZ::ItemColor(It));
	Announce(FString::Printf(TEXT("%s: %s"), *PS->GetPlayerName(), *QZ::ItemName(It)), QZ::ItemDesc(It), QZ::ItemColor(It), 3.f);
	Sfx(EQZSfx::Item);
}

void AQZGameMode::PlaceGoldenPlanet(AQZPlayerState* AwayFrom)
{
	TArray<int32> Good;
	TArray<int32> Fallback;
	const int32 Current = Board->GetGolden();
	const int32 From = AwayFrom ? AwayFrom->GetSpace() : INDEX_NONE;
	TSet<int32> Occupied;
	for (AQZPlayerState* PS : GS()->GetMatchPlayers())
	{
		Occupied.Add(PS->GetSpace());
	}
	for (int32 i = 0; i < Board->Num(); ++i)
	{
		const EQZSpace T = Board->GetType(i);
		const bool bAllowed = T == EQZSpace::Blue || T == EQZSpace::Red || T == EQZSpace::Event || T == EQZSpace::Item || T == EQZSpace::Duel;
		if (!bAllowed || i == Current)
		{
			continue;
		}
		Fallback.Add(i);
		const bool bFar = From == INDEX_NONE || Board->Distance(From, i) >= 8;
		if (bFar && !Occupied.Contains(i))
		{
			Good.Add(i);
		}
	}
	const TArray<int32>& Pool = Good.Num() > 0 ? Good : Fallback;
	if (Pool.Num() > 0)
	{
		Board->SetGolden(Pool[FMath::RandRange(0, Pool.Num() - 1)]);
	}
}

int32 AQZGameMode::SpaceBeforeGolden() const
{
	const int32 Golden = Board->GetGolden();
	if (!Board->IsValidSpace(Golden))
	{
		return INDEX_NONE;
	}
	TArray<int32> Prev = Board->GetPrev(Golden);
	for (int32 Guard = 0; Guard < 4 && Prev.Num() > 0; ++Guard)
	{
		for (int32 P : Prev)
		{
			if (QZ::SpaceCounts(Board->GetType(P)) && Board->GetType(P) != EQZSpace::Wormhole)
			{
				return P;
			}
		}
		Prev = Board->GetPrev(Prev[0]);
	}
	return INDEX_NONE;
}

int32 AQZGameMode::DistanceToGolden(const AQZPlayerState* PS) const
{
	return PS ? Board->Distance(PS->GetSpace(), Board->GetGolden()) : 9999;
}

TArray<AQZPlayerState*> AQZGameMode::Others(const AQZPlayerState* PS) const
{
	TArray<AQZPlayerState*> Out;
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		if (P != PS)
		{
			Out.Add(P);
		}
	}
	return Out;
}

// ---------------------------------------------------------------------------------------------
// Menu / lobby requests
// ---------------------------------------------------------------------------------------------

void AQZGameMode::RequestLobbyFromMenu(AQZPlayerState* By)
{
	if (GS()->Phase == EQZPhase::Menu && By)
	{
		By->bHost = true;
		SetPhase(EQZPhase::Lobby);
	}
}

void AQZGameMode::RequestProfile(AQZPlayerState* By, const FString& Name, int32 CharacterId)
{
	if (!By || GS()->IsMatchRunning())
	{
		return;
	}
	FString Clean = Name.TrimStartAndEnd().Left(16);
	Clean.ReplaceInline(TEXT("\n"), TEXT(" "));
	if (Clean.IsEmpty())
	{
		Clean = FString::Printf(TEXT("Spieler %d"), By->Slot + 1);
	}
	By->SetPlayerName(Clean);
	By->CharacterId = ((CharacterId % QZ::NumCharacters) + QZ::NumCharacters) % QZ::NumCharacters;
	if (By->Figure)
	{
		By->Figure->SetLook(By->CharacterId, By->Slot, Clean);
	}
}

void AQZGameMode::RequestLobbySettings(AQZPlayerState* By, const FQZLobbySettings& Settings)
{
	if (!By || !By->bHost || GS()->IsMatchRunning())
	{
		return;
	}
	FQZLobbySettings S = Settings;
	S.BoardId = FMath::Clamp(S.BoardId, 0, QZ::NumBoards - 1);
	S.TotalPlayers = FMath::Clamp(S.TotalPlayers, FMath::Max(2, GetHumans().Num()), QZ::MaxPlayers);
	S.Rounds = FMath::Clamp(S.Rounds, 5, 30);
	S.BotLevel = FMath::Clamp(S.BotLevel, 0, 2);

	const bool bBoardChanged = S.BoardId != GS()->Lobby.BoardId;
	GS()->Lobby = S;
	if (bBoardChanged)
	{
		Board->InitBoard(S.BoardId);
		for (AQZPlayerState* PS : GetHumans())
		{
			if (PS->Figure)
			{
				PS->Figure->PlaceAt(Board->GetStart());
			}
		}
	}
}

void AQZGameMode::RequestStart(AQZPlayerState* By)
{
	if (By && By->bHost && GS()->Phase == EQZPhase::Lobby)
	{
		StartMatch();
	}
}

void AQZGameMode::RequestBackToLobby(AQZPlayerState* By)
{
	if (!By || !By->bHost || GS()->Phase != EQZPhase::GameOver)
	{
		return;
	}
	GetWorldTimerManager().ClearTimer(FlowTimer);
	ClearBotTimers();
	RemoveBots();
	GS()->TurnOrder.Reset();
	GS()->ActivePlayer = nullptr;
	Active = nullptr;
	GS()->Round = 0;
	GS()->bFinalStretch = false;
	GS()->PlanetPrice = QZ::PlanetBasePrice;
	GS()->Awards.Reset();
	GS()->FocusSpace = -1;
	Board->ResetTypes();
	Board->ClearTraps();
	Board->SetGolden(INDEX_NONE);
	for (AQZPlayerState* PS : GetHumans())
	{
		PS->ResetForMatch();
		if (PS->Figure)
		{
			PS->Figure->PlaceAt(Board->GetStart());
		}
	}
	SetPhase(EQZPhase::Lobby);
}

// ---------------------------------------------------------------------------------------------
// Match start / rounds / turns
// ---------------------------------------------------------------------------------------------

void AQZGameMode::StartMatch()
{
	RemoveBots();
	TArray<AQZPlayerState*> Players = GetHumans();
	const int32 Total = FMath::Clamp(GS()->Lobby.TotalPlayers, FMath::Max(2, Players.Num()), QZ::MaxPlayers);

	TSet<int32> UsedCharacters;
	for (AQZPlayerState* PS : Players)
	{
		UsedCharacters.Add(PS->CharacterId);
	}
	while (Players.Num() < Total)
	{
		AQZPlayerState* Bot = SpawnBot();
		if (!Bot)
		{
			break;
		}
		Bot->Slot = FreeSlot(Bot);
		int32 Character = FMath::RandRange(0, QZ::NumCharacters - 1);
		for (int32 Try = 0; Try < QZ::NumCharacters && UsedCharacters.Contains(Character); ++Try)
		{
			Character = (Character + 1) % QZ::NumCharacters;
		}
		UsedCharacters.Add(Character);
		Bot->CharacterId = Character;
		Bot->SetPlayerName(NextBotName());
		SpawnFigureFor(Bot);
		Players.Add(Bot);
	}

	Board->ResetTypes();
	Board->ClearTraps();
	Board->SetGolden(INDEX_NONE);
	for (AQZPlayerState* PS : Players)
	{
		PS->ResetForMatch();
		if (PS->Figure)
		{
			PS->Figure->SetLook(PS->CharacterId, PS->Slot, PS->GetPlayerName());
			PS->Figure->PlaceAt(Board->GetStart());
		}
	}
	ShuffleArray(Players);
	GS()->TurnOrder.Reset();
	for (AQZPlayerState* PS : Players)
	{
		GS()->TurnOrder.Add(PS);
	}
	GS()->Round = 0;
	GS()->bFinalStretch = false;
	GS()->PlanetPrice = QZ::PlanetBasePrice;
	GS()->Awards.Reset();
	GS()->ActivePlayer = nullptr;
	GS()->FocusSpace = -1;
	MeteorSpaces.Reset();
	UsedQuestions.Reset();
	RecentCategories.Reset();
	TurnIndex = 0;

	SetPhase(EQZPhase::Intro);
	const FQZLayout& L = Board->GetLayout();
	Announce(L.Name, FString::Printf(TEXT("%s\nReihenfolge: %s\nBrett-Ereignis \"%s\": %s"), *L.Description, *JoinNames(Players),
		*L.EventName, *L.EventDescription), L.Accent, 6.f);
	Sfx(EQZSfx::Event);

	Flow(6.2f, [this]()
	{
		PlaceGoldenPlanet(nullptr);
		GS()->FocusSpace = Board->GetGolden();
		Announce(TEXT("Der goldene Planet ist erschienen!"),
			FString::Printf(TEXT("Lauf hin und kauf ihn f\u00FCr %d M\u00FCnzen. Wer am Ende die meisten Planeten hat, gewinnt!"), GS()->PlanetPrice), ColGold, 4.f);
		Sfx(EQZSfx::Fanfare);
		Flow(4.2f, [this]()
		{
			GS()->FocusSpace = -1;
			BeginRound();
		});
	});
}

void AQZGameMode::BeginRound()
{
	SetPhase(EQZPhase::Resolving);
	GS()->ActivePlayer = nullptr;
	GS()->Round++;
	const int32 Rounds = GS()->Lobby.Rounds;
	if (GS()->Round > Rounds)
	{
		GS()->Round = Rounds;
		StartFinale();
		return;
	}
	TurnIndex = 0;
	if (!GS()->bFinalStretch && Rounds >= 6 && GS()->Round == Rounds - 2)
	{
		GS()->bFinalStretch = true;
		Announce(TEXT("ENDSPURT!"), TEXT("Die letzten 3 Runden: Blaue und rote Felder z\u00E4hlen doppelt!"), ColRed, 4.f);
		Sfx(EQZSfx::Event);
		Flow(4.2f, [this]() { BeginTurn(); });
		return;
	}
	Announce(FString::Printf(TEXT("Runde %d von %d"), GS()->Round, Rounds), TEXT(""), ColWhite, 2.f);
	Flow(2.1f, [this]() { BeginTurn(); });
}

void AQZGameMode::BeginTurn()
{
	if (TurnIndex >= GS()->TurnOrder.Num())
	{
		StartQuiz();
		return;
	}
	Active = GS()->TurnOrder[TurnIndex];
	if (!Active)
	{
		++TurnIndex;
		BeginTurn();
		return;
	}
	GS()->ActivePlayer = Active;
	GS()->DiceResult = 0;
	GS()->DiceText.Reset();
	GS()->StepsLeft = 0;
	GS()->FocusSpace = -1;
	DiceCount = 1;
	FixedRoll = 0;
	bItemUsed = false;
	PendingItem = EQZItem::None;

	const TArray<int32> Prev = Board->GetPrev(Active->GetSpace());
	if (Prev.Num() > 0)
	{
		LastHeading = (Board->GetSpaceLocation(Active->GetSpace()) - Board->GetSpaceLocation(Prev[0])).GetSafeNormal2D();
	}

	if (Active->SkipTurns > 0)
	{
		Active->SkipTurns--;
		SetPhase(EQZPhase::Resolving);
		Announce(FString::Printf(TEXT("%s setzt aus"), *Active->GetPlayerName()), TEXT("Noch im Sog des Schwarzen Lochs gefangen \u2026"), ColPurple, 2.5f);
		Flow(2.8f, [this]() { EndTurn(); });
		return;
	}
	OfferTurnStart();
}

bool AQZGameMode::CanUseItem(EQZItem Item, FString& OutWhyNot) const
{
	OutWhyNot.Reset();
	switch (Item)
	{
	case EQZItem::DoubleDice:
	case EQZItem::TripleDice:
	case EQZItem::NaviDice:
		return true;
	case EQZItem::TractorBeam:
		for (AQZPlayerState* P : Others(Active))
		{
			if (P->Coins > 0)
			{
				return true;
			}
		}
		OutWhyNot = TEXT("Niemand hat M\u00FCnzen.");
		return false;
	case EQZItem::GravityClaw:
		for (AQZPlayerState* P : Others(Active))
		{
			if (P->Planets > 0)
			{
				return true;
			}
		}
		OutWhyNot = TEXT("Niemand hat einen Planeten.");
		return false;
	case EQZItem::WarpSwap:
		return Others(Active).Num() > 0;
	case EQZItem::MeteorTrap:
	{
		const int32 S = Active->GetSpace();
		const EQZSpace T = Board->GetType(S);
		if (Board->GetTrap(S) >= 0 || T == EQZSpace::Start || T == EQZSpace::Wormhole || T == EQZSpace::Shop)
		{
			OutWhyNot = TEXT("Hier kann keine Falle hin.");
			return false;
		}
		return true;
	}
	case EQZItem::StarCompass:
	{
		const int32 Before = SpaceBeforeGolden();
		if (Before == INDEX_NONE || Before == Active->GetSpace())
		{
			OutWhyNot = TEXT("Du stehst schon davor!");
			return false;
		}
		return true;
	}
	default:
		OutWhyNot = TEXT("Nur im Quiz einsetzbar.");
		return false;
	}
}

void AQZGameMode::OfferTurnStart()
{
	TArray<FQZChoice> Choices;
	FString Detail = DiceCount > 1 ? FString::Printf(TEXT("%d W\u00FCrfel (je 1\u201310)"), DiceCount) : TEXT("1 \u2013 10");
	if (Active->RollBonus > 0)
	{
		Detail += FString::Printf(TEXT(" +%d Bonus"), Active->RollBonus);
	}
	Choices.Add(FQZChoice::Make(TEXT("W\u00FCrfeln"), Detail, -1, true, FLinearColor(1.f, 0.5f, 0.1f)));
	if (!bItemUsed)
	{
		for (int32 i = 0; i < Active->Items.Num(); ++i)
		{
			const EQZItem It = Active->Items[i];
			if (!QZ::ItemUsableOnBoard(It))
			{
				continue;
			}
			FString Why;
			const bool bOk = CanUseItem(It, Why);
			Choices.Add(FQZChoice::Make(QZ::ItemName(It), bOk ? QZ::ItemDesc(It) : Why, i, bOk, QZ::ItemColor(It) * 0.6f));
		}
	}
	const FString Text = bItemUsed ? TEXT("Jetzt w\u00FCrfeln!")
		: (Choices.Num() > 1 ? TEXT("W\u00FCrfeln \u2013 oder vorher einen Gegenstand einsetzen?") : TEXT("Wirf den W\u00FCrfel!"));
	Ask(Active, EQZPromptKind::TurnStart, FString::Printf(TEXT("%s ist am Zug"), *Active->GetPlayerName()), Text, Choices, 0);
}

void AQZGameMode::UseItem(int32 ItemIndex)
{
	if (!Active->Items.IsValidIndex(ItemIndex))
	{
		OfferTurnStart();
		return;
	}
	const EQZItem It = Active->Items[ItemIndex];
	FString Why;
	if (!CanUseItem(It, Why))
	{
		OfferTurnStart();
		return;
	}
	const FString Name = Active->GetPlayerName();

	if (QZ::ItemNeedsTarget(It))
	{
		PendingItem = It;
		TArray<FQZChoice> Choices;
		int32 Default = 0;
		int32 BestScore = -1;
		for (AQZPlayerState* P : Others(Active))
		{
			bool bOk = true;
			FString Detail;
			int32 Score = 0;
			if (It == EQZItem::TractorBeam)
			{
				bOk = P->Coins > 0;
				Detail = CoinText(P->Coins);
				Score = P->Coins;
			}
			else if (It == EQZItem::GravityClaw)
			{
				bOk = P->Planets > 0;
				Detail = FString::Printf(TEXT("%d Planeten"), P->Planets);
				Score = P->Planets;
			}
			else
			{
				const int32 D = DistanceToGolden(P);
				Detail = D < 999 ? FString::Printf(TEXT("%d Felder vor dem Planeten"), D) : TEXT("");
				Score = 1000 - D;
			}
			if (bOk && Score > BestScore)
			{
				BestScore = Score;
				Default = Choices.Num();
			}
			Choices.Add(FQZChoice::Make(P->GetPlayerName(), Detail, P->Slot, bOk, P->GetColor() * 0.6f));
		}
		Ask(Active, EQZPromptKind::Target, QZ::ItemName(It), TEXT("Wen nimmst du ins Visier?"), Choices, Default);
		return;
	}

	Active->Items.RemoveAt(ItemIndex);
	bItemUsed = true;
	Sfx(EQZSfx::Item);
	Popup(Active, QZ::ItemName(It), QZ::ItemColor(It));

	switch (It)
	{
	case EQZItem::DoubleDice:
	case EQZItem::TripleDice:
		DiceCount = It == EQZItem::DoubleDice ? 2 : 3;
		Announce(FString::Printf(TEXT("%s z\u00FCndet: %s"), *Name, *QZ::ItemName(It)), QZ::ItemDesc(It), QZ::ItemColor(It), 2.f);
		Flow(1.2f, [this]() { OfferTurnStart(); });
		break;
	case EQZItem::NaviDice:
	{
		const int32 D = DistanceToGolden(Active);
		TArray<FQZChoice> Choices;
		for (int32 n = 1; n <= 10; ++n)
		{
			Choices.Add(FQZChoice::Make(FString::FromInt(n), n == D ? TEXT("Genau zum Planeten!") : TEXT(""), n, true,
				n == D ? ColGold * 0.6f : FLinearColor(0.2f, 0.35f, 0.9f)));
		}
		const FString Hint = D < 999 ? FString::Printf(TEXT("Der goldene Planet ist %d Felder entfernt (\u00FCber den k\u00FCrzesten Weg)."), D)
			: TEXT("W\u00E4hle deine Augenzahl.");
		Ask(Active, EQZPromptKind::Number, TEXT("Navi-W\u00FCrfel"), Hint, Choices, FMath::Clamp(D, 1, 10) - 1);
		break;
	}
	case EQZItem::MeteorTrap:
		Board->SetTrap(Active->GetSpace(), Active->Slot);
		Announce(FString::Printf(TEXT("%s legt eine Meteor-Falle!"), *Name), TEXT("Wer hier landet, zahlt 10 M\u00FCnzen."), ColRed, 2.5f);
		Flow(1.6f, [this]() { OfferTurnStart(); });
		break;
	case EQZItem::StarCompass:
	{
		const int32 Before = SpaceBeforeGolden();
		TeleportFigure(Active, Before);
		Announce(FString::Printf(TEXT("%s folgt dem Sternen-Kompass!"), *Name), TEXT("Direkt vor den goldenen Planeten!"), ColGold, 2.5f);
		Flow(1.6f, [this]() { OfferTurnStart(); });
		break;
	}
	default:
		OfferTurnStart();
		break;
	}
}

void AQZGameMode::ApplyTargetItem(int32 TargetSlot)
{
	AQZPlayerState* Target = GS()->GetPlayerBySlot(TargetSlot);
	const EQZItem It = PendingItem;
	PendingItem = EQZItem::None;
	if (!Target || Target == Active || !Active->RemoveItem(It))
	{
		OfferTurnStart();
		return;
	}
	bItemUsed = true;
	const FString Name = Active->GetPlayerName();
	const FString TName = Target->GetPlayerName();
	Popup(Active, QZ::ItemName(It), QZ::ItemColor(It));
	Sfx(EQZSfx::Item);

	switch (It)
	{
	case EQZItem::TractorBeam:
		if (!TryShield(Target, TEXT("den Traktorstrahl")))
		{
			const int32 Amount = -ChangeCoins(Target, -10);
			ChangeCoins(Active, Amount);
			Announce(TEXT("Traktorstrahl!"), FString::Printf(TEXT("%s saugt %s %s ab!"), *Name, *TName, *CoinText(Amount)), QZ::ItemColor(It), 3.f);
			Sfx(EQZSfx::CoinLoss);
		}
		break;
	case EQZItem::GravityClaw:
		if (!TryShield(Target, TEXT("die Gravitations-Kralle")) && Target->Planets > 0)
		{
			Target->Planets--;
			Active->Planets++;
			Popup(Target, TEXT("-1 Planet"), ColRed);
			Popup(Active, TEXT("+1 Planet"), ColGold);
			Announce(TEXT("Gravitations-Kralle!"), FString::Printf(TEXT("%s schnappt sich einen goldenen Planeten von %s!"), *Name, *TName), ColGold, 3.5f);
			Sfx(EQZSfx::Fanfare);
		}
		break;
	case EQZItem::WarpSwap:
		SwapPlaces(Active, Target);
		Announce(TEXT("Warp-Tausch!"), FString::Printf(TEXT("%s und %s tauschen die Pl\u00E4tze."), *Name, *TName), QZ::ItemColor(It), 3.f);
		break;
	default:
		break;
	}
	Flow(3.f, [this]() { OfferTurnStart(); });
}

void AQZGameMode::Roll()
{
	SetPhase(EQZPhase::Rolling);
	TArray<int32> Values;
	int32 Total = 0;
	if (FixedRoll > 0)
	{
		Values.Add(FixedRoll);
		Total = FixedRoll;
	}
	else
	{
		for (int32 i = 0; i < DiceCount; ++i)
		{
			const int32 V = FMath::RandRange(1, 10);
			Values.Add(V);
			Total += V;
		}
	}
	const int32 Bonus = Active->RollBonus;
	Active->RollBonus = 0;
	Total += Bonus;

	GS()->DiceCount = Values.Num();
	GS()->DiceResult = 0;
	GS()->DiceText.Reset();
	Sfx(EQZSfx::Dice);

	Flow(1.7f, [this, Values, Total, Bonus]()
	{
		FString Text;
		for (int32 i = 0; i < Values.Num(); ++i)
		{
			Text += (i > 0 ? TEXT(" + ") : TEXT("")) + FString::FromInt(Values[i]);
		}
		if (Bonus > 0)
		{
			Text += FString::Printf(TEXT(" + %d Bonus"), Bonus);
		}
		if (Values.Num() > 1 || Bonus > 0)
		{
			Text += FString::Printf(TEXT(" = %d"), Total);
		}
		GS()->DiceResult = FMath::Max(Total, 1);
		GS()->DiceText = Text;
		GS()->StepsLeft = FMath::Max(Total, 1);
		Popup(Active, FString::FromInt(Total), ColWhite);
		Sfx(EQZSfx::Click);
		Flow(1.1f, [this]() { StartMove(); });
	});
}

void AQZGameMode::StartMove()
{
	SetPhase(EQZPhase::Moving);
	ContinueMove();
}

void AQZGameMode::ContinueMove()
{
	SetPhase(EQZPhase::Moving);
	if (GS()->StepsLeft <= 0)
	{
		Land();
		return;
	}
	const int32 Cur = Active->GetSpace();
	const TArray<int32>& Next = Board->GetNext(Cur);
	if (Next.Num() == 0)
	{
		Land();
		return;
	}
	if (Next.Num() > 1)
	{
		AskPath(Cur, Next);
		return;
	}
	StepTo(Next[0]);
}

void AQZGameMode::AskPath(int32 Current, const TArray<int32>& Next)
{
	TArray<FQZChoice> Choices;
	int32 Best = 0;
	int32 BestDist = TNumericLimits<int32>::Max();
	const int32 Golden = Board->GetGolden();
	const FVector Here = Board->GetSpaceLocation(Current);
	for (int32 N : Next)
	{
		const FVector Dir = (Board->GetSpaceLocation(N) - Here).GetSafeNormal2D();
		const float Cross = LastHeading.X * Dir.Y - LastHeading.Y * Dir.X;
		FString Label = Cross > 0.3f ? TEXT("Rechts") : (Cross < -0.3f ? TEXT("Links") : TEXT("Geradeaus"));
		for (const FQZChoice& Existing : Choices)
		{
			if (Existing.Label == Label)
			{
				Label += TEXT(" (2)");
			}
		}
		FString Detail;
		if (Board->IsValidSpace(Golden))
		{
			const int32 D = Board->Distance(N, Golden) + (QZ::SpaceCounts(Board->GetType(N)) ? 1 : 0);
			if (D < 999)
			{
				Detail = FString::Printf(TEXT("Goldener Planet in %d Feldern"), D);
				if (D < BestDist)
				{
					BestDist = D;
					Best = Choices.Num();
				}
			}
		}
		if (Board->GetLayout().Nodes[N].Zone == 1)
		{
			Detail += Detail.IsEmpty() ? TEXT("Abenteuerpfad") : TEXT(" \u00B7 Abenteuerpfad");
		}
		Choices.Add(FQZChoice::Make(Label, Detail, N, true, FLinearColor(0.15f, 0.45f, 0.85f)));
	}
	Ask(Active, EQZPromptKind::Path, TEXT("Abzweigung!"), FString::Printf(TEXT("Noch %d Schritte. Welcher Weg?"), GS()->StepsLeft), Choices, Best);
}

void AQZGameMode::StepTo(int32 Space)
{
	SetPhase(EQZPhase::Moving);
	const int32 Cur = Active->GetSpace();
	const FVector Dir = (Board->GetSpaceLocation(Space) - Board->GetSpaceLocation(Cur)).GetSafeNormal2D();
	if (!Dir.IsNearlyZero())
	{
		LastHeading = Dir;
	}
	if (Active->Figure)
	{
		Active->Figure->MulticastStep(Space, StepTime);
	}
	Flow(StepTime, [this, Space]() { ArriveAt(Space); });
}

void AQZGameMode::ArriveAt(int32 Space)
{
	if (Active->Figure)
	{
		Active->Figure->Space = Space;
	}
	const EQZSpace T = Board->GetType(Space);
	if (!QZ::SpaceCounts(T))
	{
		OfferShop();
		return;
	}
	GS()->StepsLeft = FMath::Max(0, GS()->StepsLeft - 1);
	Active->SpacesWalked++;
	if (Space == Board->GetGolden())
	{
		OfferPlanet();
		return;
	}
	ContinueMove();
}

void AQZGameMode::OfferPlanet()
{
	const int32 Price = GS()->PlanetPrice;
	if (Active->Coins >= Price)
	{
		TArray<FQZChoice> Choices;
		Choices.Add(FQZChoice::Make(TEXT("Kaufen!"), FString::Printf(TEXT("-%d M\u00FCnzen, +1 Planet"), Price), 1, true, ColGold * 0.7f));
		Choices.Add(FQZChoice::Make(TEXT("Weiterfliegen"), TEXT(""), 0, true, FLinearColor(0.25f, 0.25f, 0.35f)));
		Ask(Active, EQZPromptKind::Planet, TEXT("Der goldene Planet!"),
			FString::Printf(TEXT("F\u00FCr %d M\u00FCnzen kaufen? Du hast %d."), Price, Active->Coins), Choices, 0);
		return;
	}
	SetPhase(EQZPhase::Resolving);
	Announce(TEXT("Zu wenig M\u00FCnzen \u2026"), FString::Printf(TEXT("%s br\u00E4uchte %d M\u00FCnzen f\u00FCr den goldenen Planeten."), *Active->GetPlayerName(), Price), ColRed, 2.2f);
	Sfx(EQZSfx::Bad);
	Flow(2.3f, [this]() { ContinueMove(); });
}

void AQZGameMode::BuyPlanet()
{
	const int32 Price = GS()->PlanetPrice;
	if (Active->Coins < Price)
	{
		ContinueMove();
		return;
	}
	ChangeCoins(Active, -Price);
	Active->Planets++;
	GS()->PlanetPrice = QZ::PlanetBasePrice;
	Popup(Active, TEXT("+1 Planet"), ColGold);
	if (Active->Figure)
	{
		Active->Figure->MulticastCheer();
	}
	Sfx(EQZSfx::Fanfare);
	Announce(FString::Printf(TEXT("%s holt den goldenen Planeten!"), *Active->GetPlayerName()), TEXT("Ein neuer Planet erscheint woanders \u2026"), ColGold, 3.f);
	SetPhase(EQZPhase::Resolving);
	Flow(2.4f, [this]()
	{
		PlaceGoldenPlanet(Active);
		GS()->FocusSpace = Board->GetGolden();
		Flow(2.8f, [this]()
		{
			GS()->FocusSpace = -1;
			ContinueMove();
		});
	});
}

void AQZGameMode::OfferShop()
{
	if (!Active->HasFreeItemSlot())
	{
		SetPhase(EQZPhase::Resolving);
		Announce(TEXT("Raumstation"), TEXT("Dein Frachtraum ist voll \u2013 weiter geht's!"), ColCyan, 1.5f);
		Flow(1.4f, [this]() { ContinueMove(); });
		return;
	}
	TArray<EQZItem> Offer;
	for (int32 Guard = 0; Guard < 40 && Offer.Num() < 4; ++Guard)
	{
		const EQZItem It = RandomItem(false);
		Offer.AddUnique(It);
	}
	Offer.Sort([](const EQZItem& A, const EQZItem& B) { return QZ::ItemPrice(A) < QZ::ItemPrice(B); });

	TArray<FQZChoice> Choices;
	for (EQZItem It : Offer)
	{
		const int32 Price = QZ::ItemPrice(It);
		Choices.Add(FQZChoice::Make(FString::Printf(TEXT("%s (%d)"), *QZ::ItemName(It), Price), QZ::ItemDesc(It), static_cast<int32>(It),
			Active->Coins >= Price, QZ::ItemColor(It) * 0.6f));
	}
	Choices.Add(FQZChoice::Make(TEXT("Weiterfliegen"), TEXT(""), -1, true, FLinearColor(0.25f, 0.25f, 0.35f)));
	Ask(Active, EQZPromptKind::Shop, TEXT("Raumstation"), FString::Printf(TEXT("Du hast %s. Was darf's sein?"), *CoinText(Active->Coins)),
		Choices, Choices.Num() - 1);
}

void AQZGameMode::BuyFromShop(int32 Value)
{
	if (Value < 0)
	{
		ContinueMove();
		return;
	}
	const EQZItem It = static_cast<EQZItem>(Value);
	const int32 Price = QZ::ItemPrice(It);
	if (Active->Coins < Price || !Active->HasFreeItemSlot())
	{
		ContinueMove();
		return;
	}
	ChangeCoins(Active, -Price);
	Active->AddItem(It);
	Sfx(EQZSfx::Item);
	Announce(FString::Printf(TEXT("%s kauft: %s"), *Active->GetPlayerName(), *QZ::ItemName(It)), QZ::ItemDesc(It), QZ::ItemColor(It), 2.f);
	Flow(1.5f, [this]() { ContinueMove(); });
}

void AQZGameMode::Land()
{
	SetPhase(EQZPhase::Resolving);
	const int32 Space = Active->GetSpace();
	const int32 TrapSlot = Board->GetTrap(Space);
	if (TrapSlot >= 0 && TrapSlot != Active->Slot)
	{
		AQZPlayerState* Owner = GS()->GetPlayerBySlot(TrapSlot);
		Board->SetTrap(Space, -1);
		if (!TryShield(Active, TEXT("die Meteor-Falle")))
		{
			const int32 Amount = -ChangeCoins(Active, -10);
			if (Owner)
			{
				ChangeCoins(Owner, Amount);
			}
			Announce(TEXT("Meteor-Falle!"), FString::Printf(TEXT("%s zahlt %s an %s."), *Active->GetPlayerName(), *CoinText(Amount),
				Owner ? *Owner->GetPlayerName() : TEXT("das All")), ColRed, 2.6f);
			Sfx(EQZSfx::Bad);
		}
		Flow(2.8f, [this]() { ResolveSpace(); });
		return;
	}
	ResolveSpace();
}

void AQZGameMode::ResolveSpace()
{
	SetPhase(EQZPhase::Resolving);
	const int32 Space = Active->GetSpace();
	const EQZSpace T = Board->GetType(Space);
	const int32 Mult = GS()->bFinalStretch ? 2 : 1;
	const FString Name = Active->GetPlayerName();

	switch (T)
	{
	case EQZSpace::Blue:
	case EQZSpace::Start:
		ChangeCoins(Active, 3 * Mult);
		Announce(TEXT(""), FString::Printf(TEXT("%s sammelt Sternenstaub: +%d M\u00FCnzen"), *Name, 3 * Mult), ColBlue, 0.f);
		Sfx(EQZSfx::CoinGain);
		Flow(1.6f, [this]() { EndTurn(); });
		break;
	case EQZSpace::Red:
	{
		const int32 Lost = -ChangeCoins(Active, -3 * Mult);
		Announce(TEXT(""), FString::Printf(TEXT("%s wird von einem Meteor getroffen: -%d M\u00FCnzen"), *Name, Lost), ColRed, 0.f);
		Sfx(EQZSfx::CoinLoss);
		Flow(1.6f, [this]() { EndTurn(); });
		break;
	}
	case EQZSpace::Item:
		GiveRandomItem(Active, false);
		Flow(2.4f, [this]() { EndTurn(); });
		break;
	case EQZSpace::Event:
		DoEvent();
		break;
	case EQZSpace::Lucky:
		DoLucky();
		break;
	case EQZSpace::BlackHole:
		DoBlackHole();
		break;
	case EQZSpace::Duel:
		AskDuel();
		break;
	case EQZSpace::Wormhole:
	{
		const int32 Partner = Board->GetPartner(Space);
		if (Board->IsValidSpace(Partner))
		{
			TeleportFigure(Active, Partner);
			Announce(TEXT("Wurmloch!"), FString::Printf(TEXT("%s wird quer durch die Galaxie geschleudert."), *Name), QZ::SpaceColor(T), 2.4f);
		}
		Flow(2.4f, [this]() { EndTurn(); });
		break;
	}
	default:
		EndTurn();
		break;
	}
}

void AQZGameMode::DoEvent()
{
	const FString Name = Active->GetPlayerName();
	const FLinearColor Col = QZ::SpaceColor(EQZSpace::Event);
	Sfx(EQZSfx::Event);
	// 0..11, the quiz flash counts twice
	static const int32 Pool[] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11 };
	const int32 Pick = Pool[FMath::RandRange(0, static_cast<int32>(UE_ARRAY_COUNT(Pool)) - 1)];
	float Wait = 3.2f;

	switch (Pick)
	{
	case 0:
		Active->RollBonus += 3;
		Announce(TEXT("Ereignis: Raketen-Boost"), FString::Printf(TEXT("%s bekommt +3 auf den n\u00E4chsten Wurf."), *Name), Col);
		break;
	case 1:
	{
		int32 Sum = 0;
		for (AQZPlayerState* P : Others(Active))
		{
			const int32 Given = -ChangeCoins(P, -2);
			Sum += Given;
		}
		ChangeCoins(Active, Sum);
		Announce(TEXT("Ereignis: Intergalaktische Spendengala"), FString::Printf(TEXT("Alle spenden %s je 2 M\u00FCnzen \u2013 insgesamt %d."), *Name, Sum), Col);
		break;
	}
	case 2:
		Announce(TEXT("Ereignis: Weltraumschrott"), FString::Printf(TEXT("%s fischt etwas N\u00FCtzliches aus dem Schrott."), *Name), Col, 2.f);
		GiveRandomItem(Active, false);
		break;
	case 3:
	{
		const int32 Win = FMath::RandRange(1, 10);
		ChangeCoins(Active, Win);
		Announce(TEXT("Ereignis: Kometen-Lotterie"), FString::Printf(TEXT("%s gewinnt %s!"), *Name, *CoinText(Win)), Col);
		Sfx(EQZSfx::CoinGain);
		break;
	}
	case 4:
	{
		TArray<AQZPlayerState*> All = GS()->GetMatchPlayers();
		All.Sort([](const AQZPlayerState& A, const AQZPlayerState& B) { return A.Coins > B.Coins; });
		AQZPlayerState* Rich = All[0];
		AQZPlayerState* Poor = All.Last();
		if (Rich->Coins == Poor->Coins)
		{
			Announce(TEXT("Ereignis: Robin Hood der Galaxis"), TEXT("Alle sind gleich reich \u2013 Robin Hood fliegt entt\u00E4uscht weiter."), Col);
		}
		else
		{
			const int32 Amount = -ChangeCoins(Rich, -5);
			ChangeCoins(Poor, Amount);
			Announce(TEXT("Ereignis: Robin Hood der Galaxis"), FString::Printf(TEXT("%s gibt %s an %s."), *Rich->GetPlayerName(), *CoinText(Amount), *Poor->GetPlayerName()), Col);
		}
		break;
	}
	case 5:
		PlaceGoldenPlanet(nullptr);
		GS()->FocusSpace = Board->GetGolden();
		Announce(TEXT("Ereignis: Der Planet flieht!"), TEXT("Der goldene Planet hat sich einen neuen Platz gesucht."), ColGold);
		Wait = 3.6f;
		break;
	case 6:
	{
		TArray<AQZPlayerState*> Others_ = Others(Active);
		AQZPlayerState* Other = Others_[FMath::RandRange(0, Others_.Num() - 1)];
		SwapPlaces(Active, Other);
		Announce(TEXT("Ereignis: Gravitationsanomalie"), FString::Printf(TEXT("%s und %s tauschen die Pl\u00E4tze!"), *Name, *Other->GetPlayerName()), Col);
		break;
	}
	case 7:
		if (!TryShield(Active, TEXT("den Meteoritenhagel")))
		{
			const int32 Lost = -ChangeCoins(Active, -5);
			Announce(TEXT("Ereignis: Meteoritenhagel"), FString::Printf(TEXT("%s verliert %s."), *Name, *CoinText(Lost)), ColRed);
			Sfx(EQZSfx::Bad);
		}
		break;
	case 8:
		Announce(TEXT("Ereignis: Quiz-Blitz!"), FString::Printf(TEXT("Eine Bonusfrage nur f\u00FCr %s \u2013 richtig = 5 M\u00FCnzen."), *Name), Col, 3.f);
		Flow(3.2f, [this]() { StartMiniQuiz(EQZQuizMode::Blitz, { Active.Get() }); });
		return;
	case 9:
	{
		TArray<int32> Spaces;
		for (int32 i = 0; i < Board->Num(); ++i)
		{
			const EQZSpace T = Board->GetType(i);
			if (QZ::SpaceCounts(T) && T != EQZSpace::Wormhole && i != Active->GetSpace())
			{
				Spaces.Add(i);
			}
		}
		if (Spaces.Num() > 0)
		{
			TeleportFigure(Active, Spaces[FMath::RandRange(0, Spaces.Num() - 1)]);
		}
		Announce(TEXT("Ereignis: Wurmloch-Sturm"), FString::Printf(TEXT("%s wird an einen zuf\u00E4lligen Ort gewirbelt."), *Name), Col);
		break;
	}
	case 10:
		GS()->PlanetPrice = FMath::Max(10, GS()->PlanetPrice - 5);
		Announce(TEXT("Ereignis: Preissturz"), FString::Printf(TEXT("Der n\u00E4chste goldene Planet kostet nur %d M\u00FCnzen!"), GS()->PlanetPrice), ColGold);
		break;
	default:
		GS()->PlanetPrice = FMath::Min(35, GS()->PlanetPrice + 5);
		Announce(TEXT("Ereignis: Galaktische Inflation"), FString::Printf(TEXT("Der n\u00E4chste goldene Planet kostet %d M\u00FCnzen."), GS()->PlanetPrice), ColRed);
		break;
	}
	Flow(Wait, [this]()
	{
		GS()->FocusSpace = -1;
		EndTurn();
	});
}

void AQZGameMode::DoLucky()
{
	const FString Name = Active->GetPlayerName();
	const FLinearColor Col = QZ::SpaceColor(EQZSpace::Lucky);
	Sfx(EQZSfx::Fanfare);
	int32 Pick = FMath::RandRange(0, 4);
	if (Pick == 2 && (SpaceBeforeGolden() == INDEX_NONE || SpaceBeforeGolden() == Active->GetSpace()))
	{
		Pick = 0;
	}
	switch (Pick)
	{
	case 0:
		ChangeCoins(Active, 10);
		Announce(TEXT("Kometen-Gl\u00FCck!"), FString::Printf(TEXT("%s f\u00E4ngt 10 M\u00FCnzen aus dem Kometenschweif."), *Name), Col);
		break;
	case 1:
		Announce(TEXT("Kometen-Gl\u00FCck!"), FString::Printf(TEXT("%s findet einen seltenen Gegenstand."), *Name), Col, 2.f);
		GiveRandomItem(Active, true);
		break;
	case 2:
		TeleportFigure(Active, SpaceBeforeGolden());
		Announce(TEXT("Kometen-Gl\u00FCck: Sternschnuppen-Sprung!"), FString::Printf(TEXT("%s landet direkt vor dem goldenen Planeten."), *Name), Col);
		break;
	case 3:
	{
		int32 Sum = 0;
		for (AQZPlayerState* P : Others(Active))
		{
			Sum += -ChangeCoins(P, -3);
		}
		ChangeCoins(Active, Sum);
		Announce(TEXT("Kometen-Gl\u00FCck: Kometenschweif!"), FString::Printf(TEXT("%s sammelt von allen je 3 M\u00FCnzen ein (%d)."), *Name, Sum), Col);
		break;
	}
	default:
		Active->RollBonus += 5;
		Announce(TEXT("Kometen-Gl\u00FCck: Turbo!"), FString::Printf(TEXT("%s bekommt +5 auf den n\u00E4chsten Wurf."), *Name), Col);
		break;
	}
	Flow(3.2f, [this]() { EndTurn(); });
}

void AQZGameMode::DoBlackHole()
{
	const FString Name = Active->GetPlayerName();
	const FLinearColor Col = ColPurple;
	if (TryShield(Active, TEXT("das Schwarze Loch")))
	{
		Flow(2.6f, [this]() { EndTurn(); });
		return;
	}
	Sfx(EQZSfx::Bad);

	TArray<AQZPlayerState*> OthersList = Others(Active);
	AQZPlayerState* Poorest = nullptr;
	for (AQZPlayerState* P : OthersList)
	{
		if (!Poorest || P->Coins < Poorest->Coins)
		{
			Poorest = P;
		}
	}
	// weighted outcomes
	TArray<TPair<int32, int32>> Options;
	Options.Add(TPair<int32, int32>(0, 30));
	if (Active->Items.Num() > 0) Options.Add(TPair<int32, int32>(1, 15));
	Options.Add(TPair<int32, int32>(2, 14));
	Options.Add(TPair<int32, int32>(3, 20));
	if (Poorest && Poorest->Coins < Active->Coins) Options.Add(TPair<int32, int32>(4, 10));
	if (Active->Planets > 0) Options.Add(TPair<int32, int32>(5, 6));
	Options.Add(TPair<int32, int32>(6, 10));
	int32 Total = 0;
	for (const TPair<int32, int32>& O : Options) Total += O.Value;
	int32 Roll = FMath::RandRange(0, Total - 1);
	int32 Pick = 0;
	for (const TPair<int32, int32>& O : Options)
	{
		if (Roll < O.Value)
		{
			Pick = O.Key;
			break;
		}
		Roll -= O.Value;
	}

	switch (Pick)
	{
	case 0:
	{
		const int32 Lost = -ChangeCoins(Active, -10);
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("%s verliert %s im Ereignishorizont."), *Name, *CoinText(Lost)), Col);
		break;
	}
	case 1:
	{
		const int32 Index = FMath::RandRange(0, Active->Items.Num() - 1);
		const EQZItem Lost = Active->Items[Index];
		Active->Items.RemoveAt(Index);
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("%s verliert: %s."), *Name, *QZ::ItemName(Lost)), Col);
		break;
	}
	case 2:
		Active->SkipTurns = 1;
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("%s steckt fest und setzt n\u00E4chste Runde aus."), *Name), Col);
		break;
	case 3:
	{
		int32 Sum = 0;
		for (AQZPlayerState* P : OthersList)
		{
			const int32 Given = -ChangeCoins(Active, -3);
			ChangeCoins(P, Given);
			Sum += Given;
		}
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("%s verteilt %d M\u00FCnzen an alle anderen."), *Name, Sum), Col);
		break;
	}
	case 4:
	{
		const int32 Mine = Active->Coins;
		const int32 Theirs = Poorest->Coins;
		Active->Coins = Theirs;
		Poorest->Coins = Mine;
		Popup(Active, FString::Printf(TEXT("%+d"), Theirs - Mine), ColRed);
		Popup(Poorest, FString::Printf(TEXT("%+d"), Mine - Theirs), ColGold);
		Announce(TEXT("Schwarzes Loch: M\u00FCnztausch!"), FString::Printf(TEXT("%s tauscht alle M\u00FCnzen mit %s."), *Name, *Poorest->GetPlayerName()), Col);
		break;
	}
	case 5:
		Active->Planets--;
		Popup(Active, TEXT("-1 Planet"), ColRed);
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("Oh nein! Das Schwarze Loch verschluckt einen Planeten von %s!"), *Name), Col, 3.5f);
		break;
	default:
		GS()->PlanetPrice = FMath::Min(35, GS()->PlanetPrice + 5);
		Announce(TEXT("Schwarzes Loch!"), FString::Printf(TEXT("Die Raumzeit verzerrt sich: Der goldene Planet kostet jetzt %d."), GS()->PlanetPrice), Col);
		break;
	}
	Flow(3.4f, [this]() { EndTurn(); });
}

void AQZGameMode::AskDuel()
{
	TArray<FQZChoice> Choices;
	int32 Default = 0;
	int32 Richest = -1;
	for (AQZPlayerState* P : Others(Active))
	{
		if (P->Coins > Richest)
		{
			Richest = P->Coins;
			Default = Choices.Num();
		}
		Choices.Add(FQZChoice::Make(P->GetPlayerName(), CoinText(P->Coins), P->Slot, true, P->GetColor() * 0.6f));
	}
	Sfx(EQZSfx::Event);
	Ask(Active, EQZPromptKind::Duel, TEXT("Quiz-Duell!"),
		TEXT("W\u00E4hle deinen Gegner. Eine Frage \u2013 wer schneller richtig liegt, kassiert bis zu 5 M\u00FCnzen vom anderen."), Choices, Default);
}

void AQZGameMode::EndTurn()
{
	SetPhase(EQZPhase::Resolving);
	GS()->FocusSpace = -1;
	GS()->StepsLeft = 0;
	GS()->DiceResult = 0;
	++TurnIndex;
	Flow(0.9f, [this]() { BeginTurn(); });
}

// ---------------------------------------------------------------------------------------------
// Board events and finale
// ---------------------------------------------------------------------------------------------

void AQZGameMode::DoBoardEvent()
{
	SetPhase(EQZPhase::Resolving);
	GS()->ActivePlayer = nullptr;
	const FQZLayout& L = Board->GetLayout();
	FString Text;

	switch (L.Theme)
	{
	case EQZTheme::Moon:
	{
		PlaceGoldenPlanet(nullptr);
		GS()->FocusSpace = Board->GetGolden();
		TArray<int32> Pool;
		for (int32 i = 0; i < Board->Num(); ++i)
		{
			const EQZSpace T = Board->GetType(i);
			const bool bChangeable = T == EQZSpace::Blue || T == EQZSpace::Red || T == EQZSpace::Event || T == EQZSpace::Item || T == EQZSpace::Duel;
			if (bChangeable && !L.Nodes[i].bFixedType && i != Board->GetGolden())
			{
				Pool.Add(i);
			}
		}
		ShuffleArray(Pool);
		const EQZSpace NewTypes[] = { EQZSpace::Blue, EQZSpace::Red, EQZSpace::Event, EQZSpace::Item, EQZSpace::Duel, EQZSpace::Lucky };
		for (int32 k = 0; k < FMath::Min(6, Pool.Num()); ++k)
		{
			Board->SetSpaceType(Pool[k], NewTypes[FMath::RandRange(0, static_cast<int32>(UE_ARRAY_COUNT(NewTypes)) - 1)]);
		}
		Text = TEXT("Der Mond bebt! Der goldene Planet springt weiter und sechs Felder verwandeln sich.");
		break;
	}
	case EQZTheme::Asteroids:
	{
		for (int32 S : MeteorSpaces)
		{
			Board->SetSpaceType(S, EQZSpace::Blue);
		}
		MeteorSpaces.Reset();
		TArray<int32> Pool;
		for (int32 i = 0; i < Board->Num(); ++i)
		{
			if (Board->GetType(i) == EQZSpace::Blue && i != Board->GetGolden() && i != Board->GetStart())
			{
				Pool.Add(i);
			}
		}
		ShuffleArray(Pool);
		for (int32 k = 0; k < FMath::Min(5, Pool.Num()); ++k)
		{
			Board->SetSpaceType(Pool[k], EQZSpace::Red);
			MeteorSpaces.Add(Pool[k]);
		}
		if (MeteorSpaces.Num() > 0)
		{
			GS()->FocusSpace = MeteorSpaces[0];
		}
		Text = TEXT("Meteoriten schlagen ein! F\u00FCnf blaue Felder sind jetzt rot \u2013 bis zum n\u00E4chsten Schauer.");
		break;
	}
	case EQZTheme::BlackHole:
	{
		TArray<AQZPlayerState*> Ranking = GS()->GetRanking();
		AQZPlayerState* Leader = Ranking.Num() > 0 ? Ranking[0] : nullptr;
		AQZPlayerState* Last = Ranking.Num() > 0 ? Ranking.Last() : nullptr;
		if (Leader && Last && Leader != Last && Leader->GetSpace() != Last->GetSpace() &&
			(Leader->Planets != Last->Planets || Leader->Coins != Last->Coins))
		{
			SwapPlaces(Leader, Last);
			GS()->FocusSpace = Last->GetSpace();
			Text = FString::Printf(TEXT("Die Raumzeit rei\u00DFt: %s (Platz 1) und %s (letzter Platz) tauschen die Positionen!"),
				*Leader->GetPlayerName(), *Last->GetPlayerName());
		}
		else
		{
			Text = TEXT("Die Raumzeit flackert \u2026 bleibt aber diesmal ruhig.");
		}
		break;
	}
	case EQZTheme::Sun:
	{
		TArray<AQZPlayerState*> Hit;
		for (AQZPlayerState* P : GS()->GetMatchPlayers())
		{
			if (Board->IsSunSide(P->GetSpace()) && !TryShield(P, TEXT("die Sonneneruption")))
			{
				ChangeCoins(P, -5);
				Hit.Add(P);
			}
		}
		Text = Hit.Num() > 0 ? FString::Printf(TEXT("Die Sonne bricht aus! %s %s je 5 M\u00FCnzen."), *JoinNames(Hit), Hit.Num() == 1 ? TEXT("verliert") : TEXT("verlieren"))
			: TEXT("Die Sonne bricht aus \u2013 aber niemand steht auf einer Korona-Abk\u00FCrzung.");
		break;
	}
	}

	Announce(FString::Printf(TEXT("Brett-Ereignis: %s"), *L.EventName), Text, L.Accent, 4.5f);
	Sfx(EQZSfx::Event);
	Flow(5.f, [this]()
	{
		GS()->FocusSpace = -1;
		BeginRound();
	});
}

void AQZGameMode::StartFinale()
{
	SetPhase(EQZPhase::Resolving);
	GS()->ActivePlayer = nullptr;
	GS()->Awards.Reset();
	Announce(TEXT("Das Spiel ist vorbei!"), TEXT("Zeit f\u00FCr die Bonus-Planeten \u2026"), ColGold, 3.5f);
	Sfx(EQZSfx::Event);
	Flow(3.8f, [this]() { GiveAward(0); });
}

void AQZGameMode::GiveAward(int32 Index)
{
	if (Index >= 3)
	{
		ShowFinalRanking();
		return;
	}
	struct FAward
	{
		const TCHAR* Title;
		const TCHAR* Unit;
	};
	static const FAward Awards[3] =
	{
		{ TEXT("Quiz-Genie"), TEXT("richtige Antworten") },
		{ TEXT("M\u00FCnzmagnet"), TEXT("gesammelte M\u00FCnzen") },
		{ TEXT("Sternenwanderer"), TEXT("gelaufene Felder") }
	};
	auto Stat = [Index](const AQZPlayerState* P)
	{
		return Index == 0 ? P->TotalCorrect : (Index == 1 ? P->TotalCoinsEarned : P->SpacesWalked);
	};

	int32 Best = 0;
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		Best = FMath::Max(Best, Stat(P));
	}
	TArray<AQZPlayerState*> Winners;
	if (Best > 0)
	{
		for (AQZPlayerState* P : GS()->GetMatchPlayers())
		{
			if (Stat(P) == Best)
			{
				Winners.Add(P);
				P->Planets++;
				Popup(P, TEXT("+1 Planet"), ColGold);
				if (P->Figure)
				{
					P->Figure->MulticastCheer();
				}
			}
		}
	}
	const FString Line = Winners.Num() > 0
		? FString::Printf(TEXT("%s: %s (%d %s)"), Awards[Index].Title, *JoinNames(Winners), Best, Awards[Index].Unit)
		: FString::Printf(TEXT("%s: niemand"), Awards[Index].Title);
	GS()->Awards.Add(Line);
	Announce(FString::Printf(TEXT("Bonus-Planet: %s"), Awards[Index].Title),
		Winners.Num() > 0 ? FString::Printf(TEXT("%s \u2013 %d %s"), *JoinNames(Winners), Best, Awards[Index].Unit) : TEXT("Diesmal geht der Preis an niemanden."),
		ColGold, 3.6f);
	Sfx(EQZSfx::Fanfare);
	Flow(4.f, [this, Index]() { GiveAward(Index + 1); });
}

void AQZGameMode::ShowFinalRanking()
{
	const TArray<AQZPlayerState*> Ranking = GS()->GetRanking();
	for (AQZPlayerState* P : Ranking)
	{
		P->FinalRank = GS()->GetRankOf(P);
	}
	SetPhase(EQZPhase::GameOver);
	if (Ranking.Num() > 0)
	{
		AQZPlayerState* Winner = Ranking[0];
		GS()->FocusSpace = Winner->GetSpace();
		if (Winner->Figure)
		{
			Winner->Figure->MulticastCheer();
		}
		Announce(FString::Printf(TEXT("%s gewinnt!"), *Winner->GetPlayerName()),
			FString::Printf(TEXT("%d goldene Planeten und %s."), Winner->Planets, *CoinText(Winner->Coins)), ColGold, 6.f);
	}
	Sfx(EQZSfx::Fanfare);
}

// ---------------------------------------------------------------------------------------------
// Quiz
// ---------------------------------------------------------------------------------------------

int32 AQZGameMode::PickCategory()
{
	const TArray<FQZCategoryData>& Cats = FQZQuizDatabase::Get().GetCategories();
	TArray<int32> Pool;
	for (int32 i = 0; i < Cats.Num(); ++i)
	{
		if (!RecentCategories.Contains(i))
		{
			Pool.Add(i);
		}
	}
	if (Pool.Num() == 0)
	{
		RecentCategories.Reset();
		for (int32 i = 0; i < Cats.Num(); ++i)
		{
			Pool.Add(i);
		}
	}
	const int32 Pick = Pool[FMath::RandRange(0, Pool.Num() - 1)];
	RecentCategories.Add(Pick);
	const int32 Memory = FMath::Min(5, Cats.Num() - 1);
	while (RecentCategories.Num() > Memory && RecentCategories.Num() > 0)
	{
		RecentCategories.RemoveAt(0);
	}
	return Pick;
}

void AQZGameMode::BuildQueue(int32 Category, int32 Count)
{
	const TArray<FQZCategoryData>& Cats = FQZQuizDatabase::Get().GetCategories();
	QuizQueue.Reset();
	QuizIndex = 0;
	if (!Cats.IsValidIndex(Category))
	{
		return;
	}
	const FQZCategoryData& Cat = Cats[Category];
	TArray<int32> Fresh;
	TArray<int32> Old;
	for (int32 i = 0; i < Cat.Questions.Num(); ++i)
	{
		const FString Key = FString::Printf(TEXT("%s:%d"), *Cat.Id, i);
		(UsedQuestions.Contains(Key) ? Old : Fresh).Add(i);
	}
	ShuffleArray(Fresh);
	ShuffleArray(Old);
	Fresh.Append(Old);
	for (int32 k = 0; k < FMath::Min(Count, Fresh.Num()); ++k)
	{
		QuizQueue.Add(Cat.Questions[Fresh[k]]);
		UsedQuestions.Add(FString::Printf(TEXT("%s:%d"), *Cat.Id, Fresh[k]));
	}
}

void AQZGameMode::FillQuizView(int32 Category, EQZQuizMode Mode, int32 Count, int32 RouletteLength)
{
	const TArray<FQZCategoryData>& Cats = FQZQuizDatabase::Get().GetCategories();
	const FQZCategoryData& Cat = Cats[Category];
	FQZQuizView V;
	V.Mode = Mode;
	V.Category = Cat.Name;
	V.Tagline = Cat.Tagline;
	V.Color = Cat.Color;
	for (int32 i = 0; i < RouletteLength; ++i)
	{
		V.Roulette.Add(Cats[FMath::RandRange(0, Cats.Num() - 1)].Name);
	}
	V.Roulette.Add(Cat.Name);
	V.Number = 0;
	V.Count = Count;
	GS()->Quiz = V;
}

void AQZGameMode::StartQuiz()
{
	SetPhase(EQZPhase::Resolving);
	GS()->ActivePlayer = nullptr;
	GS()->FocusSpace = -1;
	QuizMode = EQZQuizMode::Full;
	QuizParticipants.Reset();
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		P->ResetQuiz(true);
		QuizParticipants.Add(P);
	}
	QuizCategory = PickCategory();
	BuildQueue(QuizCategory, QZ::QuizQuestions);
	FillQuizView(QuizCategory, EQZQuizMode::Full, QuizQueue.Num(), 14);
	SetPhase(EQZPhase::QuizIntro);
	Sfx(EQZSfx::Event);
	Flow(5.5f, [this]() { NextQuestion(); });
}

void AQZGameMode::StartMiniQuiz(EQZQuizMode Mode, const TArray<AQZPlayerState*>& Participants)
{
	QuizMode = Mode;
	QuizParticipants.Reset();
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		const bool bIn = Participants.Contains(P);
		P->ResetQuiz(bIn);
		if (bIn)
		{
			QuizParticipants.Add(P);
		}
	}
	QuizCategory = PickCategory();
	BuildQueue(QuizCategory, 1);
	FillQuizView(QuizCategory, Mode, 1, 8);
	SetPhase(EQZPhase::QuizIntro);
	Sfx(EQZSfx::Event);
	Flow(3.8f, [this]() { NextQuestion(); });
}

void AQZGameMode::NextQuestion()
{
	if (QuizIndex >= QuizQueue.Num())
	{
		FinishQuiz();
		return;
	}
	const FQZQuestionData Q = QuizQueue[QuizIndex++];
	TArray<int32> Order = { 0, 1, 2, 3 };
	ShuffleArray(Order);
	TArray<FString> Answers;
	for (int32 i = 0; i < 4; ++i)
	{
		Answers.Add(Q.Answers[Order[i]]);
	}
	QuizCorrectIndex = Order.Find(0);
	QuizDifficulty = Q.Difficulty;
	QuizDuration = QuizMode == EQZQuizMode::Full ? QZ::QuizTime : QZ::DuelTime;

	FQZQuizView& V = GS()->Quiz;
	V.Number = QuizIndex;
	V.Question = Q.Text;
	V.Answers = Answers;
	V.Correct = -1;
	V.Fact = Q.Fact;
	V.StartTime = GS()->Now();
	V.EndTime = V.StartTime + QuizDuration;

	for (AQZPlayerState* P : QuizParticipants)
	{
		if (P)
		{
			P->Answer = -1;
			P->AnswerTime = 0.f;
			P->LastGain = 0;
			P->HiddenMask = 0;
		}
	}
	SetPhase(EQZPhase::QuizQuestion);
	ScheduleBotAnswers();
	Flow(QuizDuration + 0.25f, [this]() { RevealQuestion(); });
}

void AQZGameMode::ClearBotTimers()
{
	for (FTimerHandle& H : BotTimers)
	{
		GetWorldTimerManager().ClearTimer(H);
	}
	BotTimers.Reset();
}

void AQZGameMode::ScheduleBotAnswers()
{
	ClearBotTimers();
	for (AQZPlayerState* P : QuizParticipants)
	{
		if (!P || !P->bBot)
		{
			continue;
		}
		if (QuizMode == EQZQuizMode::Full && P->HasItem(EQZItem::GeniusSerum) && !P->bGenius && QuizIndex <= 2)
		{
			UseQuizItem(P, EQZItem::GeniusSerum);
		}
		if (P->HasItem(EQZItem::FiftyFifty) && FMath::FRand() < 0.35f)
		{
			UseQuizItem(P, EQZItem::FiftyFifty);
		}
		float Skill = P->BotSkill - (QuizDifficulty - 2) * 0.1f;
		if (P->HiddenMask != 0)
		{
			Skill += (1.f - Skill) * 0.5f;
		}
		Skill = FMath::Clamp(Skill, 0.1f, 0.97f);
		int32 Choice = QuizCorrectIndex;
		if (FMath::FRand() > Skill)
		{
			TArray<int32> Wrong;
			for (int32 i = 0; i < 4; ++i)
			{
				if (i != QuizCorrectIndex && !(P->HiddenMask & (1 << i)))
				{
					Wrong.Add(i);
				}
			}
			if (Wrong.Num() > 0)
			{
				Choice = Wrong[FMath::RandRange(0, Wrong.Num() - 1)];
			}
		}
		const float Delay = FMath::Clamp(FMath::Lerp(QuizDuration * 0.7f, 2.f, Skill) * FMath::FRandRange(0.6f, 1.3f), 1.2f, QuizDuration - 0.6f);
		const TWeakObjectPtr<AQZPlayerState> Weak(P);
		const int32 Number = QuizIndex;
		FTimerHandle Handle;
		GetWorldTimerManager().SetTimer(Handle, FTimerDelegate::CreateWeakLambda(this, [this, Weak, Number, Choice]()
		{
			if (Weak.IsValid())
			{
				RequestAnswer(Weak.Get(), Number, Choice);
			}
		}), Delay, false);
		BotTimers.Add(Handle);
	}
}

bool AQZGameMode::AllAnswered() const
{
	for (const AQZPlayerState* P : QuizParticipants)
	{
		if (P && P->bInQuiz && P->Answer < 0)
		{
			return false;
		}
	}
	return true;
}

void AQZGameMode::RequestAnswer(AQZPlayerState* By, int32 Number, int32 Answer)
{
	if (!By || GS()->Phase != EQZPhase::QuizQuestion || Number != GS()->Quiz.Number || !By->bInQuiz || By->Answer >= 0)
	{
		return;
	}
	if (Answer < 0 || Answer > 3 || (By->HiddenMask & (1 << Answer)))
	{
		return;
	}
	By->Answer = Answer;
	By->AnswerTime = GS()->Now() - GS()->Quiz.StartTime;
	if (AllAnswered())
	{
		Flow(0.8f, [this]() { RevealQuestion(); });
	}
}

void AQZGameMode::RequestQuizItem(AQZPlayerState* By, EQZItem Item)
{
	UseQuizItem(By, Item);
}

void AQZGameMode::UseQuizItem(AQZPlayerState* PS, EQZItem Item)
{
	if (!PS || GS()->Phase != EQZPhase::QuizQuestion || !PS->bInQuiz || PS->Answer >= 0)
	{
		return;
	}
	if (Item == EQZItem::FiftyFifty)
	{
		if (PS->HiddenMask != 0 || !PS->RemoveItem(Item))
		{
			return;
		}
		TArray<int32> Wrong;
		for (int32 i = 0; i < 4; ++i)
		{
			if (i != QuizCorrectIndex)
			{
				Wrong.Add(i);
			}
		}
		ShuffleArray(Wrong);
		PS->HiddenMask = static_cast<uint8>((1 << Wrong[0]) | (1 << Wrong[1]));
	}
	else if (Item == EQZItem::GeniusSerum)
	{
		if (QuizMode != EQZQuizMode::Full || PS->bGenius || !PS->RemoveItem(Item))
		{
			return;
		}
		PS->bGenius = true;
		Announce(TEXT(""), FString::Printf(TEXT("%s trinkt das Genie-Serum: doppelte Punkte!"), *PS->GetPlayerName()), QZ::ItemColor(Item), 0.f);
	}
}

void AQZGameMode::RevealQuestion()
{
	if (GS()->Phase != EQZPhase::QuizQuestion)
	{
		return;
	}
	ClearBotTimers();
	GS()->Quiz.Correct = QuizCorrectIndex;
	for (AQZPlayerState* P : QuizParticipants)
	{
		if (!P)
		{
			continue;
		}
		if (P->Answer == QuizCorrectIndex)
		{
			const float Speed = FMath::Clamp(1.f - P->AnswerTime / QuizDuration, 0.f, 1.f);
			int32 Gain = 10 + FMath::RoundToInt(5.f * Speed);
			if (P->bGenius)
			{
				Gain *= 2;
			}
			P->QuizPoints += Gain;
			P->QuizCorrect++;
			P->TotalCorrect++;
			P->LastGain = Gain;
		}
		else
		{
			P->LastGain = 0;
		}
	}
	SetPhase(EQZPhase::QuizReveal);
	const float Wait = GS()->Quiz.Fact.IsEmpty() ? 3.4f : 5.2f;
	Flow(Wait, [this]() { NextQuestion(); });
}

void AQZGameMode::FinishQuiz()
{
	switch (QuizMode)
	{
	case EQZQuizMode::Full:
	{
		static const int32 Rewards[4] = { 10, 6, 3, 1 };
		for (AQZPlayerState* P : QuizParticipants)
		{
			if (!P)
			{
				continue;
			}
			int32 Rank = 1;
			for (AQZPlayerState* O : QuizParticipants)
			{
				if (O && O != P && O->QuizPoints > P->QuizPoints)
				{
					++Rank;
				}
			}
			int32 Coins = P->QuizPoints > 0 ? Rewards[FMath::Clamp(Rank - 1, 0, 3)] : 0;
			if (P->QuizCorrect == QuizQueue.Num() && QuizQueue.Num() > 0)
			{
				Coins += 5;
			}
			P->QuizRank = Rank;
			P->QuizCoins = Coins;
			ChangeCoins(P, Coins);
		}
		SetPhase(EQZPhase::QuizResults);
		Sfx(EQZSfx::Fanfare);
		Flow(7.5f, [this]() { AfterFullQuiz(); });
		break;
	}
	case EQZQuizMode::Duel:
	{
		AQZPlayerState* A = QuizParticipants.IsValidIndex(0) ? QuizParticipants[0].Get() : nullptr;
		AQZPlayerState* B = QuizParticipants.IsValidIndex(1) ? QuizParticipants[1].Get() : nullptr;
		AQZPlayerState* Winner = nullptr;
		AQZPlayerState* Loser = nullptr;
		if (A && B)
		{
			const bool bA = A->Answer == QuizCorrectIndex;
			const bool bB = B->Answer == QuizCorrectIndex;
			if (bA && (!bB || A->AnswerTime <= B->AnswerTime))
			{
				Winner = A;
				Loser = B;
			}
			else if (bB)
			{
				Winner = B;
				Loser = A;
			}
		}
		for (AQZPlayerState* P : QuizParticipants)
		{
			if (P)
			{
				P->QuizRank = P == Winner ? 1 : 2;
				P->QuizCoins = 0;
			}
		}
		if (Winner)
		{
			const int32 Amount = -ChangeCoins(Loser, -5);
			ChangeCoins(Winner, Amount);
			Winner->QuizCoins = Amount;
			Loser->QuizCoins = -Amount;
			Announce(TEXT("Duell entschieden!"), FString::Printf(TEXT("%s gewinnt und kassiert %s von %s."), *Winner->GetPlayerName(), *CoinText(Amount), *Loser->GetPlayerName()), ColGold, 3.5f);
			Sfx(EQZSfx::Fanfare);
		}
		else
		{
			Announce(TEXT("Unentschieden!"), TEXT("Beide lagen daneben \u2013 die M\u00FCnzen bleiben, wo sie sind."), ColWhite, 3.f);
		}
		SetPhase(EQZPhase::QuizResults);
		Flow(4.2f, [this]() { EndMiniQuiz(); });
		break;
	}
	case EQZQuizMode::Blitz:
	{
		AQZPlayerState* P = QuizParticipants.IsValidIndex(0) ? QuizParticipants[0].Get() : nullptr;
		if (P && P->Answer == QuizCorrectIndex)
		{
			ChangeCoins(P, 5);
			P->QuizCoins = 5;
			Announce(TEXT("Richtig!"), FString::Printf(TEXT("%s kassiert 5 M\u00FCnzen."), *P->GetPlayerName()), ColGreen, 2.5f);
			Sfx(EQZSfx::CoinGain);
		}
		else if (P)
		{
			Announce(TEXT("Leider falsch!"), TEXT("Beim n\u00E4chsten Mal klappt's."), ColRed, 2.5f);
		}
		SetPhase(EQZPhase::QuizResults);
		Flow(3.2f, [this]() { EndMiniQuiz(); });
		break;
	}
	}
}

void AQZGameMode::EndMiniQuiz()
{
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		P->bInQuiz = false;
	}
	GS()->ActivePlayer = Active;
	EndTurn();
}

void AQZGameMode::AfterFullQuiz()
{
	for (AQZPlayerState* P : GS()->GetMatchPlayers())
	{
		P->bInQuiz = false;
	}
	const FQZLayout& L = Board->GetLayout();
	if (GS()->Round < GS()->Lobby.Rounds && L.EventEvery > 0 && GS()->Round % L.EventEvery == 0)
	{
		DoBoardEvent();
	}
	else
	{
		BeginRound();
	}
}

// ---------------------------------------------------------------------------------------------
// Bots
// ---------------------------------------------------------------------------------------------

void AQZGameMode::BotDecide()
{
	const FQZPrompt P = GS()->Prompt;
	AQZPlayerState* Bot = Cast<AQZPlayerState>(P.Decider.Get());
	if (GS()->Phase != EQZPhase::Deciding || P.Choices.Num() == 0)
	{
		return;
	}
	int32 Choice = P.DefaultIndex;
	const int32 Dist = Bot ? DistanceToGolden(Bot) : 9999;

	switch (P.Kind)
	{
	case EQZPromptKind::TurnStart:
	{
		Choice = 0;
		if (!Bot)
		{
			break;
		}
		for (int32 i = 1; i < P.Choices.Num(); ++i)
		{
			if (!P.Choices[i].bEnabled || !Bot->Items.IsValidIndex(P.Choices[i].Value))
			{
				continue;
			}
			const EQZItem It = Bot->Items[P.Choices[i].Value];
			bool bUse = false;
			switch (It)
			{
			case EQZItem::DoubleDice: bUse = Dist > 6 && Dist < 40; break;
			case EQZItem::TripleDice: bUse = Dist > 10; break;
			case EQZItem::NaviDice: bUse = Dist >= 1 && Dist <= 10 && Bot->Coins >= GS()->PlanetPrice; break;
			case EQZItem::TractorBeam:
				for (AQZPlayerState* O : Others(Bot)) { bUse |= O->Coins >= 8; }
				break;
			case EQZItem::GravityClaw: bUse = true; break;
			case EQZItem::WarpSwap:
				for (AQZPlayerState* O : Others(Bot)) { bUse |= DistanceToGolden(O) + 6 < Dist; }
				break;
			case EQZItem::MeteorTrap: bUse = FMath::FRand() < 0.5f; break;
			case EQZItem::StarCompass: bUse = Bot->Coins >= GS()->PlanetPrice; break;
			default: break;
			}
			if (bUse)
			{
				Choice = i;
				break;
			}
		}
		break;
	}
	case EQZPromptKind::Path:
	{
		int32 Best = TNumericLimits<int32>::Max();
		for (int32 i = 0; i < P.Choices.Num(); ++i)
		{
			const int32 D = Board->Distance(P.Choices[i].Value, Board->GetGolden());
			if (D < Best)
			{
				Best = D;
				Choice = i;
			}
		}
		if (FMath::FRand() < 0.15f)
		{
			Choice = FMath::RandRange(0, P.Choices.Num() - 1);
		}
		break;
	}
	case EQZPromptKind::Shop:
	{
		Choice = P.Choices.Num() - 1; // leave
		if (!Bot)
		{
			break;
		}
		static const EQZItem Priority[] =
		{
			EQZItem::GravityClaw, EQZItem::StarCompass, EQZItem::TripleDice, EQZItem::PlasmaShield, EQZItem::DoubleDice,
			EQZItem::FiftyFifty, EQZItem::GeniusSerum, EQZItem::NaviDice, EQZItem::TractorBeam, EQZItem::MeteorTrap, EQZItem::WarpSwap
		};
		const int32 Reserve = Dist < 15 ? GS()->PlanetPrice : 0;
		for (EQZItem Wanted : Priority)
		{
			for (int32 i = 0; i < P.Choices.Num() - 1; ++i)
			{
				const EQZItem It = static_cast<EQZItem>(P.Choices[i].Value);
				if (It == Wanted && P.Choices[i].bEnabled && Bot->Coins - QZ::ItemPrice(It) >= Reserve && !Bot->HasItem(It))
				{
					Choice = i;
					break;
				}
			}
			if (Choice != P.Choices.Num() - 1)
			{
				break;
			}
		}
		break;
	}
	case EQZPromptKind::Planet:
		Choice = 0;
		break;
	case EQZPromptKind::Number:
		Choice = FMath::Clamp(Dist, 1, 10) - 1;
		break;
	default:
		Choice = P.DefaultIndex;
		break;
	}
	ResolveChoice(Choice);
}

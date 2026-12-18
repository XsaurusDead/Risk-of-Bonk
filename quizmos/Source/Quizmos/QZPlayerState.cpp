#include "QZPlayerState.h"

#include "QZFigure.h"
#include "Net/UnrealNetwork.h"

AQZPlayerState::AQZPlayerState()
{
	QZ_SET_NET_FREQ(30.f);
}

void AQZPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AQZPlayerState, Slot);
	DOREPLIFETIME(AQZPlayerState, CharacterId);
	DOREPLIFETIME(AQZPlayerState, bBot);
	DOREPLIFETIME(AQZPlayerState, bHost);
	DOREPLIFETIME(AQZPlayerState, Figure);
	DOREPLIFETIME(AQZPlayerState, Coins);
	DOREPLIFETIME(AQZPlayerState, Planets);
	DOREPLIFETIME(AQZPlayerState, Items);
	DOREPLIFETIME(AQZPlayerState, SkipTurns);
	DOREPLIFETIME(AQZPlayerState, RollBonus);
	DOREPLIFETIME(AQZPlayerState, bInQuiz);
	DOREPLIFETIME(AQZPlayerState, QuizPoints);
	DOREPLIFETIME(AQZPlayerState, QuizCorrect);
	DOREPLIFETIME(AQZPlayerState, Answer);
	DOREPLIFETIME(AQZPlayerState, AnswerTime);
	DOREPLIFETIME(AQZPlayerState, LastGain);
	DOREPLIFETIME(AQZPlayerState, HiddenMask);
	DOREPLIFETIME(AQZPlayerState, bGenius);
	DOREPLIFETIME(AQZPlayerState, QuizRank);
	DOREPLIFETIME(AQZPlayerState, QuizCoins);
	DOREPLIFETIME(AQZPlayerState, TotalCorrect);
	DOREPLIFETIME(AQZPlayerState, TotalCoinsEarned);
	DOREPLIFETIME(AQZPlayerState, SpacesWalked);
	DOREPLIFETIME(AQZPlayerState, FinalRank);
}

int32 AQZPlayerState::AddCoins(int32 Delta)
{
	const int32 Before = Coins;
	Coins = FMath::Clamp(Coins + Delta, 0, 999);
	const int32 Change = Coins - Before;
	if (Change > 0)
	{
		TotalCoinsEarned += Change;
	}
	return Change;
}

bool AQZPlayerState::AddItem(EQZItem Item)
{
	if (Item == EQZItem::None || !HasFreeItemSlot())
	{
		return false;
	}
	Items.Add(Item);
	return true;
}

bool AQZPlayerState::RemoveItem(EQZItem Item)
{
	const int32 Index = Items.Find(Item);
	if (Index == INDEX_NONE)
	{
		return false;
	}
	Items.RemoveAt(Index);
	return true;
}

void AQZPlayerState::ResetForMatch()
{
	Coins = QZ::StartCoins;
	Planets = 0;
	Items.Reset();
	SkipTurns = 0;
	RollBonus = 0;
	TotalCorrect = 0;
	TotalCoinsEarned = 0;
	SpacesWalked = 0;
	FinalRank = 0;
	ResetQuiz(false);
}

void AQZPlayerState::ResetQuiz(bool bParticipant)
{
	bInQuiz = bParticipant;
	QuizPoints = 0;
	QuizCorrect = 0;
	Answer = -1;
	AnswerTime = 0.f;
	LastGain = 0;
	HiddenMask = 0;
	bGenius = false;
	QuizRank = 0;
	QuizCoins = 0;
}

int32 AQZPlayerState::GetSpace() const
{
	return Figure ? Figure->Space : INDEX_NONE;
}

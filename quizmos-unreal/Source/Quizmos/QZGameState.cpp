#include "QZGameState.h"

#include "QZBoard.h"
#include "QZPlayerState.h"
#include "Net/UnrealNetwork.h"

AQZGameState::AQZGameState()
{
	QZ_SET_NET_FREQ(30.f);
}

void AQZGameState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AQZGameState, Phase);
	DOREPLIFETIME(AQZGameState, PhaseStartTime);
	DOREPLIFETIME(AQZGameState, Lobby);
	DOREPLIFETIME(AQZGameState, Board);
	DOREPLIFETIME(AQZGameState, Round);
	DOREPLIFETIME(AQZGameState, bFinalStretch);
	DOREPLIFETIME(AQZGameState, TurnOrder);
	DOREPLIFETIME(AQZGameState, ActivePlayer);
	DOREPLIFETIME(AQZGameState, PlanetPrice);
	DOREPLIFETIME(AQZGameState, DiceResult);
	DOREPLIFETIME(AQZGameState, DiceCount);
	DOREPLIFETIME(AQZGameState, DiceText);
	DOREPLIFETIME(AQZGameState, StepsLeft);
	DOREPLIFETIME(AQZGameState, FocusSpace);
	DOREPLIFETIME(AQZGameState, Prompt);
	DOREPLIFETIME(AQZGameState, Quiz);
	DOREPLIFETIME(AQZGameState, Awards);
}

void AQZGameState::MulticastAnnounce_Implementation(const FString& Title, const FString& Text, FLinearColor Color, float Duration)
{
	OnAnnounce.Broadcast(Title, Text, Color, Duration);
}

void AQZGameState::MulticastSfx_Implementation(EQZSfx Sfx)
{
	OnSfx.Broadcast(Sfx);
}

TArray<AQZPlayerState*> AQZGameState::GetMatchPlayers() const
{
	TArray<AQZPlayerState*> Out;
	if (TurnOrder.Num() > 0)
	{
		for (AQZPlayerState* PS : TurnOrder)
		{
			if (PS)
			{
				Out.Add(PS);
			}
		}
		return Out;
	}
	for (APlayerState* PS : PlayerArray)
	{
		if (AQZPlayerState* QPS = Cast<AQZPlayerState>(PS))
		{
			Out.Add(QPS);
		}
	}
	Out.Sort([](const AQZPlayerState& A, const AQZPlayerState& B) { return A.Slot < B.Slot; });
	return Out;
}

TArray<AQZPlayerState*> AQZGameState::GetRanking() const
{
	TArray<AQZPlayerState*> Out = GetMatchPlayers();
	Out.Sort([](const AQZPlayerState& A, const AQZPlayerState& B)
	{
		if (A.Planets != B.Planets)
		{
			return A.Planets > B.Planets;
		}
		if (A.Coins != B.Coins)
		{
			return A.Coins > B.Coins;
		}
		return A.Slot < B.Slot;
	});
	return Out;
}

int32 AQZGameState::GetRankOf(const AQZPlayerState* PS) const
{
	if (!PS)
	{
		return 0;
	}
	// equal planets + coins share a rank
	int32 Rank = 1;
	for (AQZPlayerState* Other : GetMatchPlayers())
	{
		if (Other != PS && (Other->Planets > PS->Planets || (Other->Planets == PS->Planets && Other->Coins > PS->Coins)))
		{
			++Rank;
		}
	}
	return Rank;
}

AQZPlayerState* AQZGameState::GetPlayerBySlot(int32 Slot) const
{
	for (APlayerState* PS : PlayerArray)
	{
		AQZPlayerState* QPS = Cast<AQZPlayerState>(PS);
		if (QPS && QPS->Slot == Slot)
		{
			return QPS;
		}
	}
	return nullptr;
}

#include "QZGameInstance.h"

#include "Quizmos.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformProcess.h"
#include "IPAddress.h"
#include "Kismet/GameplayStatics.h"
#include "OnlineSessionSettings.h"
#include "OnlineSubsystem.h"
#include "OnlineSubsystemUtils.h"
#include "SocketSubsystem.h"

const TCHAR* UQZGameInstance::MapPath = TEXT("/Game/Quizmos/Maps/Galaxy");

namespace
{
	const FName KeyQuizmos(TEXT("QUIZMOS"));
	const FName KeyHost(TEXT("HOSTNAME"));
	// Literal keys so this compiles on every 5.x version (SEARCH_PRESENCE / SEARCH_LOBBIES).
	const FName KeyPresenceSearch(TEXT("PRESENCESEARCH"));
	const FName KeyLobbySearch(TEXT("LOBBYSEARCH"));
}

void UQZGameInstance::Init()
{
	Super::Init();
	PlayerName = FString(FPlatformProcess::UserName(true)).Left(16);
	if (PlayerName.IsEmpty())
	{
		PlayerName = TEXT("Raumfahrer");
	}
	CharacterId = FMath::RandRange(0, 3);
	if (GEngine)
	{
		GEngine->OnNetworkFailure().AddUObject(this, &UQZGameInstance::HandleNetworkFailure);
		GEngine->OnTravelFailure().AddUObject(this, &UQZGameInstance::HandleTravelFailure);
	}
}

void UQZGameInstance::Shutdown()
{
	if (GEngine)
	{
		GEngine->OnNetworkFailure().RemoveAll(this);
		GEngine->OnTravelFailure().RemoveAll(this);
	}
	Super::Shutdown();
}

IOnlineSessionPtr UQZGameInstance::Sessions() const
{
	return Online::GetSessionInterface(GetWorld());
}

bool UQZGameInstance::IsLan() const
{
	const IOnlineSubsystem* OSS = Online::GetSubsystem(GetWorld());
	return !OSS || OSS->GetSubsystemName() == FName(TEXT("NULL"));
}

FString UQZGameInstance::GetLocalAddress() const
{
	ISocketSubsystem* SocketSubsystem = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
	if (!SocketSubsystem)
	{
		return FString();
	}
	bool bCanBind = false;
	const TSharedRef<FInternetAddr> Addr = SocketSubsystem->GetLocalHostAddr(*GLog, bCanBind);
	return Addr->IsValid() ? Addr->ToString(false) : FString();
}

void UQZGameInstance::OpenHostMap()
{
	UGameplayStatics::OpenLevel(GetWorld(), FName(MapPath), true, TEXT("listen?lobby"));
}

void UQZGameInstance::HostOnline()
{
	IOnlineSessionPtr S = Sessions();
	if (!S.IsValid())
	{
		StatusText = TEXT("Kein Online-Subsystem \u2013 Lobby wird nur per IP erreichbar sein.");
		OpenHostMap();
		return;
	}
	if (S->GetNamedSession(NAME_GameSession))
	{
		bHostAfterDestroy = true;
		DestroyHandle = S->AddOnDestroySessionCompleteDelegate_Handle(FOnDestroySessionCompleteDelegate::CreateUObject(this, &UQZGameInstance::OnDestroyComplete));
		S->DestroySession(NAME_GameSession);
		return;
	}

	FOnlineSessionSettings Settings;
	Settings.NumPublicConnections = 4;
	Settings.NumPrivateConnections = 0;
	Settings.bShouldAdvertise = true;
	Settings.bAllowJoinInProgress = true;
	Settings.bIsLANMatch = IsLan();
	Settings.bUsesPresence = true;
	Settings.bAllowJoinViaPresence = true;
	Settings.bUseLobbiesIfAvailable = true;
	Settings.Set(KeyQuizmos, FString(TEXT("1")), EOnlineDataAdvertisementType::ViaOnlineServiceAndPing);
	Settings.Set(KeyHost, PlayerName, EOnlineDataAdvertisementType::ViaOnlineServiceAndPing);

	bBusy = true;
	StatusText = TEXT("Lobby wird erstellt \u2026");
	CreateHandle = S->AddOnCreateSessionCompleteDelegate_Handle(FOnCreateSessionCompleteDelegate::CreateUObject(this, &UQZGameInstance::OnCreateComplete));
	if (!S->CreateSession(0, NAME_GameSession, Settings))
	{
		S->ClearOnCreateSessionCompleteDelegate_Handle(CreateHandle);
		bBusy = false;
		StatusText = TEXT("Die Lobby konnte nicht erstellt werden.");
	}
}

void UQZGameInstance::OnCreateComplete(FName SessionName, bool bSuccess)
{
	if (IOnlineSessionPtr S = Sessions())
	{
		S->ClearOnCreateSessionCompleteDelegate_Handle(CreateHandle);
	}
	bBusy = false;
	if (bSuccess)
	{
		StatusText.Reset();
		OpenHostMap();
	}
	else
	{
		StatusText = TEXT("Die Lobby konnte nicht erstellt werden.");
	}
}

void UQZGameInstance::OnDestroyComplete(FName SessionName, bool bSuccess)
{
	if (IOnlineSessionPtr S = Sessions())
	{
		S->ClearOnDestroySessionCompleteDelegate_Handle(DestroyHandle);
	}
	if (bHostAfterDestroy)
	{
		bHostAfterDestroy = false;
		HostOnline();
	}
}

void UQZGameInstance::FindOnline()
{
	IOnlineSessionPtr S = Sessions();
	if (!S.IsValid())
	{
		StatusText = TEXT("Kein Online-Subsystem \u2013 nutze \"Per IP beitreten\".");
		return;
	}
	Search = MakeShared<FOnlineSessionSearch>();
	Search->MaxSearchResults = 50;
	Search->bIsLanQuery = IsLan();
	Search->QuerySettings.Set(KeyPresenceSearch, true, EOnlineComparisonOp::Equals);
	Search->QuerySettings.Set(KeyLobbySearch, true, EOnlineComparisonOp::Equals);

	bBusy = true;
	StatusText = IsLan() ? TEXT("Suche Lobbys im lokalen Netzwerk \u2026") : TEXT("Suche Lobbys \u2026");
	Found.Reset();
	++FoundVersion;
	FindHandle = S->AddOnFindSessionsCompleteDelegate_Handle(FOnFindSessionsCompleteDelegate::CreateUObject(this, &UQZGameInstance::OnFindComplete));
	if (!S->FindSessions(0, Search.ToSharedRef()))
	{
		S->ClearOnFindSessionsCompleteDelegate_Handle(FindHandle);
		bBusy = false;
		StatusText = TEXT("Suche fehlgeschlagen.");
	}
}

void UQZGameInstance::OnFindComplete(bool bSuccess)
{
	if (IOnlineSessionPtr S = Sessions())
	{
		S->ClearOnFindSessionsCompleteDelegate_Handle(FindHandle);
	}
	bBusy = false;
	Found.Reset();
	if (bSuccess && Search.IsValid())
	{
		for (int32 i = 0; i < Search->SearchResults.Num(); ++i)
		{
			const FOnlineSessionSearchResult& R = Search->SearchResults[i];
			FString Marker;
			if (!R.Session.SessionSettings.Get(KeyQuizmos, Marker))
			{
				continue; // someone else's game on the same app id
			}
			FQZFoundGame G;
			if (!R.Session.SessionSettings.Get(KeyHost, G.Host))
			{
				G.Host = R.Session.OwningUserName;
			}
			G.MaxPlayers = R.Session.SessionSettings.NumPublicConnections;
			G.Players = FMath::Clamp(G.MaxPlayers - R.Session.NumOpenPublicConnections, 0, G.MaxPlayers);
			G.Ping = R.PingInMs;
			G.ResultIndex = i;
			Found.Add(G);
		}
	}
	++FoundVersion;
	StatusText = Found.Num() > 0 ? FString::Printf(TEXT("%d Lobby(s) gefunden."), Found.Num()) : TEXT("Keine Lobby gefunden.");
}

void UQZGameInstance::JoinFound(int32 Index)
{
	IOnlineSessionPtr S = Sessions();
	if (!S.IsValid() || !Search.IsValid() || !Found.IsValidIndex(Index))
	{
		return;
	}
	const int32 ResultIndex = Found[Index].ResultIndex;
	if (!Search->SearchResults.IsValidIndex(ResultIndex))
	{
		return;
	}
	if (S->GetNamedSession(NAME_GameSession))
	{
		S->DestroySession(NAME_GameSession);
	}
	bBusy = true;
	StatusText = FString::Printf(TEXT("Trete der Lobby von %s bei \u2026"), *Found[Index].Host);
	JoinHandle = S->AddOnJoinSessionCompleteDelegate_Handle(FOnJoinSessionCompleteDelegate::CreateUObject(this, &UQZGameInstance::OnJoinComplete));
	if (!S->JoinSession(0, NAME_GameSession, Search->SearchResults[ResultIndex]))
	{
		S->ClearOnJoinSessionCompleteDelegate_Handle(JoinHandle);
		bBusy = false;
		StatusText = TEXT("Beitritt fehlgeschlagen.");
	}
}

void UQZGameInstance::OnJoinComplete(FName SessionName, EOnJoinSessionCompleteResult::Type Result)
{
	IOnlineSessionPtr S = Sessions();
	if (S.IsValid())
	{
		S->ClearOnJoinSessionCompleteDelegate_Handle(JoinHandle);
	}
	bBusy = false;
	FString Url;
	if (Result != EOnJoinSessionCompleteResult::Success || !S.IsValid() || !S->GetResolvedConnectString(SessionName, Url))
	{
		StatusText = TEXT("Beitritt fehlgeschlagen (Lobby voll oder nicht mehr da).");
		return;
	}
	if (APlayerController* PC = GetFirstLocalPlayerController())
	{
		StatusText = TEXT("Verbinde \u2026");
		PC->ClientTravel(Url, TRAVEL_Absolute);
	}
}

void UQZGameInstance::JoinAddress(const FString& Address)
{
	const FString Clean = Address.TrimStartAndEnd();
	if (Clean.IsEmpty())
	{
		StatusText = TEXT("Bitte eine IP-Adresse eingeben (z. B. 192.168.0.42).");
		return;
	}
	if (APlayerController* PC = GetFirstLocalPlayerController())
	{
		StatusText = FString::Printf(TEXT("Verbinde mit %s \u2026"), *Clean);
		PC->ClientTravel(Clean, TRAVEL_Absolute);
	}
}

void UQZGameInstance::LeaveToMenu()
{
	if (IOnlineSessionPtr S = Sessions())
	{
		if (S->GetNamedSession(NAME_GameSession))
		{
			S->DestroySession(NAME_GameSession);
		}
	}
	bBusy = false;
	UGameplayStatics::OpenLevel(GetWorld(), FName(MapPath), true);
}

void UQZGameInstance::HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType, const FString& ErrorString)
{
	StatusText = FString::Printf(TEXT("Verbindung getrennt: %s"), *ErrorString);
	bBusy = false;
	UE_LOG(LogQuizmos, Warning, TEXT("Network failure: %s"), *ErrorString);
}

void UQZGameInstance::HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType, const FString& ErrorString)
{
	StatusText = FString::Printf(TEXT("Beitritt fehlgeschlagen: %s"), *ErrorString);
	bBusy = false;
	UE_LOG(LogQuizmos, Warning, TEXT("Travel failure: %s"), *ErrorString);
}

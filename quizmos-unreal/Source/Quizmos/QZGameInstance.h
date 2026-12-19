#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "Engine/EngineBaseTypes.h"
#include "Interfaces/OnlineSessionInterface.h"
#include "QZGameInstance.generated.h"

class FOnlineSessionSearch;

/** A lobby found by "Online-Spiele suchen". */
struct FQZFoundGame
{
	FString Host;
	int32 Players = 0;
	int32 MaxPlayers = 4;
	int32 Ping = 0;
	int32 ResultIndex = 0;
};

/**
 * Keeps the local profile (name, figure) across map loads and handles online sessions:
 * host a lobby, search for lobbies (LAN with the Null subsystem, internet with Steam), join, leave.
 */
UCLASS()
class QUIZMOS_API UQZGameInstance : public UGameInstance
{
	GENERATED_BODY()

public:
	virtual void Init() override;
	virtual void Shutdown() override;

	FString PlayerName;
	int32 CharacterId = 0;

	/** Shown in the main menu (e.g. "Verbindung verloren"). */
	FString StatusText;
	bool bBusy = false;
	TArray<FQZFoundGame> Found;
	int32 FoundVersion = 0;

	void HostOnline();
	void FindOnline();
	void JoinFound(int32 Index);
	void JoinAddress(const FString& Address);
	void LeaveToMenu();
	FString GetLocalAddress() const;
	bool IsLan() const;

	static const TCHAR* MapPath;

private:
	IOnlineSessionPtr Sessions() const;
	void OpenHostMap();
	void OnCreateComplete(FName SessionName, bool bSuccess);
	void OnDestroyComplete(FName SessionName, bool bSuccess);
	void OnFindComplete(bool bSuccess);
	void OnJoinComplete(FName SessionName, EOnJoinSessionCompleteResult::Type Result);
	void HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType, const FString& ErrorString);
	void HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType, const FString& ErrorString);

	TSharedPtr<FOnlineSessionSearch> Search;
	FDelegateHandle CreateHandle;
	FDelegateHandle DestroyHandle;
	FDelegateHandle FindHandle;
	FDelegateHandle JoinHandle;
	bool bHostAfterDestroy = false;
};

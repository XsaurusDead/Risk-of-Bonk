#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "QZTypes.h"
#include "QZPlayerController.generated.h"

class ACameraActor;
class AQZGameState;
class AQZPlayerState;
class AQZFigure;
class UQZHUDWidget;
class UAudioComponent;

/**
 * Local side of a player: camera (board overview, chase cam, first-person walk), keyboard shortcuts,
 * the HUD, and the server RPCs that forward the player's decisions to the game mode.
 */
UCLASS()
class QUIZMOS_API AQZPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	AQZPlayerController();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void PlayerTick(float DeltaTime) override;

	// ---- RPCs ----
	UFUNCTION(Server, Reliable) void ServerSetProfile(const FString& Name, int32 CharacterId);
	UFUNCTION(Server, Reliable) void ServerEnterLobby();
	UFUNCTION(Server, Reliable) void ServerSetLobby(const FQZLobbySettings& Settings);
	UFUNCTION(Server, Reliable) void ServerStartMatch();
	UFUNCTION(Server, Reliable) void ServerChoose(int32 Serial, int32 Index);
	UFUNCTION(Server, Reliable) void ServerAnswer(int32 Number, int32 Answer);
	UFUNCTION(Server, Reliable) void ServerUseQuizItem(EQZItem Item);
	UFUNCTION(Server, Reliable) void ServerBackToLobby();

	// ---- used by the HUD ----
	void Choose(int32 Index);
	void Answer(int32 Index);
	void UseQuizItem(EQZItem Item);
	void ChangeLobby(int32 BoardDelta, int32 PlayersDelta, int32 RoundsDelta, int32 BotDelta);
	void CycleCharacter();
	void SendProfile();
	void ToggleMap() { bMapView = !bMapView; }
	bool IsMapView() const { return bMapView; }
	void LeaveToMenu();
	bool IsHostPlayer() const;
	bool IsLocalDecider() const;
	AQZPlayerState* GetQZPlayerState() const;
	AQZGameState* GetQZGameState() const;

private:
	void UpdateCamera(float DeltaTime);
	void HandleKeys();

	UPROPERTY(Transient) TObjectPtr<ACameraActor> BoardCamera;
	UPROPERTY(Transient) TObjectPtr<UQZHUDWidget> Hud;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> Music;

	TWeakObjectPtr<AQZFigure> HiddenFigure;
	FVector CamLocation = FVector::ZeroVector;
	FRotator CamRotation = FRotator::ZeroRotator;
	float CamFov = 70.f;
	bool bCamInit = false;
	float OrbitYaw = 0.f;
	bool bMapView = false;
	bool bProfileSent = false;
};

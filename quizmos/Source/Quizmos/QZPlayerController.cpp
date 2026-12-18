#include "QZPlayerController.h"

#include "QZBoard.h"
#include "QZFigure.h"
#include "QZGameInstance.h"
#include "QZGameMode.h"
#include "QZGameState.h"
#include "QZPlayerState.h"
#include "QZVisuals.h"
#include "UI/QZHUDWidget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"

AQZPlayerController::AQZPlayerController()
{
	bShowMouseCursor = true;
	bEnableClickEvents = false;
	bEnableMouseOverEvents = false;
}

void AQZPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController())
	{
		return;
	}

	FInputModeGameAndUI Mode;
	Mode.SetHideCursorDuringCapture(false);
	Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	SetInputMode(Mode);
	bShowMouseCursor = true;

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	BoardCamera = GetWorld()->SpawnActor<ACameraActor>(ACameraActor::StaticClass(), FTransform(FRotator(-30.f, 0.f, 0.f), FVector(-4000.f, 0.f, 2500.f)), Params);
	if (BoardCamera)
	{
		BoardCamera->SetReplicates(false);
		BoardCamera->GetCameraComponent()->SetConstraintAspectRatio(false);
		BoardCamera->GetCameraComponent()->SetFieldOfView(CamFov);
		SetViewTarget(BoardCamera);
	}

	Hud = CreateWidget<UQZHUDWidget>(this, UQZHUDWidget::StaticClass());
	if (Hud)
	{
		Hud->AddToViewport(0);
	}

	if (USoundBase* Track = QZVis::Sound(TEXT("MUS_Space")))
	{
		Music = UGameplayStatics::SpawnSound2D(this, Track, 0.35f);
	}
	SendProfile();
}

void AQZPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Music)
	{
		Music->Stop();
	}
	if (BoardCamera)
	{
		BoardCamera->Destroy();
	}
	Super::EndPlay(EndPlayReason);
}

AQZPlayerState* AQZPlayerController::GetQZPlayerState() const
{
	return GetPlayerState<AQZPlayerState>();
}

AQZGameState* AQZPlayerController::GetQZGameState() const
{
	return GetWorld() ? GetWorld()->GetGameState<AQZGameState>() : nullptr;
}

bool AQZPlayerController::IsHostPlayer() const
{
	const AQZPlayerState* PS = GetQZPlayerState();
	return PS ? PS->bHost : GetNetMode() != NM_Client;
}

bool AQZPlayerController::IsLocalDecider() const
{
	const AQZGameState* GS = GetQZGameState();
	return GS && GS->Phase == EQZPhase::Deciding && GS->Prompt.Decider && GS->Prompt.Decider.Get() == GetPlayerState<APlayerState>();
}

// ---------------------------------------------------------------------------------------------
// RPCs
// ---------------------------------------------------------------------------------------------

void AQZPlayerController::ServerSetProfile_Implementation(const FString& Name, int32 CharacterId)
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestProfile(GetQZPlayerState(), Name, CharacterId);
	}
}

void AQZPlayerController::ServerEnterLobby_Implementation()
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestLobbyFromMenu(GetQZPlayerState());
	}
}

void AQZPlayerController::ServerSetLobby_Implementation(const FQZLobbySettings& Settings)
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestLobbySettings(GetQZPlayerState(), Settings);
	}
}

void AQZPlayerController::ServerStartMatch_Implementation()
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestStart(GetQZPlayerState());
	}
}

void AQZPlayerController::ServerChoose_Implementation(int32 Serial, int32 Index)
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestChoice(GetQZPlayerState(), Serial, Index);
	}
}

void AQZPlayerController::ServerAnswer_Implementation(int32 Number, int32 InAnswer)
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestAnswer(GetQZPlayerState(), Number, InAnswer);
	}
}

void AQZPlayerController::ServerUseQuizItem_Implementation(EQZItem Item)
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestQuizItem(GetQZPlayerState(), Item);
	}
}

void AQZPlayerController::ServerBackToLobby_Implementation()
{
	if (AQZGameMode* GM = GetWorld()->GetAuthGameMode<AQZGameMode>())
	{
		GM->RequestBackToLobby(GetQZPlayerState());
	}
}

// ---------------------------------------------------------------------------------------------
// Local actions
// ---------------------------------------------------------------------------------------------

void AQZPlayerController::SendProfile()
{
	if (const UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
	{
		ServerSetProfile(GI->PlayerName, GI->CharacterId);
		bProfileSent = true;
	}
}

void AQZPlayerController::Choose(int32 Index)
{
	const AQZGameState* GS = GetQZGameState();
	if (!IsLocalDecider() || !GS->Prompt.Choices.IsValidIndex(Index) || !GS->Prompt.Choices[Index].bEnabled)
	{
		return;
	}
	QZVis::PlaySfx(this, EQZSfx::Click);
	ServerChoose(GS->Prompt.Serial, Index);
}

void AQZPlayerController::Answer(int32 Index)
{
	const AQZGameState* GS = GetQZGameState();
	const AQZPlayerState* PS = GetQZPlayerState();
	if (!GS || !PS || GS->Phase != EQZPhase::QuizQuestion || !PS->bInQuiz || PS->Answer >= 0 || Index < 0 || Index > 3)
	{
		return;
	}
	if (PS->HiddenMask & (1 << Index))
	{
		return;
	}
	QZVis::PlaySfx(this, EQZSfx::Click);
	ServerAnswer(GS->Quiz.Number, Index);
}

void AQZPlayerController::UseQuizItem(EQZItem Item)
{
	const AQZPlayerState* PS = GetQZPlayerState();
	if (PS && PS->HasItem(Item))
	{
		QZVis::PlaySfx(this, EQZSfx::Item);
		ServerUseQuizItem(Item);
	}
}

void AQZPlayerController::ChangeLobby(int32 BoardDelta, int32 PlayersDelta, int32 RoundsDelta, int32 BotDelta)
{
	const AQZGameState* GS = GetQZGameState();
	if (!GS || !IsHostPlayer())
	{
		return;
	}
	FQZLobbySettings S = GS->Lobby;
	S.BoardId = (S.BoardId + BoardDelta + QZ::NumBoards) % QZ::NumBoards;
	S.TotalPlayers = FMath::Clamp(S.TotalPlayers + PlayersDelta, 2, QZ::MaxPlayers);
	S.Rounds = FMath::Clamp(S.Rounds + RoundsDelta, 5, 30);
	S.BotLevel = FMath::Clamp(S.BotLevel + BotDelta, 0, 2);
	QZVis::PlaySfx(this, EQZSfx::Click);
	ServerSetLobby(S);
}

void AQZPlayerController::CycleCharacter()
{
	if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
	{
		GI->CharacterId = (GI->CharacterId + 1) % QZ::NumCharacters;
		QZVis::PlaySfx(this, EQZSfx::Click);
		SendProfile();
	}
}

void AQZPlayerController::LeaveToMenu()
{
	if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
	{
		GI->LeaveToMenu();
	}
}

// ---------------------------------------------------------------------------------------------
// Tick: keys + camera
// ---------------------------------------------------------------------------------------------

void AQZPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	if (!IsLocalController())
	{
		return;
	}
	HandleKeys();
	UpdateCamera(DeltaTime);
}

void AQZPlayerController::HandleKeys()
{
	const AQZGameState* GS = GetQZGameState();
	if (!GS)
	{
		return;
	}
	if (WasInputKeyJustPressed(EKeys::Escape) && Hud)
	{
		Hud->ToggleEscMenu();
	}
	if (WasInputKeyJustPressed(EKeys::M) && GS->IsMatchRunning())
	{
		ToggleMap();
	}

	static const FKey NumberKeys[10] =
	{
		EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five,
		EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero
	};
	static const FKey PadKeys[10] =
	{
		EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive,
		EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine, EKeys::NumPadZero
	};

	if (GS->Phase == EQZPhase::Deciding && IsLocalDecider())
	{
		if (WasInputKeyJustPressed(EKeys::SpaceBar) || WasInputKeyJustPressed(EKeys::Enter))
		{
			Choose(GS->Prompt.DefaultIndex);
		}
		for (int32 i = 0; i < 10; ++i)
		{
			if (WasInputKeyJustPressed(NumberKeys[i]) || WasInputKeyJustPressed(PadKeys[i]))
			{
				Choose(i);
			}
		}
	}
	else if (GS->Phase == EQZPhase::QuizQuestion)
	{
		static const FKey Letters[4] = { EKeys::A, EKeys::B, EKeys::C, EKeys::D };
		for (int32 i = 0; i < 4; ++i)
		{
			if (WasInputKeyJustPressed(NumberKeys[i]) || WasInputKeyJustPressed(PadKeys[i]) || WasInputKeyJustPressed(Letters[i]))
			{
				Answer(i);
			}
		}
		if (WasInputKeyJustPressed(EKeys::F))
		{
			UseQuizItem(EQZItem::FiftyFifty);
		}
		if (WasInputKeyJustPressed(EKeys::G))
		{
			UseQuizItem(EQZItem::GeniusSerum);
		}
	}
}

void AQZPlayerController::UpdateCamera(float DeltaTime)
{
	if (!BoardCamera)
	{
		return;
	}
	if (GetViewTarget() != BoardCamera)
	{
		SetViewTarget(BoardCamera);
	}
	const AQZGameState* GS = GetQZGameState();
	const AQZBoard* Board = GS ? GS->Board.Get() : nullptr;
	if (!GS || !Board || !Board->IsReady())
	{
		return;
	}

	const FVector Center = Board->GetCenter();
	const float R = Board->GetRadius();
	const AQZPlayerState* MyPS = GetQZPlayerState();
	AQZFigure* MyFigure = MyPS ? MyPS->Figure.Get() : nullptr;
	AQZFigure* ActiveFigure = GS->ActivePlayer ? GS->ActivePlayer->Figure.Get() : nullptr;

	FVector TLoc = CamLocation;
	FRotator TRot = CamRotation;
	float TFov = 65.f;
	float Speed = 2.f;
	bool bEgo = false;

	auto Orbit = [&](float Dist, float Height, float DegPerSec)
	{
		OrbitYaw = FRotator::NormalizeAxis(OrbitYaw + DegPerSec * DeltaTime);
		TLoc = Center + FRotator(0.f, OrbitYaw, 0.f).Vector() * Dist + FVector(0.f, 0.f, Height);
		TRot = (Center + FVector(0.f, 0.f, -R * 0.08f) - TLoc).Rotation();
	};
	auto Focus = [&](int32 Space)
	{
		FVector P = Board->GetSpaceLocation(Space);
		if (Space == Board->GetGolden())
		{
			P += FVector(0.f, 0.f, 120.f);
		}
		FVector Out = (P - Center).GetSafeNormal2D();
		if (Out.IsNearlyZero())
		{
			Out = FVector::ForwardVector;
		}
		TLoc = P + Out * 750.f + FVector(0.f, 0.f, 480.f);
		TRot = (P + FVector(0.f, 0.f, 80.f) - TLoc).Rotation();
		TFov = 60.f;
		Speed = 2.5f;
	};
	auto Chase = [&](const AQZFigure* Fig)
	{
		const FVector P = Fig->GetActorLocation();
		const FVector Fwd = Fig->GetFacing().Vector();
		TLoc = P - Fwd * 520.f + FVector(0.f, 0.f, 360.f);
		TRot = (P + Fwd * 260.f + FVector(0.f, 0.f, 40.f) - TLoc).Rotation();
		TFov = 70.f;
		Speed = 3.5f;
	};

	if (bMapView && GS->IsMatchRunning())
	{
		TLoc = Center + FVector(-R * 0.45f, 0.f, R * 1.9f + 600.f);
		TRot = FRotator(-72.f, 0.f, 0.f);
		TFov = 70.f;
		Speed = 4.f;
	}
	else
	{
		switch (GS->Phase)
		{
		case EQZPhase::Menu:
		case EQZPhase::Lobby:
			Orbit(R * 1.35f + 900.f, R * 0.55f + 500.f, 4.f);
			Speed = 1.5f;
			break;
		case EQZPhase::Intro:
			if (Board->IsValidSpace(GS->FocusSpace))
			{
				Focus(GS->FocusSpace);
			}
			else
			{
				Orbit(R * 1.1f + 700.f, R * 0.75f + 500.f, 7.f);
				Speed = 1.2f;
			}
			break;
		case EQZPhase::QuizIntro:
		case EQZPhase::QuizQuestion:
		case EQZPhase::QuizReveal:
		case EQZPhase::QuizResults:
			Orbit(R * 0.95f + 500.f, R * 0.4f + 300.f, 3.f);
			Speed = 1.f;
			break;
		case EQZPhase::GameOver:
			if (Board->IsValidSpace(GS->FocusSpace))
			{
				Focus(GS->FocusSpace);
			}
			else
			{
				Orbit(R * 1.2f, R * 0.6f, 4.f);
			}
			break;
		default:
			if (Board->IsValidSpace(GS->FocusSpace))
			{
				Focus(GS->FocusSpace);
			}
			else if (ActiveFigure)
			{
				const bool bMine = ActiveFigure == MyFigure;
				const bool bWalkView = GS->Phase == EQZPhase::Moving ||
					(GS->Phase == EQZPhase::Deciding && (GS->Prompt.Kind == EQZPromptKind::Path || GS->Prompt.Kind == EQZPromptKind::Shop || GS->Prompt.Kind == EQZPromptKind::Planet));
				if (bMine && bWalkView)
				{
					// first-person: you walk the board yourself
					bEgo = true;
					TLoc = ActiveFigure->GetEyeLocation();
					const float Pitch = GS->Prompt.Kind == EQZPromptKind::Path && GS->Phase == EQZPhase::Deciding ? -16.f : -10.f;
					TRot = ActiveFigure->GetFacing() + FRotator(Pitch, 0.f, 0.f);
					if (GS->Phase == EQZPhase::Deciding && GS->Prompt.Kind == EQZPromptKind::Planet)
					{
						TRot = (Board->GetGoldenPlanetLocation() - TLoc).Rotation();
					}
					TFov = 88.f;
					Speed = 16.f;
				}
				else
				{
					Chase(ActiveFigure);
				}
			}
			else
			{
				Orbit(R * 1.1f + 600.f, R * 0.6f + 400.f, 4.f);
			}
			break;
		}
	}

	if (!bCamInit)
	{
		bCamInit = true;
		CamLocation = TLoc;
		CamRotation = TRot;
		CamFov = TFov;
	}
	else
	{
		CamLocation = FMath::VInterpTo(CamLocation, TLoc, DeltaTime, Speed);
		CamRotation = FMath::RInterpTo(CamRotation, TRot, DeltaTime, Speed);
		CamFov = FMath::FInterpTo(CamFov, TFov, DeltaTime, 3.f);
	}
	BoardCamera->SetActorLocationAndRotation(CamLocation, CamRotation);
	BoardCamera->GetCameraComponent()->SetFieldOfView(CamFov);

	// hide our own figure while we look through its eyes
	const bool bHide = bEgo && MyFigure && FVector::Dist(CamLocation, MyFigure->GetEyeLocation()) < 160.f;
	if (HiddenFigure.IsValid() && (!bHide || HiddenFigure.Get() != MyFigure))
	{
		HiddenFigure->SetEgoHidden(false);
		HiddenFigure.Reset();
	}
	if (bHide && MyFigure)
	{
		MyFigure->SetEgoHidden(true);
		HiddenFigure = MyFigure;
	}
}

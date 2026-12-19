#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "QZBotController.generated.h"

/** A computer player. It only exists to own a player state; the game mode makes its decisions. */
UCLASS()
class QUIZMOS_API AQZBotController : public AAIController
{
	GENERATED_BODY()

public:
	AQZBotController()
	{
		bWantsPlayerState = true;
	}
};

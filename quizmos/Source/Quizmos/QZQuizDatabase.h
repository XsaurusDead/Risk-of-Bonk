#pragma once

#include "CoreMinimal.h"

struct FQZQuestionData
{
	FString Text;
	TArray<FString> Answers; // Answers[0] is the correct one (shuffled when asked)
	int32 Difficulty = 2;    // 1 easy .. 3 hard
	FString Fact;            // optional fun fact shown after the reveal
};

struct FQZCategoryData
{
	FString Id;
	FString Name;
	FString Tagline;
	FLinearColor Color = FLinearColor::White;
	TArray<FQZQuestionData> Questions;
};

/**
 * Loads the quiz categories from Content/Quizmos/Data/Questions/*.json
 * (one file per category, see README). Only the server needs it.
 */
class FQZQuizDatabase
{
public:
	static FQZQuizDatabase& Get();

	const TArray<FQZCategoryData>& GetCategories();
	void Reload();

private:
	void Load();
	void AddFallback();

	bool bLoaded = false;
	TArray<FQZCategoryData> Categories;
};

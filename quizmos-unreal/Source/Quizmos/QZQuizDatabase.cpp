#include "QZQuizDatabase.h"

#include "Quizmos.h"
#include "Dom/JsonObject.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

FQZQuizDatabase& FQZQuizDatabase::Get()
{
	static FQZQuizDatabase Instance;
	return Instance;
}

const TArray<FQZCategoryData>& FQZQuizDatabase::GetCategories()
{
	if (!bLoaded)
	{
		Load();
	}
	return Categories;
}

void FQZQuizDatabase::Reload()
{
	bLoaded = false;
	Categories.Reset();
	Load();
}

void FQZQuizDatabase::Load()
{
	bLoaded = true;
	Categories.Reset();

	const FString Dir = FPaths::ProjectContentDir() / TEXT("Quizmos/Data/Questions");
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Dir / TEXT("*.json")), true, false);
	Files.Sort();

	for (const FString& File : Files)
	{
		FString Json;
		if (!FFileHelper::LoadFileToString(Json, *(Dir / File)))
		{
			UE_LOG(LogQuizmos, Warning, TEXT("Quiz: could not read %s"), *File);
			continue;
		}

		TSharedPtr<FJsonObject> Root;
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Json);
		if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
		{
			UE_LOG(LogQuizmos, Warning, TEXT("Quiz: %s is not valid JSON"), *File);
			continue;
		}

		FQZCategoryData Category;
		Root->TryGetStringField(TEXT("id"), Category.Id);
		Root->TryGetStringField(TEXT("name"), Category.Name);
		Root->TryGetStringField(TEXT("tagline"), Category.Tagline);
		FString Hex;
		if (Root->TryGetStringField(TEXT("color"), Hex))
		{
			Category.Color = FLinearColor(FColor::FromHex(Hex));
		}
		if (Category.Name.IsEmpty())
		{
			Category.Name = FPaths::GetBaseFilename(File);
		}

		const TArray<TSharedPtr<FJsonValue>>* Questions = nullptr;
		if (Root->TryGetArrayField(TEXT("questions"), Questions) && Questions)
		{
			for (const TSharedPtr<FJsonValue>& Value : *Questions)
			{
				const TSharedPtr<FJsonObject>* Obj = nullptr;
				if (!Value.IsValid() || !Value->TryGetObject(Obj) || !Obj || !Obj->IsValid())
				{
					continue;
				}
				FQZQuestionData Q;
				(*Obj)->TryGetStringField(TEXT("q"), Q.Text);
				(*Obj)->TryGetStringField(TEXT("f"), Q.Fact);
				int32 Difficulty = 2;
				if ((*Obj)->TryGetNumberField(TEXT("d"), Difficulty))
				{
					Q.Difficulty = FMath::Clamp(Difficulty, 1, 3);
				}
				const TArray<TSharedPtr<FJsonValue>>* Answers = nullptr;
				if ((*Obj)->TryGetArrayField(TEXT("a"), Answers) && Answers)
				{
					for (const TSharedPtr<FJsonValue>& A : *Answers)
					{
						if (A.IsValid())
						{
							Q.Answers.Add(A->AsString());
						}
					}
				}
				if (!Q.Text.IsEmpty() && Q.Answers.Num() == 4)
				{
					Category.Questions.Add(MoveTemp(Q));
				}
				else
				{
					UE_LOG(LogQuizmos, Warning, TEXT("Quiz: skipped a question in %s (needs text + exactly 4 answers)"), *File);
				}
			}
		}

		if (Category.Questions.Num() > 0)
		{
			UE_LOG(LogQuizmos, Log, TEXT("Quiz: %s - %d questions"), *Category.Name, Category.Questions.Num());
			Categories.Add(MoveTemp(Category));
		}
	}

	if (Categories.Num() == 0)
	{
		UE_LOG(LogQuizmos, Warning, TEXT("Quiz: no question files found in %s - using the built-in fallback"), *Dir);
		AddFallback();
	}
}

void FQZQuizDatabase::AddFallback()
{
	FQZCategoryData C;
	C.Id = TEXT("fallback");
	C.Name = TEXT("Notfall-Quiz");
	C.Tagline = TEXT("Die Fragendateien fehlen - hier ein paar Klassiker");
	C.Color = FLinearColor(0.3f, 0.5f, 1.f);

	auto Add = [&C](const TCHAR* Q, const TCHAR* A, const TCHAR* B, const TCHAR* Cc, const TCHAR* D)
	{
		FQZQuestionData Data;
		Data.Text = Q;
		Data.Answers = { A, B, Cc, D };
		C.Questions.Add(Data);
	};
	Add(TEXT("Welcher Planet ist der Sonne am n\u00E4chsten?"), TEXT("Merkur"), TEXT("Venus"), TEXT("Mars"), TEXT("Erde"));
	Add(TEXT("Welcher Planet ist der gr\u00F6\u00DFte im Sonnensystem?"), TEXT("Jupiter"), TEXT("Saturn"), TEXT("Neptun"), TEXT("Uranus"));
	Add(TEXT("Wie hei\u00DFt unsere Galaxie?"), TEXT("Milchstra\u00DFe"), TEXT("Andromeda"), TEXT("Sombrero"), TEXT("Triangulum"));
	Add(TEXT("Was ist 7 x 8?"), TEXT("56"), TEXT("54"), TEXT("63"), TEXT("48"));
	Add(TEXT("Wie viele Beine hat eine Spinne?"), TEXT("8"), TEXT("6"), TEXT("10"), TEXT("12"));
	Add(TEXT("In welchem Jahr fiel die Berliner Mauer?"), TEXT("1989"), TEXT("1990"), TEXT("1987"), TEXT("1991"));
	Add(TEXT("Welches chemische Symbol hat Gold?"), TEXT("Au"), TEXT("Go"), TEXT("Gd"), TEXT("Ag"));
	Categories.Add(C);
}

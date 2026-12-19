#include "QZVisuals.h"

#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"

namespace
{
	UMaterialInterface* LoadMaterial(const TCHAR* Path)
	{
		return LoadObject<UMaterialInterface>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	UMaterialInterface* FallbackMaterial()
	{
		static TWeakObjectPtr<UMaterialInterface> Cached;
		if (!Cached.IsValid())
		{
			Cached = LoadMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
		}
		return Cached.Get();
	}

	UMaterialInterface* CachedBase(TWeakObjectPtr<UMaterialInterface>& Cache, bool& bTried, const TCHAR* Path)
	{
		if (!Cache.IsValid() && !bTried)
		{
			bTried = true;
			Cache = LoadMaterial(Path);
		}
		return Cache.IsValid() ? Cache.Get() : FallbackMaterial();
	}

	FName ColorKey(const TCHAR* Prefix, const FLinearColor& A, float X, float Y, const FLinearColor& B)
	{
		return FName(*FString::Printf(TEXT("%s_%.3f_%.3f_%.3f_%.3f_%.2f_%.2f_%.3f_%.3f_%.3f"),
			Prefix, A.R, A.G, A.B, A.A, X, Y, B.R, B.G, B.B));
	}
}

UMaterialInterface* FQZMatCache::Lit(UObject* Outer, const FLinearColor& Color, float Roughness, float Metallic, const FLinearColor& Emissive)
{
	const FName Key = ColorKey(TEXT("L"), Color, Roughness, Metallic, Emissive);
	if (TObjectPtr<UMaterialInstanceDynamic>* Found = Map.Find(Key))
	{
		return *Found;
	}
	UMaterialInterface* Base = QZVis::BaseLit();
	if (!Base)
	{
		return nullptr;
	}
	UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, Outer);
	MID->SetVectorParameterValue(TEXT("Color"), Color);
	MID->SetScalarParameterValue(TEXT("Roughness"), Roughness);
	MID->SetScalarParameterValue(TEXT("Metallic"), Metallic);
	MID->SetVectorParameterValue(TEXT("Emissive"), Emissive);
	Map.Add(Key, MID);
	return MID;
}

UMaterialInterface* FQZMatCache::Glow(UObject* Outer, const FLinearColor& Color, float Intensity)
{
	const FName Key = ColorKey(TEXT("G"), Color, Intensity, 0.f, FLinearColor::Black);
	if (TObjectPtr<UMaterialInstanceDynamic>* Found = Map.Find(Key))
	{
		return *Found;
	}
	UMaterialInterface* Base = QZVis::BaseGlow();
	if (!Base)
	{
		return nullptr;
	}
	UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, Outer);
	MID->SetVectorParameterValue(TEXT("Color"), Color);
	MID->SetScalarParameterValue(TEXT("Intensity"), Intensity);
	// Fallback material (BasicShapeMaterial) has no emissive, so at least keep the color.
	MID->SetVectorParameterValue(TEXT("Emissive"), Color * Intensity);
	Map.Add(Key, MID);
	return MID;
}

UMaterialInterface* FQZMatCache::Glass(UObject* Outer, const FLinearColor& Color, float Opacity)
{
	const FName Key = ColorKey(TEXT("T"), Color, Opacity, 0.f, FLinearColor::Black);
	if (TObjectPtr<UMaterialInstanceDynamic>* Found = Map.Find(Key))
	{
		return *Found;
	}
	UMaterialInterface* Base = QZVis::BaseGlass();
	if (!Base)
	{
		return nullptr;
	}
	UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(Base, Outer);
	MID->SetVectorParameterValue(TEXT("Color"), Color);
	MID->SetScalarParameterValue(TEXT("Opacity"), Opacity);
	Map.Add(Key, MID);
	return MID;
}

namespace QZVis
{
	UStaticMesh* Mesh(const TCHAR* Shape)
	{
		static TMap<FString, TWeakObjectPtr<UStaticMesh>> Cache;
		const FString Key(Shape);
		if (TWeakObjectPtr<UStaticMesh>* Found = Cache.Find(Key))
		{
			if (Found->IsValid())
			{
				return Found->Get();
			}
		}
		const FString Path = FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Shape, Shape);
		UStaticMesh* Loaded = LoadObject<UStaticMesh>(nullptr, *Path);
		Cache.Add(Key, Loaded);
		return Loaded;
	}

	UMaterialInterface* BaseLit()
	{
		static TWeakObjectPtr<UMaterialInterface> Cache;
		static bool bTried = false;
		return CachedBase(Cache, bTried, TEXT("/Game/Quizmos/Materials/M_QZ_Lit.M_QZ_Lit"));
	}

	UMaterialInterface* BaseGlow()
	{
		static TWeakObjectPtr<UMaterialInterface> Cache;
		static bool bTried = false;
		return CachedBase(Cache, bTried, TEXT("/Game/Quizmos/Materials/M_QZ_Glow.M_QZ_Glow"));
	}

	UMaterialInterface* BaseGlass()
	{
		static TWeakObjectPtr<UMaterialInterface> Cache;
		static bool bTried = false;
		return CachedBase(Cache, bTried, TEXT("/Game/Quizmos/Materials/M_QZ_Glass.M_QZ_Glass"));
	}

	UStaticMeshComponent* AddMesh(AActor* Owner, USceneComponent* Parent, const TCHAR* Shape, const FVector& Location,
		const FVector& Scale, UMaterialInterface* Material, const FRotator& Rotation, bool bCastShadow)
	{
		UStaticMeshComponent* Comp = NewObject<UStaticMeshComponent>(Owner);
		Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetStaticMesh(Mesh(Shape));
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetGenerateOverlapEvents(false);
		Comp->SetCastShadow(bCastShadow);
		Comp->SetupAttachment(Parent ? Parent : Owner->GetRootComponent());
		Comp->SetRelativeLocationAndRotation(Location, Rotation);
		Comp->SetRelativeScale3D(Scale);
		if (Material)
		{
			Comp->SetMaterial(0, Material);
		}
		Comp->RegisterComponent();
		Owner->AddInstanceComponent(Comp);
		return Comp;
	}

	UTextRenderComponent* AddText(AActor* Owner, USceneComponent* Parent, const FString& Text, const FVector& Location,
		const FRotator& Rotation, float WorldSize, const FColor& Color)
	{
		UTextRenderComponent* Comp = NewObject<UTextRenderComponent>(Owner);
		Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetupAttachment(Parent ? Parent : Owner->GetRootComponent());
		Comp->SetRelativeLocationAndRotation(Location, Rotation);
		Comp->SetText(FText::FromString(Text));
		Comp->SetWorldSize(WorldSize);
		Comp->SetTextRenderColor(Color);
		Comp->SetHorizontalAlignment(EHTA_Center);
		Comp->SetVerticalAlignment(EVRTA_TextCenter);
		Comp->SetCastShadow(false);
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->RegisterComponent();
		Owner->AddInstanceComponent(Comp);
		return Comp;
	}

	UPointLightComponent* AddLight(AActor* Owner, USceneComponent* Parent, const FVector& Location, const FLinearColor& Color,
		float Intensity, float Radius)
	{
		UPointLightComponent* Comp = NewObject<UPointLightComponent>(Owner);
		Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetupAttachment(Parent ? Parent : Owner->GetRootComponent());
		Comp->SetRelativeLocation(Location);
		Comp->SetIntensityUnits(ELightUnits::Candelas);
		Comp->SetIntensity(Intensity);
		Comp->SetLightColor(Color);
		Comp->SetAttenuationRadius(Radius);
		Comp->SetCastShadows(false);
		Comp->RegisterComponent();
		Owner->AddInstanceComponent(Comp);
		return Comp;
	}

	USceneComponent* AddScene(AActor* Owner, USceneComponent* Parent, const FVector& Location, const FRotator& Rotation)
	{
		USceneComponent* Comp = NewObject<USceneComponent>(Owner);
		Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetupAttachment(Parent ? Parent : Owner->GetRootComponent());
		Comp->SetRelativeLocationAndRotation(Location, Rotation);
		Comp->RegisterComponent();
		Owner->AddInstanceComponent(Comp);
		return Comp;
	}

	FRotator RotationFromZ(const FVector& Direction)
	{
		return FRotationMatrix::MakeFromZ(Direction.GetSafeNormal()).Rotator();
	}

	USoundBase* Sound(const TCHAR* AssetName)
	{
		static TMap<FName, TWeakObjectPtr<USoundBase>> Cache;
		static TSet<FName> Missing;
		const FName Key(AssetName);
		if (Missing.Contains(Key))
		{
			return nullptr;
		}
		if (TWeakObjectPtr<USoundBase>* Found = Cache.Find(Key))
		{
			if (Found->IsValid())
			{
				return Found->Get();
			}
		}
		const FString Path = FString::Printf(TEXT("/Game/Quizmos/Audio/%s.%s"), AssetName, AssetName);
		USoundBase* Loaded = LoadObject<USoundBase>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Loaded)
		{
			Missing.Add(Key);
			return nullptr;
		}
		Cache.Add(Key, Loaded);
		return Loaded;
	}

	void PlaySfx(const UObject* WorldContext, EQZSfx Sfx, float Volume)
	{
		static const TCHAR* Names[] =
		{
			TEXT("SFX_Click"), TEXT("SFX_Dice"), TEXT("SFX_Step"), TEXT("SFX_Coin"), TEXT("SFX_CoinLoss"),
			TEXT("SFX_Correct"), TEXT("SFX_Wrong"), TEXT("SFX_Fanfare"), TEXT("SFX_Whoosh"), TEXT("SFX_Item"),
			TEXT("SFX_Tick"), TEXT("SFX_Event"), TEXT("SFX_Bad")
		};
		const int32 Index = static_cast<int32>(Sfx);
		if (!WorldContext || Index < 0 || Index >= static_cast<int32>(UE_ARRAY_COUNT(Names)))
		{
			return;
		}
		const UWorld* World = WorldContext->GetWorld();
		if (!World || World->GetNetMode() == NM_DedicatedServer)
		{
			return;
		}
		if (USoundBase* S = Sound(Names[Index]))
		{
			UGameplayStatics::PlaySound2D(WorldContext, S, Volume);
		}
	}
}

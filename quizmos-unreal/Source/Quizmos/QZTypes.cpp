#include "QZTypes.h"

namespace
{
	struct FQZItemInfo
	{
		const TCHAR* Name;
		const TCHAR* Desc;
		int32 Price;
		int32 Weight;   // how often it drops from crates / shows up in shops
		FLinearColor Color;
	};

	// Order must match EQZItem.
	const FQZItemInfo GItems[] =
	{
		{ TEXT("-"),                   TEXT(""),                                                                   0,  0, FLinearColor::Gray },
		{ TEXT("Doppel-Rakete"),       TEXT("Wirf diesen Zug zwei W\u00FCrfel."),                                      5, 14, FLinearColor(1.0f, 0.45f, 0.15f) },
		{ TEXT("Hyperantrieb"),        TEXT("Wirf diesen Zug drei W\u00FCrfel!"),                                     10,  6, FLinearColor(1.0f, 0.25f, 0.1f) },
		{ TEXT("Navi-W\u00FCrfel"),        TEXT("Bestimme deine Augenzahl selbst (1 bis 10)."),                        8,  8, FLinearColor(0.3f, 0.85f, 1.0f) },
		{ TEXT("Traktorstrahl"),       TEXT("Saugt einem Mitspieler bis zu 10 M\u00FCnzen ab."),                       8,  9, FLinearColor(0.4f, 1.0f, 0.5f) },
		{ TEXT("Gravitations-Kralle"), TEXT("Klaut einem Mitspieler einen goldenen Planeten!"),                   30,  1, FLinearColor(1.0f, 0.8f, 0.1f) },
		{ TEXT("Warp-Tausch"),         TEXT("Tausche deinen Platz mit einem Mitspieler."),                         6,  8, FLinearColor(0.65f, 0.35f, 1.0f) },
		{ TEXT("Plasma-Schild"),       TEXT("Passiv: blockt den n\u00E4chsten Diebstahl oder Schaden."),               7,  8, FLinearColor(0.2f, 0.7f, 1.0f) },
		{ TEXT("50:50-Chip"),          TEXT("Im Quiz: entfernt zwei falsche Antworten."),                          4, 12, FLinearColor(0.95f, 0.9f, 0.3f) },
		{ TEXT("Genie-Serum"),         TEXT("Im Quiz: doppelte Punkte f\u00FCr den Rest des Quiz."),                   6,  9, FLinearColor(0.85f, 0.3f, 1.0f) },
		{ TEXT("Meteor-Falle"),        TEXT("Falle auf dein Feld legen: wer dort landet, zahlt dir 10 M\u00FCnzen."),  5, 10, FLinearColor(1.0f, 0.2f, 0.2f) },
		{ TEXT("Sternen-Kompass"),     TEXT("Teleportiert dich direkt vor den goldenen Planeten."),               18,  3, FLinearColor(1.0f, 0.9f, 0.45f) },
	};

	const FQZItemInfo& Info(EQZItem Item)
	{
		const int32 Index = FMath::Clamp(static_cast<int32>(Item), 0, static_cast<int32>(UE_ARRAY_COUNT(GItems)) - 1);
		return GItems[Index];
	}
}

namespace QZ
{
	FString ItemName(EQZItem Item) { return Info(Item).Name; }
	FString ItemDesc(EQZItem Item) { return Info(Item).Desc; }
	int32 ItemPrice(EQZItem Item) { return Info(Item).Price; }
	int32 ItemWeight(EQZItem Item) { return Info(Item).Weight; }
	FLinearColor ItemColor(EQZItem Item) { return Info(Item).Color; }

	bool ItemNeedsTarget(EQZItem Item)
	{
		return Item == EQZItem::TractorBeam || Item == EQZItem::GravityClaw || Item == EQZItem::WarpSwap;
	}

	bool ItemIsQuizItem(EQZItem Item)
	{
		return Item == EQZItem::FiftyFifty || Item == EQZItem::GeniusSerum;
	}

	bool ItemIsPassive(EQZItem Item)
	{
		return Item == EQZItem::PlasmaShield;
	}

	bool ItemUsableOnBoard(EQZItem Item)
	{
		return Item != EQZItem::None && Item != EQZItem::MAX && !ItemIsQuizItem(Item) && !ItemIsPassive(Item);
	}

	FString SpaceName(EQZSpace Space)
	{
		switch (Space)
		{
		case EQZSpace::Blue:      return TEXT("Sternenstaub-Feld");
		case EQZSpace::Red:       return TEXT("Meteor-Feld");
		case EQZSpace::Event:     return TEXT("Ereignisfeld");
		case EQZSpace::Item:      return TEXT("Frachtkiste");
		case EQZSpace::Lucky:     return TEXT("Kometen-Feld");
		case EQZSpace::BlackHole: return TEXT("Schwarzes Loch");
		case EQZSpace::Duel:      return TEXT("Quiz-Duell");
		case EQZSpace::Shop:      return TEXT("Raumstation");
		case EQZSpace::Wormhole:  return TEXT("Wurmloch");
		case EQZSpace::Start:     return TEXT("Startrampe");
		}
		return TEXT("Feld");
	}

	FString SpaceSymbol(EQZSpace Space)
	{
		switch (Space)
		{
		case EQZSpace::Blue:      return TEXT("+3");
		case EQZSpace::Red:       return TEXT("-3");
		case EQZSpace::Event:     return TEXT("?");
		case EQZSpace::Item:      return TEXT("");
		case EQZSpace::Lucky:     return TEXT("");
		case EQZSpace::BlackHole: return TEXT("");
		case EQZSpace::Duel:      return TEXT("VS");
		case EQZSpace::Shop:      return TEXT("SHOP");
		case EQZSpace::Wormhole:  return TEXT("");
		case EQZSpace::Start:     return TEXT("START");
		}
		return TEXT("");
	}

	FLinearColor SpaceColor(EQZSpace Space)
	{
		switch (Space)
		{
		case EQZSpace::Blue:      return FLinearColor(0.10f, 0.38f, 1.00f);
		case EQZSpace::Red:       return FLinearColor(1.00f, 0.12f, 0.10f);
		case EQZSpace::Event:     return FLinearColor(0.15f, 0.90f, 0.35f);
		case EQZSpace::Item:      return FLinearColor(1.00f, 0.55f, 0.08f);
		case EQZSpace::Lucky:     return FLinearColor(1.00f, 0.82f, 0.15f);
		case EQZSpace::BlackHole: return FLinearColor(0.32f, 0.04f, 0.50f);
		case EQZSpace::Duel:      return FLinearColor(0.95f, 0.25f, 0.85f);
		case EQZSpace::Shop:      return FLinearColor(0.20f, 0.90f, 0.95f);
		case EQZSpace::Wormhole:  return FLinearColor(0.50f, 0.25f, 1.00f);
		case EQZSpace::Start:     return FLinearColor(0.90f, 0.90f, 0.95f);
		}
		return FLinearColor::White;
	}

	bool SpaceCounts(EQZSpace Space)
	{
		return Space != EQZSpace::Shop;
	}

	FLinearColor SlotColor(int32 Slot)
	{
		switch (((Slot % 4) + 4) % 4)
		{
		case 0: return FLinearColor(1.00f, 0.42f, 0.08f);  // orange
		case 1: return FLinearColor(0.08f, 0.70f, 1.00f);  // cyan
		case 2: return FLinearColor(1.00f, 0.18f, 0.65f);  // pink
		default: return FLinearColor(0.45f, 1.00f, 0.15f); // lime
		}
	}

	FString SlotColorName(int32 Slot)
	{
		switch (((Slot % 4) + 4) % 4)
		{
		case 0: return TEXT("Orange");
		case 1: return TEXT("Cyan");
		case 2: return TEXT("Pink");
		default: return TEXT("Limette");
		}
	}

	FString CharacterName(int32 Id)
	{
		switch (((Id % NumCharacters) + NumCharacters) % NumCharacters)
		{
		case 0: return TEXT("Astronautin");
		case 1: return TEXT("Alien");
		case 2: return TEXT("Roboter");
		default: return TEXT("Sternenqualle");
		}
	}

	FString CharacterDesc(int32 Id)
	{
		switch (((Id % NumCharacters) + NumCharacters) % NumCharacters)
		{
		case 0: return TEXT("Mutige Raumfahrerin mit Goldvisier");
		case 1: return TEXT("Drei\u00E4ugiger Besucher vom Planeten Zorg");
		case 2: return TEXT("Rollender Wissensspeicher");
		default: return TEXT("Schwebt leuchtend durchs All");
		}
	}

	FString BotLevelName(int32 Level)
	{
		switch (Level)
		{
		case 0: return TEXT("Leicht");
		case 2: return TEXT("Schwer");
		default: return TEXT("Normal");
		}
	}

	float BotSkill(int32 Level)
	{
		switch (Level)
		{
		case 0: return 0.45f;
		case 2: return 0.80f;
		default: return 0.62f;
		}
	}
}

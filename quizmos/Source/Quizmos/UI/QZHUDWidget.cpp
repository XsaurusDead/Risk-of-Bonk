#include "UI/QZHUDWidget.h"

#include "QZBoard.h"
#include "QZGameInstance.h"
#include "QZGameState.h"
#include "QZPlayerController.h"
#include "QZPlayerState.h"
#include "QZVisuals.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/ButtonSlot.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/EditableTextBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/ProgressBar.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/UniformGridPanel.h"
#include "Components/UniformGridSlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Framework/Application/SlateApplication.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor White(1.f, 1.f, 1.f, 1.f);
	const FLinearColor Soft(0.82f, 0.86f, 0.95f, 1.f);
	const FLinearColor Dim(0.6f, 0.65f, 0.75f, 1.f);
	const FLinearColor Gold(1.f, 0.78f, 0.22f, 1.f);
	const FLinearColor PanelBg(0.02f, 0.03f, 0.08f, 0.82f);
	const FLinearColor ButtonBlue(0.13f, 0.25f, 0.62f, 1.f);
	const FLinearColor ButtonGray(0.2f, 0.22f, 0.3f, 1.f);
	const FLinearColor ButtonOrange(0.95f, 0.45f, 0.08f, 1.f);
	const FLinearColor ButtonGreen(0.12f, 0.6f, 0.25f, 1.f);
	const FLinearColor ButtonRed(0.72f, 0.14f, 0.14f, 1.f);

	FSlateBrush RoundBrush(float Radius)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(FLinearColor::White);
		B.OutlineSettings.CornerRadii = FVector4(Radius, Radius, Radius, Radius);
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		return B;
	}

	UTextBlock* MakeText(UWidgetTree* T, const FString& S, int32 Size, const FLinearColor& Color, bool bBold = false,
		bool bWrap = false, ETextJustify::Type Justify = ETextJustify::Left)
	{
		UTextBlock* W = T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass());
		W->SetText(FText::FromString(S));
		W->SetFont(FCoreStyle::GetDefaultFontStyle(bBold ? FName(TEXT("Bold")) : FName(TEXT("Regular")), Size));
		W->SetColorAndOpacity(FSlateColor(Color));
		W->SetShadowOffset(FVector2D(1.5f, 1.5f));
		W->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.65f));
		W->SetAutoWrapText(bWrap);
		W->SetJustification(Justify);
		return W;
	}

	void SetT(UTextBlock* T, const FString& S)
	{
		if (T && !T->GetText().ToString().Equals(S, ESearchCase::CaseSensitive))
		{
			T->SetText(FText::FromString(S));
		}
	}

	void SetC(UTextBlock* T, const FLinearColor& C)
	{
		if (T)
		{
			T->SetColorAndOpacity(FSlateColor(C));
		}
	}

	void Show(UWidget* W, bool bVisible, bool bHitTest = true)
	{
		if (!W)
		{
			return;
		}
		// buttons must stay hit-testable themselves, panels only let their children be clicked
		const ESlateVisibility Interactive = W->IsA<UButton>() ? ESlateVisibility::Visible : ESlateVisibility::SelfHitTestInvisible;
		const ESlateVisibility V = bVisible ? (bHitTest ? Interactive : ESlateVisibility::HitTestInvisible) : ESlateVisibility::Collapsed;
		if (W->GetVisibility() != V)
		{
			W->SetVisibility(V);
		}
	}

	UBorder* MakeBox(UWidgetTree* T, const FLinearColor& Bg, const FMargin& Pad, float Radius = 14.f)
	{
		UBorder* B = T->ConstructWidget<UBorder>(UBorder::StaticClass());
		B->SetBrush(RoundBrush(Radius));
		B->SetBrushColor(Bg);
		B->SetPadding(Pad);
		return B;
	}

	UVerticalBoxSlot* AddV(UVerticalBox* Box, UWidget* W, const FMargin& Pad = FMargin(0.f), EHorizontalAlignment H = HAlign_Fill)
	{
		UVerticalBoxSlot* S = Box->AddChildToVerticalBox(W);
		S->SetPadding(Pad);
		S->SetHorizontalAlignment(H);
		return S;
	}

	UHorizontalBoxSlot* AddH(UHorizontalBox* Box, UWidget* W, const FMargin& Pad = FMargin(0.f), bool bFill = false, EVerticalAlignment V = VAlign_Center)
	{
		UHorizontalBoxSlot* S = Box->AddChildToHorizontalBox(W);
		S->SetPadding(Pad);
		S->SetVerticalAlignment(V);
		if (bFill)
		{
			S->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		}
		return S;
	}

	UCanvasPanelSlot* AddC(UCanvasPanel* C, UWidget* W, const FAnchors& Anchors, const FVector2D& Alignment, const FVector2D& Position)
	{
		UCanvasPanelSlot* S = C->AddChildToCanvas(W);
		S->SetAnchors(Anchors);
		S->SetAlignment(Alignment);
		S->SetPosition(Position);
		S->SetAutoSize(true);
		return S;
	}

	USizeBox* Sized(UWidgetTree* T, UWidget* Child, float Width, float Height = 0.f, bool bMin = false)
	{
		USizeBox* S = T->ConstructWidget<USizeBox>(USizeBox::StaticClass());
		if (Width > 0.f)
		{
			if (bMin)
			{
				S->SetMinDesiredWidth(Width);
			}
			else
			{
				S->SetWidthOverride(Width);
			}
		}
		if (Height > 0.f)
		{
			if (bMin)
			{
				S->SetMinDesiredHeight(Height);
			}
			else
			{
				S->SetHeightOverride(Height);
			}
		}
		S->AddChild(Child);
		return S;
	}

	UQZButton* MakeButton(UWidgetTree* T, const FString& Label, int32 Size, const FLinearColor& Bg, TFunction<void()> OnClick, const FString& Detail = FString())
	{
		UQZButton* B = T->ConstructWidget<UQZButton>(UQZButton::StaticClass());
		UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		UTextBlock* L = MakeText(T, Label, Size, White, true, false, ETextJustify::Center);
		UTextBlock* D = MakeText(T, Detail, FMath::Max(11, Size - 6), FLinearColor(1.f, 1.f, 1.f, 0.82f), false, true, ETextJustify::Center);
		AddV(V, L, FMargin(0.f), HAlign_Center);
		AddV(V, D, FMargin(0.f, 2.f, 0.f, 0.f), HAlign_Center);
		D->SetVisibility(Detail.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
		if (UButtonSlot* S = Cast<UButtonSlot>(B->AddChild(V)))
		{
			S->SetPadding(FMargin(14.f, 8.f));
			S->SetHorizontalAlignment(HAlign_Center);
			S->SetVerticalAlignment(VAlign_Center);
		}
		B->Setup(L, D, Bg, MoveTemp(OnClick));
		return B;
	}

	UWidget* CoinIcon(UWidgetTree* T)
	{
		UBorder* C = MakeBox(T, FLinearColor(1.f, 0.82f, 0.2f), FMargin(0.f), 7.f);
		return Sized(T, C, 14.f, 14.f);
	}

	UWidget* PlanetIcon(UWidgetTree* T)
	{
		UBorder* Outer = MakeBox(T, FLinearColor(1.f, 0.6f, 0.05f), FMargin(3.f), 9.f);
		Outer->SetContent(MakeBox(T, FLinearColor(1.f, 0.9f, 0.45f), FMargin(0.f), 6.f));
		return Sized(T, Outer, 18.f, 18.f);
	}

	FString PhaseHint(EQZPhase Phase)
	{
		switch (Phase)
		{
		case EQZPhase::Lobby:
			return TEXT("Esc: Men\u00FC");
		case EQZPhase::QuizQuestion:
		case EQZPhase::QuizIntro:
		case EQZPhase::QuizReveal:
		case EQZPhase::QuizResults:
			return TEXT("1\u20134 / A\u2013D: Antwort   \u00B7   F: 50:50-Chip   \u00B7   G: Genie-Serum   \u00B7   Esc: Men\u00FC");
		default:
			return TEXT("Leertaste: Standardwahl   \u00B7   1\u20139: Auswahl   \u00B7   M: Karte   \u00B7   Esc: Men\u00FC");
		}
	}
}

// =============================================================================================
// UQZButton
// =============================================================================================

void UQZButton::Setup(UTextBlock* InLabel, UTextBlock* InDetail, const FLinearColor& Color, TFunction<void()> InOnClick)
{
	Label = InLabel;
	Detail = InDetail;
	OnClick = MoveTemp(InOnClick);
	OnClicked.AddUniqueDynamic(this, &UQZButton::HandleClicked);
	CurrentColor = FLinearColor::Transparent;
	SetColor(Color);
}

void UQZButton::SetColor(const FLinearColor& Color)
{
	if (Color.Equals(CurrentColor))
	{
		return;
	}
	CurrentColor = Color;
	FSlateBrush Normal = RoundBrush(12.f);
	Normal.TintColor = FSlateColor(Color);
	FSlateBrush Hovered = Normal;
	Hovered.TintColor = FSlateColor(FLinearColor(FMath::Min(Color.R * 1.3f + 0.07f, 1.f), FMath::Min(Color.G * 1.3f + 0.07f, 1.f),
		FMath::Min(Color.B * 1.3f + 0.07f, 1.f), Color.A));
	FSlateBrush Pressed = Normal;
	Pressed.TintColor = FSlateColor(FLinearColor(Color.R * 0.7f, Color.G * 0.7f, Color.B * 0.7f, Color.A));
	FSlateBrush Disabled = Normal;
	Disabled.TintColor = FSlateColor(FLinearColor(Color.R * 0.35f + 0.05f, Color.G * 0.35f + 0.05f, Color.B * 0.35f + 0.07f, 0.8f));

	FButtonStyle Style;
	Style.SetNormal(Normal);
	Style.SetHovered(Hovered);
	Style.SetPressed(Pressed);
	Style.SetDisabled(Disabled);
	Style.SetNormalPadding(FMargin(4.f));
	Style.SetPressedPadding(FMargin(4.f, 5.f, 4.f, 3.f));
	SetStyle(Style);
}

void UQZButton::SetLabel(const FString& Text)
{
	SetT(Label, Text);
}

void UQZButton::SetDetail(const FString& Text)
{
	if (Detail)
	{
		SetT(Detail, Text);
		Detail->SetVisibility(Text.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
}

void UQZButton::HandleClicked()
{
	if (FSlateApplication::IsInitialized())
	{
		FSlateApplication::Get().SetAllUserFocusToGameViewport();
	}
	if (OnClick)
	{
		OnClick();
	}
}

// =============================================================================================
// Building
// =============================================================================================

AQZPlayerController* UQZHUDWidget::PC() const
{
	return Cast<AQZPlayerController>(GetOwningPlayer());
}

AQZPlayerState* UQZHUDWidget::MyPS() const
{
	return PC() ? PC()->GetQZPlayerState() : nullptr;
}

void UQZHUDWidget::NativeOnInitialized()
{
	Super::NativeOnInitialized();
	Build();
}

void UQZHUDWidget::Build()
{
	Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("Root"));
	WidgetTree->RootWidget = Root;

	BuildQuiz();       // full-screen overlay first, so cards and banners draw above it
	BuildTopBar();
	BuildPrompt();
	BuildLobby();
	BuildGameOver();
	BuildMenu();
	BuildEscMenu();
}

void UQZHUDWidget::BuildMenu()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Box = MakeBox(T, PanelBg, FMargin(36.f, 28.f), 22.f);
	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Box->SetContent(V);

	AddV(V, MakeText(T, TEXT("QUIZMOS"), 84, Gold, true, false, ETextJustify::Center), FMargin(0.f), HAlign_Center);
	AddV(V, MakeText(T, TEXT("Die galaktische Quiz-Party"), 22, Soft, false, false, ETextJustify::Center), FMargin(0.f, 0.f, 0.f, 22.f), HAlign_Center);

	// profile
	UHorizontalBox* NameRow = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AddH(NameRow, MakeText(T, TEXT("Dein Name"), 18, Soft), FMargin(0.f, 0.f, 12.f, 0.f));
	NameBox = T->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	NameBox->SetHintText(FText::FromString(TEXT("Name eingeben")));
	if (const UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
	{
		NameBox->SetText(FText::FromString(GI->PlayerName));
	}
	AddH(NameRow, Sized(T, NameBox, 300.f), FMargin(0.f), true);
	AddV(V, NameRow, FMargin(0.f, 4.f));

	UHorizontalBox* CharRow = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	MenuCharacter = MakeText(T, TEXT("Figur: -"), 18, Soft);
	AddH(CharRow, MenuCharacter, FMargin(0.f, 0.f, 12.f, 0.f), true);
	AddH(CharRow, MakeButton(T, TEXT("Figur wechseln"), 15, ButtonGray, [this]()
	{
		if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
		{
			GI->CharacterId = (GI->CharacterId + 1) % QZ::NumCharacters;
		}
		if (PC())
		{
			PC()->SendProfile();
		}
		QZVis::PlaySfx(this, EQZSfx::Click);
	}));
	AddV(V, CharRow, FMargin(0.f, 4.f, 0.f, 18.f));

	auto SaveProfile = [this]()
	{
		if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
		{
			const FString Name = NameBox ? NameBox->GetText().ToString().TrimStartAndEnd().Left(16) : FString();
			if (!Name.IsEmpty())
			{
				GI->PlayerName = Name;
			}
		}
		if (PC())
		{
			PC()->SendProfile();
		}
		QZVis::PlaySfx(this, EQZSfx::Click);
	};

	AddV(V, MakeButton(T, TEXT("Solo-Spiel"), 24, ButtonOrange, [this, SaveProfile]()
	{
		SaveProfile();
		if (PC())
		{
			PC()->ServerEnterLobby();
		}
	}, TEXT("Du gegen Bots \u2013 sofort loslegen")), FMargin(0.f, 4.f));

	AddV(V, MakeButton(T, TEXT("Online-Lobby hosten"), 22, ButtonBlue, [this, SaveProfile]()
	{
		SaveProfile();
		if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
		{
			GI->HostOnline();
		}
	}, TEXT("Bis zu 4 Spieler, freie Pl\u00E4tze werden mit Bots gef\u00FCllt")), FMargin(0.f, 4.f));

	AddV(V, MakeButton(T, TEXT("Online-Lobbys suchen"), 22, ButtonBlue, [this, SaveProfile]()
	{
		SaveProfile();
		if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
		{
			GI->FindOnline();
		}
	}), FMargin(0.f, 4.f));

	SessionList = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddV(V, SessionList, FMargin(0.f, 2.f));

	UHorizontalBox* IpRow = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AddressBox = T->ConstructWidget<UEditableTextBox>(UEditableTextBox::StaticClass());
	AddressBox->SetHintText(FText::FromString(TEXT("IP des Hosts, z. B. 192.168.0.42")));
	AddH(IpRow, AddressBox, FMargin(0.f, 0.f, 10.f, 0.f), true);
	AddH(IpRow, MakeButton(T, TEXT("Per IP beitreten"), 16, ButtonGray, [this, SaveProfile]()
	{
		SaveProfile();
		if (UQZGameInstance* GI = GetGameInstance<UQZGameInstance>())
		{
			GI->JoinAddress(AddressBox ? AddressBox->GetText().ToString() : FString());
		}
	}));
	AddV(V, IpRow, FMargin(0.f, 10.f, 0.f, 4.f));

	AddV(V, MakeButton(T, TEXT("Beenden"), 16, ButtonRed, [this]()
	{
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	}), FMargin(0.f, 14.f, 0.f, 0.f), HAlign_Center);

	MenuStatus = MakeText(T, TEXT(""), 16, Gold, false, true, ETextJustify::Center);
	AddV(V, MenuStatus, FMargin(0.f, 12.f, 0.f, 0.f), HAlign_Center);

	MenuPanel = Sized(T, Box, 640.f);
	AddC(Root, MenuPanel, FAnchors(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D(0.f, 0.f));
	Show(MenuPanel, false);
}

void UQZHUDWidget::BuildLobby()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Box = MakeBox(T, PanelBg, FMargin(30.f, 24.f), 22.f);
	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Box->SetContent(V);

	AddV(V, MakeText(T, TEXT("Lobby"), 44, Gold, true), FMargin(0.f));
	LobbyInfo = MakeText(T, TEXT(""), 15, Soft, false, true);
	AddV(V, LobbyInfo, FMargin(0.f, 2.f, 0.f, 14.f));

	LobbyPlayers = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddV(V, LobbyPlayers, FMargin(0.f, 0.f, 0.f, 14.f));

	auto Row = [this, T, V](const FString& Caption, UTextBlock*& OutValue, TFunction<void()> Minus, TFunction<void()> Plus)
	{
		UHorizontalBox* H = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		AddH(H, Sized(T, MakeText(T, Caption, 17, Soft), 190.f));
		UQZButton* Left = MakeButton(T, TEXT("<"), 18, ButtonGray, MoveTemp(Minus));
		AddH(H, Left, FMargin(0.f, 0.f, 8.f, 0.f));
		OutValue = MakeText(T, TEXT("-"), 19, White, true, false, ETextJustify::Center);
		AddH(H, Sized(T, OutValue, 240.f), FMargin(0.f), false);
		UQZButton* Right = MakeButton(T, TEXT(">"), 18, ButtonGray, MoveTemp(Plus));
		AddH(H, Right, FMargin(8.f, 0.f, 0.f, 0.f));
		HostOnly.Add(Left);
		HostOnly.Add(Right);
		AddV(V, H, FMargin(0.f, 3.f));
	};

	UTextBlock* Value = nullptr;
	Row(TEXT("Spielbrett"), Value, [this]() { if (PC()) PC()->ChangeLobby(-1, 0, 0, 0); }, [this]() { if (PC()) PC()->ChangeLobby(1, 0, 0, 0); });
	LobbyBoard = Value;
	LobbyBoardDesc = MakeText(T, TEXT(""), 14, Dim, false, true);
	AddV(V, Sized(T, LobbyBoardDesc, 680.f), FMargin(0.f, 0.f, 0.f, 8.f));
	Row(TEXT("Spieler gesamt"), Value, [this]() { if (PC()) PC()->ChangeLobby(0, -1, 0, 0); }, [this]() { if (PC()) PC()->ChangeLobby(0, 1, 0, 0); });
	LobbyTotal = Value;
	Row(TEXT("Runden"), Value, [this]() { if (PC()) PC()->ChangeLobby(0, 0, -1, 0); }, [this]() { if (PC()) PC()->ChangeLobby(0, 0, 1, 0); });
	LobbyRounds = Value;
	Row(TEXT("Bot-St\u00E4rke"), Value, [this]() { if (PC()) PC()->ChangeLobby(0, 0, 0, -1); }, [this]() { if (PC()) PC()->ChangeLobby(0, 0, 0, 1); });
	LobbyBots = Value;

	UHorizontalBox* Buttons = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AddH(Buttons, MakeButton(T, TEXT("Figur wechseln"), 17, ButtonGray, [this]() { if (PC()) PC()->CycleCharacter(); }), FMargin(0.f, 0.f, 10.f, 0.f));
	StartButton = MakeButton(T, TEXT("Start!"), 24, ButtonOrange, [this]()
	{
		QZVis::PlaySfx(this, EQZSfx::Click);
		if (PC())
		{
			PC()->ServerStartMatch();
		}
	});
	AddH(Buttons, StartButton, FMargin(0.f, 0.f, 10.f, 0.f), true);
	AddH(Buttons, MakeButton(T, TEXT("Hauptmen\u00FC"), 17, ButtonRed, [this]() { if (PC()) PC()->LeaveToMenu(); }));
	AddV(V, Buttons, FMargin(0.f, 18.f, 0.f, 0.f));

	LobbyPanel = Sized(T, Box, 720.f);
	AddC(Root, LobbyPanel, FAnchors(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D(0.f, 40.f));
	Show(LobbyPanel, false);
}

void UQZHUDWidget::BuildTopBar()
{
	UWidgetTree* T = WidgetTree;
	UHorizontalBox* Bar = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	for (int32 i = 0; i < QZ::MaxPlayers; ++i)
	{
		FCard Card;
		Card.Frame = MakeBox(T, FLinearColor(0.02f, 0.03f, 0.08f, 0.78f), FMargin(0.f), 14.f);
		UHorizontalBox* H = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		Card.Frame->SetContent(H);
		Card.Stripe = MakeBox(T, White, FMargin(0.f), 6.f);
		AddH(H, Sized(T, Card.Stripe, 8.f, 86.f), FMargin(6.f, 6.f, 0.f, 6.f), false, VAlign_Fill);

		UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
		UHorizontalBox* Top = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		Card.Name = MakeText(T, TEXT(""), 17, White, true);
		AddH(Top, Card.Name, FMargin(0.f), true);
		Card.Rank = MakeText(T, TEXT(""), 22, Gold, true);
		AddH(Top, Card.Rank, FMargin(6.f, 0.f, 0.f, 0.f));
		AddV(V, Top);

		UHorizontalBox* Stats = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		AddH(Stats, CoinIcon(T), FMargin(0.f, 0.f, 5.f, 0.f));
		Card.Coins = MakeText(T, TEXT("0"), 18, White, true);
		AddH(Stats, Card.Coins, FMargin(0.f, 0.f, 16.f, 0.f));
		AddH(Stats, PlanetIcon(T), FMargin(0.f, 0.f, 5.f, 0.f));
		Card.Planets = MakeText(T, TEXT("0"), 18, Gold, true);
		AddH(Stats, Card.Planets, FMargin(0.f, 0.f, 12.f, 0.f), true);
		Card.Tag = MakeText(T, TEXT(""), 12, Gold, true);
		AddH(Stats, Card.Tag);
		AddV(V, Stats, FMargin(0.f, 2.f));

		Card.Items = MakeText(T, TEXT(""), 12, Dim, false, true);
		AddV(V, Card.Items);
		AddH(H, V, FMargin(10.f, 6.f, 12.f, 6.f), true);

		AddH(Bar, Sized(T, Card.Frame, 255.f), FMargin(0.f, 0.f, 10.f, 0.f));
		Cards.Add(Card);
	}
	TopBar = Bar;
	AddC(Root, TopBar, FAnchors(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(16.f, 14.f));
	Show(TopBar, false);

	UBorder* RB = MakeBox(T, FLinearColor(0.02f, 0.03f, 0.08f, 0.78f), FMargin(16.f, 10.f), 14.f);
	UVerticalBox* RV = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	RB->SetContent(RV);
	RoundText = MakeText(T, TEXT(""), 24, White, true, false, ETextJustify::Right);
	AddV(RV, RoundText, FMargin(0.f), HAlign_Right);
	RoundSub = MakeText(T, TEXT(""), 14, Soft, false, false, ETextJustify::Right);
	AddV(RV, RoundSub, FMargin(0.f), HAlign_Right);
	RoundBox = RB;
	AddC(Root, RoundBox, FAnchors(1.f, 0.f), FVector2D(1.f, 0.f), FVector2D(-16.f, 14.f));
	Show(RoundBox, false);

	// banner
	BannerBorder = MakeBox(T, FLinearColor(0.02f, 0.03f, 0.08f, 0.86f), FMargin(28.f, 14.f), 18.f);
	UVerticalBox* BV = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	BannerBorder->SetContent(BV);
	BannerTitle = MakeText(T, TEXT(""), 34, Gold, true, true, ETextJustify::Center);
	AddV(BV, BannerTitle, FMargin(0.f), HAlign_Center);
	BannerText = MakeText(T, TEXT(""), 18, White, false, true, ETextJustify::Center);
	AddV(BV, BannerText, FMargin(0.f, 4.f, 0.f, 0.f), HAlign_Center);
	USizeBox* BannerSize = T->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	BannerSize->SetMaxDesiredWidth(920.f);
	BannerSize->AddChild(BannerBorder);
	BannerPanel = BannerSize;
	AddC(Root, BannerPanel, FAnchors(0.5f, 0.f), FVector2D(0.5f, 0.f), FVector2D(0.f, 140.f));
	Show(BannerPanel, false, false);

	// log
	LogBox = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddC(Root, Sized(T, LogBox, 560.f), FAnchors(0.f, 1.f), FVector2D(0.f, 1.f), FVector2D(18.f, -16.f));

	HintText = MakeText(T, TEXT(""), 13, Dim, false, false, ETextJustify::Right);
	AddC(Root, HintText, FAnchors(1.f, 1.f), FVector2D(1.f, 1.f), FVector2D(-18.f, -12.f));
}

void UQZHUDWidget::BuildPrompt()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Box = MakeBox(T, PanelBg, FMargin(26.f, 16.f), 20.f);
	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Box->SetContent(V);
	PromptTitle = MakeText(T, TEXT(""), 26, Gold, true, false, ETextJustify::Center);
	AddV(V, PromptTitle, FMargin(0.f), HAlign_Center);
	PromptText = MakeText(T, TEXT(""), 17, White, false, true, ETextJustify::Center);
	AddV(V, PromptText, FMargin(0.f, 4.f, 0.f, 10.f), HAlign_Center);
	PromptGrid = T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass());
	PromptGrid->SetSlotPadding(FMargin(5.f));
	PromptGrid->SetMinDesiredSlotWidth(190.f);
	PromptGrid->SetMinDesiredSlotHeight(64.f);
	AddV(V, PromptGrid, FMargin(0.f), HAlign_Center);

	USizeBox* Size = T->ConstructWidget<USizeBox>(USizeBox::StaticClass());
	Size->SetMaxDesiredWidth(1250.f);
	Size->AddChild(Box);
	PromptPanel = Size;
	AddC(Root, PromptPanel, FAnchors(0.5f, 1.f), FVector2D(0.5f, 1.f), FVector2D(0.f, -40.f));
	Show(PromptPanel, false);

	UBorder* SBox = MakeBox(T, PanelBg, FMargin(26.f, 12.f), 18.f);
	StatusText = MakeText(T, TEXT(""), 24, White, true, true, ETextJustify::Center);
	SBox->SetContent(StatusText);
	StatusPanel = SBox;
	AddC(Root, StatusPanel, FAnchors(0.5f, 1.f), FVector2D(0.5f, 1.f), FVector2D(0.f, -48.f));
	Show(StatusPanel, false, false);
}

void UQZHUDWidget::BuildQuiz()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Dark = T->ConstructWidget<UBorder>(UBorder::StaticClass());
	Dark->SetBrushColor(FLinearColor(0.f, 0.005f, 0.02f, 0.62f));
	Dark->SetPadding(FMargin(40.f, 120.f, 40.f, 40.f));
	Dark->SetHorizontalAlignment(HAlign_Center);
	Dark->SetVerticalAlignment(VAlign_Center);

	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Dark->SetContent(Sized(T, V, 1180.f));

	QuizHeader = MakeBox(T, FLinearColor(0.3f, 0.3f, 0.4f), FMargin(20.f, 12.f), 18.f);
	UVerticalBox* HV = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	QuizHeader->SetContent(HV);
	QuizCategory = MakeText(T, TEXT(""), 40, White, true, false, ETextJustify::Center);
	AddV(HV, QuizCategory, FMargin(0.f), HAlign_Center);
	QuizTagline = MakeText(T, TEXT(""), 18, White, false, true, ETextJustify::Center);
	AddV(HV, QuizTagline, FMargin(0.f), HAlign_Center);
	AddV(V, QuizHeader, FMargin(0.f, 0.f, 0.f, 10.f));

	UHorizontalBox* ProgressRow = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	QuizProgress = MakeText(T, TEXT(""), 20, White, true);
	AddH(ProgressRow, QuizProgress, FMargin(0.f), true);
	QuizSeconds = MakeText(T, TEXT(""), 22, Gold, true);
	AddH(ProgressRow, QuizSeconds);
	AddV(V, ProgressRow, FMargin(4.f, 0.f));
	QuizTimer = T->ConstructWidget<UProgressBar>(UProgressBar::StaticClass());
	QuizTimer->SetPercent(1.f);
	AddV(V, Sized(T, QuizTimer, 0.f, 12.f), FMargin(0.f, 4.f, 0.f, 10.f));

	UBorder* QBox = MakeBox(T, FLinearColor(0.94f, 0.95f, 1.f, 0.97f), FMargin(26.f, 22.f), 18.f);
	QuizQuestion = MakeText(T, TEXT(""), 30, FLinearColor(0.04f, 0.06f, 0.16f), true, true, ETextJustify::Center);
	QuizQuestion->SetShadowColorAndOpacity(FLinearColor::Transparent);
	QBox->SetContent(QuizQuestion);
	QBox->SetHorizontalAlignment(HAlign_Center);
	QuizQuestionBox = QBox;
	AddV(V, QBox, FMargin(0.f, 0.f, 0.f, 12.f));

	UUniformGridPanel* Grid = T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass());
	Grid->SetSlotPadding(FMargin(6.f));
	Grid->SetMinDesiredSlotHeight(92.f);
	static const TCHAR* Letters[4] = { TEXT("A"), TEXT("B"), TEXT("C"), TEXT("D") };
	for (int32 i = 0; i < 4; ++i)
	{
		UQZButton* B = MakeButton(T, Letters[i], 22, ButtonBlue, [this, i]() { if (PC()) PC()->Answer(i); }, TEXT(" "));
		AnswerButtons.Add(B);
		Grid->AddChildToUniformGrid(B, i / 2, i % 2);
	}
	QuizAnswerGrid = Grid;
	AddV(V, Grid);

	QuizFact = MakeText(T, TEXT(""), 18, FLinearColor(1.f, 0.92f, 0.55f), false, true, ETextJustify::Center);
	AddV(V, QuizFact, FMargin(10.f, 8.f), HAlign_Fill);

	QuizJokers = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	FiftyButton = MakeButton(T, TEXT("50:50-Chip  [F]"), 16, QZ::ItemColor(EQZItem::FiftyFifty) * 0.55f, [this]() { if (PC()) PC()->UseQuizItem(EQZItem::FiftyFifty); });
	GeniusButton = MakeButton(T, TEXT("Genie-Serum  [G]"), 16, QZ::ItemColor(EQZItem::GeniusSerum) * 0.55f, [this]() { if (PC()) PC()->UseQuizItem(EQZItem::GeniusSerum); });
	AddH(QuizJokers, FiftyButton, FMargin(0.f, 0.f, 10.f, 0.f));
	AddH(QuizJokers, GeniusButton);
	AddV(V, QuizJokers, FMargin(0.f, 6.f), HAlign_Center);

	QuizPlayers = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AddV(V, QuizPlayers, FMargin(0.f, 8.f, 0.f, 0.f), HAlign_Center);

	QuizResults = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddV(V, QuizResults, FMargin(0.f, 8.f, 0.f, 0.f), HAlign_Fill);

	QuizPanel = Dark;
	UCanvasPanelSlot* S = Root->AddChildToCanvas(QuizPanel);
	S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	S->SetOffsets(FMargin(0.f));
	Show(QuizPanel, false);
}

void UQZHUDWidget::BuildGameOver()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Box = MakeBox(T, PanelBg, FMargin(34.f, 26.f), 22.f);
	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Box->SetContent(V);
	AddV(V, MakeText(T, TEXT("Endergebnis"), 46, Gold, true, false, ETextJustify::Center), FMargin(0.f, 0.f, 0.f, 12.f), HAlign_Center);
	GameOverList = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	AddV(V, GameOverList);

	UHorizontalBox* Buttons = T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
	AgainButton = MakeButton(T, TEXT("Nochmal (zur Lobby)"), 20, ButtonOrange, [this]()
	{
		QZVis::PlaySfx(this, EQZSfx::Click);
		if (PC())
		{
			PC()->ServerBackToLobby();
		}
	});
	AddH(Buttons, AgainButton, FMargin(0.f, 0.f, 10.f, 0.f), true);
	AddH(Buttons, MakeButton(T, TEXT("Hauptmen\u00FC"), 20, ButtonRed, [this]() { if (PC()) PC()->LeaveToMenu(); }), FMargin(0.f), true);
	AddV(V, Buttons, FMargin(0.f, 18.f, 0.f, 0.f));

	GameOverPanel = Sized(T, Box, 760.f);
	AddC(Root, GameOverPanel, FAnchors(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D(0.f, 60.f));
	Show(GameOverPanel, false);
}

void UQZHUDWidget::BuildEscMenu()
{
	UWidgetTree* T = WidgetTree;
	UBorder* Box = MakeBox(T, FLinearColor(0.02f, 0.03f, 0.08f, 0.94f), FMargin(30.f, 24.f), 20.f);
	UVerticalBox* V = T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
	Box->SetContent(V);
	AddV(V, MakeText(T, TEXT("Men\u00FC"), 36, Gold, true, false, ETextJustify::Center), FMargin(0.f, 0.f, 0.f, 6.f), HAlign_Center);
	AddV(V, MakeText(T, TEXT("Das Spiel l\u00E4uft im Hintergrund weiter."), 14, Dim, false, false, ETextJustify::Center), FMargin(0.f, 0.f, 0.f, 14.f), HAlign_Center);
	AddV(V, MakeButton(T, TEXT("Weiterspielen"), 20, ButtonBlue, [this]() { ToggleEscMenu(); }), FMargin(0.f, 4.f));
	AddV(V, MakeButton(T, TEXT("Karte an/aus  [M]"), 18, ButtonGray, [this]() { if (PC()) PC()->ToggleMap(); ToggleEscMenu(); }), FMargin(0.f, 4.f));
	AddV(V, MakeButton(T, TEXT("Zur\u00FCck ins Hauptmen\u00FC"), 18, ButtonRed, [this]() { if (PC()) PC()->LeaveToMenu(); }), FMargin(0.f, 4.f));
	EscPanel = Sized(T, Box, 420.f);
	AddC(Root, EscPanel, FAnchors(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D(0.f, 0.f));
	Show(EscPanel, false);
}

void UQZHUDWidget::ToggleEscMenu()
{
	bEscOpen = !bEscOpen;
	Show(EscPanel, bEscOpen);
}

// =============================================================================================
// Events
// =============================================================================================

void UQZHUDWidget::BindGameState(AQZGameState* GS)
{
	if (BoundState.Get() == GS)
	{
		return;
	}
	if (AQZGameState* Old = BoundState.Get())
	{
		Old->OnAnnounce.RemoveAll(this);
		Old->OnSfx.RemoveAll(this);
	}
	BoundState = GS;
	if (GS)
	{
		GS->OnAnnounce.AddUObject(this, &UQZHUDWidget::OnAnnounce);
		GS->OnSfx.AddUObject(this, &UQZHUDWidget::OnSfx);
	}
}

void UQZHUDWidget::OnAnnounce(const FString& Title, const FString& Text, FLinearColor Color, float Duration)
{
	AddLog(Title.IsEmpty() ? Text : (Text.IsEmpty() ? Title : Title + TEXT(" \u2013 ") + Text.Replace(TEXT("\n"), TEXT(" "))), Color);
	if (Duration <= 0.f)
	{
		return;
	}
	FAnnouncement A;
	A.Title = Title;
	A.Text = Text;
	A.Color = Color;
	A.Duration = FMath::Max(Duration, 1.5f);
	Queue.Add(A);
	while (Queue.Num() > 4)
	{
		Queue.RemoveAt(0);
	}
	if (bBannerActive && Queue.Num() > 1)
	{
		BannerDuration = FMath::Min(BannerDuration, BannerTime + 0.9f);
	}
}

void UQZHUDWidget::OnSfx(EQZSfx Sfx)
{
	QZVis::PlaySfx(this, Sfx);
}

void UQZHUDWidget::AddLog(const FString& Line, const FLinearColor& Color)
{
	if (Line.IsEmpty() || !LogBox)
	{
		return;
	}
	UTextBlock* T = MakeText(WidgetTree, Line, 14, FLinearColor::LerpUsingHSV(Color, White, 0.35f), false, true);
	AddV(LogBox, T, FMargin(0.f, 1.f));
	FLogLine L;
	L.Text = T;
	LogLines.Add(L);
	while (LogLines.Num() > 6)
	{
		if (LogLines[0].Text)
		{
			LogLines[0].Text->RemoveFromParent();
		}
		LogLines.RemoveAt(0);
	}
}

// =============================================================================================
// Tick
// =============================================================================================

void UQZHUDWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Time += InDeltaTime;

	AQZGameState* GS = GetWorld() ? GetWorld()->GetGameState<AQZGameState>() : nullptr;
	BindGameState(GS);

	const EQZPhase Phase = GS ? GS->Phase : EQZPhase::Menu;
	const bool bMenu = !GS || Phase == EQZPhase::Menu;
	const bool bLobby = GS && Phase == EQZPhase::Lobby;
	const bool bQuiz = GS && (Phase == EQZPhase::QuizIntro || Phase == EQZPhase::QuizQuestion || Phase == EQZPhase::QuizReveal || Phase == EQZPhase::QuizResults);
	const bool bOver = GS && Phase == EQZPhase::GameOver;
	const bool bGame = GS && GS->IsMatchRunning();

	Show(MenuPanel, bMenu);
	Show(LobbyPanel, bLobby);
	Show(TopBar, bLobby || bGame, false);
	Show(RoundBox, bGame, false);
	Show(QuizPanel, bQuiz);
	Show(GameOverPanel, bOver);
	SetT(HintText, bMenu ? FString() : PhaseHint(Phase));

	if (bMenu)
	{
		UpdateMenu();
	}
	if (GS)
	{
		if (bLobby)
		{
			UpdateLobby(GS);
		}
		if (bLobby || bGame)
		{
			UpdateCards(GS);
		}
		if (bGame)
		{
			UpdateRoundBox(GS);
		}
		UpdatePrompt(GS);
		UpdateStatus(GS);
		if (bQuiz)
		{
			UpdateQuiz(GS, InDeltaTime);
		}
		if (bOver)
		{
			UpdateGameOver(GS);
		}
	}
	UpdateAnnouncements(InDeltaTime);
	UpdateLog(InDeltaTime);
}

void UQZHUDWidget::UpdateMenu()
{
	const UQZGameInstance* GI = GetGameInstance<UQZGameInstance>();
	if (!GI)
	{
		return;
	}
	SetT(MenuCharacter, FString::Printf(TEXT("Figur: %s"), *QZ::CharacterName(GI->CharacterId)));
	SetT(MenuStatus, GI->StatusText);

	if (ShownFoundVersion != GI->FoundVersion && SessionList)
	{
		ShownFoundVersion = GI->FoundVersion;
		SessionList->ClearChildren();
		for (int32 i = 0; i < GI->Found.Num(); ++i)
		{
			const FQZFoundGame& G = GI->Found[i];
			const FString Label = FString::Printf(TEXT("Lobby von %s  (%d/%d)"), *G.Host, G.Players, G.MaxPlayers);
			UQZButton* B = MakeButton(WidgetTree, Label, 17, ButtonGreen, [this, i]()
			{
				if (UQZGameInstance* GII = GetGameInstance<UQZGameInstance>())
				{
					GII->JoinFound(i);
				}
			}, FString::Printf(TEXT("Ping %d ms \u2013 klicken zum Beitreten"), G.Ping));
			AddV(SessionList, B, FMargin(12.f, 3.f));
		}
	}
}

void UQZHUDWidget::UpdateLobby(AQZGameState* GS)
{
	const bool bHost = PC() && PC()->IsHostPlayer();
	const FQZLobbySettings& L = GS->Lobby;
	for (UWidget* W : HostOnly)
	{
		Show(W, bHost);
	}
	Show(StartButton, bHost);

	FString Info;
	const ENetMode NetMode = GetWorld()->GetNetMode();
	if (NetMode == NM_Standalone)
	{
		Info = TEXT("Solo-Spiel: freie Pl\u00E4tze \u00FCbernehmen Bots.");
	}
	else if (NetMode == NM_ListenServer)
	{
		const UQZGameInstance* GI = GetGameInstance<UQZGameInstance>();
		const FString Ip = GI ? GI->GetLocalAddress() : FString();
		Info = FString::Printf(TEXT("Online-Lobby offen. Freunde finden sie \u00FCber \"Online-Lobbys suchen\"%s. Freie Pl\u00E4tze werden beim Start mit Bots gef\u00FCllt."),
			Ip.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" oder per IP %s (Port 7777)"), *Ip));
	}
	else
	{
		Info = TEXT("Du bist in der Lobby. Der Host w\u00E4hlt Brett und Regeln und startet das Spiel.");
	}
	SetT(LobbyInfo, Info);

	const FQZLayout* Layout = GS->Board ? &GS->Board->GetLayout() : nullptr;
	SetT(LobbyBoard, Layout ? Layout->Name : TEXT("-"));
	SetT(LobbyBoardDesc, Layout ? FString::Printf(TEXT("%s\nBrett-Ereignis \"%s\": %s"), *Layout->Description, *Layout->EventName, *Layout->EventDescription) : FString());
	SetT(LobbyTotal, FString::Printf(TEXT("%d"), L.TotalPlayers));
	SetT(LobbyRounds, FString::Printf(TEXT("%d"), L.Rounds));
	SetT(LobbyBots, QZ::BotLevelName(L.BotLevel));

	// player list
	TArray<AQZPlayerState*> Players = GS->GetMatchPlayers();
	FString Signature = FString::Printf(TEXT("%d|"), L.TotalPlayers);
	for (const AQZPlayerState* P : Players)
	{
		Signature += FString::Printf(TEXT("%s/%d/%d/%d;"), *P->GetPlayerName(), P->Slot, P->CharacterId, P->bHost ? 1 : 0);
	}
	if (Signature != ShownLobbyPlayers && LobbyPlayers)
	{
		ShownLobbyPlayers = Signature;
		LobbyPlayers->ClearChildren();
		const int32 Total = FMath::Max(L.TotalPlayers, Players.Num());
		for (int32 i = 0; i < Total; ++i)
		{
			UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
			if (Players.IsValidIndex(i))
			{
				const AQZPlayerState* P = Players[i];
				AddH(Row, Sized(WidgetTree, MakeBox(WidgetTree, P->GetColor(), FMargin(0.f), 6.f), 14.f, 26.f), FMargin(0.f, 0.f, 10.f, 0.f));
				AddH(Row, MakeText(WidgetTree, P->GetPlayerName(), 19, White, true), FMargin(0.f, 0.f, 10.f, 0.f));
				AddH(Row, MakeText(WidgetTree, FString::Printf(TEXT("%s%s"), *QZ::CharacterName(P->CharacterId), P->bHost ? TEXT(" \u00B7 Host") : TEXT("")), 15, Dim), FMargin(0.f), true);
			}
			else
			{
				AddH(Row, Sized(WidgetTree, MakeBox(WidgetTree, FLinearColor(0.3f, 0.3f, 0.35f), FMargin(0.f), 6.f), 14.f, 26.f), FMargin(0.f, 0.f, 10.f, 0.f));
				AddH(Row, MakeText(WidgetTree, TEXT("Freier Platz \u2013 wird mit einem Bot gef\u00FCllt"), 16, Dim), FMargin(0.f), true);
			}
			AddV(LobbyPlayers, Row, FMargin(0.f, 3.f));
		}
	}
}

void UQZHUDWidget::UpdateCards(AQZGameState* GS)
{
	const TArray<AQZPlayerState*> Players = GS->GetMatchPlayers();
	const bool bGame = GS->IsMatchRunning();
	for (int32 i = 0; i < Cards.Num(); ++i)
	{
		FCard& C = Cards[i];
		UWidget* Container = C.Frame ? C.Frame->GetParent() : nullptr;
		if (!Players.IsValidIndex(i))
		{
			Show(Container, false);
			continue;
		}
		Show(Container, true, false);
		const AQZPlayerState* P = Players[i];
		const bool bActive = GS->ActivePlayer.Get() == P;
		const bool bMe = P == MyPS();
		C.Stripe->SetBrushColor(P->GetColor());
		const float Pulse = bActive ? 0.5f + 0.5f * FMath::Sin(Time * 5.f) : 0.f;
		C.Frame->SetBrushColor(bActive ? FLinearColor::LerpUsingHSV(FLinearColor(0.05f, 0.07f, 0.18f, 0.9f), P->GetColor() * 0.45f, 0.35f + 0.25f * Pulse)
			: FLinearColor(0.02f, 0.03f, 0.08f, 0.78f));
		SetT(C.Name, P->GetPlayerName() + (bMe ? TEXT(" (Du)") : TEXT("")));
		SetT(C.Coins, FString::FromInt(P->Coins));
		SetT(C.Planets, FString::FromInt(P->Planets));
		SetT(C.Rank, bGame ? FString::Printf(TEXT("%d."), GS->GetRankOf(P)) : FString());

		FString Items;
		for (EQZItem It : P->Items)
		{
			Items += (Items.IsEmpty() ? TEXT("") : TEXT(" \u00B7 ")) + QZ::ItemName(It);
		}
		if (!bGame)
		{
			Items = QZ::CharacterName(P->CharacterId) + (P->bHost ? TEXT(" \u00B7 Host") : TEXT(""));
		}
		else if (Items.IsEmpty())
		{
			Items = TEXT("keine Gegenst\u00E4nde");
		}
		SetT(C.Items, Items);

		FString Tag;
		if (bActive)
		{
			Tag = TEXT("AM ZUG");
		}
		else if (P->SkipTurns > 0)
		{
			Tag = TEXT("SETZT AUS");
		}
		else if (P->bBot)
		{
			Tag = TEXT("BOT");
		}
		SetT(C.Tag, Tag);
	}
}

void UQZHUDWidget::UpdateRoundBox(AQZGameState* GS)
{
	SetT(RoundText, GS->Round > 0 ? FString::Printf(TEXT("Runde %d / %d"), GS->Round, GS->Lobby.Rounds) : TEXT("Los geht's!"));
	const FString BoardName = GS->Board ? GS->Board->GetLayout().Name : FString();
	FString Sub = FString::Printf(TEXT("Goldener Planet: %d M\u00FCnzen\n%s"), GS->PlanetPrice, *BoardName);
	if (GS->bFinalStretch)
	{
		Sub = TEXT("ENDSPURT \u2013 Felder z\u00E4hlen doppelt!\n") + Sub;
	}
	if (PC() && PC()->IsMapView())
	{
		Sub += TEXT("\nKartenansicht (M)");
	}
	SetT(RoundSub, Sub);
	SetC(RoundSub, GS->bFinalStretch ? FLinearColor(1.f, 0.55f, 0.4f) : Soft);
}

void UQZHUDWidget::UpdatePrompt(AQZGameState* GS)
{
	const bool bShow = GS->Phase == EQZPhase::Deciding && GS->Prompt.Kind != EQZPromptKind::None;
	Show(PromptPanel, bShow);
	if (!bShow)
	{
		ShownPromptSerial = -1;
		return;
	}
	const FQZPrompt& P = GS->Prompt;
	const bool bMine = PC() && PC()->IsLocalDecider();
	const AQZPlayerState* Decider = Cast<AQZPlayerState>(P.Decider.Get());
	const FString DeciderName = Decider ? Decider->GetPlayerName() : FString();

	if (P.Serial == ShownPromptSerial && bMine == bShownPromptMine)
	{
		return;
	}
	ShownPromptSerial = P.Serial;
	bShownPromptMine = bMine;

	FString Title = P.Title;
	if (bMine && P.Kind == EQZPromptKind::TurnStart)
	{
		Title = TEXT("Du bist am Zug!");
	}
	SetT(PromptTitle, Title);
	SetC(PromptTitle, Decider ? FLinearColor::LerpUsingHSV(Decider->GetColor(), White, 0.25f) : Gold);
	SetT(PromptText, bMine ? P.Text : FString::Printf(TEXT("%s entscheidet \u2026"), *DeciderName));
	PromptGrid->ClearChildren();
	if (!bMine)
	{
		return;
	}
	if (bMine && P.Kind == EQZPromptKind::TurnStart)
	{
		QZVis::PlaySfx(this, EQZSfx::Event, 0.5f);
	}

	const int32 Num = P.Choices.Num();
	const int32 Columns = Num <= 3 ? Num : (Num == 4 ? 4 : (Num <= 6 ? 3 : 5));
	for (int32 i = 0; i < Num; ++i)
	{
		const FQZChoice& C = P.Choices[i];
		const FString Key = i < 9 ? FString::Printf(TEXT("[%d] "), i + 1) : (i == 9 ? TEXT("[0] ") : TEXT(""));
		const int32 Index = i;
		UQZButton* B = MakeButton(WidgetTree, Key + C.Label, 19, C.Color, [this, Index]() { if (PC()) PC()->Choose(Index); }, C.Detail);
		B->SetIsEnabled(C.bEnabled);
		USizeBox* Size = Sized(WidgetTree, B, 0.f, 0.f);
		Size->SetMaxDesiredWidth(300.f);
		PromptGrid->AddChildToUniformGrid(Size, i / FMath::Max(Columns, 1), i % FMath::Max(Columns, 1));
	}
}

void UQZHUDWidget::UpdateStatus(AQZGameState* GS)
{
	FString Text;
	const AQZPlayerState* Active = GS->ActivePlayer.Get();
	const bool bMine = Active && Active == MyPS();
	if (Active && GS->Phase == EQZPhase::Rolling)
	{
		if (GS->DiceResult <= 0)
		{
			Text = bMine ? TEXT("Du w\u00FCrfelst \u2026") : FString::Printf(TEXT("%s w\u00FCrfelt \u2026"), *Active->GetPlayerName());
		}
		else
		{
			const FString Roll = GS->DiceText.IsEmpty() ? FString::FromInt(GS->DiceResult) : GS->DiceText;
			Text = bMine ? FString::Printf(TEXT("Du w\u00FCrfelst %s!"), *Roll) : FString::Printf(TEXT("%s w\u00FCrfelt %s!"), *Active->GetPlayerName(), *Roll);
		}
	}
	else if (Active && GS->Phase == EQZPhase::Moving)
	{
		Text = bMine ? FString::Printf(TEXT("Noch %d %s"), GS->StepsLeft, GS->StepsLeft == 1 ? TEXT("Schritt") : TEXT("Schritte"))
			: FString::Printf(TEXT("%s fliegt \u00B7 noch %d"), *Active->GetPlayerName(), GS->StepsLeft);
	}
	Show(StatusPanel, !Text.IsEmpty(), false);
	SetT(StatusText, Text);
	if (Active)
	{
		SetC(StatusText, FLinearColor::LerpUsingHSV(Active->GetColor(), White, 0.4f));
	}
}

void UQZHUDWidget::UpdateQuiz(AQZGameState* GS, float DeltaTime)
{
	const FQZQuizView& Q = GS->Quiz;
	const EQZPhase Phase = GS->Phase;
	AQZPlayerState* Me = MyPS();
	const bool bParticipant = Me && Me->bInQuiz;
	const float Now = GS->GetServerWorldTimeSeconds();

	// ---- header / roulette ----
	FString ModeTitle;
	TArray<AQZPlayerState*> Participants;
	for (AQZPlayerState* P : GS->GetMatchPlayers())
	{
		if (P->bInQuiz)
		{
			Participants.Add(P);
		}
	}
	if (Q.Mode == EQZQuizMode::Duel && Participants.Num() >= 2)
	{
		ModeTitle = FString::Printf(TEXT("QUIZ-DUELL: %s gegen %s"), *Participants[0]->GetPlayerName(), *Participants[1]->GetPlayerName());
	}
	else if (Q.Mode == EQZQuizMode::Blitz && Participants.Num() >= 1)
	{
		ModeTitle = FString::Printf(TEXT("QUIZ-BLITZ f\u00FCr %s"), *Participants[0]->GetPlayerName());
	}

	if (Phase == EQZPhase::QuizIntro)
	{
		const float SpinTime = Q.Mode == EQZQuizMode::Full ? 3.8f : 2.4f;
		const float T01 = FMath::Clamp((Now - GS->PhaseStartTime) / SpinTime, 0.f, 1.f);
		const int32 Count = Q.Roulette.Num();
		if (Count > 0 && T01 < 1.f)
		{
			const float Eased = 1.f - FMath::Pow(1.f - T01, 3.f);
			const int32 Index = FMath::Clamp(FMath::FloorToInt(Eased * (Count - 1)), 0, Count - 1);
			if (QuizCategory && !QuizCategory->GetText().ToString().Equals(Q.Roulette[Index]))
			{
				QZVis::PlaySfx(this, EQZSfx::Tick, 0.4f);
			}
			SetT(QuizCategory, Q.Roulette[Index]);
			SetT(QuizTagline, ModeTitle.IsEmpty() ? TEXT("Die Kategorie wird ausgelost \u2026") : ModeTitle);
			QuizHeader->SetBrushColor(FLinearColor::LerpUsingHSV(FLinearColor(0.25f, 0.25f, 0.35f), Q.Color * 0.8f, Eased * 0.5f));
		}
		else
		{
			SetT(QuizCategory, Q.Category);
			SetT(QuizTagline, ModeTitle.IsEmpty() ? Q.Tagline : ModeTitle + TEXT("\n") + Q.Tagline);
			QuizHeader->SetBrushColor(FLinearColor(Q.Color.R * 0.75f, Q.Color.G * 0.75f, Q.Color.B * 0.75f, 0.97f));
		}
	}
	else
	{
		SetT(QuizCategory, Q.Category);
		SetT(QuizTagline, ModeTitle.IsEmpty() ? Q.Tagline : ModeTitle);
		QuizHeader->SetBrushColor(FLinearColor(Q.Color.R * 0.75f, Q.Color.G * 0.75f, Q.Color.B * 0.75f, 0.97f));
	}

	const bool bQuestion = Phase == EQZPhase::QuizQuestion || Phase == EQZPhase::QuizReveal;
	Show(QuizQuestionBox, bQuestion || Phase == EQZPhase::QuizIntro);
	Show(QuizAnswerGrid, bQuestion);
	Show(QuizTimer ? QuizTimer->GetParent() : nullptr, bQuestion, false);
	Show(QuizProgress, bQuestion || Phase == EQZPhase::QuizIntro, false);
	Show(QuizSeconds, Phase == EQZPhase::QuizQuestion, false);
	Show(QuizResults, Phase == EQZPhase::QuizResults);

	if (Phase == EQZPhase::QuizIntro)
	{
		SetT(QuizQuestion, Q.Mode == EQZQuizMode::Full
			? FString::Printf(TEXT("%d Fragen \u2013 wer am schnellsten richtig liegt, holt die meisten Punkte und M\u00FCnzen!"), Q.Count)
			: (Q.Mode == EQZQuizMode::Duel ? TEXT("Eine Frage. Wer schneller richtig antwortet, gewinnt bis zu 5 M\u00FCnzen!")
				: TEXT("Eine Bonusfrage \u2013 richtig = 5 M\u00FCnzen!")));
		SetT(QuizProgress, TEXT("Gleich geht's los \u2026"));
	}
	else
	{
		SetT(QuizQuestion, Q.Question);
		SetT(QuizProgress, Q.Count > 1 ? FString::Printf(TEXT("Frage %d / %d"), Q.Number, Q.Count) : TEXT("Bonusfrage"));
	}

	// ---- timer ----
	const float Duration = FMath::Max(Q.EndTime - Q.StartTime, 1.f);
	const float Remaining = FMath::Max(Q.EndTime - Now, 0.f);
	if (QuizTimer)
	{
		const float Pct = Phase == EQZPhase::QuizQuestion ? Remaining / Duration : 0.f;
		QuizTimer->SetPercent(Pct);
		QuizTimer->SetFillColorAndOpacity(FLinearColor::LerpUsingHSV(FLinearColor(1.f, 0.15f, 0.1f), FLinearColor(0.2f, 0.9f, 0.4f), Pct));
	}
	const int32 Seconds = FMath::CeilToInt(Remaining);
	SetT(QuizSeconds, FString::Printf(TEXT("%d s"), Seconds));
	if (Phase == EQZPhase::QuizQuestion && Seconds <= 5 && Seconds > 0 && Seconds != LastTickSecond)
	{
		LastTickSecond = Seconds;
		QZVis::PlaySfx(this, EQZSfx::Tick, 0.6f);
	}

	// ---- answers ----
	static const TCHAR* Letters[4] = { TEXT("A"), TEXT("B"), TEXT("C"), TEXT("D") };
	const int32 MyAnswer = Me ? Me->Answer : -1;
	const uint8 Hidden = Me ? Me->HiddenMask : 0;
	for (int32 i = 0; i < AnswerButtons.Num(); ++i)
	{
		UQZButton* B = AnswerButtons[i];
		const bool bHidden = (Hidden & (1 << i)) != 0;
		const FString AnswerText = Q.Answers.IsValidIndex(i) ? Q.Answers[i] : FString();
		B->SetLabel(bHidden && Q.Correct < 0 ? FString::Printf(TEXT("%s:  \u2014"), Letters[i]) : FString::Printf(TEXT("%s:  %s"), Letters[i], *AnswerText));

		FString Pickers;
		if (Phase == EQZPhase::QuizReveal)
		{
			for (const AQZPlayerState* P : Participants)
			{
				if (P->Answer == i)
				{
					Pickers += (Pickers.IsEmpty() ? TEXT("") : TEXT(", ")) + P->GetPlayerName();
				}
			}
		}
		else if (i == MyAnswer)
		{
			Pickers = TEXT("deine Antwort");
		}
		B->SetDetail(Pickers.IsEmpty() ? TEXT(" ") : Pickers);

		FLinearColor Color = ButtonBlue;
		if (Phase == EQZPhase::QuizReveal && Q.Correct >= 0)
		{
			Color = i == Q.Correct ? ButtonGreen : (i == MyAnswer ? ButtonRed : FLinearColor(0.1f, 0.12f, 0.2f));
		}
		else if (i == MyAnswer)
		{
			Color = ButtonOrange;
		}
		B->SetColor(Color);
		const bool bCanAnswer = Phase == EQZPhase::QuizQuestion && bParticipant && MyAnswer < 0 && !bHidden;
		B->SetIsEnabled(bCanAnswer || (Phase == EQZPhase::QuizReveal) || i == MyAnswer);
	}

	// ---- reveal feedback ----
	SetT(QuizFact, Phase == EQZPhase::QuizReveal && !Q.Fact.IsEmpty() ? FString::Printf(TEXT("Wusstest du? %s"), *Q.Fact) : FString());
	Show(QuizFact, Phase == EQZPhase::QuizReveal && !Q.Fact.IsEmpty(), false);
	if (Phase == EQZPhase::QuizReveal && RevealSoundFor != Q.Number)
	{
		RevealSoundFor = Q.Number;
		if (bParticipant)
		{
			QZVis::PlaySfx(this, MyAnswer == Q.Correct ? EQZSfx::Correct : EQZSfx::Wrong);
		}
	}
	if (Phase == EQZPhase::QuizQuestion)
	{
		RevealSoundFor = -1;
	}

	// ---- jokers ----
	const bool bJokerTime = Phase == EQZPhase::QuizQuestion && bParticipant && MyAnswer < 0;
	const bool bFifty = bJokerTime && Me->HasItem(EQZItem::FiftyFifty);
	const bool bGenius = bJokerTime && Me->HasItem(EQZItem::GeniusSerum) && Q.Mode == EQZQuizMode::Full && !Me->bGenius;
	Show(FiftyButton, bFifty);
	Show(GeniusButton, bGenius);
	if (FiftyButton)
	{
		FiftyButton->SetIsEnabled(bFifty && Hidden == 0);
	}
	Show(QuizJokers, bFifty || bGenius);

	// ---- participant chips ----
	FString Signature = FString::Printf(TEXT("%d|%d|"), static_cast<int32>(Phase), Q.Number);
	for (const AQZPlayerState* P : Participants)
	{
		Signature += FString::Printf(TEXT("%s/%d/%d/%d/%d;"), *P->GetPlayerName(), P->Answer >= 0 ? 1 : 0, P->LastGain, P->QuizPoints, P->bGenius ? 1 : 0);
	}
	if (Signature != ShownQuizPlayers && QuizPlayers)
	{
		ShownQuizPlayers = Signature;
		QuizPlayers->ClearChildren();
		for (const AQZPlayerState* P : Participants)
		{
			FString State;
			FLinearColor StateColor = Soft;
			if (Phase == EQZPhase::QuizReveal)
			{
				if (P->LastGain > 0)
				{
					State = FString::Printf(TEXT("richtig  +%d"), P->LastGain);
					StateColor = FLinearColor(0.4f, 1.f, 0.5f);
				}
				else
				{
					State = P->Answer < 0 ? TEXT("keine Antwort") : TEXT("falsch");
					StateColor = FLinearColor(1.f, 0.45f, 0.4f);
				}
			}
			else if (Phase == EQZPhase::QuizQuestion)
			{
				State = P->Answer >= 0 ? TEXT("hat geantwortet") : TEXT("\u00FCberlegt \u2026");
				StateColor = P->Answer >= 0 ? Gold : Dim;
			}
			UBorder* Chip = MakeBox(WidgetTree, FLinearColor(P->GetColor().R * 0.35f, P->GetColor().G * 0.35f, P->GetColor().B * 0.35f, 0.92f), FMargin(14.f, 6.f), 12.f);
			UVerticalBox* CV = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
			Chip->SetContent(CV);
			AddV(CV, MakeText(WidgetTree, P->GetPlayerName() + (P->bGenius ? TEXT("  x2") : TEXT("")), 16, White, true, false, ETextJustify::Center), FMargin(0.f), HAlign_Center);
			if (Q.Mode == EQZQuizMode::Full)
			{
				AddV(CV, MakeText(WidgetTree, FString::Printf(TEXT("%d Punkte"), P->QuizPoints), 14, Soft, false, false, ETextJustify::Center), FMargin(0.f), HAlign_Center);
			}
			if (!State.IsEmpty())
			{
				AddV(CV, MakeText(WidgetTree, State, 14, StateColor, true, false, ETextJustify::Center), FMargin(0.f), HAlign_Center);
			}
			AddH(QuizPlayers, Chip, FMargin(5.f, 0.f));
		}
	}

	// ---- results ----
	if (Phase == EQZPhase::QuizResults)
	{
		TArray<AQZPlayerState*> Sorted = Participants;
		Sorted.Sort([](const AQZPlayerState& A, const AQZPlayerState& B) { return A.QuizRank != B.QuizRank ? A.QuizRank < B.QuizRank : A.QuizPoints > B.QuizPoints; });
		FString ResultSig;
		for (const AQZPlayerState* P : Sorted)
		{
			ResultSig += FString::Printf(TEXT("%s/%d/%d/%d;"), *P->GetPlayerName(), P->QuizRank, P->QuizPoints, P->QuizCoins);
		}
		if (ResultSig != ShownQuizResults && QuizResults)
		{
			ShownQuizResults = ResultSig;
			QuizResults->ClearChildren();
			AddV(QuizResults, MakeText(WidgetTree, Q.Mode == EQZQuizMode::Full ? TEXT("Quiz-Wertung") : TEXT("Ergebnis"), 30, Gold, true, false, ETextJustify::Center), FMargin(0.f, 0.f, 0.f, 8.f), HAlign_Center);
			for (const AQZPlayerState* P : Sorted)
			{
				UBorder* RowBox = MakeBox(WidgetTree, FLinearColor(P->GetColor().R * 0.3f, P->GetColor().G * 0.3f, P->GetColor().B * 0.3f, 0.9f), FMargin(18.f, 8.f), 12.f);
				UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
				RowBox->SetContent(Row);
				AddH(Row, Sized(WidgetTree, MakeText(WidgetTree, FString::Printf(TEXT("%d."), P->QuizRank), 26, Gold, true), 50.f));
				AddH(Row, MakeText(WidgetTree, P->GetPlayerName(), 22, White, true), FMargin(0.f), true);
				if (Q.Mode == EQZQuizMode::Full)
				{
					AddH(Row, MakeText(WidgetTree, FString::Printf(TEXT("%d Punkte \u00B7 %d/%d richtig"), P->QuizPoints, P->QuizCorrect, Q.Count), 18, Soft), FMargin(0.f, 0.f, 20.f, 0.f));
				}
				const FString CoinsText = P->QuizCoins > 0 ? FString::Printf(TEXT("+%d M\u00FCnzen"), P->QuizCoins)
					: (P->QuizCoins < 0 ? FString::Printf(TEXT("%d M\u00FCnzen"), P->QuizCoins) : TEXT("\u00B10"));
				AddH(Row, MakeText(WidgetTree, CoinsText, 22, P->QuizCoins >= 0 ? Gold : FLinearColor(1.f, 0.45f, 0.4f), true));
				AddV(QuizResults, RowBox, FMargin(0.f, 3.f));
			}
		}
	}
	else
	{
		ShownQuizResults.Reset();
	}
}

void UQZHUDWidget::UpdateGameOver(AQZGameState* GS)
{
	const bool bHost = PC() && PC()->IsHostPlayer();
	Show(AgainButton, bHost);
	const TArray<AQZPlayerState*> Ranking = GS->GetRanking();
	FString Sig;
	for (const AQZPlayerState* P : Ranking)
	{
		Sig += FString::Printf(TEXT("%s/%d/%d/%d;"), *P->GetPlayerName(), P->FinalRank, P->Planets, P->Coins);
	}
	for (const FString& A : GS->Awards)
	{
		Sig += A;
	}
	if (Sig == ShownGameOver || !GameOverList)
	{
		return;
	}
	ShownGameOver = Sig;
	GameOverList->ClearChildren();
	for (const AQZPlayerState* P : Ranking)
	{
		const int32 Rank = P->FinalRank > 0 ? P->FinalRank : GS->GetRankOf(P);
		UBorder* RowBox = MakeBox(WidgetTree, FLinearColor(P->GetColor().R * 0.3f, P->GetColor().G * 0.3f, P->GetColor().B * 0.3f, 0.92f), FMargin(18.f, 10.f), 14.f);
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());
		RowBox->SetContent(Row);
		AddH(Row, Sized(WidgetTree, MakeText(WidgetTree, FString::Printf(TEXT("%d."), Rank), Rank == 1 ? 34 : 26, Gold, true), 60.f));
		AddH(Row, MakeText(WidgetTree, P->GetPlayerName(), Rank == 1 ? 28 : 22, White, true), FMargin(0.f), true);
		AddH(Row, PlanetIcon(WidgetTree), FMargin(0.f, 0.f, 6.f, 0.f));
		AddH(Row, MakeText(WidgetTree, FString::Printf(TEXT("%d"), P->Planets), 24, Gold, true), FMargin(0.f, 0.f, 22.f, 0.f));
		AddH(Row, CoinIcon(WidgetTree), FMargin(0.f, 0.f, 6.f, 0.f));
		AddH(Row, MakeText(WidgetTree, FString::Printf(TEXT("%d"), P->Coins), 22, White, true));
		AddV(GameOverList, RowBox, FMargin(0.f, 3.f));
	}
	if (GS->Awards.Num() > 0)
	{
		AddV(GameOverList, MakeText(WidgetTree, TEXT("Bonus-Planeten"), 22, Gold, true), FMargin(0.f, 14.f, 0.f, 4.f));
		for (const FString& A : GS->Awards)
		{
			AddV(GameOverList, MakeText(WidgetTree, A, 16, Soft, false, true), FMargin(6.f, 1.f));
		}
	}
}

void UQZHUDWidget::UpdateAnnouncements(float DeltaTime)
{
	if (!bBannerActive && Queue.Num() > 0)
	{
		const FAnnouncement A = Queue[0];
		Queue.RemoveAt(0);
		bBannerActive = true;
		BannerTime = 0.f;
		BannerDuration = A.Duration;
		SetT(BannerTitle, A.Title);
		SetC(BannerTitle, FLinearColor::LerpUsingHSV(A.Color, White, 0.15f));
		SetT(BannerText, A.Text);
		Show(BannerTitle, !A.Title.IsEmpty(), false);
		Show(BannerText, !A.Text.IsEmpty(), false);
		if (BannerBorder)
		{
			BannerBorder->SetBrushColor(FLinearColor(A.Color.R * 0.18f, A.Color.G * 0.18f, A.Color.B * 0.22f + 0.03f, 0.9f));
		}
	}
	if (bBannerActive)
	{
		BannerTime += DeltaTime;
		const float FadeIn = FMath::Clamp(BannerTime / 0.2f, 0.f, 1.f);
		const float FadeOut = FMath::Clamp((BannerDuration - BannerTime) / 0.3f, 0.f, 1.f);
		Show(BannerPanel, true, false);
		if (BannerPanel)
		{
			BannerPanel->SetRenderOpacity(FMath::Min(FadeIn, FadeOut));
			BannerPanel->SetRenderScale(FVector2D(FMath::Lerp(0.92f, 1.f, FadeIn)));
		}
		if (BannerTime >= BannerDuration)
		{
			bBannerActive = false;
			Show(BannerPanel, false, false);
		}
	}
}

void UQZHUDWidget::UpdateLog(float DeltaTime)
{
	for (int32 i = LogLines.Num() - 1; i >= 0; --i)
	{
		FLogLine& L = LogLines[i];
		L.Age += DeltaTime;
		if (!L.Text)
		{
			LogLines.RemoveAt(i);
			continue;
		}
		if (L.Age > 16.f)
		{
			L.Text->RemoveFromParent();
			LogLines.RemoveAt(i);
			continue;
		}
		L.Text->SetRenderOpacity(FMath::Clamp((16.f - L.Age) / 4.f, 0.f, 1.f));
	}
}

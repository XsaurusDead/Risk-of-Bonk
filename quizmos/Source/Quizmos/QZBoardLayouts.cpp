// Board layouts. Everything here is deterministic so server and clients build identical boards
// from nothing but the replicated board id.

#include "QZBoard.h"

namespace
{
	struct FQZBuilder
	{
		FQZLayout& L;

		explicit FQZBuilder(FQZLayout& InLayout) : L(InLayout) {}

		int32 Add(const FVector& P, int32 Zone)
		{
			FQZNode Node;
			Node.Location = P;
			Node.Zone = Zone;
			return L.Nodes.Add(Node);
		}

		void Link(int32 A, int32 B)
		{
			L.Nodes[A].Next.AddUnique(B);
		}

		void Fix(int32 Index, EQZSpace Type)
		{
			L.Nodes[Index].Type = Type;
			L.Nodes[Index].bFixedType = true;
		}

		/** Places Count points at equal arc length along a curve given by samples. */
		static TArray<FVector> Resample(const TArray<FVector>& Samples, int32 Count, bool bClosed, float& OutLength)
		{
			TArray<float> Cum;
			Cum.Add(0.f);
			const int32 Segments = bClosed ? Samples.Num() : Samples.Num() - 1;
			for (int32 i = 0; i < Segments; ++i)
			{
				const FVector& A = Samples[i];
				const FVector& B = Samples[(i + 1) % Samples.Num()];
				Cum.Add(Cum.Last() + FVector::Dist(A, B));
			}
			OutLength = Cum.Last();

			TArray<FVector> Out;
			for (int32 k = 0; k < Count; ++k)
			{
				// closed: k/Count of the loop; open (interior points only): (k+1)/(Count+1)
				const float Target = bClosed ? OutLength * k / Count : OutLength * (k + 1) / (Count + 1);
				int32 Seg = 0;
				while (Seg < Segments - 1 && Cum[Seg + 1] < Target)
				{
					++Seg;
				}
				const float SegLen = FMath::Max(Cum[Seg + 1] - Cum[Seg], KINDA_SMALL_NUMBER);
				const float Alpha = FMath::Clamp((Target - Cum[Seg]) / SegLen, 0.f, 1.f);
				Out.Add(FMath::Lerp(Samples[Seg], Samples[(Seg + 1) % Samples.Num()], Alpha));
			}
			return Out;
		}

		/** A closed loop of Count spaces along F(t), t in [0,1). */
		TArray<int32> Loop(int32 Count, TFunctionRef<FVector(float)> F, int32 Zone = 0)
		{
			TArray<FVector> Samples;
			constexpr int32 NumSamples = 720;
			for (int32 i = 0; i < NumSamples; ++i)
			{
				Samples.Add(F(static_cast<float>(i) / NumSamples));
			}
			float Length = 0.f;
			const TArray<FVector> Points = Resample(Samples, Count, true, Length);
			TArray<int32> Ids;
			for (const FVector& P : Points)
			{
				Ids.Add(Add(P, Zone));
			}
			for (int32 i = 0; i < Ids.Num(); ++i)
			{
				Link(Ids[i], Ids[(i + 1) % Ids.Num()]);
			}
			return Ids;
		}

		/** A side path from one existing space to another along a bent curve; spaces every ~Spacing cm. */
		TArray<int32> Bridge(int32 From, int32 To, const FVector& Bulge, float Lift, int32 Zone, float Spacing = 390.f)
		{
			const FVector A = L.Nodes[From].Location;
			const FVector B = L.Nodes[To].Location;
			// cubic curve that leaves both ends steeply, so the side path does not hug the main path
			const FVector C1 = A + (B - A) * 0.25f + Bulge * 1.6f;
			const FVector C2 = A + (B - A) * 0.75f + Bulge * 1.6f;
			TArray<FVector> Samples;
			constexpr int32 NumSamples = 160;
			for (int32 i = 0; i <= NumSamples; ++i)
			{
				const float T = static_cast<float>(i) / NumSamples;
				const float U = 1.f - T;
				FVector P = A * (U * U * U) + C1 * (3.f * U * U * T) + C2 * (3.f * U * T * T) + B * (T * T * T);
				P.Z += Lift * FMath::Sin(T * PI);
				Samples.Add(P);
			}
			float Length = 0.f;
			for (int32 i = 0; i < NumSamples; ++i)
			{
				Length += FVector::Dist(Samples[i], Samples[i + 1]);
			}
			const int32 Count = FMath::Max(1, FMath::RoundToInt(Length / Spacing) - 1);
			const TArray<FVector> Points = Resample(Samples, Count, false, Length);

			TArray<int32> Ids;
			int32 Prev = From;
			for (const FVector& P : Points)
			{
				const int32 Id = Add(P, Zone);
				Link(Prev, Id);
				Prev = Id;
				Ids.Add(Id);
			}
			Link(Prev, To);
			return Ids;
		}

		int32 Nearest(const TArray<int32>& Candidates, const FVector& P) const
		{
			int32 Best = Candidates.Num() > 0 ? Candidates[0] : 0;
			float BestDist = TNumericLimits<float>::Max();
			for (int32 Id : Candidates)
			{
				const float D = FVector::DistSquared2D(L.Nodes[Id].Location, P);
				if (D < BestDist)
				{
					BestDist = D;
					Best = Id;
				}
			}
			return Best;
		}

		static FVector Polar(float Degrees, float Rx, float Ry, float Z = 0.f)
		{
			const float R = FMath::DegreesToRadians(Degrees);
			return FVector(Rx * FMath::Cos(R), Ry * FMath::Sin(R), Z);
		}

		void Wormholes(int32 A, int32 B)
		{
			Fix(A, EQZSpace::Wormhole);
			Fix(B, EQZSpace::Wormhole);
			L.Nodes[A].Partner = B;
			L.Nodes[B].Partner = A;
		}

		/** Randomizes the types of all spaces that were not fixed by the layout. */
		void AssignTypes(int32 Seed)
		{
			FRandomStream Rng(Seed);
			// Blue, Red, Event, Item, Lucky, BlackHole, Duel
			const int32 Weights[2][7] =
			{
				{ 50, 15, 12, 10, 3, 2, 8 },
				{ 30, 20, 12, 10, 13, 9, 6 }
			};
			const EQZSpace Kinds[7] =
			{
				EQZSpace::Blue, EQZSpace::Red, EQZSpace::Event, EQZSpace::Item, EQZSpace::Lucky, EQZSpace::BlackHole, EQZSpace::Duel
			};

			// junctions and the space after the start are always friendly
			for (int32 i = 0; i < L.Nodes.Num(); ++i)
			{
				if (!L.Nodes[i].bFixedType && L.Nodes[i].Next.Num() > 1)
				{
					Fix(i, EQZSpace::Blue);
				}
			}
			for (int32 N : L.Nodes[L.Start].Next)
			{
				if (!L.Nodes[N].bFixedType)
				{
					Fix(N, EQZSpace::Blue);
				}
			}

			EQZSpace Previous = EQZSpace::Blue;
			for (int32 i = 0; i < L.Nodes.Num(); ++i)
			{
				FQZNode& Node = L.Nodes[i];
				if (Node.bFixedType)
				{
					Previous = Node.Type;
					continue;
				}
				const int32 Zone = FMath::Clamp(Node.Zone, 0, 1);
				int32 Total = 0;
				for (int32 W : Weights[Zone])
				{
					Total += W;
				}
				int32 Roll = Rng.RandRange(0, Total - 1);
				EQZSpace Picked = EQZSpace::Blue;
				for (int32 k = 0; k < 7; ++k)
				{
					if (Roll < Weights[Zone][k])
					{
						Picked = Kinds[k];
						break;
					}
					Roll -= Weights[Zone][k];
				}
				// no two "special" spaces in a row
				if (Picked != EQZSpace::Blue && Picked == Previous)
				{
					Picked = EQZSpace::Blue;
				}
				if ((Picked == EQZSpace::BlackHole || Picked == EQZSpace::Lucky) &&
					(Previous == EQZSpace::BlackHole || Previous == EQZSpace::Lucky))
				{
					Picked = EQZSpace::Blue;
				}
				Node.Type = Picked;
				Previous = Picked;
			}
		}
	};

	void BuildMoon(FQZLayout& L)
	{
		L.Name = TEXT("Mondbasis Selene");
		L.Description = TEXT("Eine gem\u00FCtliche Mondbasis mit Kraterpfad und Basis-Korridor \u2013 perfekt f\u00FCr den Einstieg.");
		L.EventName = TEXT("Mondbeben");
		L.EventDescription = TEXT("Alle 4 Runden bebt der Mond: Der goldene Planet springt und einige Felder ver\u00E4ndern sich.");
		L.EventEvery = 4;
		L.Theme = EQZTheme::Moon;
		L.Accent = FLinearColor(0.55f, 0.75f, 1.f);

		FQZBuilder B(L);
		const TArray<int32> Ring = B.Loop(34, [](float T)
		{
			const float A = T * 2.f * PI;
			return FVector(2500.f * FMath::Cos(A) + 120.f * FMath::Cos(3.f * A), 1700.f * FMath::Sin(A), 40.f * FMath::Sin(3.f * A));
		});
		L.Start = Ring[0];
		B.Fix(L.Start, EQZSpace::Start);
		B.Fix(B.Nearest(Ring, FQZBuilder::Polar(180.f, 2500.f, 1700.f)), EQZSpace::Shop);

		// "Kraterrand": a longer, riskier detour on the outside
		{
			const int32 From = B.Nearest(Ring, FQZBuilder::Polar(48.f, 2500.f, 1700.f));
			const int32 To = B.Nearest(Ring, FQZBuilder::Polar(118.f, 2500.f, 1700.f));
			const FVector Mid = (L.Nodes[From].Location + L.Nodes[To].Location) * 0.5f;
			B.Bridge(From, To, Mid.GetSafeNormal2D() * 1200.f, 120.f, 1);
		}
		// "Basis-Korridor": a shortcut right through the base, with a second station in the middle
		{
			const int32 From = B.Nearest(Ring, FQZBuilder::Polar(140.f, 2500.f, 1700.f));
			const int32 To = B.Nearest(Ring, FQZBuilder::Polar(320.f, 2500.f, 1700.f));
			const TArray<int32> Path = B.Bridge(From, To, FVector(0.f, 250.f, 0.f), 60.f, 0);
			if (Path.Num() > 2)
			{
				B.Fix(Path[Path.Num() / 2], EQZSpace::Shop);
			}
		}
		B.AssignTypes(7001);
	}

	void BuildAsteroids(FQZLayout& L)
	{
		L.Name = TEXT("Asteroideng\u00FCrtel Ceres");
		L.Description = TEXT("Felder auf schwebenden Felsbrocken, Wurml\u00F6cher quer \u00FCber die Karte und eine wackelige Kometenbr\u00FCcke.");
		L.EventName = TEXT("Meteoritenschauer");
		L.EventDescription = TEXT("Alle 3 Runden schlagen Meteoriten ein und verwandeln blaue Felder in rote.");
		L.EventEvery = 3;
		L.Theme = EQZTheme::Asteroids;
		L.Accent = FLinearColor(1.f, 0.6f, 0.3f);

		FQZBuilder B(L);
		const TArray<int32> Ring = B.Loop(38, [](float T)
		{
			const float A = T * 2.f * PI;
			return FVector(2800.f * FMath::Cos(A) + 250.f * FMath::Cos(3.f * A), 2000.f * FMath::Sin(A),
				220.f * FMath::Sin(2.f * A) + 120.f * FMath::Cos(5.f * A));
		});
		L.Start = Ring[0];
		B.Fix(L.Start, EQZSpace::Start);
		B.Fix(B.Nearest(Ring, FQZBuilder::Polar(205.f, 2800.f, 2000.f)), EQZSpace::Shop);

		// "Kometenbruecke": arcs high over the middle of the belt
		{
			const int32 From = B.Nearest(Ring, FQZBuilder::Polar(30.f, 2800.f, 2000.f));
			const int32 To = B.Nearest(Ring, FQZBuilder::Polar(160.f, 2800.f, 2000.f));
			const FVector Mid = (L.Nodes[From].Location + L.Nodes[To].Location) * 0.5f;
			B.Bridge(From, To, -Mid.GetSafeNormal2D() * 900.f, 520.f, 1);
		}
		// "Truemmerfeld": outside detour
		{
			const int32 From = B.Nearest(Ring, FQZBuilder::Polar(245.f, 2800.f, 2000.f));
			const int32 To = B.Nearest(Ring, FQZBuilder::Polar(318.f, 2800.f, 2000.f));
			const FVector Mid = (L.Nodes[From].Location + L.Nodes[To].Location) * 0.5f;
			B.Bridge(From, To, Mid.GetSafeNormal2D() * 1350.f, -150.f, 1);
		}
		B.Wormholes(B.Nearest(Ring, FQZBuilder::Polar(95.f, 2800.f, 2000.f)), B.Nearest(Ring, FQZBuilder::Polar(282.f, 2800.f, 2000.f)));
		B.Wormholes(B.Nearest(Ring, FQZBuilder::Polar(178.f, 2800.f, 2000.f)), B.Nearest(Ring, FQZBuilder::Polar(350.f, 2800.f, 2000.f)));
		B.AssignTypes(7002);
	}

	void BuildBlackHole(FQZLayout& L)
	{
		L.Name = TEXT("Ereignishorizont");
		L.Description = TEXT("Zwei Ringe um ein Schwarzes Loch. Der innere Ring lockt mit Kometen \u2013 und mit dem Abgrund.");
		L.EventName = TEXT("Raum-Zeit-Riss");
		L.EventDescription = TEXT("Alle 3 Runden rei\u00DFt die Raumzeit: Der F\u00FChrende und der Letzte tauschen die Pl\u00E4tze.");
		L.EventEvery = 3;
		L.Theme = EQZTheme::BlackHole;
		L.Accent = FLinearColor(0.75f, 0.35f, 1.f);

		FQZBuilder B(L);
		const TArray<int32> Outer = B.Loop(42, [](float T)
		{
			const float A = T * 2.f * PI;
			return FVector(2700.f * FMath::Cos(A), 2700.f * FMath::Sin(A), 60.f * FMath::Sin(3.f * A));
		});
		const TArray<int32> Inner = B.Loop(24, [](float T)
		{
			const float A = T * 2.f * PI;
			return FVector(1500.f * FMath::Cos(A), 1500.f * FMath::Sin(A), 160.f + 40.f * FMath::Sin(4.f * A));
		}, 1);
		L.Start = Outer[0];
		B.Fix(L.Start, EQZSpace::Start);
		B.Fix(B.Nearest(Outer, FQZBuilder::Polar(100.f, 2700.f, 2700.f)), EQZSpace::Shop);
		B.Fix(B.Nearest(Outer, FQZBuilder::Polar(280.f, 2700.f, 2700.f)), EQZSpace::Shop);

		// ramps in
		B.Bridge(B.Nearest(Outer, FQZBuilder::Polar(25.f, 2700.f, 2700.f)), B.Nearest(Inner, FQZBuilder::Polar(38.f, 1500.f, 1500.f)), FVector::ZeroVector, 40.f, 1);
		B.Bridge(B.Nearest(Outer, FQZBuilder::Polar(205.f, 2700.f, 2700.f)), B.Nearest(Inner, FQZBuilder::Polar(218.f, 1500.f, 1500.f)), FVector::ZeroVector, 40.f, 1);
		// ramps out
		B.Bridge(B.Nearest(Inner, FQZBuilder::Polar(135.f, 1500.f, 1500.f)), B.Nearest(Outer, FQZBuilder::Polar(150.f, 2700.f, 2700.f)), FVector::ZeroVector, 40.f, 1);
		B.Bridge(B.Nearest(Inner, FQZBuilder::Polar(315.f, 1500.f, 1500.f)), B.Nearest(Outer, FQZBuilder::Polar(330.f, 2700.f, 2700.f)), FVector::ZeroVector, 40.f, 1);
		B.AssignTypes(7003);
	}

	void BuildSun(FQZLayout& L)
	{
		L.Name = TEXT("Sonnenschmiede Helios");
		L.Description = TEXT("Eine Werft rund um eine kleine Sonne. Die Korona-Abk\u00FCrzungen sind schnell \u2013 aber hei\u00DF.");
		L.EventName = TEXT("Sonneneruption");
		L.EventDescription = TEXT("Alle 4 Runden bricht die Sonne aus: Wer auf einer Korona-Abk\u00FCrzung steht, verliert 5 M\u00FCnzen.");
		L.EventEvery = 4;
		L.Theme = EQZTheme::Sun;
		L.Accent = FLinearColor(1.f, 0.55f, 0.15f);

		FQZBuilder B(L);
		const TArray<int32> Ring = B.Loop(41, [](float T)
		{
			const float A = T * 2.f * PI;
			return FVector(3000.f * FMath::Cos(A), 2200.f * FMath::Sin(A), 50.f * FMath::Sin(2.f * A));
		});
		L.Start = Ring[0];
		B.Fix(L.Start, EQZSpace::Start);
		B.Fix(B.Nearest(Ring, FQZBuilder::Polar(180.f, 3000.f, 2200.f)), EQZSpace::Shop);

		auto Corona = [&B, &L, &Ring](const FVector& FromP, const FVector& ToP, float BulgeX)
		{
			const TArray<int32> Path = B.Bridge(B.Nearest(Ring, FromP), B.Nearest(Ring, ToP), FVector(BulgeX, 0.f, 0.f), 90.f, 1);
			for (int32 Id : Path)
			{
				L.Nodes[Id].bSunSide = true;
			}
		};
		Corona(FVector(1270.f, -1995.f, 0.f), FVector(1270.f, 1995.f, 0.f), 250.f);
		Corona(FVector(-1270.f, 1995.f, 0.f), FVector(-1270.f, -1995.f, 0.f), -250.f);
		B.AssignTypes(7004);
	}
}

void QZBuildLayout(int32 BoardId, FQZLayout& Out)
{
	Out = FQZLayout();
	switch (FMath::Clamp(BoardId, 0, QZ::NumBoards - 1))
	{
	case 0: BuildMoon(Out); break;
	case 1: BuildAsteroids(Out); break;
	case 2: BuildBlackHole(Out); break;
	default: BuildSun(Out); break;
	}
}

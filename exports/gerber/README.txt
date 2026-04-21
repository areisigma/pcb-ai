Ten katalog zawiera pliki Gerber wygenerowane przez PCB Agent.

Pliki Gerber to format produkcyjny używany przez zakłady PCB
(np. JLCPCB, PCBWay, Eurocircuits) do wytwarzania płytek drukowanych.

Struktura plików generowanych przez /export/gerber:
  F.Cu.gbr        — warstwa miedzi przednia (Top copper)
  B.Cu.gbr        — warstwa miedzi tylna (Bottom copper)
  F.SilkS.gbr     — opisy elementów przednie (Top silkscreen)
  B.SilkS.gbr     — opisy elementów tylne (Bottom silkscreen)
  F.Mask.gbr      — maska lutownicza przednia (Top soldermask)
  B.Mask.gbr      — maska lutownicza tylna (Bottom soldermask)
  Edge.Cuts.gbr   — kontur płytki (Board outline)
  drill.drl       — plik wiertła (Excellon drill)

Każdy projekt jest eksportowany do osobnego podkatalogu.

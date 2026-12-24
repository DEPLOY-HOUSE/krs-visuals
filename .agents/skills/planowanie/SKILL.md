---
name: planowanie
description: Obowiązkowy plan przed kodem w KRS Visuals - cel, granice, wpływ, ryzyka, decyzje i akceptacja. Użyj przed każdą nietrywialną zmianą, nową funkcją, przebudową, zmianą wersji Minecrafta albo decyzją, czym ma być produkt.
---

# Najpierw plan, potem kod

Nie zmieniaj plików, dopóki plan nie jest zaakceptowany. Czytanie kodu i sprawdzanie sygnatur jest dozwolone od razu.

Bez planu wolno zrobić tylko drobiazg o oczywistym, lokalnym skutku: literówkę, tekst, jedną wartość. Gdy w trakcie okaże się większy, wróć tutaj.

## Krok 1. Ustal, o co chodzi

Najpierw stan pracy: `git remote -v` (`origin` to `DEPLOY-HOUSE/krs-visuals-dev`), `git branch --show-current`, `git status` i otwarte PR-y drugiej osoby (`gh pr list -R DEPLOY-HOUSE/krs-visuals-dev`).

- **Cel**: co gracz zobaczy albo co się poprawi. Jedno, dwa zdania.
- **Rodzaj zmiany**:
  - kod moda (`src/`): idź dalej,
  - decyzja o produkcie (sam mod, paczka `.mrpack`, własny launcher, inna wersja gry): najpierw `docs/decyzje/002-mod-vs-wersja-minecraft.md`. Dopóki ma status „Otwarte”, nie pisz kodu, który ją przesądza.
- **Wpływ**, sprawdzony w kodzie, nie z pamięci:
  - klasy i efekty, których to dotknie (`AGENTS.md`, dział Layout),
  - mixiny: nowe albo zmienione, także zgodność z Sodium,
  - wersja Minecrafta, Yarn i Fabric API (`gradle.properties`); sygnatury przez `bash scripts/mcapi.sh`,
  - klucze konfiguracji: nazwy efektów i ustawień muszą zostać te same,
  - obietnice dla graczy: nowy adres, pakiety, proces, dostęp do plików. To `SECURITY.md` i test `PromisesTest`; najpierw zmiana obietnicy za zgodą autora, nigdy osłabienie testu.
- **Środowisko**: czy budowa lub test wymaga Javy (CI: Temurin 25) albo Codespace (`praca-zespolowa`).
- **Pliki z obietnicami i decyzjami**: czy zmiana wpływa na `SECURITY.md`, `src/main/resources/fabric.mod.json` albo `docs/decyzje/`. Jeśli tak, napisz to w planie.
- **Istniejące decyzje**: przejrzyj `docs/decyzje/`.
- **Praca drugiej osoby**: czy ktoś nie rusza tych samych plików (`praca-zespolowa`).

## Krok 2. Pokaż krótki plan

```
Cel:
Zmieniamy:      konkretne pliki i zachowania
Nie ruszamy:    co zostaje bez zmian
Sprawdzimy:     testy, build, audyt mixinów, co obejrzeć w grze, pomiar fps
Ryzyka:         co może się zepsuć i jak to zauważymy
Pytania:        tylko prawdziwe rozwidlenia
```

Pytaj tylko o to, co zmienia plan i czego nie da się ustalić z kodu lub dokumentów. Do każdego pytania dodaj swoją propozycję. Resztę rozstrzygnij sam i zapisz jako założenie.

Duży pomysł podziel na małe pull requesty, z których każdy działa osobno.

## Krok 3. Zapisz ważną decyzję

Decyzję, którą trudno odwrócić albo o którą ktoś zapyta za miesiąc, zapisz w `docs/decyzje/NNN-nazwa.md` (kolejny numer). Działy: Status, Kontekst, Decyzja, Skutki; dla otwartej także Możliwości. Statusy: Otwarte, Przyjęte, Zastąpione przez NNN. Przyjętej decyzji nie przepisuj: dodaj nową, która ją zastępuje.

Zwykła nowa funkcja nie potrzebuje takiego wpisu.

## Krok 4. Po akceptacji

1. Gałąź ze świeżego `nightly`, według `praca-zespolowa`.
2. Kod. Nowy efekt: skill `nowy-efekt`.
3. Lista zmian, commit i pull request: skill `wersje`.

Gdy plan przestaje pasować do tego, co widzisz w kodzie, zatrzymaj się, powiedz co się zmieniło i popraw plan.

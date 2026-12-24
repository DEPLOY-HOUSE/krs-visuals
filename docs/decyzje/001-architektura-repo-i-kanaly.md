# 001. Dwa repozytoria i trzy kanały

**Status:** Przyjęte (2026-12-24)

## Kontekst

Nad modem pracują dwie osoby na osobnych komputerach, z różnymi modelami AI. Potrzebne są: miejsce na niedokończone próby, codzienna wspólna wersja do testów i publiczne repozytorium, w którym gracz widzi tylko sprawdzony kod. Paczki rozdajemy na Discordzie.

## Decyzja

| Kanał | Repozytorium i gałąź | Paczka |
|---|---|---|
| `dev` / `exp` | `DEPLOY-HOUSE/krs-visuals-dev` (prywatne): `feat/*`, `fix/*`, `exp/*` | brak, tylko CI przy pull requeście |
| `nightly` | `DEPLOY-HOUSE/krs-visuals-dev`, domyślna `nightly` | po każdym merge: wydanie testowe pod tagiem `nightly-latest`, plik `krs-visuals-nightly.jar` |
| `stable` | `DEPLOY-HOUSE/krs-visuals` (publiczne), domyślna `main` | po tagu `vX.Y.Z`: wydanie, plik `krs-visuals.jar` pod stałym linkiem |

- **Jedno drzewo.** Oba repozytoria mają ten sam kod, skille i workflowy. Różni je tylko to, które zdarzenia w nich zachodzą i jakie sekrety są ustawione.
- **Jedna historia.** Zmiany wchodzą do `nightly` przez squash. Promocja do `main` i powrót `main` do `nightly` to zwykły merge, żeby historie się nie rozeszły.
- **Discord.** Nightly wysyła plik jako załącznik, bo linku do prywatnego repozytorium nikt spoza zespołu nie otworzy. Wydanie wysyła publiczny link. Oba powiadomienia są opcjonalne i zależą od sekretu w danym repozytorium. Na darmowym planie sekret w `-dev` jest dostępny dla każdej gałęzi, więc wiadomość z Nightly jest domyślnie wyłączona ([`docs/wydawanie.md`](../wydawanie.md#discord)).

## Skutki

- Historia `nightly` staje się publiczna przy promocji. W `-dev` obowiązują te same zasady: bez sekretów, prywatnych danych i cudzych grafik.
- Zasada „tylko pull request i zielone CI gotowe” na publicznym `main` ma być wymuszona ochroną gałęzi (ustawienia: [`docs/wydawanie.md`](../wydawanie.md#ustawienia-githuba-raz)). W prywatnym repozytorium ochrona gałęzi wymaga płatnego planu organizacji (co najmniej Team); na darmowym jest to umowa między nami.
- Prywatne repozytorium zużywa limit minut GitHub Actions. Jeden merge to CI pull requesta i budowa Nightly; osobnego CI na gałęzi `nightly` nie ma, bo Nightly sprawdza to samo.
- Tag wydania testowego to `nightly-latest`, nie `nightly`, żeby w Gicie nie mylił się z gałęzią.
- Podpisane poświadczenie pochodzenia ma tylko wydanie publiczne. Nightly ma samą sumę SHA-256.

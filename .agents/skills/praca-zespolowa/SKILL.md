---
name: praca-zespolowa
description: Praca dwóch osób na osobnych komputerach nad KRS Visuals - dwa repozytoria, kanały exp/feat, nightly i stable, synchronizacja bez konfliktów. Użyj na początku pracy, przy zakładaniu gałęzi, pobieraniu cudzych zmian, konflikcie albo pytaniu, gdzie coś trafia.
---

# Praca we dwóch

Pracują dwie osoby (Marcel i Kuba), każda na swoim komputerze i z dowolnym modelem AI. Wspólny stan jest tylko na GitHubie. Uzasadnienie układu: `docs/decyzje/001-architektura-repo-i-kanaly.md`.

## Kanały

| Kanał | Gdzie | Co tam jest | Jak trafia |
|---|---|---|---|
| `dev` / `exp` | `DEPLOY-HOUSE/krs-visuals-dev` (prywatne), gałęzie `feat/<temat>`, `fix/<temat>`, `exp/<temat>` | jedna zmiana jednej osoby, żyje krótko | zawsze ze świeżego `nightly` |
| `nightly` | `DEPLOY-HOUSE/krs-visuals-dev`, domyślna gałąź `nightly` | połączona praca z obu komputerów | tylko pull request i zielone „CI gotowe” |
| `stable` | `DEPLOY-HOUSE/krs-visuals` (publiczne), domyślna gałąź `main` | sprawdzony kod i wydania | pull request z `nightly`, zielone CI, tag `vX.Y.Z` (skill `wydanie`) |

Każdy merge do `nightly` buduje świeżą paczkę z linkiem i załącznikiem na Discordzie. `exp/` to próby: do `nightly` idą dopiero po planie i uporządkowaniu albo się je kasuje.

## Pierwsze ustawienie komputera

```sh
git clone --no-tags git@github.com:DEPLOY-HOUSE/krs-visuals-dev.git
cd krs-visuals-dev
git remote add --no-tags stable git@github.com:DEPLOY-HOUSE/krs-visuals.git
git config --add remote.stable.fetch 'refs/tags/v*:refs/tags/v*'
git fetch stable
gh repo set-default DEPLOY-HOUSE/krs-visuals-dev
```

`origin` to repozytorium prywatne, `stable` publiczne.

**Pułapka:** w `-dev` istnieje i gałąź `nightly`, i tag `nightly` (wydanie testowe). Gdy tag trafi na komputer, sama nazwa `nightly` staje się dwuznaczna. Dlatego klonujemy z `--no-tags`, nie używamy `git fetch --tags` i zawsze piszemy `origin/nightly`. Jeśli tag już jest: `git tag -d nightly`.

## Codziennie

1. **Początek**: `git status`, `git fetch origin`, `gh pr list`. Zobacz, co robi druga osoba.
2. **Gałąź**: `git switch -c feat/<temat> --no-track origin/nightly`. Jedna sprawa na gałąź.
3. **Małe kroki**: małe, samodzielne commity i małe pull requesty, najlepiej na jeden dzień pracy. Pierwszy push rób wcześnie, choćby jako szkic (`gh pr create --draft --base nightly`), żeby druga osoba widziała temat.
4. **Nadążanie za `nightly`**, co najmniej raz dziennie i tuż przed pull requestem:
   - gałąź jeszcze nie wypchnięta: `git fetch origin && git rebase origin/nightly`,
   - gałąź już wypchnięta: `git fetch origin && git merge origin/nightly`. Rebase wymagałby tu `--force`, a tego nie robimy.
5. **Koniec dnia**: `git push -u origin HEAD`. Niewypchnięta praca nie istnieje dla drugiej osoby ani dla jej modelu.

Dalej, od listy zmian do połączenia: skill `wersje`.

## Zasady

- Nikt nie pushuje prosto na `nightly` ani `main`. Bez wyjątków i także wtedy, gdy GitHub na to pozwala.
- Zero `--force` i `--force-with-lease`, także na własnych wypchniętych gałęziach.
- Nie pracujcie naraz w tych samych plikach bez uzgodnienia. Najczęściej zderzają się: `effect/Effects.java`, `util/Pl.java`, `preview/Preview.java`, `krsvisuals.mixins.json`, `CHANGELOG.md`, `gradle.properties`. Zmiany w nich trzymaj małe i łącz szybko.
- Na cudzej gałęzi nie commituj bez zgody. Uwagi zostaw w pull requeście.
- Konflikt rozwiązuj, rozumiejąc obie strony. Nie wybieraj w ciemno „ours” ani „theirs”; gdy nie wiesz, po co jest druga zmiana, zapytaj jej autora. Po konflikcie `./gradlew build`.
- Zepsute `nightly` ma pierwszeństwo przed nową pracą: poprawka albo `git revert` przez pull request.
- `krs-visuals-dev` jest prywatne, ale historia `nightly` stanie się publiczna przy promocji. Sekrety, prywatne dane i cudze grafiki nie trafiają także tam.

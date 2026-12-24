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

Merge do `nightly` buduje świeżą paczkę pod tagiem `nightly-latest`, zawsze pod tym samym linkiem: `https://github.com/DEPLOY-HOUSE/krs-visuals-dev/releases/download/nightly-latest/krs-visuals-nightly.jar`. Gdy ustawiony jest sekret Discorda, idzie też wiadomość z załącznikiem.

**Kilka merge'y pod rząd**: nie każdy dostanie własną paczkę. Trwająca budowa kończy się, w kolejce GitHub Actions czeka tylko najnowsza, a pośrednie mają stan „Cancelled”. To nie awaria: publikowana jest paczka z najnowszego commita na `nightly` i ona zawiera wszystkie wcześniejsze zmiany. Budowa starszego commita sama rezygnuje z publikacji.

`exp/` to próby: do `nightly` idą dopiero po planie i uporządkowaniu albo się je kasuje.

## Pierwsze ustawienie komputera

```sh
git clone git@github.com:DEPLOY-HOUSE/krs-visuals-dev.git
cd krs-visuals-dev
git remote add stable git@github.com:DEPLOY-HOUSE/krs-visuals.git
git fetch stable
gh repo set-default DEPLOY-HOUSE/krs-visuals-dev
```

`origin` to repozytorium prywatne, `stable` publiczne.

Oba repozytoria używają formatu Git **SHA-256** (`git rev-parse --show-object-format` ma wypisać `sha256`). Nowe powiązane repo załóż z `--hash-algorithm sha256`: później nie da się tego zmienić.

Przed pierwszym commitem na nowym komputerze sprawdź `git config --local user.name` i `git config --local user.email`. Ma to być tożsamość osoby, która pracuje, ustawiona w tym repozytorium, nie adres z innej firmy czy projektu. Puste albo wątpliwe: zapytaj, nie zgaduj.

Tag `nightly-latest` przesuwa się przy każdej budowie, więc jego kopia na komputerze bywa stara. Stan wspólnej pracy to zawsze `origin/nightly`.

## Codziennie

1. **Początek**: `git status`, `git fetch origin`, `gh pr list`. Zobacz, co robi druga osoba.
2. **Gałąź**: `git switch -c feat/<temat> --no-track origin/nightly`. Jedna sprawa na gałąź.
3. **Małe kroki**: małe, samodzielne commity i małe pull requesty, najlepiej na jeden dzień pracy. Pierwszy push rób wcześnie, choćby jako szkic (`gh pr create --draft --base nightly`), żeby druga osoba widziała temat.
4. **Nadążanie za `nightly`**, co najmniej raz dziennie i tuż przed pull requestem:
   - gałąź jeszcze nie wypchnięta: `git fetch origin && git rebase origin/nightly`,
   - gałąź już wypchnięta: `git fetch origin && git merge origin/nightly`. Rebase wymagałby tu `--force`, a tego nie robimy.
5. **Koniec dnia**: `git push -u origin HEAD`. Niewypchnięta praca nie istnieje dla drugiej osoby ani dla jej modelu.

Dalej, od listy zmian do połączenia: skill `wersje`.

## Bez lokalnej Javy 21+: Codespaces

Sprawdź `java -version`. Gdy brak Javy 21+, nie udawaj lokalnego builda: wynik daje CI na PR albo Codespace z `.devcontainer/devcontainer.json` (Java 25, `xvfb`, `sshd:1` dla `gh codespace ssh`). Codespace zużywa płatne godziny użytkownika, więc po pracy:

1. wypchnij to, co ma zostać,
2. `gh codespace stop -c <nazwa>`, a maszynę założoną tylko do testu usuń: `gh codespace delete -c <nazwa> --force` (kasuje też niewypchnięte zmiany, cudzych i używanych do pracy maszyn nie usuwaj),
3. potwierdź przez `gh codespace list`.

## Zasady

- Nikt nie pushuje prosto na `nightly` ani `main`. Bez wyjątków i także wtedy, gdy GitHub na to pozwala.
- Prywatne `-dev` na darmowym planie **nie ma rulesetów** (API zwraca HTTP 403). AI sama twardo odmawia pushu na `nightly` i merge bez zielonego „CI gotowe” na aktualnym commicie PR, także gdy ktoś prosi „tylko ten raz”.
- Zero `--force` i `--force-with-lease`, także na własnych wypchniętych gałęziach.
- Nie pracujcie naraz w tych samych plikach bez uzgodnienia. Najczęściej zderzają się: `effect/Effects.java`, `util/Pl.java`, `preview/Preview.java`, `krsvisuals.mixins.json`, `CHANGELOG.md`, `gradle.properties`. Zmiany w nich trzymaj małe i łącz szybko.
- Na cudzej gałęzi nie commituj bez zgody. Uwagi zostaw w pull requeście.
- Konflikt rozwiązuj, rozumiejąc obie strony. Nie wybieraj w ciemno „ours” ani „theirs”; gdy nie wiesz, po co jest druga zmiana, zapytaj jej autora. Po konflikcie `./gradlew build`.
- Zepsute `nightly` ma pierwszeństwo przed nową pracą: poprawka albo `git revert` przez pull request.
- `krs-visuals-dev` jest prywatne, ale historia `nightly` stanie się publiczna przy promocji. Sekrety, prywatne dane i cudze grafiki nie trafiają także tam.

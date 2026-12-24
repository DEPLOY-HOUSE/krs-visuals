---
name: wersje
description: Praca z gitem w KRS Visuals - gałęzie, commity, lista zmian i pull requesty do nightly. Użyj przed zapisaniem zmian, zrobieniem gałęzi, commita, pushem albo pull requestem.
---

# Zmiana od gałęzi do nightly

Codzienna praca toczy się w prywatnym `DEPLOY-HOUSE/krs-visuals-dev` (`origin`), a jej celem jest gałąź `nightly`. Publiczne `DEPLOY-HOUSE/krs-visuals` z gałęzią `main` (kanał `stable`) dostaje kod tylko przy wydaniu. Ustawienie komputera i zasady dla dwóch osób: `praca-zespolowa`. Nietrywialna zmiana ma już zaakceptowany plan: `planowanie`.

1. `git remote -v`: push ma iść do `origin`, czyli `DEPLOY-HOUSE/krs-visuals-dev`, nie do publicznego `stable`. `git config --local user.email`: własny adres, nie obcy. `git status` i `git diff`: czy są tylko zmiany do tego zadania. Cudzych nie cofaj.
2. Gałąź od świeżego nightly: `git fetch origin && git switch -c feat/<temat> --no-track origin/nightly` (poprawka: `fix/<temat>`, próba: `exp/<temat>`). Niezapisane zmiany przechodzą na nową gałąź same.
3. Dopisz `CHANGELOG.md`, dział „Nieopublikowane” (Dodane, Zmienione, Naprawione, Usunięte): po polsku, językiem gracza. Pomiń rzeczy niewidoczne dla gracza.
4. `./gradlew build`, przy zmianie mixinów także `JAVA_TOOL_OPTIONS=-Dkrs.audit=true ./gradlew runClient` (ma wypisać `KRS AUDIT OK`). Przy zmianie w `scripts/`: `python3 -m unittest discover -s scripts -p 'test_*.py'`. Bez lokalnej Javy 21+ nie uruchomisz `./gradlew build` ani audytu: napisz to wprost i oprzyj się na zielonym „CI gotowe” na PR (CI buduje i szuka `KRS AUDIT OK`).
5. Obejrzyj, co trafi do repozytorium: `git diff --cached --stat`. Traktuj to jak publiczne, bo przy wydaniu takie będzie: żadnych kluczy, adresów webhooków, prywatnych ścieżek, e-maili (także w autorach commitów: `git log --format='%ae %ce' origin/nightly..HEAD`), plików z `run/`, cudzych grafik.
6. Commit w stylu Conventional Commits: `feat:`, `fix:`, `perf:`, `docs:`, `test:`, `ci:`, `build:`, `refactor:`, `chore:`.
7. Dociągnij `nightly` (`praca-zespolowa`, „Nadążanie za nightly”), potem `git push -u origin HEAD` i `gh pr create -R DEPLOY-HOUSE/krs-visuals-dev --base nightly --fill`. Sprawdź `gh pr checks --watch`.
8. Po zielonym „CI gotowe”: `gh pr merge --squash --delete-branch`, o ile autor na to pozwolił. Wyjątek: przeniesienie `main` do `nightly` po wydaniu łączymy przez `--merge`.
9. Merge uruchamia Nightly. Sprawdź `gh run list -R DEPLOY-HOUSE/krs-visuals-dev --workflow nightly.yml`, a paczkę obejrzyj w grze: `gh release download nightly-latest -R DEPLOY-HOUSE/krs-visuals-dev -p krs-visuals-nightly.jar`. Przebieg „Cancelled” przy kilku merge'ach naraz jest w porządku, gdy nowszy się udał. Po udanym przebiegu podaj autorowi link (działa dla osób z dostępem do `-dev`): `https://github.com/DEPLOY-HOUSE/krs-visuals-dev/releases/download/nightly-latest/krs-visuals-nightly.jar`.

Nie zapisuj wprost na `main` ani `nightly`. Nie używaj `--force`. Nie omijaj zasad gałęzi ani czerwonego CI. Wydanie to osobny skill: `wydanie`.

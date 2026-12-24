---
name: wydanie
description: Wydanie nowej wersji KRS Visuals (X.Y.Z), czyli promocja nightly z krs-visuals-dev do publicznego krs-visuals, także hotfix, sprawdzenie pobranego pliku i link na Discorda. Użyj, gdy autor prosi o wydanie, release, nową wersję, promocję do stable albo pilną poprawkę wydanej.
---

# Wydanie

Promocja: `DEPLOY-HOUSE/krs-visuals-dev` (`nightly`) → `DEPLOY-HOUSE/krs-visuals` (`main` i tag `vX.Y.Z`).

Wydanie jest publiczne i traktujemy je jak nieodwracalne: tagu `v*` nie przesuwamy ani nie usuwamy. Rób je tylko na prośbę autora. Pełny opis z komendami: `docs/wydawanie.md`; przeczytaj go i trzymaj się go.

Publiczne repo ma aktywne rulesety, których nie omijamy i nie wyłączamy:

- `Protect main (stable)`: PR i „CI gotowe” na aktualnym `main`, bez wyjątków także dla adminów,
- `Protect release tags v*`: tagi tworzą, zmieniają i usuwają tylko admini (mimo to ich nie ruszamy).

1. **Numer.** Przejrzyj „Nieopublikowane” w `CHANGELOG.md` i `git log stable/main..origin/nightly`. Same poprawki: Z. Nowości: Y. Zepsute stare ustawienia albo nowa wersja gry: X. Powiedz autorowi, jaki numer i dlaczego.
2. **Co stanie się publiczne.** Cała ta historia i `git diff stable/main origin/nightly` trafią do publicznego repozytorium. Sprawdź, czy nie ma tam kluczy, prywatnych danych i cudzych grafik. Znalazłeś: zatrzymaj się i powiedz autorowi.
3. **Lista zmian** ma być pełna i zrozumiała dla gracza; staje się opisem wydania.
4. **Przygotowanie**: gałąź `release/X.Y.Z` z `origin/nightly`, `python3 scripts/wersja.py podnies X.Y.Z`, `./gradlew build`, przejrzenie efektów w grze. Pull request do `main` w `DEPLOY-HOUSE/krs-visuals`, łączony zwykłym merge.
5. **Tag** po połączeniu i zielonym „CI gotowe” na `main`: `python3 scripts/wersja.py sprawdz vX.Y.Z`, potem tag z opisem i `git push stable refs/tags/vX.Y.Z`.
6. **Dopilnuj**: `gh run list -R DEPLOY-HOUSE/krs-visuals --workflow release.yml`, `gh run watch <id> -R DEPLOY-HOUSE/krs-visuals --exit-status`. Wydanie nie ruszyło: `gh workflow run release.yml -R DEPLOY-HOUSE/krs-visuals --ref vX.Y.Z`, zawsze na tagu, nigdy na `main`. Kolejny tag wypchnij dopiero po końcu poprzedniego wydania.
7. **Sprawdź to, co dostanie gracz**, na plikach pobranych do pustego folderu:
   - `gh release download vX.Y.Z -R DEPLOY-HOUSE/krs-visuals` i `sha256sum -c SHA256SUMS.txt` (macOS: `shasum -a 256 -c SHA256SUMS.txt`),
   - `gh attestation verify krs-visuals-X.Y.Z.jar --repo DEPLOY-HOUSE/krs-visuals`,
   - stały link `https://github.com/DEPLOY-HOUSE/krs-visuals/releases/latest/download/krs-visuals.jar` oddaje ten sam plik (ta sama suma). Przy poprawce starszej wersji ma zostać na wyższej,
   - gra startuje z pobranym plikiem.
8. **Discord**: gdy w środowisku `discord-release` jest sekret `DISCORD_RELEASE_WEBHOOK`, wiadomość wysyła się sama; sprawdź, czy przyszła. Gdy go nie ma, podaj autorowi gotowy tekst według wzoru niżej. Nie wypisuj adresu webhooka: to hasło.
   - Sekret zapisuje się tylko w środowisku `discord-release` publicznego repo. Najpierw utwórz środowisko i ochronę (**Restrict creations** na tagach `v*`, opcjonalnie Required reviewers), dopiero potem sekret: `docs/wydawanie.md`, dział Discord.
   - `DISCORD_NIGHTLY_WEBHOOK` w `-dev` na planie Free zostaje nieustawiony.

   ```
   **KRS Visuals X.Y.Z**
   <2-3 zdania z listy zmian>
   Pobierz tę wersję: https://github.com/DEPLOY-HOUSE/krs-visuals/releases/download/vX.Y.Z/krs-visuals-X.Y.Z.jar

   Stały link, zawsze najnowsza wersja: https://github.com/DEPLOY-HOUSE/krs-visuals/releases/latest/download/krs-visuals.jar
   ```

   Przy poprawce starszej wersji pomiń stały link.
9. **Przenieś `main` do `nightly`** pull requestem w `-dev`, łączonym zwykłym merge.
10. Podaj autorowi link do wydania i to, co sprawdziłeś.

**Hotfix**: `hotfix/X.Y.Z` od `stable/main`, wpis w liście zmian, dalej tak samo od punktu 4.

**Awaria**: nie usuwaj tagu, nie podmieniaj plików w wydaniu, nie wyłączaj testów. Popraw przyczynę i wydaj kolejny numer Z.

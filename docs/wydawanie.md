# Wydawanie wersji

## Repozytoria i gałęzie

Kod jest jeden, repozytoria są dwa. Dlaczego: [decyzja 001](decyzje/001-architektura-repo-i-kanaly.md).

| Gdzie | Gałąź | Do czego |
|---|---|---|
| `DEPLOY-HOUSE/krs-visuals-dev` (prywatne, `origin`) | `nightly`, domyślna | wspólna bieżąca praca; każdy merge buduje wersję testową |
| | `feat/temat`, `fix/temat`, `exp/temat` | jedna zmiana; z `nightly`, przez pull request do `nightly` |
| `DEPLOY-HOUSE/krs-visuals` (publiczne, `stable`) | `main`, domyślna | tylko to, co wydane albo zaraz wydawane; stąd powstają wydania |
| | `release/X.Y.Z` | przygotowanie wydania; z `nightly` do `main` |
| | `hotfix/X.Y.Z` | pilna poprawka wydanej wersji; z `main` do `main`, potem też do `nightly` |

Jak ustawić komputer z oboma repozytoriami (`origin` i `stable`): [praca zespołowa](../.agents/skills/praca-zespolowa/SKILL.md#pierwsze-ustawienie-komputera).

## Stałe linki

| Co | Link |
|---|---|
| Najnowsze wydanie, do przypięcia na Discordzie | `https://github.com/DEPLOY-HOUSE/krs-visuals/releases/latest/download/krs-visuals.jar` |
| Strona wydań | `https://github.com/DEPLOY-HOUSE/krs-visuals/releases` |
| Wersja testowa, tylko dla osób z dostępem do `-dev` | `https://github.com/DEPLOY-HOUSE/krs-visuals-dev/releases/download/nightly/krs-visuals-nightly.jar` |

Pierwszy link zaczyna działać po pierwszym wydaniu i zawsze prowadzi do najnowszego. `krs-visuals.jar` to ten sam plik co `krs-visuals-X.Y.Z.jar`, tylko pod stałą nazwą. Do folderu `mods` wrzuca się jeden z nich, nie oba.

## Numer wersji

`X.Y.Z` według [SemVer](https://semver.org/lang/pl/):

- **Z**: same poprawki (`1.2.3` → `1.2.4`),
- **Y**: nowe efekty i opcje, stare ustawienia dalej działają (`1.2.3` → `1.3.0`),
- **X**: zmiana, po której stare ustawienia przepadają albo mod wymaga innej wersji gry (`1.2.3` → `2.0.0`).

Jedyne miejsce z numerem to `mod_version` w `gradle.properties`. Zmienia go skrypt, nie ręka.

## Wydanie krok po kroku

Najpierw obejrzyj, co stanie się publiczne. Cała ta historia trafi do publicznego repozytorium:

```sh
git fetch origin && git fetch stable
git log --stat stable/main..origin/nightly
```

Przygotowanie:

```sh
git switch -c release/1.1.0 --no-track origin/nightly
python3 scripts/wersja.py podnies 1.1.0     # numer + dział w CHANGELOG.md
./gradlew build
```

Skrypt wpisuje na dole `CHANGELOG.md` dwa odnośniki z adresem pierwotnego repozytorium i gałęzią `develop`. Popraw je ręcznie na `https://github.com/DEPLOY-HOUSE/krs-visuals/...` i `main`. Potem:

```sh
git commit -am "chore(release): 1.1.0"
git push -u stable release/1.1.0            # od tej chwili publiczne
gh pr create -R DEPLOY-HOUSE/krs-visuals --base main --head release/1.1.0 \
  --title "Wydanie 1.1.0" --body "Promocja nightly do stable. Zmiany: CHANGELOG.md."
```

Gdy „CI gotowe” jest zielone, połącz pull request zwykłym *merge commit* (nie squash). Poczekaj na zielone CI na `main`, a potem:

```sh
git fetch stable && git switch --detach stable/main
python3 scripts/wersja.py sprawdz v1.1.0
git tag -a v1.1.0 -m "KRS Visuals 1.1.0"
git push stable refs/tags/v1.1.0
```

Tag uruchamia [Wydanie](../.github/workflows/release.yml):

1. sprawdza, czy to publiczne repozytorium, czy tag leży na `main` i zgadza się z numerem oraz listą zmian,
2. buduje od zera, puszcza testy i start z grą,
3. liczy sumy SHA-256 i podpisuje poświadczenie pochodzenia,
4. tworzy wydanie z opisem z `CHANGELOG.md` i plikami `krs-visuals-X.Y.Z.jar`, `krs-visuals.jar`, `SHA256SUMS.txt`,
5. wysyła wiadomość na Discorda, jeśli ustawiono sekret.

Gdy tag już jest, a wydanie nie powstało, można je uruchomić ręcznie: Actions → Wydanie → Run workflow na `main`, z nazwą tagu. Kontrole są te same.

Pobierz pliki do pustego folderu i sprawdź je tak, jak zrobi to gracz:

```sh
gh release download v1.1.0 -R DEPLOY-HOUSE/krs-visuals
sha256sum -c SHA256SUMS.txt                  # macOS: shasum -a 256 -c SHA256SUMS.txt
gh attestation verify krs-visuals-1.1.0.jar --repo DEPLOY-HOUSE/krs-visuals
```

Na koniec przenieś wydanie do `nightly`, też zwykłym *merge commit*:

```sh
git fetch origin && git switch -c chore/po-1.1.0 --no-track stable/main
git merge origin/nightly
git push -u origin chore/po-1.1.0
gh pr create -R DEPLOY-HOUSE/krs-visuals-dev --base nightly --head chore/po-1.1.0 \
  --title "chore: po wydaniu 1.1.0" --body "Powrót main do nightly."
```

## Gdy coś pójdzie nie tak

- **Budowa się nie powiodła**: wydanie nie powstało. Tagów `v*` nie przesuwamy ani nie usuwamy, więc popraw kod i wydaj kolejny numer `Z`. Awarię samego GitHuba załatwia „Re-run failed jobs”.
- **Wydana wersja ma poważny błąd**: `hotfix/X.Y.Z` od `stable/main`, nowy numer. Nie podmieniaj pliku w starym wydaniu: suma i poświadczenie przestałyby się zgadzać.
- **Nie przyszła wiadomość na Discorda**: wydanie i tak istnieje. Popraw sekret i uruchom ponownie tylko zadanie „Discord”.

## Nightly

[Nightly](../.github/workflows/nightly.yml) buduje się po każdym merge do `nightly` w `krs-visuals-dev`. Można go też uruchomić ręcznie: Actions → Nightly → Run workflow na domyślnej gałęzi. W publicznym repozytorium nie ma gałęzi `nightly`, więc sam się tam nie uruchamia.

Wynik leży zawsze pod tagiem `nightly` i zastępuje poprzedni: `krs-visuals-<numer>.jar`, ten sam plik jako `krs-visuals-nightly.jar` i `SHA256SUMS.txt`. Numer, np. `1.1.1-nightly.20270115+ab12cd3`, jest wyższy od ostatniego wydania i niższy od następnego.

## Discord

Bez sekretu powiadomienie jest pomijane, reszta działa tak samo.

| Sekret | Repozytorium | Co wysyła |
|---|---|---|
| `DISCORD_NIGHTLY_WEBHOOK` | `DEPLOY-HOUSE/krs-visuals-dev` | wersja, ostatnia zmiana, link i plik `krs-visuals-nightly.jar` w załączniku |
| `DISCORD_RELEASE_WEBHOOK` | `DEPLOY-HOUSE/krs-visuals` | opis wydania i link do pobrania `krs-visuals.jar` |

1. Discord: ustawienia kanału → Integracje → Webhooki → Nowy webhook → Kopiuj adres URL. Dla nightly wybierz kanał, który widzą tylko testerzy: załącznik pobierze każdy, kto widzi kanał.
2. Zapisz go jako sekret. Polecenie zapyta o wartość, więc adres nie zostanie w historii terminala:

```sh
gh secret set DISCORD_NIGHTLY_WEBHOOK -R DEPLOY-HOUSE/krs-visuals-dev
gh secret set DISCORD_RELEASE_WEBHOOK -R DEPLOY-HOUSE/krs-visuals
```

Adres webhooka działa jak hasło: kto go zna, może pisać na kanale. Gdy wycieknie, usuń webhook na Discordzie i zrób nowy. Plik większy niż 10 MB nie zmieści się w załączniku i wtedy idzie sam link.

## Ustawienia GitHuba, raz

- **Publiczne repozytorium, gałąź `main`**: wymagany pull request i sprawdzenie „CI gotowe”, zakaz `force push` i usuwania.
- **Publiczne repozytorium, tagi `v*`**: reguła zakazująca zmiany i usuwania.
- **Środowisko `wydanie`** (Settings → Environments) powstaje przy pierwszym wydaniu. Można dodać w nim osobę, która zatwierdza publikację.
- **`-dev`, gałąź `nightly`**: to samo co na `main`, jeśli plan organizacji na to pozwala.

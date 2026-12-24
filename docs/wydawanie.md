# Wydawanie wersji

## Repozytoria i gałęzie

Kod jest jeden, repozytoria są dwa. Dlaczego: [decyzja 001](decyzje/001-architektura-repo-i-kanaly.md).

| Gdzie | Gałąź | Do czego |
|---|---|---|
| `DEPLOY-HOUSE/krs-visuals-dev` (prywatne, `origin`) | `nightly`, domyślna | wspólna bieżąca praca; merge buduje wersję testową |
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
| Wersja testowa, tylko dla osób z dostępem do `-dev` | `https://github.com/DEPLOY-HOUSE/krs-visuals-dev/releases/download/nightly-latest/krs-visuals-nightly.jar` |

Pierwszy link zaczyna działać po pierwszym wydaniu i zawsze prowadzi do najwyższej wydanej wersji. Wiadomość o konkretnym wydaniu podaje link do pliku z numerem, żeby po latach dalej pobierał tę samą wersję. `krs-visuals.jar` to ten sam plik co `krs-visuals-X.Y.Z.jar`, tylko pod stałą nazwą. Do folderu `mods` wrzuca się jeden z nich, nie oba.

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

Skrypt sam uzupełnia też odnośniki na dole `CHANGELOG.md`. Potem:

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

1. sprawdza, czy to publiczne repozytorium, czy tag leży na `main`, wskazuje na commit, na którym ruszył workflow, i zgadza się z numerem oraz listą zmian,
2. buduje od zera, puszcza testy i start z grą,
3. liczy sumy SHA-256, jeszcze raz porównuje commit tagu i podpisuje poświadczenie pochodzenia,
4. tworzy wydanie z opisem z `CHANGELOG.md` i plikami `krs-visuals-X.Y.Z.jar`, `krs-visuals.jar`, `SHA256SUMS.txt`; jako „Latest” oznacza je i dodaje `krs-visuals.jar` tylko wtedy, gdy żadne opublikowane wydanie nie ma wyższego numeru (sam tag, z którego wydanie nie powstało, się nie liczy),
5. wysyła wiadomość na Discorda, jeśli ustawiono sekret.

Gdy tag już jest, a wydanie nie powstało, uruchom je ręcznie **na tagu**: Actions → Wydanie → Run workflow, w polu „Use workflow from” zakładka Tags i `v1.1.0`, albo:

```sh
gh workflow run release.yml -R DEPLOY-HOUSE/krs-visuals --ref v1.1.0
```

Na gałęzi, także na `main`, workflow odmówi i nie ruszy przy tym kolejki prawdziwych wydań. Poświadczenie zapisuje commit, na którym ruszył workflow, więc tylko uruchomienie na tagu potwierdza prawdziwe pochodzenie pliku. Pozostałe kontrole są te same.

Wydawaj po jednej wersji naraz. Wydania ustawiają się w kolejce, ale GitHub trzyma w niej tylko jedno czekające: trzeci tag wypchnięty w trakcie pierwszego wydania anuluje drugie. Takie anulowane wydanie uruchom ręcznie, jak wyżej.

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
- **Poprawka starszej wersji, gdy jest już wyższa** (np. `1.0.1` po `1.1.0`): takie wydanie nie dostaje oznaczenia „Latest” ani pliku `krs-visuals.jar`, więc stały link dalej prowadzi do `1.1.0`. Discord dostaje tylko link do pliku z numerem.
- **Nie przyszła wiadomość na Discorda**: wydanie i tak istnieje. Popraw sekret i uruchom ponownie tylko zadanie „Discord”.

## Nightly

[Nightly](../.github/workflows/nightly.yml) buduje się po merge do `nightly` w `krs-visuals-dev`. Można go też uruchomić ręcznie: Actions → Nightly → Run workflow na gałęzi `nightly`. Na innej gałęzi i w każdym innym repozytorium, także publicznym, wszystkie jego zadania są pomijane.

Wynik leży zawsze w wydaniu pod tagiem `nightly-latest`: `krs-visuals-<numer>.jar`, ten sam plik jako `krs-visuals-nightly.jar` i `SHA256SUMS.txt`. Wydania nie kasujemy przy podmianie. Najpierw dochodzi nowa paczka z numerem, potem zmienia się plik pod stałą nazwą, a na końcu znikają stare paczki. Zostają dwie: bieżąca i poprzednio opublikowana, na wypadek kłopotów z nową. Którą opublikowano poprzednio, mówi opis wydania: zmienia się dopiero po wysłaniu wszystkich plików, więc resztki po nieudanym przebiegu też znikają.

Sama podmiana `krs-visuals-nightly.jar` trwa chwilę, bo GitHub nie pozwala nadpisać pliku: stary znika tuż przed wysłaniem nowego. Gdy wysyłanie zawiedzie, workflow próbuje trzy razy. Jeśli i to nie pomoże, przebieg jest czerwony, a paczki z numerami dalej można pobrać ze strony wydania; użyj „Re-run failed jobs”.

**Kilka merge'y pod rząd.** Trwająca budowa kończy się, a w kolejce GitHub Actions czeka tylko jedna: każdy następny merge zastępuje czekającą, która dostaje stan „Cancelled”. Tuż przed publikacją workflow porównuje swój commit z gałęzią `nightly` i jeśli jest tam już nowszy, niczego nie publikuje. Dlatego pod stałym linkiem kończy paczka z najnowszego commita na `nightly`, a ponowienie starego przebiegu jej nie cofnie.

Numer, np. `1.1.1-nightly.20270115+ab12cd3`, jest wyższy od ostatniego wydania i niższy od następnego.

## Discord

Bez sekretu powiadomienie jest pomijane, reszta działa tak samo.

| Sekret | Repozytorium | Gdzie go zapisać | Co wysyła |
|---|---|---|---|
| `DISCORD_RELEASE_WEBHOOK` | `DEPLOY-HOUSE/krs-visuals` | środowisko `discord-release` | opis wydania, link do pliku tej wersji, a przy najnowszej także stały link do `krs-visuals.jar` |
| `DISCORD_NIGHTLY_WEBHOOK` | `DEPLOY-HOUSE/krs-visuals-dev` | nigdzie na darmowym planie; od planu Team środowisko `discord-nightly` | wersja, ostatnia zmiana, link i plik `krs-visuals-nightly.jar` w załączniku |

Adres webhooka: Discord, ustawienia kanału → Integracje → Webhooki → Nowy webhook → Kopiuj adres URL. Ma mieć dokładnie postać `https://discord.com/api/webhooks/<numer>/<token>`, bez dopisków na końcu; inny skrypt odrzuci. Działa jak hasło: kto go zna, może pisać na kanale. Gdy wycieknie, usuń webhook na Discordzie i zrób nowy.

### Wydania: `discord-release`

W publicznym repozytorium środowiska i ich reguły działają na darmowym planie. Sama reguła środowiska „tylko tagi `v*`” nie wystarcza: kto może utworzyć taki tag, może go postawić na własnym commicie ze zmienionym workflowem i odczytać sekret. Dlatego najpierw ochrona, dopiero potem sekret:

1. `DEPLOY-HOUSE/krs-visuals` → Settings → Environments → New environment → `discord-release`.
2. **Obowiązkowo: kto tworzy tagi `v*`.** Settings → Rules → Rulesets, reguła dla tagów `v*` z włączonym **Restrict creations**, a obok **Restrict updates** i **Restrict deletions**. Na liście wyjątków (Bypass list) tylko administratorzy repozytorium. Drugie zabezpieczenie, do wyboru: **Required reviewers** w środowisku `discord-release`, wtedy sekret czeka na zatwierdzenie przez wskazaną osobę.
3. Deployment branches and tags → Selected branches and tags → Add rule → typ **Tag**, wzór `v*`. Innych reguł nie dodawaj: wtedy żadna gałąź nie dostanie sekretu.
4. Sekret zapisz w tym środowisku. Polecenie zapyta o wartość, więc adres nie zostanie w historii terminala:

```sh
gh secret set DISCORD_RELEASE_WEBHOOK -R DEPLOY-HOUSE/krs-visuals --env discord-release
```

Nie zapisuj go jako zwykłego sekretu repozytorium ani organizacji (bez `--env`): taki widzi workflow z każdej gałęzi i reguła `v*` go nie chroni.

### Nightly: `discord-nightly`

**Na darmowym planie zostaw `DISCORD_NIGHTLY_WEBHOOK` nieustawiony.** Organizacja jest dziś na darmowym planie, a w prywatnym repozytorium GitHub nie daje wtedy ani sekretów środowisk, ani reguł środowisk, ani reguł gałęzi. Nazwa `discord-nightly` w workflowie niczego wtedy nie chroni. Bez sekretu paczka i tak powstaje, brakuje tylko wiadomości.

Innego bezpiecznego miejsca na ten sekret na darmowym planie nie ma: zapisany gdziekolwiek w `-dev` jest dostępny dla workflowu z każdej gałęzi, czyli dla każdego, kto może tam zrobić push. Ustawienie go oznacza świadomą zgodę na taki dostęp.

Od planu Team: utwórz środowisko `discord-nightly` z regułą typu **Branch** i wzorem `nightly`, a potem zapisz sekret w tym środowisku:

```sh
gh secret set DISCORD_NIGHTLY_WEBHOOK -R DEPLOY-HOUSE/krs-visuals-dev --env discord-nightly
```

Wybierz kanał, który widzą tylko testerzy: załącznik pobierze każdy, kto widzi kanał. Plik większy niż 10 MB nie zmieści się w załączniku i wtedy idzie sam link.

## Ustawienia GitHuba, raz

- **Publiczne repozytorium, gałąź `main`**, reguła „Protect main (stable)”: wymagany pull request i sprawdzenie „CI gotowe” na aktualnym `main`, zakaz `force push` i usuwania.
- **Publiczne repozytorium, tagi `v*`**, reguła „Protect release tags v*”: tworzyć, zmieniać i usuwać mogą tylko administratorzy. Administratorom GitHub nie przeszkodzi, więc zasada „tagu nie przesuwamy” zależy od nich.
- **Środowisko `wydanie`** (Settings → Environments, publiczne repozytorium) powstaje przy pierwszym wydaniu. Można dodać w nim osobę, która zatwierdza publikację, i regułę tagów `v*`.
- **Środowiska `discord-release` i `discord-nightly`**: [Discord](#discord). Utwórz je przed zapisaniem sekretów. Środowisko, które powstało samo przy pierwszym uruchomieniu, nie ma żadnych reguł.
- **`-dev`, gałąź `nightly`**: na darmowym planie GitHub nie daje reguł w prywatnym repozytorium, więc pull request i zielone „CI gotowe” to umowa między nami. Od planu Team ustaw to samo co na `main`.

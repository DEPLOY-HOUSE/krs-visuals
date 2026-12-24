# 002. Sam mod czy cała paczka z Minecraftem

**Status:** Otwarte / Do decyzji

## Kontekst

Dziś KRS Visuals to jeden plik `.jar` dla Fabric. Gracz sam instaluje Fabric Loader i Fabric API. Pojawia się pytanie, czy dawać coś prostszego: gotową paczkę albo własny launcher, czyli „naszą wersję Minecrafta”.

## Możliwości

| | A. Mod Fabric (`.jar`) | B. Paczka `.mrpack` | C. Własny launcher |
|---|---|---|---|
| Co dostaje gracz | plik do folderu `mods` | plik do importu w launcherze, np. Modrinth App lub Prism Launcher | program, który instaluje i uruchamia wszystko |
| Zalety | najprostszy, działa z innymi modami, tak jest teraz | jedno kliknięcie, zgodny zestaw modów i ustawień | pełna kontrola nad wyglądem i aktualizacją |
| Wady | gracz sam ustawia Fabric | utrzymanie zestawu, licencje każdego dołączonego moda | osobny duży produkt: logowanie Microsoft, aktualizacje, podpisywanie, bezpieczeństwo kont |
| Koszt dla nas | bez zmian | mały | bardzo duży |

## Ograniczenia, których nie obchodzimy

- [EULA Minecrafta](https://www.minecraft.net/eula) nie pozwala rozdawać gry. Nie publikujemy klienta (`client.jar`), plików i zasobów Mojanga ani zmienionej gry, w żadnym repozytorium, wydaniu ani na Discordzie.
- Paczka `.mrpack` zawiera listę plików z adresami i sumami oraz nasze ustawienia. Grę pobiera launcher gracza z serwerów Mojanga, na jego koncie.
- Cudzy mod w paczce: tylko gdy pozwala na to jego licencja, najlepiej przez adres do oficjalnego pliku.
- Nazwa i grafika nie mogą sugerować oficjalnego produktu Mojanga.
- Obietnice z [`SECURITY.md`](../../SECURITY.md) (mod nie czyta kont ani tokenów) dotyczą moda. Launcher musiałby logować gracza, więc potrzebowałby osobnych zasad i osobnego repozytorium.

Przed wyborem B lub C sprawdź aktualną treść EULA i zasad użycia marki. Ten dokument nie jest poradą prawną.

## Zasada do czasu decyzji: rozdzielone warstwy

- `src/` to tylko mod. Nie wie, czy uruchomiła go paczka, czy launcher, i działa bez nich.
- Paczka, jeśli powstanie, trafi do osobnego folderu (np. `paczka/`) i będzie używać gotowego `.jar` z wydania. Launcher: osobne repozytorium.
- Budowa i wydanie moda nie zależą od paczki ani launchera.
- Nie dodajemy kodu „na zapas” pod B lub C.

## Co trzeba rozstrzygnąć

1. Dla kogo to jest: gracze, którzy mają już swoje mody, czy ktoś, kto instaluje pierwszy raz?
2. Czy instalacja Fabric to dziś prawdziwa przeszkoda? Policzyć pytania na Discordzie.
3. Jeśli paczka: jakie mody poza Fabric API i kto pilnuje ich zgodności?

**Propozycja robocza, niezatwierdzona:** zostać przy A, a B dodać dopiero, gdy odpowiedź na pytanie 2 będzie twierdząca.

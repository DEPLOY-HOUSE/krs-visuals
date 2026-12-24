# API wersji dla strony

Opis trzech plików JSON na GitHub Pages, odświeżanych po każdym wydaniu i każdym nightly. Nie potrzeba klucza, można je czytać z przeglądarki (CORS jest otwarty), nie mają limitu zapytań API GitHuba.

> **Jeszcze nie działa.** Pod `deploy-house.github.io` nic na razie nie leży: w tym repozytorium nie ma workflowu, który publikuje te pliki, a GitHub Pages jest wyłączone. Pliki tworzy `python3 scripts/wersja.py api`. Do tego czasu używaj [stałego linku do pobrania](wydawanie.md#stałe-linki).

| Adres | Co zawiera |
|---|---|
| `https://deploy-house.github.io/krs-visuals/api/latest.json` | najnowsze wydanie |
| `https://deploy-house.github.io/krs-visuals/api/versions.json` | wszystkie wydania, od najnowszego |
| `https://deploy-house.github.io/krs-visuals/api/nightly.json` | wersja testowa |

```json
{
  "schema": 1,
  "released": true,
  "requires": { "minecraft": "1.21.11", "loader": "fabric", "loaderVersion": "0.17.3", "java": 21 },
  "release": {
    "version": "1.0.0",
    "tag": "v1.0.0",
    "date": "2026-12-24T12:00:00Z",
    "page": "https://github.com/DEPLOY-HOUSE/krs-visuals/releases/tag/v1.0.0",
    "file": "krs-visuals-1.0.0.jar",
    "download": "https://github.com/DEPLOY-HOUSE/krs-visuals/releases/download/v1.0.0/krs-visuals-1.0.0.jar",
    "size": 5000000,
    "sha256": "…",
    "notes": "opis zmian w Markdownie"
  }
}
```

- Przed pierwszym wydaniem `released` to `false`, a `release` to `null`.
- `sha256` może być `null`.
- Dopóki zmiany tylko dodają pola, `schema` zostaje `1`.
- GitHub trzyma kopię plików do 10 minut, więc nowa wersja może pojawić się z takim opóźnieniem.
- `notes` to tekst: przed wstawieniem do strony przepuść go przez bezpieczny renderer Markdownu, nie przez `innerHTML`.

## Przycisk pobierania

```html
<a id="pobierz" href="https://github.com/DEPLOY-HOUSE/krs-visuals/releases">Pobierz KRS Visuals</a>
<script type="module">
  const a = document.getElementById('pobierz');
  try {
    const r = await fetch('https://deploy-house.github.io/krs-visuals/api/latest.json');
    const { release } = await r.json();
    if (release) {
      a.href = release.download;
      a.textContent = `Pobierz ${release.version}`;
    } else {
      a.textContent = 'Już niebawem';
    }
  } catch {
    // bez odpowiedzi zostaje odnośnik do listy wydań
  }
</script>
```

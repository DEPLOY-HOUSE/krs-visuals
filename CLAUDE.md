@AGENTS.md

Skille leżą w `.agents/skills/` (jedno źródło dla wszystkich modeli); `.claude/skills` to tylko symlink do tego folderu. Gdy na Windowsie symlink się nie utworzył i skilli nie widać, czytaj je wprost z `.agents/skills/<nazwa>/SKILL.md` albo usuń plik `.claude\skills` i w `cmd`, w głównym folderze repozytorium, wpisz `mklink /J .claude\skills .agents\skills`. Tej podmiany nie commituj.

#!/usr/bin/env bash
# PostToolUse (Edit|Write): po zmianie pliku .py w tests/ uruchamia na nim pytest.
# Przy niepowodzeniu zwraca JSON z additionalContext, żeby agent zobaczył wynik testów.
# --no-cov: próg pokrycia 90% dotyczy całego zestawu, dla jednego pliku dawałby fałszywe błędy.
# Wymaga jq; bez niego hook nic nie robi. Brak uv trafia do agenta jako błąd.

command -v jq >/dev/null 2>&1 || exit 0

file=$(jq -r '.tool_input.file_path // empty')
root="${CLAUDE_PROJECT_DIR:-$PWD}"
rel="${file#"$root"/}"

[[ "$rel" == tests/*.py && -f "$root/$rel" ]] || exit 0

cd "$root" || exit 0

out=$(uv run pytest --no-cov "$rel" 2>&1)
status=$?

# 5 = pytest nie znalazł testów (np. conftest.py), to nie jest błąd
if [[ $status -ne 0 && $status -ne 5 ]]; then
  jq -n --arg msg "pytest nie przeszedł po edycji ${rel} (kod ${status}):
$(tail -c 8000 <<<"$out")" \
    '{hookSpecificOutput: {hookEventName: "PostToolUse", additionalContext: $msg}}'
fi

exit 0

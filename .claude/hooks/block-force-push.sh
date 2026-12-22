#!/usr/bin/env bash
# PreToolUse (Bash): blokuje wymuszony push (--force, --force-with-lease, -f, +refspec).
# Exit 2 = blokada wywołania, a stderr wraca do Claude'a jako powód.
# Polecenie analizuje block_force_push.py, więc sam cytat (np. w echo) przechodzi.
# To zabezpieczenie przed pomyłką, nie pełna ochrona: aliasy i skrypty go omijają.

input=$(cat)

python3 -I "$(dirname "$0")/block_force_push.py" <<<"$input" 2>/dev/null
status=$?

# Parser zawiódł (brak python3, niedomknięty cudzysłów): ostrożnie szukamy w całym tekście.
if [[ $status -ne 0 && $status -ne 2 ]]; then
  status=0
  grep -Eq 'git[^;&|]*[[:space:]]push[^;&|]*[[:space:]](--force|-[[:alnum:]]*f|\+)' <<<"$input" &&
    status=2
fi

if [[ $status -eq 2 ]]; then
  echo "Zablokowano: wymuszony push (git push --force) może nadpisać historię na zdalnym repozytorium. Użyj zwykłego 'git push'; jeśli nadpisanie jest konieczne, wykonaj je samodzielnie w terminalu." >&2
  exit 2
fi

exit 0

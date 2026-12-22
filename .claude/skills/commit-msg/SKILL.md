---
name: commit-msg
description: Analizuje zmiany z indeksu (git diff --staged) i proponuje komunikat commita w konwencji Conventional Commits. Nie wykonuje commita.
disable-model-invocation: true
allowed-tools: Bash(git diff *)
---

## Instrukcje

1. Uruchom `git diff --staged --stat`, a potem `git diff --staged -- . ':!uv.lock' ':!frontend/package-lock.json'`.
2. Jeśli nic nie jest dodane do indeksu, napisz o tym, zasugeruj `git add <pliki>` i zakończ.
   Nie analizuj zmian spoza indeksu i niczego sam nie dodawaj.
3. Zaproponuj komunikat w konwencji Conventional Commits:

   ```
   <typ>(<opcjonalny zakres>): <krótki opis>

   <opcjonalna treść: co i dlaczego>
   ```

   - Typy: `feat`, `fix`, `docs`, `test`, `chore`, `refactor`.
   - Zakres tylko wtedy, gdy zmiana dotyczy jednego obszaru, np. `frontend`.
   - Nagłówek: tryb rozkazujący, bez kropki na końcu, najwyżej 72 znaki.
   - Zmiana łamiąca zgodność: `!` po typie lub zakresie i stopka `BREAKING CHANGE:`.
   - Bez `Co-Authored-By` i stopek o Claude.
4. Jeśli w indeksie są niezwiązane ze sobą zmiany, zaproponuj podział na osobne commity.
5. Pokaż propozycję w bloku kodu. **Nie uruchamiaj `git commit`, `git add` ani `git push`.**
   Decyzję podejmuje użytkownik.

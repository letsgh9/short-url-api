"""Sprawdza, czy polecenie z wejścia hooka PreToolUse to wymuszony `git push`.

Kod wyjścia: 2 = blokować, 0 = przepuścić. Inny kod (np. błąd parsowania) obsługuje
block-force-push.sh, który wtedy szuka wzorca w całym tekście.
"""

import json
import re
import shlex
import sys

PUNCTUATION = "();<>|&\n"
# słowa, po których dopiero stoi właściwe polecenie
PREFIXES = {"sudo", "env", "command", "exec", "nohup", "time", "timeout", "xargs"}
KEYWORDS = {"then", "do", "else", "elif", "if", "while", "until", "{", "!"}
SHELLS = {"bash", "sh", "zsh"}
FORCE = re.compile(r"--force(-with-lease|-if-includes)?(=.*)?|-[A-Za-z0-9]*f[A-Za-z0-9]*|\+.+")


def split_commands(command: str) -> list[list[str]]:
    lexer = shlex.shlex(command.replace("\\\n", ""), posix=True, punctuation_chars=PUNCTUATION)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""  # komentarz shlex zjadałby też koniec linii
    commands: list[list[str]] = [[]]
    for token in lexer:
        if token and all(char in PUNCTUATION for char in token):
            commands.append([])
        else:
            commands[-1].append(token)
    return [words for words in commands if words]


def strip_prefixes(words: list[str]) -> list[str]:
    wrapped = False
    while words:
        word = words[0]
        if word in PREFIXES:
            wrapped = True
        elif not (
            word in KEYWORDS
            or re.match(r"[A-Za-z_]\w*=", word)
            or (wrapped and re.match(r"-|\d", word))  # opcje sudo, limit czasu timeout
        ):
            break
        words = words[1:]
    return words


def is_force_push(command: str) -> bool:
    for words in split_commands(command):
        words = strip_prefixes(words)
        if not words:
            continue
        program, args = words[0].lstrip("`").rsplit("/", 1)[-1], words[1:]
        if program == "eval" and is_force_push(" ".join(args)):
            return True
        if program in SHELLS:
            for i, arg in enumerate(args[:-1]):
                if re.fullmatch(r"-[a-z]*c", arg) and is_force_push(args[i + 1]):
                    return True
        if program != "git":
            continue
        while args and args[0].startswith("-"):  # opcje globalne gita
            args = args[2:] if args[0] in ("-C", "-c") else args[1:]
        if args[:1] == ["push"] and any(FORCE.fullmatch(a.rstrip("`")) for a in args[1:]):
            return True
    return False


if __name__ == "__main__":
    sys.exit(2 if is_force_push(json.load(sys.stdin)["tool_input"]["command"]) else 0)

import json
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).parents[1] / ".claude" / "hooks" / "block-force-push.sh"


def run_hook(command: str) -> int:
    payload = json.dumps({"tool_input": {"command": command}})
    return subprocess.run(
        ["bash", str(HOOK)], input=payload, text=True, capture_output=True
    ).returncode


@pytest.mark.parametrize(
    "command",
    [
        "git push --force",
        "git push -f origin main",
        'git push "--force"',
        "git -C /x push --force-with-lease",
        "git push origin +main",
        "cd a && git push -uf origin x",
        "echo ok\ngit push -f",
        "sudo -E git push -f",
        "GIT_TRACE=1 timeout 30 git push --force",
        'bash -c "git push -f"',
        "echo $(git push --force)",
        "git push -f # don't",  # niedomknięty cudzysłów: ścieżka awaryjna
    ],
)
def test_blocks_force_push(command):
    assert run_hook(command) == 2


@pytest.mark.parametrize(
    "command",
    [
        'echo "git push --force"',
        'git commit -m "docs: opisz git push --force"',
        'grep -r "git push -f" .',
        "git push",
        "git push --follow-tags",
        "git push && rm -f x",
        "git fetch --force",
    ],
)
def test_allows_other_commands(command):
    assert run_hook(command) == 0

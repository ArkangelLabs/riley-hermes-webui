"""Regression tests for Honcho dependency in Docker WebUI venv."""
import pathlib


REPO_ROOT = pathlib.Path(__file__).parent.parent
INIT_SH = (REPO_ROOT / "docker_init.bash").read_text(encoding="utf-8")
REQUIREMENTS_TXT = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")


def test_docker_init_installs_honcho_distribution():
    assert "uv pip show honcho-ai" in INIT_SH
    assert '"honcho-ai>=2.0.1,<3"' in INIT_SH
    assert 'uv pip install "${_honcho_client_requirement}"' in INIT_SH


def test_honcho_install_runs_after_fast_restart_guard():
    deps_guard_pos = INIT_SH.find("if [ -f /app/venv/.deps_installed ]; then")
    assert deps_guard_pos != -1, ".deps_installed fast-restart guard not found"

    expected_sequence = "\nensure_honcho_client_docker_dependency\n"
    call_after_guard_pos = INIT_SH.find(expected_sequence, deps_guard_pos)
    assert call_after_guard_pos != -1, (
        "honcho-ai install check must run outside the .deps_installed guard "
        "so old Docker venvs self-heal on fast restart"
    )


def test_honcho_dependency_stays_docker_specific():
    assert "honcho-ai" not in REQUIREMENTS_TXT

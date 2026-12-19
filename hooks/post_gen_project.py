import shutil
import subprocess


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True)


if shutil.which("git") is None:
    print("Предупреждение: git не найден, репозиторий не создан.")
else:
    git("init", "-b", "main")
    git("add", ".")
    result = git("commit", "-m", "Initial commit")
    if result.returncode != 0:
        print(
            "Предупреждение: первый коммит не создан. "
            "Настройте git config user.name и user.email и закоммитьте вручную.\n"
            + result.stderr.strip()
        )

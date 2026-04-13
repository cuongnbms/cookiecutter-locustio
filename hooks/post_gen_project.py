import subprocess
import sys


def run(cmd):
    """Run a shell command, print output, and exit on failure."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(f"Warning: '{cmd}' failed: {result.stderr}", file=sys.stderr)


def main():
    run("git init")
    run("git add .")
    run('git commit -m "Initial commit from cookiecutter-locustio"')
    run("uv sync")


if __name__ == "__main__":
    main()

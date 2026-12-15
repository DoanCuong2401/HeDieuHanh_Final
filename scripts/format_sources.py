"""Run clang-format, retaining Never semantics on older boolean-only releases."""

from pathlib import Path
import subprocess
import sys
import tempfile
import os


def main():
    root = Path(__file__).resolve().parents[1]
    formatter = os.environ.get("CLANG_FORMAT", "clang-format-18")
    probe = subprocess.run([formatter, "--style=file", "--dump-config"],
                           cwd=root, text=True, capture_output=True)
    style = "file"
    if probe.returncode:
        if "ReflowComments: Never" not in probe.stderr or "invalid boolean" not in probe.stderr:
            sys.stderr.write(probe.stderr)
            raise SystemExit(probe.returncode)
        # Only this documented enum-to-boolean compatibility translation is
        # permitted. Never ignore other configuration/formatting failures.
        config = (root / ".clang-format").read_text()
        print("clang-format compatibility: Never -> false; BreakAfterReturnType -> AlwaysBreakAfterReturnType")
        with tempfile.TemporaryDirectory(prefix=".format-", dir=root) as directory:
            path = Path(directory) / ".clang-format"
            path.write_text(config.replace("ReflowComments: Never", "ReflowComments: false")
                            .replace("BreakAfterReturnType:", "AlwaysBreakAfterReturnType:"))
            subprocess.run([formatter, "--style=file:" + str(path), "-i", *sys.argv[1:]], cwd=root, check=True)
        return
    subprocess.run([formatter, "--style=" + style, "-i", *sys.argv[1:]], cwd=root, check=True)


if __name__ == "__main__":
    main()

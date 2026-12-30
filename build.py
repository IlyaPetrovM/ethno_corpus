#!/usr/bin/env python3
"""Build debug and release Windows executables.

Usage: python build.py [debug|release|all]
Artifacts are written to ``dist/debug/<name>`` and ``dist/release/<name>``.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()


def build(mode: str, build_root: Path = ROOT / "build", dist_root: Path = ROOT / "dist") -> Path:
    release = mode == "release"
    name = f"ethno_corpus_{mode}"
    work_dir = build_root.resolve() / mode
    dist_dir = dist_root.resolve() / mode
    work_dir.mkdir(parents=True, exist_ok=True)
    dist_dir.mkdir(parents=True, exist_ok=True)

    for child in work_dir.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    output_dir = dist_dir / name
    if output_dir.exists():
        shutil.rmtree(output_dir)
    old_exe = dist_dir / f"{name}.exe"
    if old_exe.exists():
        old_exe.unlink()

    command = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--onedir", "--name", name,
        "--workpath", str(work_dir), "--distpath", str(dist_dir),
        "--specpath", str(work_dir), "--optimize", "2" if release else "0",
        "--console" if not release else "--windowed", "main.py",
        "--icon", str(ROOT / "ethno_corpus" / "favicon.ico"),
        "--add-data", f"{ROOT / 'vendor' / 'antiword'};vendor/antiword",
    ]

    # Package __init__ modules use importlib for lazy loading.  PyInstaller
    # cannot infer those module names from the dynamic imports.
    for module in (
        "ethno_corpus.ui.main_window",
        "ethno_corpus.ui.search_widget",
        "ethno_corpus.ui.text_viewer",
        "ethno_corpus.core.document_analyzer",
        "ethno_corpus.core.index_builder",
        "ethno_corpus.core.search_engine",
        "ethno_corpus.core.morphology",
        "ethno_corpus.core.passport_extractor",
    ):
        command.extend(["--hidden-import", module])

    upx = shutil.which("upx")
    if upx:
        command.extend(["--upx-dir", str(Path(upx).parent)])
    elif release:
        print("WARNING: UPX не найден; release использует максимальное встроенное сжатие PyInstaller.")

    print(f"Building {mode}: {' '.join(command)}")
    subprocess.run(command, cwd=ROOT, check=True)
    exe_path = output_dir / f"{name}.exe"
    if not exe_path.exists():
        raise FileNotFoundError(f"PyInstaller не создал {exe_path}")
    print(f"{mode}: {exe_path} ({exe_path.stat().st_size / (1024 * 1024):.1f} MB)")
    return exe_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Сборка debug/release версий ethno_corpus")
    parser.add_argument("mode", choices=("debug", "release", "all"), nargs="?", default="all")
    parser.add_argument("--build-root", type=Path, default=ROOT / "build")
    parser.add_argument("--dist-root", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("PyInstaller не установлен. Установите: pip install pyinstaller", file=sys.stderr)
        return 1
    modes = ("debug", "release") if args.mode == "all" else (args.mode,)
    for mode in modes:
        build(mode, args.build_root, args.dist_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

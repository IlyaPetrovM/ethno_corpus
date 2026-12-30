import sys
import os
import hashlib
import re
from pathlib import Path

if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
    # Program files are replaced during updates. Keep the database and index
    # in the user's profile so an update never overwrites user data.
    _local_app_data = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    USER_DATA_DIR = Path(_local_app_data) / "EthnoCorpusData" if _local_app_data else BASE_DIR / "ethno_corpus_data"
else:
    BASE_DIR = Path(__file__).parent.parent.parent
    USER_DATA_DIR = BASE_DIR / "EthnoCorpusData"

INPUT_DIR = BASE_DIR / "input"
PROCESS_DIR = USER_DATA_DIR
DB_PATH = PROCESS_DIR / "corpus.db"  # legacy/default location
INDEX_DIR = PROCESS_DIR / "whoosh_index"  # legacy/default location
LAST_FOLDER_FILE = USER_DATA_DIR / "last_folder.txt"

# Создать директории если их нет
PROCESS_DIR.mkdir(exist_ok=True)
INDEX_DIR.mkdir(exist_ok=True)

SUPPORTED_FORMATS = {".doc", ".docx", ".txt"}


def project_paths(input_dir: Path):
    """Return the data directory, database and index for a source folder."""
    source = Path(input_dir).expanduser().resolve(strict=False)
    normalized = os.path.normcase(str(source))
    code = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]
    name = re.sub(r"[^A-Za-z0-9А-Яа-я_.-]+", "_", source.name).strip("._") or "archive"
    project_dir = USER_DATA_DIR / f"{name}_{code}"
    return project_dir, project_dir / "corpus.db", project_dir / "whoosh_index"


def save_last_folder(input_dir: Path) -> None:
    LAST_FOLDER_FILE.parent.mkdir(parents=True, exist_ok=True)
    LAST_FOLDER_FILE.write_text(str(Path(input_dir).resolve(strict=False)), encoding="utf-8")


def load_last_folder():
    try:
        value = LAST_FOLDER_FILE.read_text(encoding="utf-8").strip()
    except (FileNotFoundError, OSError):
        return None
    path = Path(value)
    return path if path.is_dir() else None

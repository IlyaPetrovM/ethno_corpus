import sys
import os
from pathlib import Path

if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
    # Program files are replaced during updates. Keep the database and index
    # in the user's profile so an update never overwrites user data.
    _local_app_data = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    USER_DATA_DIR = Path(_local_app_data) / "EthnoCorpusData" if _local_app_data else BASE_DIR / "ethno_corpus_data"
else:
    BASE_DIR = Path(__file__).parent.parent.parent
    USER_DATA_DIR = BASE_DIR / "ethno_corpus_temp"

INPUT_DIR = BASE_DIR / "input"
PROCESS_DIR = USER_DATA_DIR
DB_PATH = PROCESS_DIR / "corpus.db"
INDEX_DIR = PROCESS_DIR / "whoosh_index"

# Создать директории если их нет
PROCESS_DIR.mkdir(exist_ok=True)
INDEX_DIR.mkdir(exist_ok=True)

SUPPORTED_FORMATS = {".doc", ".docx", ".txt"}

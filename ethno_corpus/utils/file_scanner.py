import os
import re
from pathlib import Path
from typing import List, Dict
from .config import INPUT_DIR, SUPPORTED_FORMATS


class FileScanner:
    """!
    @brief Сканер папки документов
    """
    @staticmethod
    def scan_documents(input_dir: Path = None) -> List[Dict[str, any]]:
        """!
        @brief Рекурсивный обход; год/место из имени папки 1-го уровня
        @param input_dir Path?=INPUT_DIR
        @return List[dict{file_path,file_name,location,year,rel_path}] (по году, месту)
        """
        if input_dir is None:
            input_dir = INPUT_DIR

        input_dir = Path(input_dir)
        documents = []

        for root, dirs, files in os.walk(input_dir):
            for file in files:
                if Path(file).suffix.lower() in SUPPORTED_FORMATS:
                    file_path = Path(root) / file

                    # Год извлекаем только из отдельного четырехзначного числа,
                    # похожего на календарный год. Номера вроде 1561 не считаем годом.
                    parts = file_path.relative_to(input_dir).parts
                    location = None
                    year = None

                    if len(parts) > 0:
                        folder_name = parts[0]
                        year_match = re.search(r"(?<!\d)(18\d{2}|19\d{2}|20\d{2}|21\d{2})(?!\d)", folder_name)
                        if year_match:
                            year = int(year_match.group(1))
                            location = (folder_name[:year_match.start()] + " " +
                                        folder_name[year_match.end():]).strip()
                        else:
                            location = folder_name

                    documents.append({
                        "file_path": str(file_path),
                        "file_name": file,
                        "location": location,
                        "year": year,
                        "rel_path": str(file_path.relative_to(input_dir))
                    })

        return sorted(documents, key=lambda x: (x.get("year") or 0, x.get("location") or ""))

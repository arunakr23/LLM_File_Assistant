"""Core file-system tools for the resume assistant project
This module provides 4 core tools required by the assignment:
1) read_file
2) list_files
3) write_file
4) search_in_file
"""

from pathlib import Path
from datetime import datetime
import re


def _format_time(timestamp: float) -> str:
    """Convert a Unix timestamp to a readable date-time string."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def _get_file_metadata(path: Path) -> dict:
    """Return common file metadata in dictionary format."""
    stat_obj = path.stat()
    return {
        "filepath": str(path),
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": stat_obj.st_size,
        "modified_at": _format_time(stat_obj.st_mtime),
    }


def _read_txt(path: Path) -> str:
    """Read text from a .txt file."""
    return path.read_text(encoding="utf-8", errors="ignore")


def _read_pdf(path: Path) -> str:
    """Read text from a .pdf file using pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    all_pages_text = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        all_pages_text.append(page_text)

    return "\n".join(all_pages_text).strip()


def _read_docx(path: Path) -> str:
    """Read text from a .docx file using python-docx."""
    from docx import Document

    doc = Document(str(path))
    lines = []

    for para in doc.paragraphs:
        cleaned = para.text.strip()
        if cleaned:
            lines.append(cleaned)

    return "\n".join(lines).strip()


def read_file(filepath: str) -> dict:
    """Read resume files (.txt, .pdf, .docx) and return structured output."""
    path = Path(filepath)

    # 1) Validate that the file exists.
    if not path.exists() or not path.is_file():
        return {
            "success": False,
            "error": "File not found.",
            "filepath": str(path),
            "content": "",
        }

    # 2) Validate extension support.
    extension = path.suffix.lower()
    supported = {".txt", ".pdf", ".docx"}
    if extension not in supported:
        return {
            "success": False,
            "error": f"Unsupported file type: {extension}",
            "filepath": str(path),
            "content": "",
        }

    # 3) Read content safely.
    try:
        if extension == ".txt":
            content = _read_txt(path)
        elif extension == ".pdf":
            content = _read_pdf(path)
        else:
            content = _read_docx(path)

        return {
            "success": True,
            "message": "File read successfully.",
            **_get_file_metadata(path),
            "content": content,
            "character_count": len(content),
        }

    except Exception as err:
        return {
            "success": False,
            "error": f"Could not read file: {err}",
            "filepath": str(path),
            "content": "",
        }


def list_files(directory: str, extension: str = None) -> list:
    """List files in a folder, optionally filtered by extension."""
    folder = Path(directory)

    # 1) Validate directory.
    if not folder.exists() or not folder.is_dir():
        return [
            {
                "success": False,
                "error": "Directory not found.",
                "directory": str(folder),
            }
        ]

    # 2) Normalize extension filter.
    normalized_extension = None
    if extension:
        normalized_extension = extension.lower().strip()
        if not normalized_extension.startswith("."):
            normalized_extension = "." + normalized_extension

    # 3) Collect file metadata.
    output = []
    for item in folder.iterdir():
        if not item.is_file():
            continue

        if normalized_extension and item.suffix.lower() != normalized_extension:
            continue

        row = _get_file_metadata(item)
        row["success"] = True
        output.append(row)

    # Sort for stable output.
    output.sort(key=lambda x: x["filename"].lower())
    return output


def write_file(filepath: str, content: str) -> dict:
    """Write text to file. Create directories if needed."""
    path = Path(filepath)

    try:
        # 1) Ensure parent folder exists.
        if path.parent and not path.parent.exists():
            path.parent.mkdir(parents=True, exist_ok=True)

        # 2) Write content as UTF-8 text.
        path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "message": "File written successfully.",
            **_get_file_metadata(path),
            "character_count": len(content),
        }

    except Exception as err:
        return {
            "success": False,
            "error": f"Could not write file: {err}",
            "filepath": str(path),
        }


def search_in_file(filepath: str, keyword: str) -> dict:
    """Search keyword in file content (case-insensitive) with context snippets."""
    # 1) Read the file first.
    file_result = read_file(filepath)
    if not file_result.get("success"):
        return {
            "success": False,
            "error": file_result.get("error", "Unable to read file."),
            "filepath": filepath,
            "keyword": keyword,
            "matches": [],
        }

    # 2) Validate keyword.
    cleaned_keyword = keyword.strip()
    if not cleaned_keyword:
        return {
            "success": False,
            "error": "Keyword cannot be empty.",
            "filepath": filepath,
            "keyword": keyword,
            "matches": [],
        }

    content = file_result["content"]
    lower_content = content.lower()
    lower_keyword = cleaned_keyword.lower()

    # 3) Find all matches.
    matches = []
    pattern = re.compile(re.escape(lower_keyword))

    for found in pattern.finditer(lower_content):
        start_index = found.start()
        end_index = found.end()

        # Get nearby text for context.
        context_start = max(0, start_index - 40)
        context_end = min(len(content), end_index + 40)

        matches.append(
            {
                "start_index": start_index,
                "end_index": end_index,
                "matched_text": content[start_index:end_index],
                "context": content[context_start:context_end],
            }
        )

    return {
        "success": True,
        "message": "Search completed.",
        "filepath": filepath,
        "keyword": cleaned_keyword,
        "match_count": len(matches),
        "matches": matches,
    }

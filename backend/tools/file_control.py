"""LUMA file/folder controls.

Stage support: safe folder browsing, file metadata/search/read helpers for
agent workflows, and Windows Explorer integration. This module deliberately
avoids deleting, moving, or modifying user files.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

HOME = Path.home().resolve()
COMMON_FOLDERS = {
    "home": HOME,
    "downloads": HOME / "Downloads",
    "documents": HOME / "Documents",
    "desktop": HOME / "Desktop",
    "pictures": HOME / "Pictures",
    "videos": HOME / "Videos",
    "music": HOME / "Music",
}

# Roots permitted for file-reading agent tools. Folder listing can still use a
# known common folder or an explicit path, but agent document reads use this list.
DOCUMENT_ROOTS = tuple(
    p.resolve() for p in COMMON_FOLDERS.values() if p.exists()
)
TEXT_EXTENSIONS = {
    ".txt", ".md", ".csv", ".json", ".log", ".py", ".js", ".jsx",
    ".ts", ".tsx", ".html", ".css", ".java", ".c", ".cpp", ".h",
    ".sql", ".yaml", ".yml", ".toml", ".ini", ".xml", ".sh", ".bat",
    ".ps1", ".env.example",
}
MAX_READ_BYTES = 1_000_000
MAX_SEARCH_RESULTS = 100


def _is_within(path: Path, roots: Iterable[Path]) -> bool:
    """Return True only when path is inside one of the allowed roots."""
    for root in roots:
        try:
            path.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def resolve_folder(name: str | os.PathLike[str]) -> Path:
    """Resolve an existing folder from a common name or absolute path."""
    raw = os.fspath(name).strip()
    if not raw:
        raise ValueError("Provide a folder name or absolute path.")
    key = raw.casefold()
    if key in COMMON_FOLDERS:
        path = COMMON_FOLDERS[key]
    else:
        candidate = Path(raw).expanduser()
        if not candidate.is_absolute():
            raise ValueError("Use a known folder name or an absolute folder path.")
        path = candidate
    path = path.resolve(strict=True)
    if not path.is_dir():
        raise NotADirectoryError(f"Not a folder: {path}")
    return path


def resolve_document(path_value: str | os.PathLike[str], *, must_exist: bool = True) -> Path:
    """Resolve a document path restricted to the user's standard folders."""
    raw = os.fspath(path_value).strip()
    if not raw:
        raise ValueError("Provide a document path.")
    path = Path(raw).expanduser()
    if not path.is_absolute():
        raise ValueError("Document tools require an absolute path.")
    # strict resolution also prevents simple symlink traversal outside the roots.
    path = path.resolve(strict=must_exist)
    if not _is_within(path, DOCUMENT_ROOTS):
        raise PermissionError("LUMA document access is limited to Desktop, Documents, Downloads, Pictures, Videos, and Music.")
    if must_exist and not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")
    return path


def open_folder(name: str) -> dict:
    """Open an approved folder in Windows Explorer."""
    path = resolve_folder(name)
    if os.name != "nt":
        raise OSError("Opening folders through Explorer is supported on Windows only.")
    os.startfile(str(path))  # type: ignore[attr-defined]
    return {"ok": True, "path": str(path)}


def list_folder(name: str, limit: int = 50) -> dict:
    """List folder contents without reading file contents or changing files."""
    path = resolve_folder(name)
    limit = max(1, min(int(limit), 200))
    items = []
    for entry in sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.casefold()))[:limit]:
        try:
            stat = entry.stat()
            items.append({
                "name": entry.name,
                "path": str(entry),
                "is_directory": entry.is_dir(),
                "size": stat.st_size if entry.is_file() else None,
                "modified": stat.st_mtime,
                "extension": entry.suffix.lower() if entry.is_file() else None,
            })
        except (OSError, PermissionError):
            items.append({"name": entry.name, "path": str(entry), "is_directory": entry.is_dir(), "unavailable": True})
    return {"ok": True, "path": str(path), "count": len(items), "items": items}


def search_files(folder: str, query: str, limit: int = 50) -> dict:
    """Search filenames recursively under a chosen folder (no content indexing)."""
    root = resolve_folder(folder)
    query = query.strip().casefold()
    if not query:
        raise ValueError("Provide a filename search term.")
    limit = max(1, min(int(limit), MAX_SEARCH_RESULTS))
    matches = []
    for current, dirs, files in os.walk(root):
        # Do not traverse hidden/system-like directories by default.
        dirs[:] = [d for d in dirs if not d.startswith(".") and d.casefold() not in {"node_modules", ".git", "__pycache__"}]
        for filename in files:
            if query in filename.casefold():
                full = Path(current) / filename
                try:
                    st = full.stat()
                    matches.append({"name": filename, "path": str(full), "size": st.st_size, "modified": st.st_mtime})
                except OSError:
                    continue
                if len(matches) >= limit:
                    return {"ok": True, "root": str(root), "query": query, "items": matches, "truncated": True}
    return {"ok": True, "root": str(root), "query": query, "items": matches, "truncated": False}


def read_text_file(path_value: str, max_bytes: int = MAX_READ_BYTES) -> dict:
    """Read a supported text/source file for Stage 17 document analysis."""
    path = resolve_document(path_value)
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        raise ValueError(f"Unsupported text/source extension: {path.suffix or '(none)'}")
    max_bytes = max(1, min(int(max_bytes), MAX_READ_BYTES))
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"File is {size} bytes; maximum allowed for this read is {max_bytes} bytes.")
    text = path.read_text(encoding="utf-8", errors="replace")
    return {"ok": True, "path": str(path), "size": size, "content": text}


def get_file_info(path_value: str) -> dict:
    """Return metadata for a file/folder inside approved user folders."""
    raw = Path(path_value).expanduser()
    if not raw.is_absolute():
        raise ValueError("Use an absolute path.")
    path = raw.resolve(strict=True)
    if not _is_within(path, DOCUMENT_ROOTS):
        raise PermissionError("File metadata access is limited to standard user folders.")
    stat = path.stat()
    return {
        "ok": True,
        "path": str(path),
        "name": path.name,
        "is_directory": path.is_dir(),
        "size": stat.st_size if path.is_file() else None,
        "modified": stat.st_mtime,
        "extension": path.suffix.lower() if path.is_file() else None,
    }

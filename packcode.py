import os
from pathlib import Path

# Folders to skip completely
IGNORE_DIRS = {
    ".git", "__pycache__", "venv", ".venv", "env",
    "node_modules", ".next", "dist", "build", ".idea", ".vscode"
}

# Binary, media, database, and session files to skip
IGNORE_EXTS = {
    ".session", ".session-journal", ".db", ".sqlite", ".sqlite3",
    ".pyc", ".pyo", ".log", ".zip", ".tar", ".gz", ".7z", ".rar",
    ".mp4", ".webm", ".mkv", ".avi", ".mov",
    ".mp3", ".wav", ".ogg", ".flac", ".m4a",
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".svg",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".exe", ".dll", ".so", ".bin", ".pdf"
}

# Exact filenames to skip (keeps secrets safe and avoids self-packing)
IGNORE_FILES = {
    ".env", ".env.local", ".env.production",
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "pack_code.py", "packed_code.txt"
}

def is_text_file(file_path: Path) -> bool:
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(4096)
            if b"\x00" in chunk:  # Null bytes indicate binary file
                return False
        return True
    except Exception:
        return False

def pack_project(root_dir=".", output_file="packed_code.txt"):
    root = Path(root_dir).resolve()
    packed_blocks = []
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted([d for d in dirnames if d not in IGNORE_DIRS])

        for filename in sorted(filenames):
            if filename in IGNORE_FILES:
                continue

            file_path = Path(dirpath) / filename
            if file_path.suffix.lower() in IGNORE_EXTS:
                continue

            if not is_text_file(file_path):
                continue

            rel_path = file_path.relative_to(root)
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                packed_blocks.append(f"{'='*60}\nFILE: {rel_path}\n{'='*60}\n{content}\n")
                file_count += 1
            except Exception as e:
                packed_blocks.append(f"{'='*60}\nFILE: {rel_path} (Skipped: {e})\n{'='*60}\n")

    Path(output_file).write_text("\n".join(packed_blocks), encoding="utf-8")
    print(f"Packed {file_count} files into '{output_file}'.")

if __name__ == "__main__":
    pack_project()
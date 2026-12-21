"""Copy the bundled solo skill for this user. Never replace another installation."""
import shutil
from pathlib import Path


def install(home):
    src = Path(__file__).resolve().parent / ".agents" / "skills" / "solo"
    dest = home / ".agents" / "skills" / "solo"
    for item in [src, *src.rglob("*")]:
        if item.is_symlink():
            raise ValueError(f"พบ symlink ในต้นฉบับ {item}")
    if not (src / "SKILL.md").is_file():
        raise ValueError("ไม่พบ SKILL.md ในชุดสกิล")
    for existing in (dest, home / ".codex" / "skills" / "solo"):
        if existing.exists() or existing.is_symlink():
            raise FileExistsError(f"มีสกิลอยู่แล้วที่ {existing} จึงไม่เขียนทับ")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", ".DS_Store", ".env", ".env.*"))
    return dest


if __name__ == "__main__":
    try:
        path = install(Path.home())
    except (ValueError, OSError) as exc:
        raise SystemExit(f"ติดตั้งไม่สำเร็จ — {exc}")
    print(f"ติดตั้ง $solo ที่ {path} แล้ว เปิด Codex ใหม่ถ้ายังไม่พบสกิล")

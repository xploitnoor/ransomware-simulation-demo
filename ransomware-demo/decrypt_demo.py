import sys
from pathlib import Path
from typing import List
from cryptography.fernet import Fernet

MARKER_FILE = "ALLOW_DEMO.txt"
KEY_FILE = ".demo_key.txt"
BACKUP_DIR = ".demo_safe_backup"

def find_target_dir() -> Path:
    if len(sys.argv) < 2:
        print("Usage: python decrypt_demo.py <TARGET_FOLDER>")
        sys.exit(1)
    p = Path(sys.argv[1]).expanduser().resolve()
    if not p.exists() or not p.is_dir():
        print(f"[!] Target folder not found: {p}")
        sys.exit(1)
    return p

def safety_checks(target: Path):
    marker = target / MARKER_FILE
    if not marker.exists():
        print(f"[!] Safety check failed: {MARKER_FILE} not found.")
        sys.exit(1)
    if (target / KEY_FILE).exists() is False:
        print(f"[!] Missing key file: {KEY_FILE}")
        sys.exit(1)

def find_locked_files(target: Path) -> List[Path]:
    return sorted([p for p in target.rglob("*.locked") if p.is_file()])

def restore_files(target: Path):
    key = (target / KEY_FILE).read_bytes()
    f = Fernet(key)
    locked_files = find_locked_files(target)
    if not locked_files:
        print("[!] No .locked files found.")
        return

    for lp in locked_files:
        ciphertext = lp.read_bytes()
        try:
            plaintext = f.decrypt(ciphertext)
        except Exception:
            print(f"[!] Skipping (decryption failed): {lp}")
            continue

        original_path = Path(str(lp)[:-7])  # remove ".locked"
        original_path.write_bytes(plaintext)
        lp.unlink(missing_ok=True)

        print(f"[+] Restored: {original_path.name}")

    print("\n[✓] Decryption complete.")
    print(f"(Backups remain in {BACKUP_DIR}; you can delete that folder after verifying.)")

def main():
    target = find_target_dir()
    print(f"[*] Target: {target}")
    safety_checks(target)
    restore_files(target)

if __name__ == "__main__":
    main()

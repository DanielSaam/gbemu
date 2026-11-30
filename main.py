"""Game Boy Emulator - Einstiegspunkt.

Nutzung:
    python main.py <rom.gba>
"""

import os
import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("Nutzung: python main.py <rom.gba>")
        return 1

    rom_path = sys.argv[1]
    if not os.path.exists(rom_path):
        print(f"Fehler: ROM-Datei nicht gefunden: {rom_path}")
        return 1

    print(f"loaded: {rom_path}")
    # Step 6: Hier startet der Emulator-Hauptloop.
    return 0


if __name__ == "__main__":
    sys.exit(main())

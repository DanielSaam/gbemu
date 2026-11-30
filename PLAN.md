# Game Boy Emulator – Projektplan

> Status: **Planung abgeschlossen** – Schritte unten arbeiten wir nacheinander ab.
> Markierung: `[ ]` offen · `[x]` erledigt.

---

## 1. Ziel & Scope (v1)

- **Abspielen originaler Game-Boy-ROMs** (≤ 32 KB, **ohne Bank-Switching**).
- **Echtzeit-Rendering** in ein pygame-Fenster (640×576 = 160×144 × 4).
- **Tastatur-Eingabe** (D-Pad, A, B, Start, Select).
- **Kein Sound** (APU kommt in v2), **kein GBC**, keine Zusatzfeatures.
- **Python 3.12 + venv** (3.14: pygame 2.6.1 liefert keine Wheel, Source-Build scheitert → Fallback 3.12).

### Technische Eckdaten (original Game Boy)
- **CPU:** 4.194304 MHz, 8080-derivat, PC-Start 0x8000.
- **Frame:** ~5973 Cycles (5972.74) ≈ 60.0955 FPS.
- **Scanline:** 333.333 Cycles · 154 Linien (144 sichtbar + 10 off-screen) · LCD-off 30 Cycles.
- **VSYNC-Interrupt:** Line 8.
- **Bildauflösung:** 160 × 144 Pixel, 4 Farben (1 Bit/Pixel).

### Speicherkarte (original GB)
| Adresse       | Inhalt                     |
|---------------|----------------------------|
| 0x0000–0x00FF | Boot ROM                   |
| 0x0100–0x01FF | Work RAM                   |
| 0x0200–0x03FF | Work RAM                   |
| 0x0400–0x047F | I/O                        |
| 0x0500–0x05FF | Zero-Page                  |
| 0x0600–0x07FF | VRAM (Tile-Table)          |
| 0x0780–0x07FF | VRAM (Tile-Table)          |
| 0x8000–0x9FFF | Video ROM / Cartridge      |
| 0xA000–0xBFFF | Video ROM                  |
| 0xC000–0xFFFF | Video ROM / Cartridge      |
| 0xFF00–0xFF3F | Register                   |
| 0xFF40–0xFF5F | Interrupt-Vektoren         |
| 0xFF60–0xFF6F | Timer                      |
| 0xFF70–0xFF7F | Flags                      |

> **Offene Punkte / Limits v1:** keine Bank-Switching (ROMs > 32 KB werden abgelehnt), kein Sound, kein GBC.

---

## 2. Projektstruktur

```
GBEmu/
├── PLAN.md              # dieses Dokument (Step 1)
├── README.md            # Nutzung, Tastatur, Limits (Step 8)
├── requirements.txt     # pygame, pytest
├── main.py              # Einstieg: ROM-Pfad aus argv, Emulator starten
├── tests/
│   ├── __init__.py
│   ├── test_cpu.py
│   └── test_ppu.py
└── gbemu/
    ├── __init__.py
    ├── constants.py     # Speicherlayout, Timing
    ├── memory.py        # 64KB-Map, I/O-Register 0xFF00–0xFF7F
    ├── cartridge.py     # ROM-Load nach 0x8000, Größen-Check ≤ 32KB
    ├── cpu.py           # 8080-derivat, 256 Opcodes, Flags, Interrupts
    ├── ppu.py           # Tiles, Paletten, OAM, Scanline-Rendering 160×144
    ├── input.py         # Tastatur → D-Pad/A/B/Start/Select
    ├── display.py       # pygame-Window, Frame-Upload
    └── emulator.py      # Hauptloop: CPU-Cycles → Frame → Display
```

---

## 3. Schritte

### Step 1 – Scaffolding
- [x] venv anlegen (`python -m venv .venv`) → Python 3.12 (siehe Scope)
- [x] Abhängigkeiten installieren (`pygame`, `pytest`) → `requirements.txt`
- [x] Projektstruktur (oben) anlegen, leere `__init__.py`
- [x] `PLAN.md` schreiben (dieses Dokument)
- [x] `main.py`: ROM-Pfad aus argv übernehmen, leeren Loop mit „loaded" ausgeben
- [x] **Erledigt:** `python main.py somefile.gb` startet und „loaded" printet (ohne Crash)

### Step 2 – Memory + Cartridge
- [ ] `constants.py`: Speicherlayout + Timing-Konstanten
- [ ] `memory.py`: 64KB-Map (bytearray), I/O-Register-Bereich 0xFF00–0xFF7F
- [ ] `cartridge.py`: ROM nach 0x8000 laden, PC = 0x8000, Fehler bei > 32KB
- [ ] Kleiner Selbsttest: ROM-Load + PC-Set funktioniert
- **Erledigt wenn:** Eine ≤ 32KB ROM wird geladen und in die Map geschrieben.

### Step 3 – CPU-Kern (größter Block)
- [ ] Register: A, B, C, D, E, F, H, L, SP, PC, R0–R7
- [ ] Flags: Z, H, P/V, N, C, S
- [ ] Alle 256 Opcodes (Register, Memory, Flags, Control-Flow)
- [ ] Interrupts: 0x40 VSYNC, 0x48 Timer, 0x50 LR, 0x58 Timer, 0x60 LR
- [ ] `step()` / `step_n(n)` API für den Emulator-Loop
- **Erledigt wenn:** `test_cpu.py` grün (ADD/SUB/Flags/Jump/Call/Interrupts).

### Step 4 – PPU
- [ ] Tile-Table (256 Tiles × 8×8, 1 Bit/Pixel)
- [ ] 4-Farb-Palette (0xFF00–0xFF03)
- [ ] OAM (32 Einträge), Tile-Map, Line-8-Interrupt
- [ ] Scanline-Rendering auf 160×144
- [ ] `render()` → Frame-Buffer
- **Erledigt wenn:** `test_ppu.py` grün (bekanntes VRAM-Setup → erwartete Pixelzeile).

### Step 5 – Input
- [ ] Tastaturbelegung: Pfeile = D-Pad, `Z` = A, `X` = B, `C` = Start, `V` = Select
- [ ] `read_input()` → I/O-Register (0xFF30)
- **Erledigt wenn:** Tastendrücke in die I/O-Register geschrieben werden.

### Step 6 – Hauptloop + Display
- [ ] `display.py`: pygame-Window 640×576
- [ ] Loop: CPU bis Frame-Grenze (5973 Cycles) → PPU-Frame rendern → Surface 4× skalieren → anzeigen
- [ ] 60 FPS über `pygame.Clock`
- **Erledigt wenn:** ROM läuft im Fenster (stabile Bilder, kein Flackern/Krash).

### Step 7 – Tests & Verifikation
- [ ] `test_cpu.py`: ADD/SUB, Flags, Jump/Call/Ret, Interrupts
- [ ] `test_ppu.py`: bekanntes VRAM-Setup → erwartete Pixelzeile
- [ ] Integration: `main.py` mit echter ROM aus deiner Sammlung → visuell prüfen
- [ ] Edge Cases: ROM > 32KB → klarer Fehler; fehlende ROM → klarer Fehler
- **Erledigt wenn:** `pytest` grün + Emulator spielt eine echte ROM ab.

### Step 8 – Doku
- [ ] `README.md`: Nutzung, Tastaturbelegung, Limits
- [ ] `PLAN.md` als Checkbox-Liste aktualisieren (Schritte abhaken)
- **Erledigt wenn:** README vorhanden, PLAN.md abgehakt.

---

## 4. Verifikation (Gesamt)

- [ ] `pytest` grün (CPU + PPU Unit-Tests)
- [ ] `python main.py <rom>.gb` startet und rendert stabile Bilder
- [ ] Edge Cases abgehandelt (zu große ROM, fehlende ROM)
- [ ] README + PLAN.md final

---

## 5. Nächster Schritt
**Step 2 – Memory + Cartridge** starten.

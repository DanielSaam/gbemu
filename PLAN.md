# Game Boy Emulator – Projektplan

> Status: **Planung abgeschlossen** – Schritte unten arbeiten wir nacheinander ab.
> Markierung: `[ ]` offen · `[x]` erledigt.
> Technische Werte **nur aus docs/** (Pan Docs) übernehmen – nie aus dem Gedächtnis.

---

## 1. Ziel & Scope (v1)

- **Abspielen originaler Game-Boy-ROMs** (≤ 32 KB, **ohne Bank-Switching**).
- **Echtzeit-Rendering** in ein pygame-Fenster (640×576 = 160×144 × 4).
- **Tastatur-Eingabe** (D-Pad, A, B, Start, Select).
- **Kein Sound** (APU kommt in v2), **kein GBC**, keine Zusatzfeatures.
- **Python 3.12 + venv** (3.14: pygame 2.6.1 liefert keine Wheel, Source-Build scheitert → Fallback 3.12).

### Technische Eckdaten (original Game Boy, Quelle: docs/)
- **CPU:** Sharp SM83 (LR35902), 4.194304 MHz, CISC – 256 Opcodes + 256 CB-Opcodes.
- **Start:** Kein Boot-ROM – ROM ab 0x0000 laden, Start bei PC=0x0100,
  SP=0xFFFE, AF=0x01B0, BC=0x0013, DE=0x00D8, HL=0x014D.
- **Flags:** nur Z, N, H, C (obere 4 Bit von F).
- **Frame:** 456 Takte pro Zeile × 154 Zeilen = 70224 Takte pro Frame (~59,7 Hz).
- **Timing:** CPU-Zeiten in T-Cycles zählen (1 M-Cycle = 4 T-Cycles; T-Cycle = 4.194304 MHz = 1 Dot, vgl. docs/Rendering.md).
- **Scanline:** 456 Takte · 154 Linien (144 sichtbar + 10 off-screen) · VBlank ab Zeile 144.
- **Bildauflösung:** 160 × 144 Pixel, 4 Farben (2 Bit/Pixel).
- **Interrupts:** 0x40 VBlank, 0x48 LCD STAT, 0x50 Timer, 0x58 Serial, 0x60 Joypad.

### Speicherkarte (original GB, Quelle: docs/Memory_Map.md)
| Adresse       | Inhalt                                  |
|---------------|-----------------------------------------|
| 0x0000–0x3FFF | ROM Bank 00 (Cartridge, feste Bank)     |
| 0x4000–0x7FFF | ROM Bank 01–NN (Cartridge, per MBC)     |
| 0x8000–0x9FFF | VRAM (8 KiB)                            |
| 0xA000–0xBFFF | Extern RAM (Cartridge, per MBC)         |
| 0xC000–0xCFFF | WRAM (4 KiB)                            |
| 0xD000–0xDFFF | WRAM (4 KiB)                            |
| 0xE000–0xFDFF | Echo RAM (Spiegel von C000–DDFF)        |
| 0xFE00–0xFE9F | OAM (Object Attribute Memory)           |
| 0xFEA0–0xFEFF | Nicht nutzbar                           |
| 0xFF00–0xFF7F | I/O-Register                            |
| 0xFF80–0xFFFE | HRAM (High RAM)                         |
| 0xFFFF        | IE (Interrupt-Enable)                   |

> **Offene Punkte / Limits v1:** kein Bank-Switching (ROMs > 32 KB werden abgelehnt), kein Sound, kein GBC.

---

## 2. Projektstruktur

```
GBEmu/
├── PLAN.md              # dieses Dokument (Step 1)
├── README.md            # Nutzung, Tastatur, Limits (Step 13)
├── requirements.txt     # pygame, pytest
├── main.py              # Einstieg: ROM-Pfad aus argv, Emulator starten
├── tests/
│   ├── __init__.py
│   ├── test_cpu.py
│   ├── test_ppu.py
│   └── roms/            # Blargg-Test-ROMs (z. B. cpu_instrs)
└── gbemu/
    ├── __init__.py
    ├── constants.py     # Speicherlayout, Timing
    ├── memory.py        # 64KB-Map, I/O-Register 0xFF00–0xFF7F
    ├── cartridge.py     # ROM-Load nach 0x0000, Größen-Check ≤ 32KB
    ├── cpu.py           # SM83, 256 Opcodes + 256 CB-Opcodes, Flags, Interrupts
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
- [ ] `constants.py`: Speicherlayout + Timing-Konstanten (aus docs/)
- [ ] `memory.py`: 64KB-Map (bytearray), I/O-Register-Bereich 0xFF00–0xFF7F
- [ ] Schreibzugriffe auf 0x0000–0x7FFF (ROM-Bereich) ignorieren – v1 ohne MBC (in echter HW steuern sie den MBC, vgl. docs/Memory_Map.md)
- [ ] I/O-Sonderfälle über Hooks in memory.py (z. B. Write auf DIV 0xFF04 → reset auf $00)
- [ ] `cartridge.py`: ROM nach 0x0000 laden (in den ROM-Bereich 0x0000–0x7FFF), Start PC = 0x0100, Fehler bei > 32KB
- [ ] Kleiner Selbsttest: ROM-Load + PC-Set funktioniert
- **Erledigt wenn:** Eine ≤ 32KB ROM wird geladen und in die Map geschrieben.

### Step 3 – CPU: Register & Flags
- [ ] Register: A, B, C, D, E, F, H, L, SP, PC (16-Bit: AF, BC, DE, HL, SP, PC)
- [ ] Flags: nur Z, N, H, C (obere 4 Bit von F)
- [ ] Startwerte: SP=0xFFFE, AF=0x01B0, BC=0x0013, DE=0x00D8, HL=0x014D, PC=0x0100
- [ ] Kleiner Selbsttest: Register-Setup + Startwerte
- **Erledigt wenn:** Register und Flags korrekt gesetzt und startfähig.

### Step 4 – CPU: Basis-Opcodes (256)
- [ ] Block 0–3: Register-Loads, Arithmetik (add/adc/sub/sbc/and/xor/or/cp), Speicher-Loads, Control-Flow (jr, jp, call, ret, rst), push/pop, inc/dec, halt, stop, ei/di
- [ ] (Referenz: docs/CPU_Instruction_Set.md)
- **Erledigt wenn:** `test_cpu.py` grün (ADD/SUB/Flags/Jump/Call/Ret).

### Step 5 – CPU: CB-Opcodes (256)
- [ ] CB-Präfix: rlc, rrc, rl, rr, sla, sra, swap, srl, bit, res, set
- [ ] (Referenz: docs/CPU_Instruction_Set.md, Abschnitt „$CB prefix instructions")
- **Erledigt wenn:** `test_cpu.py` grün (CB-Opcodes).

### Step 6 – CPU: Interrupts
- [ ] IE (0xFFFF), IF (0xFF0F), IME-Flag
- [ ] Vektoren: 0x40 VBlank, 0x48 LCD STAT, 0x50 Timer, 0x58 Serial, 0x60 Joypad
- [ ] Interrupt-Handling (5 M-Cycles, Priorität, Nesting)
- **Erledigt wenn:** `test_cpu.py` grün (Interrupts).

### Step 7 – Timer
- [ ] DIV (0xFF04): Zähler @ 16384 Hz, Write reset auf $00
- [ ] TIMA (0xFF05): Zähler nach TAC, Overflow → reset auf TMA + Timer-Interrupt
- [ ] TMA (0xFF06): Timer-Modulo (Wert bei Overflow)
- [ ] TAC (0xFF07): Bit 2 = Enable, Bit 1-0 = Clock select
- **Erledigt wenn:** Timer zählt und bei Overflow einen Interrupt anfordert (Test).

### Step 8 – CPU: step()-API + Blargg-Test
- [ ] `step()` / `step_n(n)` API für den Emulator-Loop
- [ ] Blargg-Test: `cpu_instrs` (tests/roms/)
- [ ] Serial-Ausgabe (0xFF01/0xFF02) auf die Konsole schreiben (für Blargg-Verifikation)
- [ ] Nur Einzel-ROMs aus `cpu_instrs/individual` verwenden (32 KB, ohne MBC)
- **Erledigt wenn:** `pytest` grün + Blargg cpu_instrs bestehen → **CPU fertig**.

### Step 9 – PPU
- [ ] Tile-Table (384 Tiles × 8×8, 2 Bit/Pixel, VRAM 0x8000–0x97FF)
- [ ] 4-Farb-Palette (BGP 0xFF47, OBP0/OBP1 0xFF48–0xFF49)
- [ ] OAM (40 Einträge), Tile-Map (32×32), STAT-Interrupt (LYC==LY)
- [ ] LCDC (0xFF40), STAT-Modi (PPU-Modi 0–3, Interrupt-Select-Bits 1–3), SCY/SCX (0xFF42/0xFF43), LY (0xFF44)
- [ ] Scanline-Rendering auf 160×144, pro Scanline 456 T-Cycles
- [ ] `render()` → Frame-Buffer
- **Erledigt wenn:** `test_ppu.py` grün (bekanntes VRAM-Setup → erwartete Pixelzeile).

### Step 10 – Input
- [ ] Tastaturbelegung: Pfeile = D-Pad, `Z` = A, `X` = B, `C` = Start, `V` = Select
- [ ] JOYP-Register (0xFF00): Bit 4 = D-Pad, Bit 5 = Buttons, Lower Nibble read-only, gedrückt = 0
- [ ] `read_input()` → I/O-Register (0xFF00)
- **Erledigt wenn:** Tastendrücke in die I/O-Register geschrieben werden.

### Step 11 – Hauptloop + Display
- [ ] `display.py`: pygame-Window 640×576
- [ ] Loop: CPU bis Frame-Grenze (70224 T-Cycles = 17556 M-Cycles) → PPU-Frame rendern → Surface 4× skalieren → anzeigen
- [ ] ~59,7 FPS über `pygame.Clock`
- **Erledigt wenn:** ROM läuft im Fenster (stabile Bilder, kein Flackern/Krash).

### Step 12 – Tests & Verifikation
- [ ] `test_cpu.py`: ADD/SUB, Flags, Jump/Call/Ret, Interrupts, CB-Opcodes
- [ ] `test_ppu.py`: bekanntes VRAM-Setup → erwartete Pixelzeile
- [ ] Blargg: `cpu_instrs` (tests/roms/)
- [ ] Integration: `main.py` mit echter ROM aus deiner Sammlung → visuell prüfen
- [ ] Edge Cases: ROM > 32KB → klarer Fehler; fehlende ROM → klarer Fehler
- **Erledigt wenn:** `pytest` grün + Emulator spielt eine echte ROM ab.

### Step 13 – Doku
- [ ] `README.md`: Nutzung, Tastaturbelegung, Limits
- [ ] `PLAN.md` als Checkbox-Liste aktualisieren (Schritte abhaken)
- **Erledigt wenn:** README vorhanden, PLAN.md abgehakt.

---

## 4. Verifikation (Gesamt)

- [ ] `pytest` grün (CPU + PPU Unit-Tests)
- [ ] Blargg `cpu_instrs` bestehen
- [ ] `python main.py <rom>.gb` startet und rendert stabile Bilder
- [ ] Edge Cases abgehandelt (zu große ROM, fehlende ROM)
- [ ] README + PLAN.md final

---

## 5. Nächster Schritt
**Step 2 – Memory + Cartridge** starten.

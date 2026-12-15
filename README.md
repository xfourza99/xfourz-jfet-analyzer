# JFET Analyzer — N-channel JFET Transfer & Self-Bias (Lab 05)

โปรแกรม CLI ภาษา Python สำหรับ **ENG29 2121 Lab 05 (Individual JFET Project)**
คำนวณ Transfer Characteristic ตามสมการ Shockley, หา Q-point ของวงจร
Self-Bias ด้วยวิธี Bisection, ตรวจบริเวณการทำงาน (Saturation)
และวาดกราฟ `ID (mA)` เทียบ `VGS (V)` พร้อมจุด Q

- **Project:** JFET Analyzer (โปรเจกต์ใหม่ แยกจาก BJT Simulator)
- **ผู้จัดทำ:** Phuriwat Thdee · B6814182
- **ขอบเขต:** N-channel JFET หนึ่งตัว, DC model, บริเวณ Saturation

![Transfer characteristic ของ N-channel JFET: ID (mA) เทียบ VGS (V) พร้อมจุด Q](outputs/transfer_curve.png)

*กราฟที่โปรแกรมสร้างจากค่าเริ่มต้น (`IDSS = 8 mA`, `VP = −4 V`, `VDD = 15 V`,
`RD = 2 kΩ`, `RS = 1 kΩ`) — จุด Q อยู่ที่ `VGS = −2 V`, `ID = 2 mA`*

---

## Features

| Feature | รายละเอียด |
|---|---|
| Transfer Curve | `ID = IDSS(1 − VGS/VP)²` สำหรับ `VP ≤ VGS ≤ 0` สร้าง 201 จุด |
| Cutoff / Range Check | `VGS ≤ VP` → `ID = 0`; `VGS > 0` หรือ `VP ≥ 0` → Error |
| Self-Bias Solver | Bisection บน `G(VGS) = IDSS(1 − VGS/VP)² + VGS/RS` |
| Q-Point | รายงาน `IDQ`, `VGSQ`, `VDSQ`, `VD`, `VS` พร้อมหน่วย |
| Region Check | ตรวจ `VDS ≥ VGS − VP`; ถ้าไม่ผ่านแสดง **WARNING** |
| Plot | บันทึก `outputs/transfer_curve.png` (ข้ามได้ด้วย `--no-plot`) |
| Validation | `scripts/run_validation.py` ตรวจ case J1–J6 อัตโนมัติ |

---

## Requirements

- Python 3.10 ขึ้นไป (ทดสอบกับ 3.12.7)
- matplotlib (สำหรับกราฟเท่านั้น)

```bash
python -m pip install -r requirements.txt
```

---

## โครงสร้างโปรเจกต์

```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── docs/
│   ├── ideas.md          # Before AI + AI Review
│   ├── design.md         # Requirements, Contract, Diagram, Approval
│   └── validation.md     # Case J1–J6 + การคำนวณมือ
├── src/
│   ├── jfet_model.py     # Shockley transfer model + validation
│   ├── self_bias.py      # Bisection Q-point + region check
│   ├── plotting.py       # บันทึกกราฟ PNG (Agg backend)
│   └── cli.py            # argparse + รายงานผล
├── scripts/
│   └── run_validation.py # ตรวจ J1–J6 พร้อม PASS/FAIL
└── outputs/
    └── transfer_curve.png
```

---

## วิธีรัน

รันจากโฟลเดอร์รากของโปรเจกต์ (โฟลเดอร์ที่มี `src/`)

```bash
# ค่าเริ่มต้น: IDSS=8 mA, VP=-4 V, VDD=15 V, RD=2 kΩ, RS=1 kΩ
python -m src.cli

# ระบุค่าครบ + ตรวจ Transfer ที่ VGS = -2 V
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -2

# ไม่ต้องสร้างกราฟ
python -m src.cli --no-plot

# กำหนดตำแหน่งไฟล์กราฟเอง
python -m src.cli --plot outputs/my_curve.png

# เปิดหน้าต่างกราฟเมื่อรันเสร็จ
python -m src.cli --show
```

> กราฟถูกบันทึกเป็นไฟล์ `outputs/transfer_curve.png` และเปิดหน้าต่างได้ด้วย
> `--show` หรือเปิดไฟล์ตรง ๆ ด้วย `start outputs\transfer_curve.png` บน Windows

| Option | หน่วย | ค่าเริ่มต้น |
|---|---|---|
| `--idss` | mA | 8 |
| `--vp` | V (ต้อง < 0) | −4 |
| `--vdd` | V | 15 |
| `--rd` | kΩ | 2 |
| `--rs` | kΩ (ต้อง > 0) | 1 |
| `--vgs` | V | ไม่ระบุ |
| `--points` | จำนวนจุด | 201 |
| `--plot` | path | `outputs/transfer_curve.png` |
| `--no-plot` | — | ปิดการบันทึกกราฟ |
| `--show` | — | เปิดหน้าต่างกราฟหลังบันทึกไฟล์ |

### ตัวอย่าง Output

```text
JFET Analyzer - N-channel JFET, Shockley DC model
Units: ID in mA, voltages in V, resistances in kOhm
--------------------------------------------------------------
[1] Inputs
  IDSS :     8.000 mA
  VP   :    -4.000 V
  VDD  :    15.000 V
  RD   :     2.000 kOhm
  RS   :     1.000 kOhm
--------------------------------------------------------------
[2] Transfer characteristic (VP <= VGS <= 0 V)
  ID(VGS = 0 V)      =    8.000 mA   (= IDSS)
  ID(VGS = VP)       =    0.000 mA   (cutoff)
  ID(VGS = VP/2)     =    2.000 mA
  ID(VGS = -2.000 V) =    2.000 mA
--------------------------------------------------------------
[3] Self-bias Q-point
  IDQ  :     2.000 mA
  VGSQ :    -2.000 V
  VDSQ :     9.000 V
  VD   :    11.000 V
  VS   :     2.000 V
  solver iterations: 36
--------------------------------------------------------------
[4] Model check
  VGS - VP =    2.000 V
  VDS      =    9.000 V
  Region   : saturation (VDS >= VGS - VP)
  Status   : VALID (saturation)
--------------------------------------------------------------
[5] Plot saved: outputs\transfer_curve.png
```

### ตัวอย่าง Warning (VDD ต่ำเกินไป)

```bash
python -m src.cli --vdd 6 --no-plot
```

```text
  VDSQ :     0.000 V
  ...
  Region   : triode / ohmic (VDS < VGS - VP)
  Status   : WARNING (model not applicable)
  WARNING: VDS = 0.000 V is below VGS - VP = 2.000 V. The JFET is not in
  saturation, so the Shockley saturation model is NOT applicable.
```

### ตัวอย่าง Error

```bash
python -m src.cli --vp 4 --no-plot
# ERROR: VP must be negative for an N-channel JFET (got 4 V). Use VP = VGS(off) < 0.
# exit code 2
```

---

## การตรวจสอบ (Validation)

```bash
python scripts/run_validation.py
```

สคริปต์รัน case J1–J6 (Transfer, Self-Bias, Warning, Input Validation)
แล้วพิมพ์ Expected / Observed / PASS–FAIL จากผลจริง
รายละเอียดการคำนวณมืออยู่ใน [`docs/validation.md`](docs/validation.md)

ผลรันล่าสุด: **ALL PASS (7/7 cases)**

---

## แบบจำลองและข้อจำกัด

- ใช้ **Shockley DC model** ในบริเวณ Saturation ของ N-channel JFET
  `ID = IDSS(1 − VGS/VP)²` โดย `VP = VGS(off) < 0`
- Self-Bias: Gate ต่อกราวด์ผ่าน `RG` (`IG ≈ 0`), `VGS = −ID·RS`
- ตรวจ Saturation ด้วย `VDS ≥ VGS − VP` ก่อนยืนยันผล
- **ไม่ครอบคลุม**: Triode region, AC/small-signal, MOSFET, P-channel,
  อุณหภูมิ, ความคลาดเคลื่อนของอุปกรณ์จริง และ Datasheet fitting
- หน่วยทั้งระบบ: **mA, V, kΩ** (ไม่มีการผสมหน่วย)

---

## เอกสาร

- [`docs/ideas.md`](docs/ideas.md) — แนวคิดก่อนใช้ AI, ขอบเขต, AI Review
- [`docs/design.md`](docs/design.md) — Requirements, Acceptance Criteria,
  Input/Output Contract, Data Flow, Design Decisions
- [`docs/validation.md`](docs/validation.md) — Case J1–J6 และการคำนวณอ้างอิง

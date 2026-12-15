# Lab 05 — JFET Analyzer: Design Document

> ผู้จัดทำ: Phuriwat Thdee · B6814182
> โปรเจกต์: `jfet-analyzer` — N-channel JFET Transfer & Self-Bias CLI
> เอกสารที่เกี่ยวข้อง: [`ideas.md`](ideas.md) · [`validation.md`](validation.md)

---

## 1. Problem Statement

นักศึกษาวิศวกรรมไฟฟ้าต้องหา Transfer Characteristic และ Q-point ของวงจร
JFET Self-Bias ด้วยมือซ้ำ ๆ ซึ่งเสี่ยงต่อการเลือกรากผิด การใช้หน่วยผสมกัน
และการลืมตรวจว่าจุดทำงานอยู่ในบริเวณ Saturation จริงหรือไม่
โปรแกรมนี้จึงรวมการคำนวณเหล่านั้นไว้ใน CLI เดียวที่ตรวจอินพุต
แสดงหน่วยครบ และเตือนเมื่อสมมติฐานของแบบจำลองไม่เป็นจริง

---

## 2. Requirements

### 2.1 Functional Requirements

| ID | ข้อกำหนด | Input | Output |
|---|---|---|---|
| FR-01 | สร้างชุดข้อมูล Transfer Curve ตามสมการ Shockley ตั้งแต่ `VGS = VP` ถึง `VGS = 0` | `IDSS` (mA), `VP` (V), จำนวนจุด | ลิสต์ `(VGS, ID)` จำนวน `--points` จุด (ค่าเริ่มต้น 201) |
| FR-02 | คำนวณ `ID` ที่ `VGS` ใด ๆ และจัดการขอบเขตแบบจำลอง | `IDSS`, `VP`, `VGS` | `ID` (mA); คืน `0` เมื่อ `VGS ≤ VP`; error เมื่อ `VGS > 0` หรือ `VP ≥ 0` |
| FR-03 | แก้สมการ Self-Bias ด้วยวิธี Bisection บนช่วง `VP ≤ VGS ≤ 0` | `VDD` (V), `RD` (kΩ), `RS` (kΩ), `IDSS`, `VP` | `IDQ` (mA), `VGSQ` (V), `VDSQ` (V), `VD` (V), `VS` (V) |
| FR-04 | ตรวจบริเวณการทำงานและรายงานคำเตือน | ผลจาก FR-03 | `region` (saturation / triode / off), `model_valid`, รายการ Warning |
| FR-05 | วาดกราฟ `ID (mA)` vs `VGS (V)` พร้อมจุด Q และบันทึกเป็น PNG | ผลจาก FR-01, FR-03, path ปลายทาง | ไฟล์ `outputs/transfer_curve.png` (ข้ามได้ด้วย `--no-plot`) |
| FR-06 | ปฏิเสธอินพุตที่ไม่ถูกต้องก่อนคำนวณ | ค่า CLI ทั้งหมด | ข้อความ `ERROR: ...` ทาง stderr และ exit code `2` |

### 2.2 Non-functional Requirements

| ID | ข้อกำหนด | วิธีตรวจ |
|---|---|---|
| NFR-01 | ทุกค่าที่พิมพ์ต้องมีหน่วย และทั้งระบบใช้ mA, V, kΩ อย่างสอดคล้อง | อ่านผลลัพธ์ CLI (ดูตัวอย่างใน README) |
| NFR-02 | ต้องไม่รายงาน Q-point ว่าใช้ได้เมื่อเงื่อนไข Saturation ไม่จริง | case J5 ต้องได้ Warning และ `model_valid = False` |
| NFR-03 | ใช้เฉพาะ Python Standard Library + matplotlib; ผลลัพธ์ทำซ้ำได้ | `pip install -r requirements.txt` แล้วรันซ้ำได้ค่าเดิม |
| NFR-04 | แยกความรับผิดชอบเป็นโมดูลย่อย ฟังก์ชันสั้นและอธิบาย input/output ได้ | อ่าน `src/` ตามตารางโมดูลในหัวข้อ 4 |

### 2.3 Acceptance Criteria

| ID | Input | Expected Behavior |
|---|---|---|
| AC-01 (J1) | `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 8.000 mA` เท่ากับ `IDSS` |
| AC-02 (J2) | `VGS = VP = −4 V` | `ID = 0.000 mA` (Cutoff) |
| AC-03 (J3) | `VGS = −2 V` | `ID = 2.000 mA` (ตรวจมือได้ `8·(1 − 0.5)² = 2`) |
| AC-04 (J4) | `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V` | `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`, Region = Saturation, ไม่มี Warning |
| AC-05 (J5) | เปลี่ยนเฉพาะ `VDD = 6 V` | ยังได้ `IDQ = 2 mA` แต่ `VDSQ = 0 V < VGS − VP = 2 V` ต้องแสดง Warning และไม่ยืนยันว่าเป็น Q-point ที่ใช้ได้ |
| AC-06 (J6a) | `VP = +4 V` | `ERROR: VP must be negative ...` และ exit code `2` |
| AC-07 (J6b) | `VGS = +1 V` | `ERROR: VGS = 1 V is above 0 V ...` และ exit code `2` |

### 2.4 Out-of-Scope

AC analysis, MOSFET, P-channel JFET, Small-signal model, การจำลอง Triode,
Web/GUI, ngspice, การ fit พารามิเตอร์จาก Datasheet จริง

### 2.5 Traceability (Requirement → Acceptance → Evidence)

| Requirement | Acceptance Criteria | หลักฐานใน Repository |
|---|---|---|
| FR-01, FR-02 | AC-01, AC-02, AC-03 | case J1–J3 ใน `docs/validation.md` + `scripts/run_validation.py` |
| FR-03 | AC-04 | case J4 (ค่ามือ ↔ ค่าโปรแกรม) |
| FR-04 | AC-05 | case J5 (`model_valid = false` + Warning) |
| FR-06 | AC-06, AC-07 | case J6a/J6b + exit code 2 |
| FR-05 | — | `outputs/transfer_curve.png` (แกนมีหน่วย mA/V) |

---

## 3. Input / Output Contract

### 3.1 หน่วย

ทั้งระบบใช้ **mA, V, kΩ** เพราะ `1 mA × 1 kΩ = 1 V` จึงไม่ต้องแปลงหน่วยกลางทาง
และไม่มีจุดใดนำค่าคนละหน่วยมาคูณกัน

### 3.2 Input

| ชื่อ | หน่วย | ชนิด | ช่วงที่ยอมรับ | เมื่อผิดเงื่อนไข |
|---|---|---|---|---|
| `IDSS` | mA | float | `> 0` และ finite | `JfetParameterError` → exit 2 |
| `VP` | V | float | `< 0` และ finite | `JfetParameterError` → exit 2 |
| `VDD` | V | float | `> 0` | `JfetParameterError` → exit 2 |
| `RD` | kΩ | float | `≥ 0` | `JfetParameterError` → exit 2 |
| `RS` | kΩ | float | `> 0` | `JfetParameterError` → exit 2 |
| `VGS` (ไม่บังคับ) | V | float | `VP ≤ VGS ≤ 0` | `ModelRangeError` → exit 2 |
| `--points` | จำนวน | int | `≥ 2` | `JfetParameterError` → exit 2 |

### 3.3 Output

| ชื่อ | หน่วย | ความหมาย |
|---|---|---|
| `IDQ` | mA | กระแส Drain ที่จุดทำงาน |
| `VGSQ` | V | `−IDQ·RS` (Gate ต่อกราวด์, `IG ≈ 0`) |
| `VDSQ` | V | `VDD − IDQ(RD + RS)` |
| `VD`, `VS` | V | `VDD − IDQ·RD` และ `IDQ·RS` |
| `region` | ข้อความ | Saturation / Triode / Device off |
| `model_valid` | bool | `true` เมื่อ `VDS ≥ VGS − VP` |
| `warnings` | รายการ | เหตุผลที่แบบจำลองใช้ไม่ได้ (ถ้ามี) |
| PNG | ไฟล์ | กราฟ `ID (mA)` vs `VGS (V)` + จุด Q |

กรณีที่ให้คำตอบอย่างน่าเชื่อถือไม่ได้ (Triode / `VDS < 0`) โปรแกรม **ไม่** เปลี่ยน
ค่าให้ดูถูกต้อง แต่รายงานค่าจริงพร้อม `model_valid = false` และ Warning

---

## 4. Architecture / Data Flow

```mermaid
flowchart LR
    A["User Inputs<br/>IDSS, VP, VDD, RD, RS<br/>CLI / argparse"] --> B["Validate<br/>jfet_model.validate_parameters<br/>units + ranges"]
    B -- valid --> C["Transfer Model<br/>jfet_model.transfer_curve<br/>ID = IDSS(1 - VGS/VP)^2"]
    B -- invalid --> E["ERROR + exit code 2"]
    C --> D["Self-Bias Solver<br/>self_bias.solve_self_bias<br/>bisection on VP..0"]
    D --> F["Region Check<br/>VDS >= VGS - VP ?"]
    C --> G["Plot<br/>plotting.plot_transfer_curve"]
    D --> G
    F --> H["CLI Report<br/>IDQ, VGSQ, VDSQ, VD, VS<br/>region + warnings"]
    G --> I["outputs/transfer_curve.png"]
```

### 4.1 Module Responsibilities

| ไฟล์ / ฟังก์ชัน | รับอะไร | คืนอะไร | หน้าที่ |
|---|---|---|---|
| `src/jfet_model.py :: validate_parameters` | `IDSS`, `VP` | `None` หรือ raise | ตรวจว่าค่าเป็นไปได้ทางฟิสิกส์ |
| `src/jfet_model.py :: drain_current` | `IDSS`, `VP`, `VGS` | `ID` (mA) | สมการ Shockley + จัดการ Cutoff / นอกช่วง |
| `src/jfet_model.py :: transfer_curve` | `IDSS`, `VP`, `points` | `(vgs_list, id_list)` | สร้างชุดข้อมูลสำหรับกราฟ |
| `src/self_bias.py :: solve_self_bias` | `VDD, RD, RS, IDSS, VP` | `BiasResult` | Bisection หา Q-point + ตรวจ Region |
| `src/plotting.py :: plot_transfer_curve` | พารามิเตอร์ + Q-point | `Path` ของ PNG | วาดกราฟและบันทึกไฟล์ |
| `src/cli.py :: main` | argv | exit code | รวมทุกโมดูลและพิมพ์รายงาน |
| `scripts/run_validation.py` | — | PASS/FAIL + exit code | รัน case J1–J6 เทียบค่าคาดหมาย |

### 4.2 สมการที่ใช้

```
Shockley (VP ≤ VGS ≤ 0):   ID = IDSS (1 − VGS/VP)²
Self-Bias:                 VG = 0, VS = ID·RS, VGS = −ID·RS
Bias equation ที่แก้:      G(VGS) = IDSS (1 − VGS/VP)² + VGS/RS = 0
Saturation check:          VDS ≥ VGS − VP
```

`G(VP) = VP/RS < 0`, `G(0) = IDSS > 0` และ `G` เพิ่มขึ้นเชิงเดียวบน `[VP, 0]`
จึงมีรากเดียวและ Bisection ลู่เข้าหาคำตอบทางฟิสิกส์เสมอ

---

## 5. Design Decisions

1. **Bisection บน `VGS` แทน Quadratic Formula บน `ID`**
   สมการกำลังสองให้สองรากและต้องเลือกเองทุกครั้ง การ bisection บนช่วง
   `[VP, 0]` บังคับขอบเขตฟิสิกส์ไว้ในตัว algorithm และอธิบายได้ด้วย
   Intermediate Value Theorem — ใช้ quadratic formula เฉพาะเป็นวิธีตรวจมือใน
   `validation.md`
2. **หน่วย mA / kΩ / V**
   ทำให้ `I·R` ออกมาเป็น V โดยตรง ลดโอกาส تبدیلหน่วยผิด
3. **แยก Validation ออกจาก Calculation**
   `validate_parameters` และ `_validate_circuit` ถูกเรียกก่อนคำนวณ
   อินพุตผิดจึงไม่ทำให้เกิดกราฟหรือ Q-point ปลอม
4. **Warning แทนการ clamp ค่า**
   เมื่อ `VDS < VGS − VP` โปรแกรมเก็บค่าจริงและรายงาน `model_valid = false`
   ตาม NFR-02
5. **แยก Plot ออกจาก Model**
   `jfet_model` และ `self_bias` ไม่ import matplotlib ทำให้ทดสอบได้โดยไม่ต้องมีจอ

---

## 6. Design Approval

**Design reviewed and approved by me.**

เหตุผล: โครงสร้าง Input → Validate → Transfer / Self-Bias → Result + Plot
ตรงกับใบงาน, แต่ละโมดูลมีหน้าที่เดียว, หน่วยชัดเจนทั้งระบบ,
มีจุดตรวจ Region แยกจากตัว solver และทุก Acceptance Criterion
ตรวจได้จากคำสั่งหรือสคริปต์ใน Repository โดยไม่ต้องเปิดกราฟ

> หมายเหตุ: ไฟล์นี้เป็นแบบที่ผู้เรียนตรวจและอนุมัติก่อนให้ AI สร้างโค้ด
> โดย AI ทำหน้าที่ร่างและชี้ช่องว่าง ผู้เรียนเป็นผู้ตัดสินใจขอบเขตสุดท้าย

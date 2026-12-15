# Lab 05 — JFET Analyzer: Validation Record

> ผู้จัดทำ: Phuriwat Thdee · B6814182
> วันที่รัน: 15 ธันวาคม 2569 · Python 3.12.7 · matplotlib 3.11.0

## 1. วิธีตรวจ

1. คำนวณค่าคาดหมาย (Expected) ด้วยมือจากสมการ Shockley และสมการ Self-Bias
2. รันโปรแกรมจริงด้วยคำสั่งที่ระบุในแต่ละ case
3. บันทึกค่าที่โปรแกรมรายงาน (Observed) แล้วเทียบเป็น PASS/FAIL
4. รันสคริปต์สรุปทั้งหมดอีกครั้งด้วย `python scripts/run_validation.py`

**เกณฑ์ผ่าน:** ผลต่างจากค่าคาดหมาย ≤ `1e-6` (หรือพฤติกรรม Warning / Error
ตรงตามที่กำหนด) ค่าที่แสดงด้านล่างคัดลอกมาจากผลรันจริง

---

## 2. ผลการตรวจ (Case J1–J6)

| Case | Input / Condition | Expected (คำนวณมือ) | Observed (โปรแกรม) | ผล |
|---|---|---|---|---|
| J1 | `IDSS = 8 mA, VP = −4 V, VGS = 0 V` | `ID = 8.000 mA` | `ID = 8.000 mA` | **PASS** |
| J2 | `VGS = VP = −4 V` | `ID = 0.000 mA` (Cutoff) | `ID = 0.000 mA` | **PASS** |
| J3 | `VGS = −2 V` | `ID = 2.000 mA` | `ID = 2.000 mA` | **PASS** |
| J4 | `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V` | `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`, Saturation | `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`, `region = saturation`, `model_valid = true` | **PASS** |
| J5 | J4 แต่ `VDD = 6 V` | `IDQ = 2.000 mA`, `VDSQ = 0.000 V` และต้องมี Warning (Triode) | `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 0.000 V`, `region = triode / ohmic`, `model_valid = false` + 2 Warnings | **PASS** |
| J6a | `VP = +4 V` | ปฏิเสธอินพุต (`VP` ต้อง < 0) | `ERROR: VP must be negative for an N-channel JFET (got 4 V).` exit code 2 | **PASS** |
| J6b | `VGS = +1 V` | ปฏิเสธเพราะนอกช่วง `VP ≤ VGS ≤ 0` | `ERROR: VGS = 1 V is above 0 V. ...` exit code 2 | **PASS** |

สรุป: **7/7 cases PASS**

---

## 3. การคำนวณอ้างอิงด้วยมือ

### 3.1 Transfer Model (case J3)

กำหนด `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`

```
ID = IDSS (1 − VGS/VP)²
   = 8 mA · (1 − (−2)/(−4))²
   = 8 mA · (1 − 0.5)²
   = 8 mA · 0.25
   = 2 mA
```

โปรแกรมรายงาน `2.000 mA` → ตรงกัน (PASS)

ตรวจเพิ่มที่ขอบเขต: `VGS = 0` → `8·1² = 8 mA` (= IDSS) และ
`VGS = VP = −4` → `8·0² = 0 mA` (Cutoff) ตรงกับ J1 และ J2

### 3.2 Self-Bias Q-Point (case J4)

กำหนด `VDD = 15 V`, `RD = 2 kΩ`, `RS = 1 kΩ`, `IDSS = 8 mA`, `VP = −4 V`

**ขั้นที่ 1 — ตั้งสมการ** (Gate ต่อกราวด์, `IG ≈ 0`):

```
VGS = −ID·RS = −ID·(1 kΩ)   →   VGS = −ID   (ID หน่วย mA)
```

**ขั้นที่ 2 — แทนลงใน Shockley:**

```
ID = 8 (1 − VGS/(−4))²
ID = 8 (1 + VGS/4)²
ให้ u = −VGS = ID:   u = 8 (1 − u/4)²
                      u = 8 − 4u + 0.5u²
              0.5u² − 5u + 8 = 0
                 u² − 10u + 16 = 0
                 (u − 2)(u − 8) = 0   →   u = 2 หรือ u = 8
```

**ขั้นที่ 3 — เลือกรากทางฟิสิกส์:**

- `ID = 8 mA` → `VGS = −8 V` ซึ่ง `VGS < VP = −4 V` → อยู่นอกแบบจำลอง (Cutoff) **ใช้ไม่ได้**
- `ID = 2 mA` → `VGS = −2 V` ซึ่งอยู่ใน `[−4, 0]` → **รากที่ถูกต้อง**

**ขั้นที่ 4 — ตรวจบริเวณการทำงาน:**

```
VDS = VDD − ID(RD + RS) = 15 − 2(2 + 1) = 15 − 6 = 9 V
VGS − VP = −2 − (−4) = 2 V
9 V ≥ 2 V  →  Saturation  (แบบจำลองใช้ได้)
VD = 15 − 2·2 = 11 V,  VS = 2·1 = 2 V
```

โปรแกรมรายงาน `IDQ = 2.000 mA`, `VGSQ = −2.000 V`, `VDSQ = 9.000 V`,
`VD = 11.000 V`, `VS = 2.000 V`, Region = Saturation → ตรงกัน (PASS)

**หมายเหตุวิธีของโปรแกรม:** โปรแกรมไม่แก้ quadratic formula แต่ใช้ Bisection
บน `G(VGS) = IDSS(1 − VGS/VP)² + VGS/RS` ในช่วง `[−4, 0]`
โดย `G(−4) = −4/1 = −4 < 0` และ `G(0) = 8 > 0` ฟังก์ชันเพิ่มขึ้นเชิงเดียว
รากจึงมีเพียงค่าเดียวและเป็น `VGS = −2 V` ตามที่คำนวณมือ (ลู่เข้าใน 36 รอบ)

### 3.3 กรณีที่แบบจำลองใช้ไม่ได้ (case J5)

เปลี่ยนเฉพาะ `VDD = 6 V` ค่า `IDQ` ยังเป็น 2 mA เพราะ Self-Bias ไม่ขึ้นกับ `VDD`
ในแบบจำลองนี้ แต่

```
VDS = 6 − 2(2 + 1) = 0 V
VGS − VP = 2 V
0 V < 2 V  →  ไม่อยู่ใน Saturation (Triode)  →  Shockley saturation model ใช้ไม่ได้
```

โปรแกรมจึงรายงาน `region = triode / ohmic (VDS < VGS - VP)` และ
`Status = WARNING (model not applicable)` พร้อมคำอธิบาย ไม่ยืนยันว่าเป็น
Q-point ที่ใช้ได้ → ตรงกับ AC-05 (PASS)

ข้อความ Warning ที่โปรแกรมพิมพ์จริง:

```text
Region   : triode / ohmic (VDS < VGS - VP)
Status   : WARNING (model not applicable)
WARNING: VDS = 0.000 V is below VGS - VP = 2.000 V. The JFET is not in
saturation, so the Shockley saturation model is NOT applicable. Do not
report this Q-point as valid.
WARNING: Q-point is a mathematical result only. Re-design VDD/RD/RS or use
a model that covers the triode region.
```

---

## 4. คำสั่งที่ใช้รันจริง

```bash
# Transfer + Q-point ปกติ (J1–J4)
python -m src.cli --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --vgs -2

# กรณี Warning (J5)
python -m src.cli --idss 8 --vp -4 --vdd 6 --rd 2 --rs 1 --no-plot

# กรณีอินพุตผิด (J6)
python -m src.cli --vp 4 --no-plot          # exit code 2
python -m src.cli --vgs 1 --no-plot         # exit code 2

# ตรวจทุก case พร้อมกัน
python scripts/run_validation.py
```

---

## 5. ผลรันสคริปต์ตรวจสอบ (คัดลอกจริง)

```text
JFET Analyzer - reference case validation
==============================================================================
J1   [PASS]  IDSS=8 mA, VP=-4 V, VGS=0 V
     expected: ID=8.000 mA
     observed: ID=8.000 mA
J2   [PASS]  VGS=VP=-4 V
     expected: ID=0.000 mA (cutoff)
     observed: ID=0.000 mA
J3   [PASS]  VGS=-2 V
     expected: ID=2.000 mA
     observed: ID=2.000 mA
J4   [PASS]  VDD=15 V, RD=2 kOhm, RS=1 kOhm
     expected: IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, saturation
     observed: IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, saturation (VDS >= VGS - VP)
J5   [PASS]  J4 with VDD=6 V
     expected: VDSQ=0.000 V, WARNING (not saturation)
     observed: VDSQ=0.000 V, triode / ohmic (VDS < VGS - VP)
J6a  [PASS]  VP=+4 V
     expected: Parameter error (VP must be < 0)
     observed: rejected
J6b  [PASS]  VGS=+1 V
     expected: Model-range error (VP <= VGS <= 0)
     observed: rejected
==============================================================================
Overall: ALL PASS (7/7 cases)
```

---

## 6. ข้อสังเกตจากการตรวจ

- ค่า `VDSQ` ของ J5 อาจแสดง `-0.000` จาก floating point โปรแกรมจึงปัดค่า
  ที่ใกล้ศูนย์ (`|VDS| < 1e-9`) เป็น `0.0` ก่อนตรวจ Region เพื่อไม่ให้
  classification ผิดพลาด
- J6 ทั้งสองกรณีหยุดก่อนสร้างกราฟและก่อนพิมพ์ตัวเลขใด ๆ
  (ตรวจ `--vgs` ล่วงหน้าใน `main`) จึงไม่มีผลลัพธ์ครึ่ง ๆ กลาง ๆ
- ค่า `IDSS`, `VP` ที่ใช้อ้างอิงเป็นค่าตัวอย่างในใบงาน ไม่ใช่ค่าจาก Datasheet
  ของอุปกรณ์จริง

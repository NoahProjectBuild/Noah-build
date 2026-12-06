# Phase 3B — 12-DOF 본체 섀시 · 배터리 레일 · ModPort CadPilot 가이드

`NOMAD v2.4.0` 기반 **`4× 200 mm 1515` 알루미늄 케이지(`COTS-A`)**, **`8 mm PA6-CF` 전단 격벽**, **`(±204,±70)` 외장 `Hip_AA`**, **`±32 mm` 배터리 슬라이드 레일**, **`ModPort-B (+30,0,+52)`** 및 **`150 mm Cam-B` 붐(`+270,0,+18`)** 을 제작하는 **CadPilot Overlay** 3모듈입니다.

| 모듈 | 레시피 JSON | 난이도 / 시간 | 핵심 내용 |
| :-: | :--- | :-: | :--- |
| **3B-1** | [noah-3b1-chassis-bulkheads.json](noah-3b1-chassis-bulkheads.json) | 초중급 · 22분 | `1515` 케이지, 전단 격벽(`Ø85.4×2.5`), 외장 `Hip_AA` `L-크래들` |
| **3B-2** | [noah-3b2-battery-avionics.json](noah-3b2-battery-avionics.json) | 입문 · 20분 | `-12 mm` 드롭 벨리(`±32 mm` 레일), `RPi 5` / `PDB` / `IMU` 트레이 |
| **3B-3** | [noah-3b3-modport-camera.json](noah-3b3-modport-camera.json) | 초중급 · 20분 | `ModPort-B(M4 ≤6 mm)`, 서비스 브리지, `150 mm Cam-B` 붐 |

* **상위 마스터 허브**: [../../cadpilot/README.md](../../cadpilot/README.md) · **문서형 가이드**: [../guides/README.md](../guides/README.md)

```powershell
python cad/cadpilot/build_all_recipes.py --track 3b --sync-cadlearning --launch 3b1
```

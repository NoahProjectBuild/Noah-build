# Phase 2A — 3-DOF 다리 & MGN12H 수직 지그 CadPilot 가이드

`ICD-LEG-2` (`NOMAD v2.4.0`) 기준 **3-DOF 다리 모듈(`Core-A` · `Shape-2` · `Calf-2` · `HTD-3M 10.5:1`)** 및 **`2020 + MGN12H 500 mm` 수직 테스트 지그**를 Fusion 360 위에서 단계별로 제작하는 **CadPilot Overlay** 3모듈입니다.

| 모듈 | 레시피 JSON | 난이도 / 시간 | 핵심 내용 |
| :-: | :--- | :-: | :--- |
| **2A-1** | [noah-2a1-hip-and-links.json](noah-2a1-hip-and-links.json) | 초중급 · 22분 | `Core-A(d1=39)`, `Shape-2(L1=160)`, `Calf-2(L2=160)` |
| **2A-2** | [noah-2a2-knee-belt-stops.json](noah-2a2-knee-belt-stops.json) | 초중급 · 20분 | `20T:30T` 풀리, `405-3M` 벨트, `e=6 mm` 텐셔너, `Foot-A`, 스톱 |
| **2A-3** | [noah-2a3-vertical-jig.json](noah-2a3-vertical-jig.json) | 입문 · 18분 | `2020(600)` + `MGN12H(500)` + `92×92` 어댑터 (`10 cm` 낙하 지그) |

* **상위 마스터 허브**: [../../cadpilot/README.md](../../cadpilot/README.md) · **문서형 가이드**: [../guides/README.md](../guides/README.md)

```powershell
python cad/cadpilot/build_all_recipes.py --track 2a --sync-cadlearning --launch 2a1
```

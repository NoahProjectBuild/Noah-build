# Phase 6A — Noah-Arm 5-DOF · 로컬 벅 · SO-101 어댑터 CadPilot 가이드

상판 **`Noah-ModPort v1.0`**(`40×40 M4 ≤6 mm` + `2× Ø5` 핀 + `AUX_XT30` + `AUX_USB`) 규격에 맞춰 **`Noah-Arm` 5-DOF 경량 로봇팔(`≤1.05 kg`)**, **`24V→7.4V/12V` 로컬 벅 전원 트레이**, **`SO-101` 어댑터 & 책상 클램프 지그**를 제작하는 **CadPilot Overlay** 3모듈입니다.

| 모듈 | 레시피 JSON | 난이도 / 시간 | 핵심 내용 |
| :-: | :--- | :-: | :--- |
| **6A-1** | [noah-6a1-arm-5dof-cad.json](noah-6a1-arm-5dof-cad.json) | 초중급 · 22분 | `J1~J3 Act-B` + `J4~J5 STS3215` + 카본 링크 (`≤1.05 kg`) |
| **6A-2** | [noah-6a2-local-buck-base.json](noah-6a2-local-buck-base.json) | 입문 · 18분 | `24V→7.4V/12V` 벅, `15 A` 퓨즈, `PESD1CAN`, `120 Ω` Cold-Swap |
| **6A-3** | [noah-6a3-so101-adapter-jig.json](noah-6a3-so101-adapter-jig.json) | 입문 · 18분 | `SO-101`/터렛 `ModPort` 어댑터 & 책상 `C-클램프` 테스트 지그 |

* **상위 마스터 허브**: [../../cadpilot/README.md](../../cadpilot/README.md) · **문서형 가이드**: [../guides/README.md](../guides/README.md)

```powershell
python cad/cadpilot/build_all_recipes.py --track 6a --sync-cadlearning --launch 6a1
```

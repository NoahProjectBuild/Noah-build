# Track ENV — Zero-Wait ICD 더미 엔벨로프 CadPilot 가이드

선행 기어(`1B`)나 몸통(`3B`) 완성 전에도 다리·본체·로봇팔 트랙을 동시에 설계할 수 있는 **`Actuator_QDD_Env` (`Ø85.0 × 50.0 mm`, `PCD Ø76/Ø32`)** 및 **`ModPort_TopDeck_Env` (`80×80 mm`)** 더미 제작용 **CadPilot Overlay** 레시피입니다.

* **레시피**: [noah-env1-icd-dummies.json](noah-env1-icd-dummies.json) (8스텝 · `production`)
* **상위 마스터 허브**: [../../cadpilot/README.md](../../cadpilot/README.md) · **트랙 개요**: [../README.md](../README.md)

```powershell
python cad/cadpilot/build_all_recipes.py --track env --sync-cadlearning --launch env1
```

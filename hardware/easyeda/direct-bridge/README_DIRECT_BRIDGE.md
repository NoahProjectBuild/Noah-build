# Noah Direct Bridge — MCP 없이 EasyEDA Pro 직접 제어하기

`easyeda-mcp-pro`의 프로파일(`TOOL_PROFILE`) 제한이나 대용량 배치 한계에 의존하지 않고, **EasyEDA Pro 공식 확장(`.eext`) API**를 로컬 WebSocket/HTTP(`127.0.0.1:27189`)로 직접 호출하기 위한 경량 브릿지입니다.
(`easyeda-mcp-pro`와 별도 포트를 사용하므로 두 브릿지를 동시에 띄워 둘 수 있습니다.)

> Antigravity / Claude Code MCP 연동 방법과 커스텀 `.eext` 확장 제작·재빌드 전체 가이드는 [docs/EASYEDA_AI_AUTOMATION.md](../../../docs/EASYEDA_AI_AUTOMATION.md)를 참고하세요.

## 구성 파일

| 파일 | 역할 |
| :--- | :--- |
| `noah-direct-control.eext` | EasyEDA Pro에 가져오기(Import)할 패키징된 확장 (`zip`) |
| `extension/` | 확장 소스 (`extension.json`, `dist/index.js`) — 수정 후 `python build_eext.py`로 재패키징 |
| `build_eext.py` | `extension/`을 `noah-direct-control.eext`로 묶는 패키징 스크립트 |
| `noah_eda_daemon.mjs` | 로컬 데몬 (`127.0.0.1:27189`, 외부 패키지 의존성 0, 기본 패시브 대기 모드) |
| `noah_eda_cli.mjs` | 터미널에서 EasyEDA SDK API를 호출하는 CLI |
| `examples/inspect_board.py` | Python 표준 라이브러리(`urllib.request`) 기반 읽기 전용 보드/DRC 점검 예제 |

## 빠른 시작 (Quick Start)

1. **로컬 데몬 실행** (기본값은 보드를 건드리지 않는 안전한 패시브 브릿지 모드입니다):
   ```powershell
   node hardware/easyeda/direct-bridge/noah_eda_daemon.mjs
   ```
   *(Noah `Board1` 전용 4층 DRC 규칙을 접속 즉시 자동 적용하려면 `--auto-rules` 플래그를 명시하세요.)*
2. **EasyEDA Pro에 확장 가져오기**:
   * EasyEDA Pro → **고급(Advanced) → 확장 관리자(Extensions Manager) → 가져오기(Import)** → `hardware/easyeda/direct-bridge/noah-direct-control.eext` 선택
   * **"외부 상호작용 허용(Allow External Interaction)"** 체크 및 활성화
   * 자동 연결되지 않으면 상단 메뉴 **Noah Direct → 3. Connect Local Daemon (27189)** 클릭
3. **연결 및 읽기 전용 점검**:
   ```powershell
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs status
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs apis
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs drc
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs call pcb_PrimitiveComponent getAll
   python hardware/easyeda/direct-bridge/examples/inspect_board.py
   ```

## CLI 명령 요약

```powershell
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs status
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs last
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs apply-rules
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs drc
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs snapshot
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs apis
node hardware/easyeda/direct-bridge/noah_eda_cli.mjs call <module> <method> [jsonParamsArray]
```

`call <모듈> <메서드> '[인자 배열]'` 형식으로 `eda.pcb_*`, `eda.sch_*`, `eda.dmt_*` 등 EasyEDA Pro 확장 SDK 메서드를 직접 호출할 수 있습니다.

### Noah 4층 FOC DRC 프리셋 (`apply-rules` / `--auto-rules`)
* `Safe Spacing` 매트릭스의 타이트한 간격(`≈6 mil`)을 JLCPCB 4층 기본 공정 이내인 **`5 mil (0.127 mm)`** 로 조정 (단위 `mm` / `10mil` / `mil` 자동 감지, 보드 외곽·홀 간격 등 큰 값은 유지)
* 동일 풋프린트 내부 패드 검사 플래그 해제 및 규칙 이름 `Noah_JLCPCB_4L_FOC` 저장
* Net Class 생성: `Power_Motor`, `Power_Logic`, `FOC_Sense_SPI`
* 차동쌍 생성: `USB_DIFF` (`USB_D+`/`USB_D-`), `CAN_DIFF` (`CAN_H`/`CAN_L`)
* 실행 전 원본 설정은 결과 리포트(`last_rule_execution.json`)의 `rawBefore`에 기록됩니다.

## 참고: 파일 기반 외부 라우터 연동 (Specctra DSN / SES)

EasyEDA Pro 메뉴의 `파일 → 내보내기 → 라우팅 파일(.dsn)`로 보드를 내보낸 뒤 외부 라우터(Freerouting 등) 또는 자체 Python 스크립트로 배선하고 `파일 → 가져오기 → 라우팅 세션(.ses)`로 다시 불러올 수 있습니다. (`easyeda-mcp-pro`의 `easyeda_pcb_export_route_context`를 사용할 경우 `~/.easyeda-mcp-pro/artifacts/<project-id>-route-context` 아래에 DSN이 생성됩니다.)

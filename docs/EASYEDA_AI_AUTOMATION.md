# EasyEDA Pro AI 연동 가이드 (MCP & 커스텀 Direct Bridge 확장)

이 문서는 **Antigravity** 또는 **Claude Code**에서 **EasyEDA Pro**를 AI와 연결해 회로도·PCB 검사, DRC/ERC 검증, 배치·배선·제조 산출물 내보내기를 수행하는 두 가지 방법을 설명합니다.

1. **방법 A (`easyeda-mcp-pro` MCP 서버)**: 검증된 84~140개의 MCP 도구를 통해 회로도/PCB를 조회·검증·내보내기하는 표준 방식
2. **방법 B (`Direct Bridge` 커스텀 `.eext` 확장 + 로컬 데몬)**: MCP 서버에 의존하지 않고 EasyEDA Pro 공식 확장 SDK(`eda.pcb_*`, `eda.sch_*`, `eda.dmt_*`) 전체를 `127.0.0.1:27189` HTTP/WebSocket으로 직접 호출하는 방식

---

## 1. 두 가지 연동 방식 비교

| 항목 | 방법 A: `easyeda-mcp-pro` (MCP) | 방법 B: `Direct Bridge` (커스텀 `.eext`) |
| :--- | :--- | :--- |
| **통신 구조** | AI 클라이언트 ↔ `stdio` MCP 서버 ↔ 브릿지 확장 | AI/CLI/Python ↔ HTTP(`127.0.0.1:27189`) ↔ Node 데몬 ↔ WS ↔ `.eext` 확장 |
| **도구 범위** | 스키마화된 도구 (`core` 84 ~ `experimental` 140개) | EasyEDA Pro 확장 SDK 전체 (`eda.*` 리플렉션 호출) |
| **강점** | 회로/BOM/LCSC 소싱/DRC·ERC 리뷰, 트랜잭션, Gerber/PDF 내보내기 | 프로파일 제한 없음, 대량 배치(`batch_create`/`call_api`), 커스텀 메뉴/룰 직접 구현 |
| **실행 요구사항** | Node.js `24.x` (`>=24 <25`) + EasyEDA Pro (`^3.0.0`) | 표준 Node.js (외부 npm 의존성 0) + EasyEDA Pro (`^3.0.0`) |
| **동시 실행** | 가능 (포트 충돌 없음) | 가능 (`27189` 루프백 전용) |

> 두 방식 모두 각자의 `.eext` 확장을 EasyEDA Pro에 설치해 동작하며 포트가 겹치지 않으므로 동시에 연결해 두고 목적에 따라 병행 사용할 수 있습니다. 단, 두 브릿지 모두 **EasyEDA Pro에서 현재 포커스된 문서 탭**을 대상으로 동작하므로 쓰기 작업 전 활성 탭을 확인해야 합니다.

---

## 2. 방법 A: `easyeda-mcp-pro` 연결하기 (Antigravity & Claude Code)

[`easyeda-mcp-pro`](https://github.com/oaslananka/easyeda-mcp-pro)는 EasyEDA Pro용 오픈소스 MCP 서버입니다.

### 2.1 사전 요구 사항

* **EasyEDA Pro**: v3.0 이상 (`^3.0.0` / `v4.x` 지원)
* **Node.js `24.x`** (`package.json` 기준 `>=24 <25` 요구)
  * 시스템 기본 Node 버전이 다르다면 별도 폴더에 Node 24 바이너리를 두고 설정 파일에서 그 실행 경로를 직접 지정하면 됩니다.

### 2.2 1단계 — EasyEDA Pro에 MCP 브릿지 확장 설치

1. 터미널에서 번들 확장(`.eext`) 경로를 확인하거나 엽니다:
   ```bash
   npx easyeda-mcp-pro extension --open
   ```
   *(사전 설치된 패키지 경로에서 `easyeda-bridge-extension.eext` 파일을 직접 찾아도 됩니다.)*
2. **EasyEDA Pro** 실행 → 상단 메뉴 **고급(Advanced) → 확장 관리자(Extensions Manager) → 가져오기(Import)** → `easyeda-bridge-extension.eext` 선택
3. 확장 목록에서 **"외부 상호작용 허용(Allow External Interaction)"** 을 체크하고 활성화합니다.
4. EasyEDA Pro를 재시작한 뒤 프로젝트를 열고, 상단 메뉴에서 **`MCP Bridge → Connect Local`** 을 클릭합니다.
5. 터미널에서 연결 상태를 점검합니다:
   ```bash
   npx easyeda-mcp-pro --doctor
   ```

### 2.3 2단계 — Antigravity에 연결

자동 등록 CLI를 사용하거나 Antigravity MCP 설정 파일에 직접 추가할 수 있습니다.

* **자동 등록**:
  ```bash
  npx easyeda-mcp-pro setup all
  ```
* **수동 설정** (`~/.gemini/config/mcp_config.json`, Windows: `%USERPROFILE%\.gemini\config\mcp_config.json`):

  ① 표준 `npx` 방식:
  ```json
  {
    "mcpServers": {
      "easyeda-mcp-pro": {
        "command": "npx",
        "args": ["-y", "easyeda-mcp-pro"],
        "env": {
          "TOOL_PROFILE": "pro"
        }
      }
    }
  }
  ```

  ② 시스템 Node와 분리된 전용 Node 24 경로를 직접 지정하는 방식 (Windows 예시):
  ```json
  {
    "mcpServers": {
      "easyeda-mcp-pro": {
        "command": "<path-to-node24>/node.exe",
        "args": ["<path-to-easyeda-mcp-pro>/dist/index.js"],
        "env": {
          "TOOL_PROFILE": "pro"
        }
      }
    }
  }
  ```

* **`TOOL_PROFILE` 선택 기준**:
  * `core` (84개): 기본 조회·검증 위주
  * `pro` (115개, **Noah 권장**): 회로도/PCB 설계 리뷰·BOM·내보내기 포함
  * `full` (132개) / `dev` (137개) / `experimental` (140개): 확장·실험 기능 포함
* 설정 저장 후 Antigravity를 재시작하고, 채팅에서 `easyeda_health_check` 및 `easyeda_bridge_status` 호출이 정상 응답하는지 확인합니다.

### 2.4 3단계 — Claude Code에 연결

#### 방법 1: `claude mcp add` CLI 등록

* **macOS / Linux**:
  ```bash
  claude mcp add easyeda-mcp-pro --scope user -e TOOL_PROFILE=pro -- npx -y easyeda-mcp-pro
  ```
* **Windows (PowerShell / CMD)**:
  ```powershell
  claude mcp add easyeda-mcp-pro --scope user -e TOOL_PROFILE=pro -- cmd /c npx -y easyeda-mcp-pro
  ```
  *(전용 Node 24 경로를 쓸 때는 `-- <path-to-node24>/node.exe <path-to-easyeda-mcp-pro>/dist/index.js` 형식으로 지정합니다.)*

#### 방법 2: 저장소 공유용 `.mcp.json` (`--scope project`)

프로젝트 루트에 `.mcp.json`을 두면 팀원/기여자가 같은 MCP 구성을 공유할 수 있습니다.

```json
{
  "mcpServers": {
    "easyeda-mcp-pro": {
      "command": "npx",
      "args": ["-y", "easyeda-mcp-pro"],
      "env": {
        "TOOL_PROFILE": "pro"
      }
    }
  }
}
```

#### 연결 확인

```bash
claude mcp list
claude mcp get easyeda-mcp-pro
```

Claude Code 세션 내부에서는 `/mcp` 명령으로 서버 연결 및 도구 로드 상태를 확인할 수 있습니다.

### 2.5 실전 운용 주의사항 (Noah Phase 1A 경험 기준)

* **활성 탭 포커스 확인**: 회로도(`P1`)와 PCB(`Board1`)가 동시에 열려 있을 때 브릿지가 다른 탭을 바라볼 수 있습니다. 작업 전 `easyeda_document_activate`로 대상 문서를 명시적으로 활성화하세요.
* **명시적 저장**: MCP 쓰기 작업은 메모리상의 문서를 수정하므로 변경 완료 후 반드시 `easyeda_project_save` (또는 EasyEDA GUI `Ctrl+S`)로 저장해야 합니다.
* **대용량 3D 파일 전송 한도**: `STEP` 등 수 MB 이상 파일은 브릿지 메시지 한도(~8 MB)에 걸릴 수 있습니다. 이 경우 경량 `OBJ` 내보내기 또는 EasyEDA GUI `파일 → 내보내기 → 3D` 메뉴를 직접 사용하세요.

---

## 3. 방법 B: MCP 없이 직접 EasyEDA Pro 확장(`.eext`) 만들어 연결하기 (`Direct Bridge`)

MCP 서버가 노출하지 않는 세부 SDK 메서드를 호출하거나, `TOOL_PROFILE` 제한·메시지 크기 제약 없이 수백 개의 비아/트랙/실크스크린을 고속 일괄 처리하려면 **EasyEDA Pro 공식 확장(`.eext`) + 로컬 Node.js 데몬** 조합을 직접 구축해 사용할 수 있습니다. Noah 저장소의 [hardware/easyeda/direct-bridge/](../hardware/easyeda/direct-bridge/README_DIRECT_BRIDGE.md)에 즉시 실행 가능한 구현체가 포함되어 있습니다.

### 3.1 아키텍처

```mermaid
flowchart LR
    agent["AI Agent / CLI / Python"] -->|"HTTP POST 127.0.0.1:27189/rpc"| daemon["noah_eda_daemon.mjs (Zero-Dep Node.js)"]
    daemon <-->|"WebSocket ws://127.0.0.1:27189"| ext["noah-direct-control.eext (EasyEDA Pro)"]
    ext -->|"eda.* SDK Reflection"| sdk["eda.pcb_* / eda.sch_* / eda.dmt_*"]
```

* `noah_eda_daemon.mjs`: 외부 npm 패키지 없이 Node.js 내장 `node:http`, `node:crypto`만으로 WebSocket 업그레이드와 HTTP JSON RPC 서버(`127.0.0.1:27189`)를 동시에 처리합니다.
* `noah-direct-control.eext`: EasyEDA Pro 내부에서 실행되며 데몬에 WebSocket으로 접속해 `eda.*` API 호출을 중계합니다.

### 3.2 저장소에 포함된 Direct Bridge 바로 사용하기

1. **로컬 데몬 실행** (기본값은 보드를 변경하지 않는 안전한 패시브 브릿지 모드입니다):
   ```powershell
   node hardware/easyeda/direct-bridge/noah_eda_daemon.mjs
   ```
   *(Noah `Board1` 전용 4층 DRC 규칙을 연결 즉시 자동 적용하려면 `--auto-rules` 플래그를 추가하세요.)*
2. **EasyEDA Pro에 `.eext` 가져오기**:
   * EasyEDA Pro → **고급(Advanced) → 확장 관리자(Extensions Manager) → 가져오기(Import)** → [noah-direct-control.eext](../hardware/easyeda/direct-bridge/noah-direct-control.eext) 선택
   * **"외부 상호작용 허용(Allow External Interaction)"** 체크 및 활성화
   * 토스트 알림(`Noah daemon connected`)이 뜨지 않으면 상단 메뉴 **Noah Direct → 3. Connect Local Daemon (27189)** 클릭
3. **CLI 및 Python으로 동작 확인 (읽기 전용)**:
   ```powershell
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs status
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs apis
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs drc
   node hardware/easyeda/direct-bridge/noah_eda_cli.mjs call pcb_PrimitiveComponent getAll
   python hardware/easyeda/direct-bridge/examples/inspect_board.py
   ```

### 3.3 Antigravity / Claude Code에서 MCP 없이 활용하기

MCP 도구가 비활성화된 환경에서도, AI 에이전트가 터미널 실행 권한으로 `noah_eda_cli.mjs` 또는 `http://127.0.0.1:27189/rpc`로 요청을 보내는 Python 스크립트를 실행하면 EasyEDA Pro를 직접 제어할 수 있습니다.

```python
import json, urllib.request

def call_eda(module: str, method: str, params: list | None = None):
    body = json.dumps({
        "cmd": "call_api",
        "args": {"module": module, "method": method, "params": params or []},
    }).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:27189/rpc",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

print(call_eda("dmt_SelectControl", "getCurrentDocumentInfo"))
```

### 3.4 HTTP 엔드포인트 & RPC 명령 요약

| 경로 / RPC `cmd` | 설명 |
| :--- | :--- |
| `GET /status` | 데몬 상태 및 확장 WebSocket 연결 여부(`extensionConnected`) 반환 |
| `GET /last-result` | 마지막 `apply_rules` 실행 리포트(`last_rule_execution.json`) 반환 |
| `POST /rpc` `{"cmd": "ping"}` | 확장 응답 및 버전(`1.0.5`) 확인 |
| `POST /rpc` `{"cmd": "list_eda_apis"}` | 현재 EasyEDA Pro 런타임이 노출하는 전체 `eda.*` 모듈/메서드 목록 |
| `POST /rpc` `{"cmd": "call_api", "args": {"module", "method", "params"}}` | 임의의 `eda.<module>.<method>(...params)` 호출 (`$polygon` / `$complexPolygon` 자동 변환 지원) |
| `POST /rpc` `{"cmd": "batch_create" \| "batch_delete", "args": {"items"}}` | 트랙·비아·실크스크린 다량 생성/삭제 일괄 처리 |
| `POST /rpc` `{"cmd": "get_components_slim"}` | PCB 부품 목록(`primitiveId`, `designator`, `x`, `y`, `rotation`, `layer`) 경량 조회 |
| `POST /rpc` `{"cmd": "apply_placement_batch", "args": {"items"}}` | 부품 좌표/회전/층 일괄 이동 |
| `POST /rpc` `{"cmd": "drc_check", "args": {"strict", "ui"}}` | 실시간 DRC 실행 |
| `POST /rpc` `{"cmd": "get_rules_raw"}` / `"apply_rules"` | 현재 DRC 규칙 원본 덤프 / Noah 4층 DRC 규칙(`Noah_JLCPCB_4L_FOC`) 적용 |

### 3.5 직접 커스텀 확장(`.eext`) 수정·제작·재빌드하기 (From Scratch)

`.eext` 파일은 본질적으로 루트에 `extension.json`과 진입점 JS(`dist/index.js`)를 담은 **ZIP 아카이브**입니다.

1. **매니페스트 ([extension.json](../hardware/easyeda/direct-bridge/extension/extension.json)) 핵심 필드**:
   * `uuid`: 32자리 16진수 고유 ID (새 확장을 만들 때는 중복되지 않는 새 UUID 부여)
   * `engines.eda`: `"^3.0.0"`
   * `entry`: `"./dist/index"`
   * `allowExternalInteraction`: **`true`** (로컬 WebSocket/HTTP 통신 허용에 필수)
   * `activationEvents.onStartupFinished`: `true` (에디터 시작 시 자동 활성화)
   * `headerMenus`: `home`, `sch`, `pcb` 메뉴바에 등록할 항목과 `registerFn` 이름 매핑
2. **확장 엔트리 ([extension/dist/index.js](../hardware/easyeda/direct-bridge/extension/dist/index.js)) 핵심 설계**:
   * **IIFE + 전역 노출**: `edaEsbuildExportName` 즉시실행함수 패턴으로 작성하고 `headerMenus`에 등록한 함수명을 `globalThis`와 `eda` 객체에 노출합니다.
   * **WebSocket 3단 폴백**: EasyEDA 버전에 따라 `eda.sys_WebSocket.register(...)` → `eda.sys_WebSocket.create(...)` → `globalThis.WebSocket` 순으로 연결을 시도합니다.
   * **하트비트 워치독**: `eda.sys_Timer`로 `10초` 주기 `ping_hb` 응답을 감시하고 `25초` 이상 무응답 시 자동 재연결합니다.
   * **제네릭 API 리플렉션 (`call_api`)**: `eda[module][method](...params)`를 동적으로 호출하며, `$polygon` / `$complexPolygon` 플레이스홀더를 `eda.pcb_MathPolygon` 객체로 자동 변환(`materialize`)합니다.
3. **수정 후 `.eext` 재빌드**:
   ```powershell
   python hardware/easyeda/direct-bridge/build_eext.py
   ```
   생성된 `noah-direct-control.eext`를 EasyEDA Pro 확장 관리자에서 다시 가져오기(Import)하면 새 버전이 즉시 반영됩니다.

### 3.6 보안 및 보드 보호 원칙

* **루프백 바인딩 유지**: `noah_eda_daemon.mjs`의 `HOST = '127.0.0.1'`을 `0.0.0.0`으로 변경하지 마세요. 외부 네트워크에 로컬 EasyEDA 제어 포트가 노출됩니다.
* **문서 타입 확인 후 쓰기**: PCB 전용 API(`pcb_*`) 호출 전에는 `dmt_SelectControl.getCurrentDocumentInfo()`의 `documentType === 3` 여부를 확인하세요 (`1`은 회로도).
* **쓰기 전 JSON 백업**: 부품 이동, 비아/트랙 수정 등 되돌리기 어려운 대량 배치를 실행하기 전에는 반드시 현재 상태를 JSON 스냅샷으로 먼저 저장하세요.

---

## 4. 참고: 파일 기반 외부 라우터 연동 (`Specctra DSN / SES`)

MCP나 확장 없이도 EasyEDA Pro는 표준 Specctra 파일 교환을 지원합니다.

* 내보내기: EasyEDA Pro `파일 → 내보내기 → 라우팅 파일(.dsn)` (또는 `easyeda-mcp-pro`의 `easyeda_pcb_export_route_context`)
* 외부 라우팅: Freerouting 등 외부 오토라우터 또는 자체 Python 최적화 스크립트 실행
* 가져오기: EasyEDA Pro `파일 → 가져오기 → 라우팅 세션(.ses)`

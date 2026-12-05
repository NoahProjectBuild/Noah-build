## 변경 요약 (Summary)
<!-- 무엇을 왜 변경했는지 간결하게 적어 주세요. -->

* 관련 이슈: #

## 변경 영역 (Scope)
- [ ] `hardware/` (회로도 / PCB / BOM / JLCPCB 패키지)
- [ ] `cad/fusion360/` (기구 CAD / STEP / 3D 프린팅 공차)
- [ ] `firmware/actuator_esp32s3/` (드라이버 / 브링업 / 테스트 / 가이드)
- [ ] `software/` 또는 `sim/mujoco/` (호스트 CAN / IK / MuJoCo)
- [ ] `docs/` 또는 CI/툴링 (`AGENTS.md`, `ROADMAP.md`, `CONTRIBUTING.md` 등)

## 검증 결과 (Verification)
<!-- 실행한 명령과 실제 출력 결과를 붙여넣어 주세요. -->
- [ ] 펌웨어 호스트 테스트 (`.\firmware\actuator_esp32s3\grade.ps1 0` 및 해당 단계 통과)
- [ ] PlatformIO 크로스 컴파일 (`.\firmware\actuator_esp32s3\grade.ps1 pio`)
- [ ] 호스트 CAN / 제어 테스트 (`python -m pytest software/leg_controller/tests -v`)
- [ ] PCB DRC `0`건 확인 (하드웨어 변경 시)
- [ ] `STEP` 파일 및 실측/출력 정보 포함 (CAD 변경 시)
- [ ] `main`의 스타터 키트(`TODO` / `___`) 및 개인 `learning_log` 미침범 확인
- [ ] 포크/팀 제작 레포(전 Phase)에서 도출한 가이드·트러블슈팅·공용 개선 PR인 경우, 학습용 TODO 빈칸 풀이 답안·개체별 설정·개인 로그를 제외하고 공용 변경분만 포함함

## AI 에이전트 사용 여부
<!-- 예: Antigravity / Claude Code / Codex 등을 사용했다면 어떤 부분을 보조받았는지, 그리고 직접 검증한 내용을 적어 주세요. -->
- [ ] AI 코딩 에이전트를 사용함 (로컬 `AGENTS.md` 규칙 준수 확인)

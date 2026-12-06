# 레고 설명서 0A: 2-레포 Git 운영 · `Public-First` 브랜치 · 업스트림 기여 루틴

목표: `Noah` 가이드 레포(`srain0626/Noah`)와 팀 제작 레포(`Noah-build` 등 Org Fork)를 **충돌 없이 운영**하고, 공용 산출물을 `main`에 먼저 반영한 뒤 로컬 작업 브랜치로 흡수하는 `Public-First` 워크플로우를 직접 손에 익힙니다.

> 상위 레퍼런스: [../../AGENTS.md](../../AGENTS.md) · [../../CONTRIBUTING.md](../../CONTRIBUTING.md) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 이 가이드는 실물 하드웨어 완성 없이 Git 저장소와 터미널만 있으면 즉시 진행할 수 있습니다.

---

## 0단계: 작업 대상 확인

1. 👉 **로컬 저장소 상태 확인**
   ```powershell
   git status -sb        # 현재 브랜치와 untracked/modified 파일 확인
   git remote -v         # origin / upstream 리모트 확인
   git branch -a         # main / my-progress 등 로컬·원격 브랜치 확인
   ```
2. **건드리지 않을 영역 (불변식)**:
   * `main`의 [../../firmware/actuator_esp32s3/include/core/*.h](../../firmware/actuator_esp32s3/include/core/) 및 [../../software/leg_controller/*.py](../../software/leg_controller/)의 학습용 `TODO` / `___` 빈칸 — **합의 없이 완성 코드로 덮어쓰기 금지** ([../../AGENTS.md](../../AGENTS.md) §2 스타터 키트 보호)
   * `contracts/`의 볼트원·핀맵·CAN ID·관절명/부호·TF 좌표 — `[ICD]` PR로만 변경

---

## 1단계: 핵심 원리 — 2-레포 구조와 3종 브랜치 역할

| 리모트 / 브랜치 | URL 예시 | 역할 |
| :--- | :--- | :--- |
| `origin` (가이드 레포) | `https://github.com/srain0626/Noah.git` | **단일 기준선** — 공용 가이드·스켈레톤·검증된 하드웨어/CAD 산출물 |
| `origin` (팀 제작 레포) | `<org>/Noah-build` (Fork/Template) | 팀 실물 제작·개체별 캘리브레이션·현장 로그 (비공개 가능) |
| `main` | — | 누구나 따라 만들 수 있는 공개 스타터 키트. **개인 풀이 답안·일회성 실험물 금지** |
| `my-progress` 등 로컬 브랜치 | — | `1C-1 ~ 1C-6` 빈칸 풀이, 개체별 튜닝 파라미터, 로컬 실험 산출물 |

1. **`Public-First` 원칙**: 새 Phase/Stage 시작이나 공용 가이드·로드맵·스켈레톤 갱신은 **항상 `main`에 먼저 반영 → 로컬 브랜치가 `git merge main`으로 흡수**하는 순서를 지킵니다. 이 순서를 지키면 포크 간 divergence가 생기지 않습니다.
2. **검산 예시 — 동기화 확인**:
   ```powershell
   git checkout main
   git pull --ff-only origin main   # fast-forward만 허용 (의외 merge 방지)
   git log --oneline -1             # 최신 커밋 해시를 PR/이슈 기록과 대조
   ```
   `--ff-only`가 실패하면 로컬 `main`에 커밋이 섞여 있다는 신호이므로 `git rebase origin/main` 또는 리셋으로 정리한 뒤 다시 시도합니다.
3. **업스트림 기여 의무 (전 Phase 자동 준수)**: 어느 Phase에서든 새로 만든 가이드·드라이버·`STEP`·테스트는 **개인 답안을 제외하고 `srain0626/Noah` `main`에 PR로 기여**합니다. 포크 기반 작업이라면 PR 전용 브랜치를 분리합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 리모트 구조 구성 (팀 제작 레포 사용 시)

```powershell
git clone https://github.com/<org>/Noah-build.git   # origin = 팀 제작 레포
cd Noah-build
git remote add upstream https://github.com/srain0626/Noah.git
git fetch upstream
git remote -v    # origin + upstream 2줄이 보여야 합니다
```

* 기준선 반영은 `git merge upstream/main` (rebase보다 히스토리 보존이 안전).

### ② `Public-First` 전환 루틴 (가이드 레포 기여)

```powershell
# 1) 로컬 작업 브랜치 상태 정리 후 main으로
git checkout main
git pull --ff-only origin main

# 2) 공개용 공용 파일만 선택 스테이징 (전체 add 금지!)
git status -sb
git add docs/GUIDES_INDEX.md firmware/actuator_esp32s3/src/drivers/twai_can_esp32.cpp
git commit -m "feat(1c-0): public infrastructure patch"
git push origin main

# 3) 로컬 작업 브랜치로 복귀해 최신 main 반영
git checkout my-progress
git merge main
```

**손으로 확인할 것**: ②의 `git status -sb` 출력에서 스테이징 목록에 `include/core/*.h`나 `software/leg_controller/*.py`가 **없는지** 직접 눈으로 검산하세요.

### ③ 포크 기반 PR 브랜치 분리 (업스트림 기여)

```powershell
git remote add upstream https://github.com/srain0626/Noah.git  # 미등록 시
git fetch upstream
git checkout -b docs/phase0-repo-workflow upstream/main
# ... 가이드/공용 변경분만 커밋 (개인 답안·개체별 설정 제외) ...
gh pr create --repo srain0626/Noah --base main   # gh 미설치 시 푸시 후 웹 PR
```

---

## 3단계: 자가 검증 (DoD)

1. 아래 3가지 모두 성립하는지 직접 확인합니다:
   ```powershell
   git remote -v                                        # upstream(또는 origin=Noah) 등록 확인
   git diff upstream/main -- "*include/core/*.h"      # 스타터 키트 빈칸 diff 0줄이어야 PASS
   git diff upstream/main -- "*software/leg_controller/*.py"  # 동일하게 0줄
   ```
2. **합격 기준**: `upstream` 리모트 등록 확인 + 스타터 키트 파일 diff **`0줄`** + `main` 푸시 성공.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `git pull` 시 의외의 merge 커밋 발생 | 로컬 `main`에 커밋이 섞임 | `git pull --ff-only`로 막고, 로컬 커밋은 작업 브랜치로 이동 후 리셋 |
> | PR에 개인 빈칸 풀이 답안이 섞임 | `git add .` 남용 | `git add <public-files...>` 선택 스테이징만 사용 |
> | 팀 제작 레포가 가이드 기준선보다 뒤처짐 | `upstream/main` merge 누락 | `git fetch upstream && git merge upstream/main` |
> | `main` 푸시 거부 (권한 없음) | Fork에서 직접 push 시도 | PR 브랜치(`docs/...`, `feat/...`)로 푸시 후 웹에서 PR 생성 |

* **안전 규격 remind**: 어떤 브랜치에서도 `Board1 v1.0` 핀맵(`ENC_CS=21`, `STAT_LED=14`), `VREF_DIV=1`(`0x0243`), `XT30APB(2+2)` 패드 순서(`CAN_H/CAN_L/GND/VM`)를 바꾸는 커밋은 `[ICD]` 합의 없이는 merge 금지입니다.
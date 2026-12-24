# Raft Architect (래프트 건축 플래너)

GitHub Pages 정적 호스팅을 지원하는 Raft (Final Chapter 1.0) 2D/3D 건축 플래너입니다.

## 주요 기능
- **2D 건축 / 평면 도면(PNG) / 3D WebGL 뷰(Three.js)** 지원
- **래프트 동일 3D 자동 적층**: 층 선택 없이 커서가 가리키는 바닥·기둥·벽·지붕 위에 바로 쌓기
- **실시간 협동 건축 방 (Firebase Realtime Database)**: 방 ID/공유 링크, 실시간 동기화, 접속자 닉네임·인원 표시, 자동/수동 클라우드 저장, 선택적 편집 비밀번호(구경 전용 모드)
- **58종 전 카탈로그 실제 Raft 3D 모델 (`./models/*.glb`) & 인게임 아이콘 (`./icons/*.png`)**
- **배치 규칙 검증**: 고정식 닻(`water_hole`), 엔진·전기 정수기(`hybrid_water`), 층/벽부착/수집 그물 규칙
- **자동 재료 계산기(BOM)**, **`.json` 파일 백업/불러오기**, **내장 회귀 테스트 스위트(36종)**

## 협동 방(Firebase) 연결 설정
1. [Firebase 콘솔](https://console.firebase.google.com/)에서 무료(Spark) 프로젝트 생성 → **Realtime Database** 생성
2. **규칙(Rules)** 탭에 `database.rules.json` 내용 붙여넣기 후 게시
3. 프로젝트 설정 → 내 앱(웹)에서 발급받은 `firebaseConfig`를 `firebase-config.js`에 입력 후 푸시

## 자동 회귀 테스트
- **로컬 원클릭 테스트** (58종 에셋/아이콘/매니페스트 무결성 + 헤드리스 Chrome 10개 스위트):
  ```powershell
  powershell -ExecutionPolicy Bypass -File tools\run_tests.ps1
  ```
- **GitHub Actions CI**: `main` 브랜치에 푸시/PR할 때마다 `.github/workflows/ci.yml`이 자동 실행되어 에셋 누락 및 회귀 오류를 검증합니다.

## 로컬 실행
```powershell
powershell -ExecutionPolicy Bypass -File serve.ps1 -Port 8080
```
브라우저에서 `http://localhost:8080/` 접속.

## GitHub Pages 배포
저장소 루트(`index.html` + `models/` + `icons/` 폴더)를 그대로 GitHub에 푸시한 뒤, Repository Settings → Pages → Source: `Deploy from a branch` (`main` / `/root`)로 설정하면 바로 배포됩니다.

## 에셋 재생성 파이프라인 (`tools/`)
- `model_map.json`: 아이템 ID ↔ Raft 프리팹 매핑 및 오버레이/머티리얼 설정
- `tools/blender_process.py`: AssetRipper 추출물 → 불필요 노드/슬롯/버텍스컬러 제거·스키닝 메시 복원·텍스처 압축 → `models/<id>.glb`
- `tools/generate_manifest.ps1`: `tools/model_report.json` 기반 `models/manifest.json` 좌표/스케일 보정표 자동 생성
- `tools/extract_icons.ps1`: AssetRipper `Texture2D/BuildingIcon_*.png` 및 `ItemIcons.png` + `Sprite/*.json` 크롭 → `icons/<id>.png` (58종, 128×128)

# Raft Architect (래프트 건축 플래너)

GitHub Pages 정적 호스팅을 지원하는 Raft (Final Chapter 1.0) 2D/3D 건축 플래너입니다.

## 주요 기능
- **2D 건축 / 평면 도면(PNG) / 3D WebGL 뷰(Three.js)** 지원
- **58종 전 카탈로그 실제 Raft 3D 모델 (`./models/*.glb`)** 내장 및 자동 로드 (`./models/manifest.json`)
- **배치 규칙 검증**: 고정식 닻(`water_hole`), 엔진·전기 정수기(`hybrid_water`), 층/벽부착/수집 그물 규칙
- **자동 재료 계산기(BOM)** 및 **내장 회귀 테스트 스위트(24종)**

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

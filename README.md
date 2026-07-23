# SketchForge

로컬 스케치 → 포토리얼 렌더 툴 (Vizcom 대체, 로컬 실행).

## 실행 방법

1. ComfyUI가 안 떠있으면 백엔드가 자동으로 켭니다 (최초 기동 시 모델 로딩으로 1~2분 소요 가능).
2. 백엔드:
   ```bash
   cd sketch-render-tool
   backend/venv/Scripts/uvicorn backend.main:app --reload --port 8000
   ```
3. 프론트엔드:
   ```bash
   cd sketch-render-tool/frontend
   npm run dev
   ```
4. 브라우저에서 http://localhost:5173 접속

## 설정

`.env.example`을 `.env`로 복사 후 본인 환경에 맞게 경로 수정.

## 테스트

```bash
cd sketch-render-tool
backend/venv/Scripts/pytest backend/tests/ -v
```

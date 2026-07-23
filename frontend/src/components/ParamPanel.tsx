import type { GenerateParams } from "../types";

interface ParamPanelProps {
  params: GenerateParams;
  onChange: (params: GenerateParams) => void;
  onSubmit: () => void;
  disabled: boolean;
  availableTypes: string[];
}

export function ParamPanel({ params, onChange, onSubmit, disabled, availableTypes }: ParamPanelProps) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <label>
        프롬프트
        <textarea
          value={params.prompt}
          onChange={(e) => onChange({ ...params, prompt: e.target.value })}
          placeholder="예: white ABS plastic housing, studio lighting, product photo"
        />
      </label>
      <label>
        네거티브 프롬프트
        <textarea
          value={params.negativePrompt}
          onChange={(e) => onChange({ ...params, negativePrompt: e.target.value })}
          placeholder="예: blurry, low quality, distorted"
        />
      </label>
      <label>
        형태 보존 강도: {params.controlnetWeight.toFixed(2)}
        <input
          type="range"
          min={0.3}
          max={1.2}
          step={0.05}
          value={params.controlnetWeight}
          onChange={(e) => onChange({ ...params, controlnetWeight: Number(e.target.value) })}
        />
      </label>
      <label>
        ControlNet 타입
        <select
          value={params.controlnetType}
          onChange={(e) => onChange({ ...params, controlnetType: e.target.value })}
        >
          {availableTypes.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>
      </label>
      <label>
        <input
          type="checkbox"
          checked={params.seed === null}
          onChange={(e) => onChange({ ...params, seed: e.target.checked ? null : 0 })}
        />
        시드 랜덤
      </label>
      {params.seed !== null && (
        <label>
          시드 값
          <input
            type="number"
            value={params.seed}
            onChange={(e) => onChange({ ...params, seed: Number(e.target.value) })}
          />
        </label>
      )}
      <button onClick={onSubmit} disabled={disabled || !params.prompt || !params.controlnetType}>
        {disabled ? "생성 중..." : "렌더 생성"}
      </button>
    </div>
  );
}

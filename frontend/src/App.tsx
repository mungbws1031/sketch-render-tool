import { useEffect, useRef, useState } from "react";
import { UploadZone } from "./components/UploadZone";
import { ParamPanel } from "./components/ParamPanel";
import { ResultPanel } from "./components/ResultPanel";
import { submitGenerate, fetchJobStatus, fetchControlnetTypes } from "./api";
import type { GenerateParams, JobStatus } from "./types";

const DEFAULT_PARAMS: GenerateParams = {
  prompt: "",
  negativePrompt: "",
  controlnetWeight: 0.8,
  controlnetType: "",
  seed: null,
};

export default function App() {
  const [sketch, setSketch] = useState<File | null>(null);
  const [params, setParams] = useState<GenerateParams>(DEFAULT_PARAMS);
  const [availableTypes, setAvailableTypes] = useState<string[]>([]);
  const [job, setJob] = useState<JobStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    fetchControlnetTypes()
      .then((types) => {
        setAvailableTypes(types);
        if (types.length > 0) {
          setParams((p) => ({ ...p, controlnetType: types[0] }));
        }
      })
      .catch(() => setError("ControlNet 타입 목록을 불러오지 못했습니다 (백엔드가 켜져있는지 확인하세요)"));

    return () => {
      if (pollRef.current !== null) window.clearInterval(pollRef.current);
    };
  }, []);

  async function handleSubmit() {
    if (!sketch) {
      setError("스케치를 먼저 업로드하세요");
      return;
    }
    setError(null);
    setJob({ status: "queued" });
    try {
      const id = await submitGenerate(sketch, params);
      pollRef.current = window.setInterval(async () => {
        const status = await fetchJobStatus(id);
        setJob(status);
        if (status.status === "done" || status.status === "error") {
          if (pollRef.current !== null) window.clearInterval(pollRef.current);
        }
      }, 2000);
    } catch (e) {
      setError(e instanceof Error ? e.message : "알 수 없는 오류");
      setJob(null);
    }
  }

  const isGenerating = job !== null && (job.status === "queued" || job.status === "running");

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 24, padding: 24 }}>
      <UploadZone onFileSelected={setSketch} />
      <ParamPanel
        params={params}
        onChange={setParams}
        onSubmit={handleSubmit}
        disabled={isGenerating}
        availableTypes={availableTypes}
      />
      <div>
        {error && <p style={{ color: "red" }}>{error}</p>}
        <ResultPanel job={job} />
      </div>
    </div>
  );
}

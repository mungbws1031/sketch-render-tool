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
  const pollSeqRef = useRef(0);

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
    // Clear any interval left over from a previous submit (e.g. a fast double-click
    // before the disabled state repaints) so we never run two pollers at once.
    if (pollRef.current !== null) {
      window.clearInterval(pollRef.current);
      pollRef.current = null;
    }
    setError(null);
    setJob({ status: "queued" });
    try {
      const id = await submitGenerate(sketch, params);
      pollRef.current = window.setInterval(async () => {
        // Guard against out-of-order responses: if a slow tick's fetch resolves
        // after a later tick has already started, its response is stale — drop it.
        const seq = ++pollSeqRef.current;
        try {
          const status = await fetchJobStatus(id);
          if (seq !== pollSeqRef.current) return;
          setJob(status);
          if (status.status === "done" || status.status === "error") {
            if (pollRef.current !== null) {
              window.clearInterval(pollRef.current);
              pollRef.current = null;
            }
          }
        } catch (e) {
          if (seq !== pollSeqRef.current) return;
          if (pollRef.current !== null) {
            window.clearInterval(pollRef.current);
            pollRef.current = null;
          }
          setJob({
            status: "error",
            error_message: "상태 확인 중 오류가 발생했습니다: " + (e instanceof Error ? e.message : String(e)),
          });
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

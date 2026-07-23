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
  // Identifies the current polling "session" (one per handleSubmit call). Bumped
  // synchronously, before any await, so async work from an old session (a stale
  // submitGenerate resolving, a stale poll tick still in flight) can recognize
  // it's been superseded and avoid clobbering a newer session's state/interval.
  const sessionRef = useRef(0);
  // Synchronous re-entrancy guard: blocks a second handleSubmit call from
  // starting while a submitGenerate() request is in flight, closing the window
  // where a fast double-click lands before React has re-rendered the disabled
  // button.
  const isSubmittingRef = useRef(false);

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
    // Re-entrancy guard first: if a submission is already in flight, ignore
    // this call outright (e.g. a second click landing before React disables
    // the button).
    if (isSubmittingRef.current) return;
    if (!sketch) {
      setError("스케치를 먼저 업로드하세요");
      return;
    }
    isSubmittingRef.current = true;
    // Claim a new session synchronously, before the first await, so nothing
    // async from a previous session can be mistaken for belonging to this one.
    const session = ++sessionRef.current;
    try {
      // Clear any interval left over from a previous session so we never run
      // two pollers at once.
      if (pollRef.current !== null) {
        window.clearInterval(pollRef.current);
        pollRef.current = null;
      }
      setError(null);
      setJob({ status: "queued" });
      const id = await submitGenerate(sketch, params);
      if (session !== sessionRef.current) {
        // A newer session started while this request was in flight (should be
        // impossible given the guard above, but stay safe) — abandon it.
        return;
      }
      let tickSeq = 0; // per-session tick counter, guards against out-of-order poll responses
      pollRef.current = window.setInterval(async () => {
        const mySeq = ++tickSeq;
        try {
          const status = await fetchJobStatus(id);
          // Drop this response if a newer session has since started, or if a
          // later tick of THIS session already landed first.
          if (session !== sessionRef.current || mySeq !== tickSeq) return;
          setJob(status);
          if (status.status === "done" || status.status === "error") {
            if (pollRef.current !== null) {
              window.clearInterval(pollRef.current);
              pollRef.current = null;
            }
          }
        } catch (e) {
          if (session !== sessionRef.current || mySeq !== tickSeq) return;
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
      if (session === sessionRef.current) {
        setError(e instanceof Error ? e.message : "알 수 없는 오류");
        setJob(null);
      }
    } finally {
      isSubmittingRef.current = false;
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

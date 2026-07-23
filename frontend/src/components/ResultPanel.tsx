import type { JobStatus } from "../types";

interface ResultPanelProps {
  job: JobStatus | null;
}

const API_BASE = "http://localhost:8000";

export function ResultPanel({ job }: ResultPanelProps) {
  if (job === null) {
    return <p>아직 생성된 결과가 없습니다.</p>;
  }
  if (job.status === "queued" || job.status === "running") {
    return <p>생성 중입니다...</p>;
  }
  if (job.status === "error") {
    return <p style={{ color: "red" }}>오류: {job.error_message}</p>;
  }
  return (
    <div>
      <img src={`${API_BASE}${job.image_url}`} alt="렌더 결과" style={{ maxWidth: "100%" }} />
      <div>
        <a href={`${API_BASE}${job.image_url}`} download>
          다운로드
        </a>
      </div>
      {job.params_used && (
        <pre style={{ fontSize: 12, whiteSpace: "pre-wrap" }}>{JSON.stringify(job.params_used, null, 2)}</pre>
      )}
    </div>
  );
}

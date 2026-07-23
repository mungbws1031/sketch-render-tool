import { useState } from "react";
import type { JobStatus } from "../types";

interface ResultPanelProps {
  job: JobStatus | null;
}

const API_BASE = "http://localhost:8000";

export function ResultPanel({ job }: ResultPanelProps) {
  const [downloadError, setDownloadError] = useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);

  if (job === null) {
    return <p>아직 생성된 결과가 없습니다.</p>;
  }
  if (job.status === "queued" || job.status === "running") {
    return <p>생성 중입니다...</p>;
  }
  if (job.status === "error") {
    return <p style={{ color: "red" }}>오류: {job.error_message}</p>;
  }

  async function handleDownload() {
    if (!job?.image_url) return;
    setDownloading(true);
    setDownloadError(null);
    try {
      const res = await fetch(`${API_BASE}${job.image_url}`);
      if (!res.ok) throw new Error(`다운로드 실패 (${res.status})`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = job.image_url.split("/").pop() ?? "sketchforge-result.png";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setDownloadError(err instanceof Error ? err.message : "다운로드 중 오류가 발생했습니다");
    } finally {
      setDownloading(false);
    }
  }

  return (
    <div>
      <img src={`${API_BASE}${job.image_url}`} alt="렌더 결과" style={{ maxWidth: "100%" }} />
      <div>
        <button type="button" onClick={handleDownload} disabled={downloading}>
          {downloading ? "다운로드 중..." : "다운로드"}
        </button>
        {downloadError && <p style={{ color: "red" }}>{downloadError}</p>}
      </div>
      {job.params_used && (
        <pre style={{ fontSize: 12, whiteSpace: "pre-wrap" }}>{JSON.stringify(job.params_used, null, 2)}</pre>
      )}
    </div>
  );
}

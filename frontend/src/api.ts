import type { GenerateParams, JobStatus } from "./types";

const API_BASE = "http://localhost:8000";

export async function fetchControlnetTypes(): Promise<string[]> {
  const res = await fetch(`${API_BASE}/api/controlnet-types`);
  if (!res.ok) throw new Error(`타입 목록 조회 실패 (${res.status})`);
  const data = await res.json();
  return data.types as string[];
}

export async function submitGenerate(sketch: File, params: GenerateParams): Promise<string> {
  const formData = new FormData();
  formData.append("sketch", sketch);
  formData.append("prompt", params.prompt);
  formData.append("negative_prompt", params.negativePrompt);
  formData.append("controlnet_weight", String(params.controlnetWeight));
  formData.append("controlnet_type", params.controlnetType);
  if (params.seed !== null) {
    formData.append("seed", String(params.seed));
  }

  const res = await fetch(`${API_BASE}/api/generate`, { method: "POST", body: formData });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `요청 실패 (${res.status})`);
  }
  const data = await res.json();
  return data.job_id as string;
}

export async function fetchJobStatus(jobId: string): Promise<JobStatus> {
  const res = await fetch(`${API_BASE}/api/jobs/${jobId}`);
  if (!res.ok) throw new Error(`상태 조회 실패 (${res.status})`);
  return res.json();
}

export interface GenerateParams {
  prompt: string;
  negativePrompt: string;
  controlnetWeight: number;
  controlnetType: string;
  seed: number | null;
}

export interface JobStatus {
  status: "queued" | "running" | "done" | "error";
  image_url?: string;
  error_message?: string;
  params_used?: Record<string, unknown>;
}

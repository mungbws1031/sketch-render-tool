import { useEffect, useRef, useState } from "react";

interface UploadZoneProps {
  onFileSelected: (file: File) => void;
}

export function UploadZone({ onFileSelected }: UploadZoneProps) {
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Revoke the previous preview's blob URL whenever it's replaced, and on unmount.
  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  function handleFile(file: File) {
    if (!["image/png", "image/jpeg"].includes(file.type)) {
      setError("PNG 또는 JPG 파일만 업로드할 수 있습니다");
      return;
    }
    setError(null);
    setPreviewUrl(URL.createObjectURL(file));
    onFileSelected(file);
  }

  function handleDrop(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLDivElement>) {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputRef.current?.click();
    }
  }

  return (
    <div
      onDrop={handleDrop}
      onDragOver={(e) => e.preventDefault()}
      onClick={() => inputRef.current?.click()}
      onKeyDown={handleKeyDown}
      role="button"
      tabIndex={0}
      style={{ border: "2px dashed #888", borderRadius: 8, padding: 24, textAlign: "center", cursor: "pointer" }}
    >
      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg"
        style={{ display: "none" }}
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
      />
      {previewUrl ? (
        <img src={previewUrl} alt="스케치 미리보기" style={{ maxWidth: "100%", maxHeight: 300 }} />
      ) : (
        <p>스케치를 드래그하거나 클릭해서 업로드하세요 (PNG/JPG)</p>
      )}
      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}

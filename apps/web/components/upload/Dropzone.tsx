"use client";

import { UploadCloud } from "lucide-react";
import { useCallback, useRef, useState } from "react";

import { ALLOWED_EXTENSIONS } from "@/lib/constants";

interface DropzoneProps {
  onFileSelected: (file: File) => void;
  disabled?: boolean;
}

export function Dropzone({ onFileSelected, disabled }: DropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      setIsDragging(false);
      if (disabled) return;
      const file = event.dataTransfer.files[0];
      if (file) onFileSelected(file);
    },
    [disabled, onFileSelected]
  );

  return (
    <div
      onDragOver={(event) => {
        event.preventDefault();
        if (!disabled) setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => !disabled && inputRef.current?.click()}
      role="button"
      aria-disabled={disabled}
      className={`group relative flex flex-col items-center justify-center rounded-3xl border-2 border-dashed px-6 py-16 text-center transition-all duration-300 ${
        disabled
          ? "cursor-not-allowed border-white/10 bg-white/[0.02] opacity-60"
          : `cursor-pointer border-blue-400/40 bg-white/[0.02] hover:border-blue-400/70 hover:bg-blue-500/[0.05] ${
              isDragging ? "" : "animate-glow"
            }`
      } ${
        isDragging && !disabled
          ? "border-blue-400 bg-blue-500/[0.08] shadow-[0_0_60px_-10px_rgba(59,130,246,0.6)]"
          : ""
      }`}
    >
      <div
        className={`mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-500/10 text-blue-400 transition-transform duration-300 ${
          !disabled ? "group-hover:scale-110 group-hover:text-blue-300" : ""
        } ${isDragging ? "scale-110 text-blue-300" : ""}`}
      >
        <UploadCloud className="h-8 w-8" />
      </div>
      <p className="text-lg font-semibold text-white">Drop acá tu documento</p>
      <p className="mt-1 text-sm text-gray-400">o haz clic para seleccionar</p>
      <p className="mt-4 text-xs text-gray-500">Arrastra y suelta tu archivo aquí</p>
      <input
        ref={inputRef}
        type="file"
        accept={ALLOWED_EXTENSIONS.join(",")}
        className="hidden"
        disabled={disabled}
        onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) onFileSelected(file);
          event.target.value = "";
        }}
      />
    </div>
  );
}

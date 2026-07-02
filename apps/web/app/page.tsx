"use client";

import { FeatureCards } from "@/components/home/FeatureCards";
import { Dropzone } from "@/components/upload/Dropzone";
import { FormatBadges } from "@/components/upload/FormatBadges";
import { useUpload } from "@/hooks/useUpload";

export default function Home() {
  const { upload, status, error } = useUpload();
  const isBusy = status === "uploading" || status === "processing";

  return (
    <div className="mx-auto flex max-w-5xl flex-col items-center px-6 py-14 sm:py-20">
      <h1 className="text-center text-4xl font-bold tracking-tight text-white sm:text-5xl">
        Optimiza tu gasto de{" "}
        <span className="bg-gradient-to-r from-blue-400 to-blue-500 bg-clip-text text-transparent">
          tokens
        </span>{" "}
        en IA
      </h1>
      <p className="mt-4 max-w-xl text-center text-base text-gray-400 sm:text-lg">
        Convierte y optimiza tus documentos para obtener el máximo contexto con el mínimo de
        tokens.
      </p>

      <div className="mt-10 w-full">
        <Dropzone onFileSelected={upload} disabled={isBusy} />
      </div>

      <div className="mt-4 h-5">
        {isBusy && (
          <p className="text-sm text-blue-400" role="status">
            {status === "uploading" ? "Subiendo…" : "Optimizando…"}
          </p>
        )}
        {status === "error" && error && (
          <p className="text-sm text-red-400" role="alert">
            {error}
          </p>
        )}
      </div>

      <div className="mt-4 w-full">
        <FormatBadges />
      </div>

      <div className="mt-14 w-full">
        <FeatureCards />
      </div>

      <p className="mt-14 text-center text-xs text-gray-600">
        MDrop v1.0.0 — Optimiza. Ahorra. Impulsa tu IA.
      </p>
    </div>
  );
}

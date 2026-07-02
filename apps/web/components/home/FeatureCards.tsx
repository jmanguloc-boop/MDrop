import { Lock, Sparkles, Zap } from "lucide-react";

const FEATURES = [
  {
    icon: Zap,
    title: "Menos tokens, más contexto",
    description: "Reduce hasta 90% del gasto de tokens sin perder información importante.",
  },
  {
    icon: Sparkles,
    title: "Optimizado para IA",
    description: "Formateo ideal para modelos como GPT, Claude, Gemini y más.",
  },
  {
    icon: Lock,
    title: "Privado y seguro",
    description: "Tus documentos nunca salen de tu dispositivo. 100% privado.",
  },
];

export function FeatureCards() {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
      {FEATURES.map(({ icon: Icon, title, description }) => (
        <div
          key={title}
          className="rounded-2xl border border-white/10 bg-white/[0.03] p-5 backdrop-blur-xl transition-colors duration-300 hover:border-blue-400/30"
        >
          <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-blue-500/10 text-blue-400">
            <Icon className="h-[18px] w-[18px]" />
          </div>
          <p className="mb-1 text-sm font-semibold text-white">{title}</p>
          <p className="text-sm leading-relaxed text-gray-400">{description}</p>
        </div>
      ))}
    </div>
  );
}

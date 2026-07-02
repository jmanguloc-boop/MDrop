export function PlanCard() {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4 backdrop-blur-xl">
      <p className="mb-1 text-sm font-semibold text-white">Mejora tu plan</p>
      <p className="mb-3 text-xs leading-relaxed text-gray-400">
        Más optimización, más rápido y sin límites.
      </p>
      <button
        type="button"
        className="w-full rounded-lg bg-gradient-to-r from-blue-600 to-blue-500 px-3 py-2 text-xs font-semibold text-white shadow-[0_0_20px_-4px_rgba(59,130,246,0.8)] transition-transform hover:scale-[1.02]"
      >
        Actualizar
      </button>
    </div>
  );
}

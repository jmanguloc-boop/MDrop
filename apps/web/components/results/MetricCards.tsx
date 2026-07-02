import type { TokenMetrics } from "@/lib/api/types";
import { formatNumber } from "@/lib/format";

function MetricCard({
  label,
  value,
  accent,
}: {
  label: string;
  value: string;
  accent?: boolean;
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-4 backdrop-blur-xl">
      <p className="mb-1 text-sm text-gray-400">{label}</p>
      <p className={`text-2xl font-bold ${accent ? "text-blue-400" : "text-white"}`}>{value}</p>
    </div>
  );
}

export function MetricCards({ metrics }: { metrics: TokenMetrics }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
      <MetricCard label="Original tokens" value={formatNumber(metrics.original_tokens)} />
      <MetricCard label="Optimized tokens" value={formatNumber(metrics.optimized_tokens)} />
      <MetricCard label="Reduction" value={`${metrics.reduction_percent}%`} accent />
    </div>
  );
}

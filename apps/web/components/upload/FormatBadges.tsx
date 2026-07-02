const FORMATS: { label: string; color: string }[] = [
  { label: "PDF", color: "bg-red-500" },
  { label: "DOCX", color: "bg-blue-500" },
  { label: "PPTX", color: "bg-orange-500" },
  { label: "XLSX", color: "bg-green-500" },
  { label: "TXT", color: "bg-gray-500" },
  { label: "MD", color: "bg-violet-500" },
  { label: "HTML", color: "bg-teal-500" },
];

export function FormatBadges() {
  return (
    <div className="flex flex-wrap items-center justify-center gap-x-5 gap-y-2 text-sm">
      <span className="text-gray-500">Aceptamos:</span>
      {FORMATS.map(({ label, color }) => (
        <span key={label} className="inline-flex items-center gap-1.5 text-gray-400">
          <span className={`h-4 w-4 rounded-[4px] ${color}`} aria-hidden />
          {label}
        </span>
      ))}
    </div>
  );
}

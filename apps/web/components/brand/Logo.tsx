import Image from "next/image";
import Link from "next/link";

export function Logo({ className = "h-10 w-auto" }: { className?: string }) {
  return (
    <Link href="/" className="inline-flex items-center" aria-label="MDrop — Inicio">
      <Image
        src="/logo-dark.png"
        alt="MDrop"
        width={739}
        height={253}
        priority
        className={`${className} select-none`}
      />
    </Link>
  );
}

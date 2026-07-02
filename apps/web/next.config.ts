import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Disables the floating dev-tools indicator badge (route/build status bubble,
  // bottom-left by default). Dev-only — Next.js never renders it in production
  // builds, but it's distracting during local testing/screenshots.
  devIndicators: false,
};

export default nextConfig;

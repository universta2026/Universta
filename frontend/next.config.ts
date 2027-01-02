import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Small self-contained server for the production Docker image (frontend/Dockerfile). `npm run dev` is not affected.
  output: "standalone",
  // The study abroad pages moved from /studyabroad to /study-abroad: keep old links and bookmarks working.
  async redirects() {
    return [
      { source: "/student-visa", destination: "/visa", permanent: true },
      { source: "/student-visa/:path*", destination: "/visa/:path*", permanent: true },
      { source: "/studyabroad", destination: "/study-abroad", permanent: true },
      { source: "/studyabroad/:slug*", destination: "/study-abroad/:slug*", permanent: true },
      { source: "/scholarships/eiffel-excellence", destination: "/scholarships/france-excellence-eiffel-scholarship", permanent: true },
    ];
  },
};

export default nextConfig;

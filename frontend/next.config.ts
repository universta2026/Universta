import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // The study abroad pages moved from /studyabroad to /study-abroad: keep old links and bookmarks working.
  async redirects() {
    return [
      { source: "/student-visa", destination: "/visa", permanent: true },
      { source: "/student-visa/:path*", destination: "/visa/:path*", permanent: true },
      { source: "/studyabroad", destination: "/study-abroad", permanent: true },
      { source: "/studyabroad/:slug*", destination: "/study-abroad/:slug*", permanent: true },
    ];
  },
};

export default nextConfig;

import { defineConfig, type Plugin } from "vite";
import { writeFileSync } from "node:fs";

// SITE_BASE: serving path. SITE_URL: absolute address for og:image, canonical and sitemap (unset keeps relative links).
const siteUrl = process.env.SITE_URL ? process.env.SITE_URL.replace(/\/?$/, "/") : "";

function absoluteUrls(): Plugin {
  return {
    name: "absolute-urls",
    transformIndexHtml(html, ctx) {
      if (!siteUrl || !ctx.filename.endsWith("index.html")) return html;
      return html
        .replace('<meta property="og:image" content="share.png">', `<meta property="og:image" content="${siteUrl}share.png">\n  <link rel="canonical" href="${siteUrl}">`);
    },
    closeBundle() {
      if (!siteUrl) return;
      writeFileSync("dist/sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${siteUrl}</loc></url>\n</urlset>\n`);
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [absoluteUrls()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});

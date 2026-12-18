import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';

// Static output for Cloudflare Pages. `npm run build` writes `dist/`
// and then Pagefind indexes that folder. No adapter required.
export default defineConfig({
  site: 'https://mentalbunker.com',
  integrations: [mdx()],
  trailingSlash: 'never',
});

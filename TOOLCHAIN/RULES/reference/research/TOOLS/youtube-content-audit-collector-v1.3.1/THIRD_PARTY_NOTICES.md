# Third-party notices

This distribution does not bundle `node_modules`. `package-lock.json` records exact dependency versions; `npm ci`
downloads them from their respective publishers.

Primary runtime dependencies:

- `youtubei.js` — MIT License — Copyright LuanRT and contributors —
  <https://github.com/LuanRT/YouTube.js>
- `commander` — MIT License — Copyright TJ Holowaychuk and contributors
- `dotenv` — BSD-2-Clause License — Copyright Motdotla
- `zod` — MIT License — Copyright Colin McDonnell

Development dependencies include TypeScript, ESLint, Prettier, and Vitest under their respective open-source
licenses. Run the following after installation for a machine-readable dependency inventory:

```text
npm query ":root > *" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(x=>({name:x.name,version:x.version,license:x.license})),null,2)))"
```

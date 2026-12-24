import fs from 'node:fs'; const D = '/root/fw/game/js/render/arena/';
for (const [f, n] of [['hirsch', 'hirschform'], ['ochse', 'ochsenform'], ['kiefer', 'kieferform'], ['falke', 'falkenform'], ['glocke', 'koenigform']]) {
  const m = await import(D + n + '.js'); fs.writeFileSync('/root/fw/game/assets/arena/form/' + n + '.bin', Buffer.from(m.DATEN, 'base64'));
  let t = fs.readFileSync(D + n + '.js', 'utf8'); const k = t.length; t = t.replace(/\nexport const DATEN = "[^"]*";?/, `\n// Die Bytes liegen in assets/arena/form/${n}.bin, herausgelöst mit tools/formen.mjs; arena/index.js lädt sie nur für diese Karte.`); fs.writeFileSync(D + n + '.js', t);
  let j = fs.readFileSync(D + f + '.js', 'utf8'), v = j; j = j.replace(`import { META, DATEN } from './${n}.js'`, `import { META } from './${n}.js'`).replace('Uint8Array.from(atob(DATEN), c => c.charCodeAt(0)).buffer', 'formBytes'); fs.writeFileSync(D + f + '.js', j); console.log(n, k, t.length, v !== j);
}

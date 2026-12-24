// node tools/voelkerwahl.mjs <ordner> [de|en] [breite] [höhe]: fotografiert Volkswahl und Heldenwahl der drei neuen Völker
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, sprache = 'de', w = 1600, h = 900] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open(`index.html?voelker=neu&roh&ohnevorladen&sprache=${sprache}`, { w: +w, h: +h });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 }); await page.evaluate(() => document.querySelectorAll('.titelmenue button')[1].click()); await page.waitForSelector('.voelker'); await page.waitForTimeout(700); await page.screenshot({ path: `shots/${dir}/wahl_${sprache}_${w}.jpg`, type: 'jpeg', quality: 88 });
  for (const n of [2, 3, 4]) { await page.evaluate(n => document.querySelectorAll('.volk')[n].click(), n); await page.evaluate(() => document.querySelectorAll('.kopfzeile button')[1].click()); await page.waitForTimeout(600); await page.screenshot({ path: `shots/${dir}/held${n}_${sprache}_${w}.jpg`, type: 'jpeg', quality: 88 }); await page.evaluate(() => document.querySelectorAll('.kopfzeile button')[0].click()); }
} finally { await close(); }

// اختبار رندر Node Playwright: SVG عربي → PNG + HTML → PDF
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  // SVG عربي RTL
  const svg = `<html dir="rtl"><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="480" height="240"><rect width="480" height="240" fill="#F0FBF9" rx="12"/><text x="240" y="80" text-anchor="middle" font-family="Cairo" font-size="22" font-weight="700" fill="#0A2540">مخطط مفاهيم تجريبي</text><rect x="190" y="110" width="100" height="44" rx="8" fill="#14B8A6"/><text x="240" y="137" text-anchor="middle" font-family="Cairo" font-size="15" fill="#fff">الفكرة</text></svg></body></html>`;
  await page.setContent(svg, { waitUntil: "networkidle" });
  await page.screenshot({ path: "/tmp/node-svg-test.png" });
  // PDF عربي
  const html = `<html dir="rtl"><head><style>@font-face{font-family:Cairo;src:url("file:///home/z/my-project/public/fonts/Cairo-VF.ttf")}</style></head><body style="font-family:Cairo;font-size:16px"><h1>كتيب اختبار عربي</h1><p>نص عربي مع تشكيل: الْبَرْمَجَةُ لُغَةُ التَّفْكِير.</p></body></html>`;
  await page.setContent(html, { waitUntil: "networkidle" });
  await page.pdf({ path: "/tmp/node-test.pdf", format: "A4" });
  await browser.close();
  const fs = require("fs");
  const png = fs.statSync("/tmp/node-svg-test.png");
  const pdf = fs.statSync("/tmp/node-test.pdf");
  console.log(`PNG=${png.size}B PDF=${pdf.size}B`);
  console.log(png.size > 3000 && pdf.size > 5000 ? "✓ Node Playwright render OK" : "✗ render broken");
})().catch((e) => console.log("THREW:", String(e).slice(0, 400)));

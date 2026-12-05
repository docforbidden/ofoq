// ============================================================
// عامل رندر أفق — يعمل كعملية node مستقلة خارج bundle الخادم
// يستقبل لائحة مهام JSON: لقطات HTML (رسومات/شرائح) وPDF عربي.
// جلسة متصفح واحدة لكل الدفعة — النتيجة JSON {ok, results[]}.
// الاستخدام: node lesson-render-worker.js <in.json> <out.json>
// ============================================================
const fs = require("fs");

(async () => {
  const [, , inPath, outPath] = process.argv;
  const job = JSON.parse(fs.readFileSync(inPath, "utf8"));
  const { chromium } = require("playwright");
  const browser = await chromium.launch();
  const results = [];
  try {
    const page = await browser.newPage();
    for (const t of job.tasks) {
      if (t.type === "shot") {
        await page.setViewportSize({ width: t.width ?? 1000, height: t.height ?? 700 });
        await page.setContent(t.html, { waitUntil: "networkidle" });
        await page.waitForTimeout(150);
        if (t.selector) await page.locator(t.selector).screenshot({ path: t.out });
        else await page.screenshot({ path: t.out, clip: t.clip });
        results.push({ out: t.out, ok: fs.existsSync(t.out) && fs.statSync(t.out).size > 0 });
      } else if (t.type === "pdf") {
        await page.setContent(t.html, { waitUntil: "networkidle" });
        await page.waitForTimeout(150);
        await page.pdf({
          path: t.out,
          format: "A4",
          displayHeaderFooter: true,
          headerTemplate: `<div style="width:100%;font-size:8px;color:#6B8299;text-align:left;padding:0 12mm;font-family:Arial;"></div>`,
          footerTemplate: `<div style="width:100%;font-size:10px;color:#45607A;text-align:center;font-family:Arial;direction:rtl;">صفحة <span class="pageNumber"></span> من <span class="totalPages"></span> — أفق</div>`,
          printBackground: true,
        });
        results.push({ out: t.out, ok: fs.existsSync(t.out) && fs.statSync(t.out).size > 0 });
      }
    }
    fs.writeFileSync(outPath, JSON.stringify({ ok: true, results }));
  } catch (e) {
    try { fs.writeFileSync(outPath, JSON.stringify({ ok: false, error: String(e).slice(0, 400), results })); } catch {}
    process.exitCode = 2;
  } finally {
    await browser.close();
  }
})();

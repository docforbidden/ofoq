// إعادة بناء حزمة الدرس مباشرة (بعد إصلاح هندسة مخطط المفاهيم)
import { getEnrichedLesson } from "../src/lib/ofoq/server/lesson-store";
import { buildPackage } from "../src/lib/ofoq/server/lesson-package";

async function main() {
  const KEY = "spec:programming:p-l1";
  const lesson = await getEnrichedLesson(KEY);
  if (!lesson || lesson.status !== "ready" || !lesson.content) {
    console.log("lesson not ready:", lesson?.status);
    process.exit(1);
  }
  const t0 = Date.now();
  const meta = await buildPackage(
    KEY,
    lesson as Parameters<typeof buildPackage>[1],
    (k, st, d) => console.log(`  [${st}] ${k} — ${d ?? ""}`)
  );
  console.log("DONE in", Math.round((Date.now() - t0) / 1000), "s | status:", meta.status, "| files:", meta.files.map((f) => `${f.name}(${Math.round(f.sizeBytes / 1024)}KB)`).join(", "));
}
void main();

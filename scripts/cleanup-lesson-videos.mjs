// ============================================================
// تنظيف فيديوهات الدروس — المرحلة الأولى من الإصلاح الشامل:
// 1) حذف كل الفيديوهات التي أضافها المحرك تلقائياً قبل تفعيل نظام
//    التحقق الدلالي الصارم (بحاجة إلى مراجعة وإعادة تحقق).
// 2) الحفاظ على الدروس نفسها ومحتواها ومصادرها وسجل التحقق والتقدم.
// 3) الحفاظ على أي فيديو مصدره "user" (مضاف يدوياً) — دفاعياً ولو لم
//    توجد ميزة حفظ يدوي في التطبيق حتى الآن.
// 4) وسم كل درس نُظفت فيديوهاته بـ videosClearedAt ورسالة صادقة:
//    «بحاجة إلى إعادة البحث» — ولا يعرض الفيديو القديم على أنه صالح.
// 5) حذف مفاتيح الاختبار (test-*) التي أنتجتها جلسات التحقق السابقة
//    لأنها ليست دروساً حقيقية للمستخدم.
// تشغيل: node scripts/cleanup-lesson-videos.mjs
// ============================================================
import { promises as fs } from "fs";

const FILE = new URL("../.data/lesson-content.json", import.meta.url).pathname;
const NOW = new Date().toISOString();
const CLEAR_NOTE =
  "حُذفت الفيديوهات القديمة لأنها أُضيفت تلقائياً قبل تفعيل نظام التحقق الدلالي الصارم (المجال والمفهوم والهدف و4 كلمات تخصصية في العنوان) — حالة الفيديو الآن: بحاجة إلى إعادة البحث. محتوى الدرس ومصادره وسجل التحقق محفوظة كما هي.";

const raw = await fs.readFile(FILE, "utf8");
const store = JSON.parse(raw);
const lessons = store.lessons ?? {};

const summary = { deletedTestKeys: [], clearedVideos: [], keptUserVideos: [], untouched: [] };

for (const key of Object.keys(lessons)) {
  const lesson = lessons[key];

  // مفاتيح اختبارية من جلسات التحقق السابقة — ليست دروس المستخدم
  if (key.startsWith("test-")) {
    delete lessons[key];
    summary.deletedTestKeys.push(`${key} (topic: ${lesson?.meta?.topic ?? "?"})`);
    continue;
  }

  const videos = Array.isArray(lesson.videos) ? lesson.videos : [];
  if (videos.length === 0) {
    summary.untouched.push(`${key}: لا فيديوهات محفوظة أصلاً`);
    continue;
  }

  // دفاعي: الفيديو المضاف يدوياً (source === "user") لا يُحذف أبداً
  const manual = videos.filter((v) => v.source === "user");
  const auto = videos.filter((v) => v.source !== "user");

  lesson.videos = manual; // المحرك تلقائياً لا يوسم شيئاً بـ user حتى الآن → يُحذف كله
  if (auto.length > 0) {
    lesson.videosClearedAt = NOW;
    lesson.videoNote = CLEAR_NOTE;
    summary.clearedVideos.push(`${key}: حُذف ${auto.length} فيديو تلقائي${manual.length ? ` وحُفظ ${manual.length} يدوي` : ""}`);
  }
  if (manual.length > 0) summary.keptUserVideos.push(`${key}: ${manual.length} فيديو يدوي محفوظ`);
}

// كتابة ذرية (نفس أسلوب المخزن في الخادم)
const tmp = FILE + ".tmp";
await fs.writeFile(tmp, JSON.stringify(store, null, 2), "utf8");
await fs.rename(tmp, FILE);

console.log("=== نتيجة التنظيف ===");
console.log("مفاتيح اختبارية حُذفت:", summary.deletedTestKeys.length ? "" : "لا شيء");
for (const s of summary.deletedTestKeys) console.log("  ✗ " + s);
console.log("دروس نُظفت فيديوهاتها التلقائية:", summary.clearedVideos.length ? "" : "لا شيء");
for (const s of summary.clearedVideos) console.log("  ✓ " + s);
console.log("فيديوهات يدوية حُفظت:", summary.keptUserVideos.length ? "" : "لا شيء (التطبيق لا يملك ميزة إضافة يدوية حتى الآن)");
for (const s of summary.keptUserVideos) console.log("  ★ " + s);
console.log("دروس لم تُمس:", summary.untouched.length ? "" : "لا شيء");
for (const s of summary.untouched) console.log("  - " + s);

const after = JSON.parse(await fs.readFile(FILE, "utf8")).lessons;
console.log(`\nإجمالي الدروس بعد التنظيف: ${Object.keys(after).length}`);
for (const [k, v] of Object.entries(after)) {
  console.log(`  ${k}: videos=${(v.videos ?? []).length} clearedAt=${v.videosClearedAt ? "نعم" : "لا"} status=${v.status}`);
}

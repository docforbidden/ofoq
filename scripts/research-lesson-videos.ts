// ============================================================
// إعادة بناء قاعدة الفيديوهات — المرحلة الثانية من الإصلاح الشامل:
// لكل درس حقيقي جاهز (بعد التنظيف): بحث دلالي صارم جديد من مساره
// ومجاله وهدفه (لا يُعاد استخدام أي رابط قديم)، وحفظ سجل التدقيق
// الكامل: سبب الاختيار، الكلمات المعنوية والتخصصية في العنوان،
// المجال والمسار المتحقق منهما، ونتيجة الفلترة لكل مرشح.
// الدروس التي يظهر فيها 0 مقبول تبقى «بحاجة إلى إعادة البحث» بصدق.
// تشغيل: bun scripts/research-lesson-videos.ts
// ============================================================
import { promises as fs } from "fs";
import { searchLessonVideos, type VideoFilterEntry } from "../src/lib/ofoq/server/lesson-media";
import { verifyLessonContent } from "../src/lib/ofoq/server/lesson-content";

const FILE = new URL("../.data/lesson-content.json", import.meta.url).pathname;
const LOG = new URL("../.data/video-rebuild.log", import.meta.url).pathname;
const CONCURRENCY = 2;

type Lesson = Record<string, unknown> & {
  key: string;
  status?: string;
  content?: { objective?: string; sections?: { heading: string }[] } | null;
  sources?: unknown[];
  videos?: unknown[];
  videoNote?: string;
  videosClearedAt?: string;
  videoFilterLog?: VideoFilterEntry[];
  verification?: unknown;
  meta?: { minutes?: number; level?: string; topic?: string; spec?: string; domain?: string; goal?: string };
};

async function readStore(): Promise<{ lessons: Record<string, Lesson> }> {
  return JSON.parse(await fs.readFile(FILE, "utf8"));
}

// قفل كتابة تسلسلي (نفس أسلوب المخزن) — الكتابات المتوازية لا تسبق بعضها
let writeChain: Promise<void> = Promise.resolve();
function saveLesson(lesson: Lesson): Promise<void> {
  const run = writeChain.then(async () => {
    const store = await readStore();
    store.lessons[lesson.key] = lesson;
    const tmp = FILE + ".tmp";
    await fs.writeFile(tmp, JSON.stringify(store, null, 2), "utf8");
    await fs.rename(tmp, FILE);
  });
  writeChain = run.then(() => undefined, () => undefined);
  return run;
}

async function logLine(msg: string): Promise<void> {
  const line = `[${new Date().toISOString()}] ${msg}`;
  console.log(line);
  await fs.appendFile(LOG, line + "\n", "utf8").catch(() => {});
}

async function rebuildOne(key: string): Promise<void> {
  const store = await readStore();
  const lesson = store.lessons[key];
  if (!lesson || lesson.status !== "ready" || !lesson.content) {
    await logLine(`${key}: تخطي — ليس درساً جاهزاً بمحتوى`);
    return;
  }
  const meta = lesson.meta ?? {};
  const topic = meta.topic ?? "الدرس";
  await logLine(`${key}: بدء إعادة البحث — «${topic}» (مسار: ${meta.spec ?? "?"} / مجال: ${meta.domain ?? "غير محدد"})`);
  const t0 = Date.now();
  try {
    const out = await searchLessonVideos({
      topic,
      levelHint: meta.level ?? "",
      domain: meta.domain,
      specName: meta.spec,
      goal: meta.goal ?? lesson.content?.objective,
      steps: lesson.content?.sections?.map((s) => s.heading).slice(0, 6),
      lessonType: "نظري",
    });
    lesson.videos = out.videos;
    lesson.videoNote = out.note;
    lesson.videoFilterLog = out.filterLog ?? [];
    if (out.videos.length > 0) {
      lesson.videosClearedAt = undefined; // نجح البحث الجديد — الخروج من حالة «بحاجة إلى إعادة البحث»
      lesson.verification = verifyLessonContent(lesson.content, lesson.sources ?? [], {
        videosCount: out.videos.length,
        minutes: meta.minutes ?? 15,
        levelName: meta.level ?? "",
      });
    }
    await saveLesson(lesson);
    const secs = Math.round((Date.now() - t0) / 1000);
    await logLine(`${key}: اكتمل في ${secs}s — مقبول ${out.videos.length} / مرفوض ${out.rejectedCount} / مرشحون ${out.acceptedCount! + out.rejectedCount!} (جولات: ${out.rounds})`);
    for (const v of out.videos) {
      const sel = v.selection!;
      await logLine(`  ✓ [${sel.score}/100 | معنوية ${sel.titleWords} | تخصصية ${sel.specialtyHits.length}] «${v.title.slice(0, 70)}»`);
      await logLine(`     ${sel.reason.slice(0, 130)}`);
    }
    for (const r of (out.filterLog ?? []).filter((f) => f.verdict === "rejected").slice(0, 4)) {
      await logLine(`  ✗ [${r.score}/100] «${r.title.slice(0, 60)}» — ${r.reason.slice(0, 110)}`);
    }
  } catch (e) {
    // فشل البحث لا يعطل الدرس: يبقى بلا فيديو وبحالة «بحاجة إلى إعادة البحث»
    lesson.videoNote = `تعذر إعادة البحث الآن (${String((e as Error)?.message ?? e).slice(0, 80)}) — الدرس محفوظ والفيديو بحاجة إلى إعادة البحث.`;
    await saveLesson(lesson);
    await logLine(`${key}: فشل إعادة البحث — ${String((e as Error)?.message ?? e).slice(0, 120)}`);
  }
}

async function main(): Promise<void> {
  await fs.writeFile(LOG, `=== إعادة بناء الفيديوهات ${new Date().toISOString()} ===\n`, "utf8");
  const store = await readStore();
  // مفاتيح اختيارية عبر argv لإعادة بحث دروس محددة فقط
  const argvKeys = process.argv.slice(2);
  const allKeys = Object.keys(store.lessons).filter((k) => store.lessons[k].status === "ready" && store.lessons[k].content);
  const keys = argvKeys.length ? argvKeys.filter((k) => allKeys.includes(k)) : allKeys;
  await logLine(`دروس جاهزة لإعادة البحث: ${keys.length} → ${keys.join("، ")}`);

  // مجمّع توازٍ محدود (2) — دون إثقال خدمات البحث والرؤية
  let idx = 0;
  const workers = Array.from({ length: Math.min(CONCURRENCY, keys.length) }, async () => {
    while (idx < keys.length) {
      const k = keys[idx++];
      await rebuildOne(k);
    }
  });
  await Promise.all(workers);
  await logLine("=== انتهت إعادة البناء لجميع الدروس ===");

  // ملخص نهائي من المخزن الفعلي
  const after = await readStore();
  for (const [k, l] of Object.entries(after.lessons)) {
    const n = (l.videos ?? []).length;
    console.log(`SUMMARY ${k}: videos=${n} cleared=${l.videosClearedAt ? "yes" : "no"}`);
  }
}

main().catch((e) => {
  console.error("REBUILD-FAILED:", e?.message ?? e);
  process.exit(1);
});

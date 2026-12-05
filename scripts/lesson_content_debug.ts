// تشخيص: استدعاء مولد محتوى الدرس مباشرة لرؤية الخطأ الخام
import { generateLessonContent } from "../src/lib/ofoq/server/lesson-content";

async function main() {
  try {
    const c = await generateLessonContent({
      topic: "ما هي البرمجة وكيف يفكر الحاسب",
      specName: "البرمجة وتطوير البرمجيات",
      domain: "تقني",
      levelName: "مبتدئ",
      lessonType: "نظري",
      minutes: 25,
      steps: [],
      exampleHint: "",
    });
    console.log("OK sections:", c.sections.length, "| qc:", c.quickCheck.length, "| objective:", c.objective.slice(0, 60));
  } catch (e) {
    console.log("THREW:", String((e as Error)?.message ?? e).slice(0, 600));
    if ((e as Error)?.stack) console.log("STACK:", (e as Error).stack?.slice(0, 500));
  }
}
void main();

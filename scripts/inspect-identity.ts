// فحص سريع: الهوية الدلالية التي يبنيها النظام لدروس محددة — للتحقق من
// كفاية المصطلحات والمرادفات الإنجليزية في بوابة الكلمات التخصصية.
// تشغيل: bun scripts/inspect-identity.ts "الاختبارات الآلية وإدارة الإصدارات" "البرمجة وتطوير البرمجيات"
import { buildSemanticIdentity } from "../src/lib/ofoq/server/lesson-media";

const [topic, spec] = process.argv.slice(2);
const identity = await buildSemanticIdentity({
  topic: topic ?? "الاختبارات الآلية وإدارة الإصدارات",
  specName: spec ?? "البرمجة وتطوير البرمجيات",
  levelHint: "متوسط",
});
console.log("domain:", identity.domain, "| specialty:", identity.specialty);
console.log("coreConcept:", identity.coreConcept);
console.log("goal:", identity.goal);
console.log("preciseTerms:", identity.preciseTerms.join("، "));
console.log("synonymsAr:", identity.synonymsAr.join("، "));
console.log("synonymsEn:", identity.synonymsEn.join("، "));
console.log("contextWords:", identity.contextWords.join("، "));
console.log("excludeTerms:", identity.excludeTerms.join("، "));
console.log("queries:", identity.queries.map((q) => `«${q}»`).join("، "));

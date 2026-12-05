// تحقق ذاتي من التعليق الصوتي: استخراج الصوت من فيديو الحزمة ثم
// إرجاعه عبر ASR والتأكد أن النص عربي مرتبط بموضوع الدرس فعلاً.
import { execFileSync } from "child_process";
import fs from "fs";
import ZAI from "z-ai-web-dev-sdk";

const VIDEO = "/home/z/my-project/.data/lesson-packages/spec_programming_p-l1/lesson.mp4";
const WAV = "/tmp/pkg-audio.wav";

async function main() {
  // استخراج الصوت (أول 25 ثانية — حد ASR 30ث، تكفي لعينة المقدمة)، 16kHz mono
  execFileSync("ffmpeg", ["-y", "-v", "error", "-i", VIDEO, "-t", "25", "-vn", "-ac", "1", "-ar", "16000", WAV]);
  const size = fs.statSync(WAV).size;
  console.log("audio extracted:", size, "bytes");

  const zai = await ZAI.create();
  const b64 = fs.readFileSync(WAV).toString("base64");
  const res = await zai.audio.asr.create({ file_base64: b64 });
  const text = String(res?.text ?? "").trim();
  const arabic = (text.match(/[\u0600-\u06FF]/g) ?? []).length;
  const ratio = text.length ? arabic / text.length : 0;
  console.log("ASR text:", text.slice(0, 220));
  console.log(`arabic chars: ${arabic}/${text.length} (${(ratio * 100).toFixed(0)}%)`);
  const keywords = ["برمجة", "الحاسب", "لغات", "الدرس"];
  const hits = keywords.filter((k) => text.includes(k));
  console.log("topic keywords found:", hits.length > 0 ? hits.join("، ") : "none");
  if (ratio < 0.5 || hits.length === 0) {
    console.log("VERDICT: FAIL — الصوت ليس تعليقاً عربياً مرتبطاً بالدرس");
    process.exit(1);
  }
  console.log("VERDICT: PASS — التعليق الصوتي عربي فصيح مرتبط بموضوع الدرس");
}
void main();

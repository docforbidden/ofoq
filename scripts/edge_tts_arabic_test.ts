// اختبار edge-tts عربي: توليد → تحقق ASR دائري (نفس منهجية اختبار TTS السابق)
import ZAI from "z-ai-web-dev-sdk";
import fs from "fs";
import { execSync } from "child_process";

const TEXT = "مرحباً بك في درس اليوم. سنتعلم أساسيات البرمجة خطوة بخطوة بأمثلة عملية واضحة.";

async function main() {
  // 1) توليد عبر edge-tts بصوت عربي
  execSync(
    `python3 -I -m edge_tts --voice ar-SA-ZariyahNeural --text ${JSON.stringify(TEXT)} --write-media /tmp/edge-ar.mp3 2>/tmp/edge-tts-err.log`,
    { timeout: 45000 }
  );
  const buf = fs.readFileSync("/tmp/edge-ar.mp3");
  console.log(`edge-tts: size=${buf.length}B`);
  const dur = execSync("ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/edge-ar.mp3").toString().trim();
  console.log(`duration=${dur}s`);

  // 2) تحقق دائري عبر ASR (مثل اختبار TTS الخادمي السابق) — ASR يقبل WAV فقط
  execSync("ffmpeg -y -v error -i /tmp/edge-ar.mp3 -ar 16000 -ac 1 /tmp/edge-ar.wav");
  const wav = fs.readFileSync("/tmp/edge-ar.wav");
  const zai = await ZAI.create();
  const asr = await zai.audio.asr.create({ file_base64: wav.toString("base64") });
  const text = (asr?.text ?? "").trim();
  const arabicChars = (text.match(/[\u0600-\u06FF]/g) ?? []).length;
  console.log(`ASR: "${text.slice(0, 90)}" (arabic=${arabicChars})`);
  console.log(arabicChars > 15 ? "✓ التعليق الصوتي العربي حقيقي وسليم" : "✗ لا ينطق العربية");
}
void main().catch((e) => {
  console.log("FAILED:", String(e?.message ?? e).slice(0, 300));
  try { console.log("stderr:", fs.readFileSync("/tmp/edge-tts-err.log", "utf8").slice(0, 300)); } catch {}
});

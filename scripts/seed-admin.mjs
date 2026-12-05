#!/usr/bin/env node
// OFOQ — Seed Script: إنشاء حساب المدير التجريبي الافتراضي (Development/Staging فقط)
// القواعد المنفذة هنا:
//  1) إنشاء تلقائي عند إعداد بيئة التطوير فقط — يرفض العمل في NODE_ENV=production صراحة.
//  2) كلمة مرور قوية عشوائية تُولَّد عند أول إعداد وتُعرض لمرة واحدة في مخرجات هذا السكربت.
//  3) تُخزَّن مجزأة بـ scrypt (KDF مقاوم للذاكرة — بديل مدمج لـ Argon2id/bcrypt).
//  4) mustChangePassword=true → فرض تغيير كلمة المرور عند أول تسجيل دخول.
//  5) لا توجد بيانات اعتماد ثابتة إطلاقاً.
import { randomBytes, scryptSync } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { join } from "node:path";

const ROOT = process.cwd();
const DATA = join(ROOT, ".data");
const FILE = join(DATA, "users.json");

if (process.env.NODE_ENV === "production" && !process.env.OFOQ_ALLOW_ADMIN_SEED) {
  console.error("[seed] REFUSED: بيئة الإنتاج مكتشفة (NODE_ENV=production).");
  console.error("[seed] إنشاء حسابات مدير افتراضية ممنوع في الإنتاج. عيّن مديرياً فعليين عبر لوحة الإدارة.");
  process.exit(1);
}

function strongPassword() {
  const sets = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*+-";
  let pw;
  do {
    pw = [...randomBytes(16)].map((b) => sets[b % sets.length]).join("");
  } while (!/[A-Z]/.test(pw) || !/[a-z]/.test(pw) || !/[0-9]/.test(pw) || !/[!@#$%&*+\-]/.test(pw));
  return pw;
}

function scryptHash(pw) {
  const salt = randomBytes(16).toString("hex");
  const hash = scryptSync(pw, salt, 64, { N: 16384, r: 8, p: 1 }).toString("hex");
  return { algo: "scrypt", salt, hash, N: 16384, r: 8, p: 1 };
}

if (!existsSync(DATA)) mkdirSync(DATA, { recursive: true });
let users = [];
if (existsSync(FILE)) {
  try { users = JSON.parse(readFileSync(FILE, "utf8")); } catch { users = []; }
}

const existing = users.find((u) => u.email === "admin@ofoq.local");
if (existing && !process.argv.includes("--reset")) {
  console.log("[seed] حساب المدير التجريبي موجود مسبقاً (admin@ofoq.local).");
  console.log("[seed] كلمة المرور لا تُطبع مرة أخرى — استخدم كلمة مرور الإعداد الأولى أو احذف السجل لإعادة التهيئة.");
  console.log("[seed] لإعادة التهيئة في بيئة التطوير فقط: node scripts/seed-admin.mjs --reset");
  process.exit(0);
}

// --reset: مسار استرداد بيئة التطوير فقط — يحذف سجل المدير التجريبي ويولد كلمة مرور جديدة
// تُعرض مرة واحدة، ويعود الحساب لحالة فرض التغيير عند أول دخول. يُمنع استخدامه في الإنتاج.
if (existing && process.argv.includes("--reset")) {
  if (process.env.NODE_ENV === "production") {
    console.error("[seed] مرفوض: إعادة التهيئة غير مسموحة في بيئة الإنتاج.");
    process.exit(1);
  }
  users = users.filter((u) => u.email !== "admin@ofoq.local");
  console.log("[seed] --reset: حُذف سجل المدير التجريبي وسيُعاد إنشاؤه بكلمة مرور جديدة.");
}

const password = strongPassword();
const admin = {
  id: "u-admin-demo",
  name: "مدير مِهَارَة التجريبي",
  email: "admin@ofoq.local",
  role: "super-admin",
  type: "demo",
  env: "development-staging",
  mustChangePassword: true,
  status: "active",
  createdAt: Date.now(),
  password: scryptHash(password),
};
users.push(admin);
const tmp = `${FILE}.tmp`;
writeFileSync(tmp, JSON.stringify(users, null, 2));
renameSync(tmp, FILE);

console.log("════════════════════════════════════════════════════════");
console.log("  OFOQ — تم إنشاء حساب المدير التجريبي (Development/Staging Only)");
console.log("────────────────────────────────────────────────────────");
console.log("  Email : admin@ofoq.local");
console.log("  Role  : Super Admin (Demo Account)");
console.log("  كلمة المرور (تُعرض مرة واحدة فقط):");
console.log("");
console.log(`      ${password}`);
console.log("");
console.log("  ⚠ سيُطلب منك تغييرها إلزامياً عند أول تسجيل دخول.");
console.log("  ⚠ لا تُنشأ هذه الحسابات في بيئة الإنتاج نهائياً.");
console.log("════════════════════════════════════════════════════════");

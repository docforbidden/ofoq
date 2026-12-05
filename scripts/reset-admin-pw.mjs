#!/usr/bin/env node
// إعادة تعيين كلمة مرور المدير التجريبي (بيئة تطوير فقط) — بنفس صيغة seed-admin.mjs
// يطبع كلمة مرور جديدة عشوائية مرة واحدة إلى stdout وملف مؤقت.
import { randomBytes, scryptSync } from "node:crypto";
import { existsSync, readFileSync, writeFileSync, renameSync } from "node:fs";
import { join } from "node:path";

const ROOT = process.cwd();
const FILE = join(ROOT, ".data", "users.json");

if (process.env.NODE_ENV === "production") {
  console.error("[reset] مرفوض في بيئة الإنتاج.");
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

const raw = readFileSync(FILE, "utf-8");
const users = JSON.parse(raw);
const admin = (Array.isArray(users) ? users : users.users).find((u) => u.role === "super-admin");
if (!admin) { console.error("[reset] لا يوجد مدير."); process.exit(1); }
const pw = strongPassword();
admin.password = scryptHash(pw);
admin.mustChangePassword = false;
const tmp = FILE + ".tmp";
writeFileSync(tmp, JSON.stringify(users, null, 2) + "\n");
renameSync(tmp, FILE);
writeFileSync("/tmp/admin-pw.txt", pw);
console.log("[reset] admin password rotated -> /tmp/admin-pw.txt");

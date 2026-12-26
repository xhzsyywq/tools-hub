// A12 本地模拟：直接调用被测分支 _auth.js/session.js 逻辑，mock 时间与请求。不连生产。
import { makeSessionCookie, checkSession, requireOwner, deny, SESSION_MAX_AGE } from "/workspace/work/adminux-undertest/functions/api/admin/_auth.js";
import { onRequestGet, onRequestPost } from "/workspace/work/adminux-undertest/functions/api/admin/session.js";

const env = { SESSION_SECRET: "test-secret-not-real", OWNER_EMAIL: "owner@example.com", GOOGLE_CLIENT_ID: "fake-client" };
const out = [];
const realNow = Date.now;
function at(secOffset) { return realNow() + secOffset * 1000; }

async function cookieAt(offsetSec) {
  const saved = Date.now;
  Date.now = () => at(offsetSec);
  try { return await makeSessionCookie(env); } finally { Date.now = saved; }
}
function reqWith(cookieHeader, headers = {}) {
  const h = new Headers(headers);
  if (cookieHeader) h.set("Cookie", cookieHeader);
  return new Request("https://local.invalid/api/admin/session", { headers: h });
}
async function checkAt(cookieHeader, offsetSec) {
  const saved = Date.now;
  Date.now = () => at(offsetSec);
  try { return await checkSession(reqWith(cookieHeader), env); } finally { Date.now = saved; }
}

const c0 = await cookieAt(0);
const cookiePair = c0.split(";")[0];
const m = cookiePair.match(/admin_session=([^;]+)/);
out.push({ case: "cookie issued Max-Age=1800 HttpOnly Secure SameSite=Lax", cookie: c0.includes("Max-Age=1800") && c0.includes("HttpOnly") && c0.includes("Secure") && c0.includes("SameSite=Lax"), maxAgeConst: SESSION_MAX_AGE });

const v29 = await checkAt(cookiePair, 29 * 60);
out.push({ case: "29min still valid", ok: !!v29, email: v29 && v29.email });
const v31 = await checkAt(cookiePair, 31 * 60);
out.push({ case: "31min expired rejected", ok: v31 === null });
// sliding renewal: GET session at 29min issues fresh cookie exp ~59min
{
  const saved = Date.now; Date.now = () => at(29 * 60);
  let renewed;
  try { renewed = await onRequestGet({ request: reqWith(cookiePair), env }); } finally { Date.now = saved; }
  const sc = renewed.headers.get("Set-Cookie") || "";
  const pair2 = sc.split(";")[0];
  const v58 = await checkAt(pair2, 58 * 60);
  const v60 = await checkAt(pair2, 60 * 60);
  out.push({ case: "sliding renewal at 29min extends to ~59min", renewedStatus: renewed.status, setCookie: !!sc, validAt58min: !!v58, expiredAt60min: v60 === null });
}
// no cookie / tampered / wrong email
out.push({ case: "no cookie rejected", ok: (await checkAt("", 0)) === null });
const tampered = cookiePair.slice(0, -3) + "xxx";
out.push({ case: "tampered signature rejected", ok: (await checkAt(tampered, 0)) === null });
out.push({ case: "requireOwner no credential null", ok: (await requireOwner(reqWith(""), env)) === null });
{
  const r = deny();
  out.push({ case: "deny() 403 forbidden shape", status: r.status, body: await r.text() });
  const g = await onRequestGet({ request: reqWith(""), env });
  out.push({ case: "session GET unauthenticated", status: g.status, body: await g.text() });
  const p = await onRequestPost({ request: reqWith(""), env });
  out.push({ case: "session POST unauthenticated", status: p.status, body: await p.text() });
}
console.log(JSON.stringify(out, null, 2));

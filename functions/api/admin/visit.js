// GET /api/admin/visit — 访问统计只读汇总（登录后台专用，访客读不到）。
// 复用会话鉴权 requireOwner/deny：未登录返回与现有管理口一致的 403 {error:'forbidden'}。
// 服务端按维度分别聚合后返回（不受公开 GET 200 行截断影响）；只读，不写库、不建表。
// 筛选参数 range：7d（近 7 天，默认）| 30d（近 30 天）| all（全部）；缺失/非法按默认 7d 处理，不 500。
// 首次/回访只按接受 Cookie 的访问统计（visit_device_counter 子集），会小于总访问量（visit_counter 全量）。
import { requireOwner, deny, turso, jsonResponse } from './_auth.js';
import { shanghaiDay, dayOffset } from '../visit.js';

export const VISIT_RANGES = new Set(['7d', '30d', 'all']);
export const VISIT_DEFAULT_RANGE = '7d';
const DIMENSIONS = ['device', 'width', 'dpr', 'touch', 'theme', 'lang', 'stay', 'browser'];

export function parseVisitRange(url) {
  const r = url && url.searchParams ? url.searchParams.get('range') : null;
  return VISIT_RANGES.has(r) ? r : VISIT_DEFAULT_RANGE;
}

function rangeWhere(range, today) {
  if (range === 'all') return { sql: ' WHERE day <= ?', args: [today] };
  const days = range === '30d' ? 30 : 7;
  return { sql: ' WHERE day >= ? AND day <= ?', args: [dayOffset(today, -(days - 1)), today] };
}

function num(v) {
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
}

async function sumHits(env, table, where) {
  const rows = await turso(env, `SELECT COALESCE(SUM(hits),0) AS hits FROM ${table}${where.sql}`, where.args);
  return rows.length ? num(rows[0].hits) : 0;
}

async function distribution(env, dim, where) {
  const rows = await turso(
    env,
    `SELECT ${dim} AS k, COALESCE(SUM(hits),0) AS hits FROM visit_device_counter${where.sql} GROUP BY ${dim} ORDER BY hits DESC`,
    where.args
  );
  return rows.map((r) => ({ key: String(r.k), hits: num(r.hits) }));
}

export async function onRequestGet({ request, env }) {
  try {
    if (!(await requireOwner(request, env))) return deny();
    const range = parseVisitRange(new URL(request.url));
    const today = shanghaiDay();
    const where = rangeWhere(range, today);

    const totalHits = await sumHits(env, 'visit_counter', where);
    const todayRows = await turso(
      env,
      'SELECT COALESCE(SUM(hits),0) AS hits FROM visit_counter WHERE day = ?',
      [today]
    );
    const todayHits = todayRows.length ? num(todayRows[0].hits) : 0;

    const byDayRows = await turso(
      env,
      `SELECT day, COALESCE(SUM(hits),0) AS hits FROM visit_counter${where.sql} GROUP BY day ORDER BY day ASC`,
      where.args
    );
    const byDay = byDayRows.map((r) => ({ day: String(r.day), hits: num(r.hits) }));

    const byPathRows = await turso(
      env,
      `SELECT path, COALESCE(SUM(hits),0) AS hits FROM visit_counter${where.sql} GROUP BY path ORDER BY hits DESC`,
      where.args
    );
    const byPath = byPathRows.map((r) => ({ path: String(r.path), hits: num(r.hits) }));

    const distributions = {};
    for (const dim of DIMENSIONS) {
      distributions[dim] = await distribution(env, dim, where);
    }

    const consentedHits = await sumHits(env, 'visit_device_counter', where);
    const retRows = await turso(
      env,
      `SELECT "returning" AS k, COALESCE(SUM(hits),0) AS hits FROM visit_device_counter${where.sql} GROUP BY "returning"`,
      where.args
    );
    let first = 0;
    let returning = 0;
    for (const r of retRows) {
      const flag = Number(r.k);
      if (flag === 1) returning += num(r.hits);
      else if (flag === 0) first += num(r.hits);
    }

    return jsonResponse({
      range,
      totalHits,
      todayHits,
      consentedHits,
      returning: { first, returning, consented: consentedHits },
      byDay,
      byPath,
      distributions,
    });
  } catch (e) {
    return jsonResponse({ error: 'Internal server error' }, 500);
  }
}

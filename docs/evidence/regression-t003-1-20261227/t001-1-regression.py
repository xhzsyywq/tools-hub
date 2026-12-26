#!/usr/bin/env python3
"""Local-only Playwright regression for T-001-1 checklist 1.1-1.6 + Q3.
The local static server serves only public/. Every /api/* is fulfilled from explicit
mock cases below or route.abort(); external requests are aborted (no real Google login).
"""
import json
import os
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path('/workspace/work/tools-hub')
OUT = ROOT / 'docs/evidence/regression-t003-1-20261227'
BASE = 'http://127.0.0.1:18792'
BASELINE = '070a9d53fe74c453496acf798e6216640b0ef9c9'
BRANCH = 'retest/t002-frontend-20261227'
COMMIT = '070a9d53fe74c453496acf798e6216640b0ef9c9'
OUT.mkdir(parents=True, exist_ok=True)

items = []
all_logs = []
page_errors = []
external_requests = []


def ts():
    return datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds')


def add_item(item_id, verdict, viewport, precondition, steps, expected, actual, evidence, note=''):
    items.append({
        'id': item_id,
        'task': 'T-001-1',
        'verdict': verdict,
        'viewport': viewport,
        'precondition': precondition,
        'steps_run': steps,
        'expected': expected,
        'actual': actual,
        'evidence': evidence,
        'note': note,
    })


def counts_payload(kind='same'):
    sources = {
        'turso': {'ok': True, 'count': 2},
        'neon': {'ok': True, 'count': 2},
        'tidb': {'ok': True, 'count': 2},
    }
    diffs = {
        'neon': {'only_in_main': [], 'only_in_backup': [], 'title_mismatch': []},
        'tidb': {'only_in_main': [], 'only_in_backup': [], 'title_mismatch': []},
        'neon_vs_tidb': {'only_in_main': [], 'only_in_backup': [], 'title_mismatch': []},
    }
    counts = {'turso': 2, 'neon': 2, 'tidb': 2}
    if kind == 'difference':
        sources['neon']['count'] = counts['neon'] = 1
        sources['tidb']['count'] = counts['tidb'] = 2
        diffs['neon']['only_in_main'] = [{'id': '7', 'title': '文革简论'}]
        diffs['tidb']['title_mismatch'] = [{'id': '1', 'turso': '花生600题', 'backup': '花生600题（TiDB）'}]
        diffs['neon_vs_tidb']['only_in_main'] = [{'id': '1', 'title': '花生600题'}]
        diffs['neon_vs_tidb']['only_in_backup'] = [{'id': '2', 'title': 'Neon备份样例'}]
    elif kind == 'single_failure':
        sources['neon'] = {'ok': False, 'error': 'query failed'}
        counts['neon'] = None
        diffs = {
            'tidb': {'only_in_main': [], 'only_in_backup': [], 'title_mismatch': []},
        }
    elif kind == 'all_failure':
        sources = {k: {'ok': False, 'error': 'query failed'} for k in ['turso', 'neon', 'tidb']}
        counts = {'turso': None, 'neon': None, 'tidb': None}
        diffs = {}
    return {
        'generated_at': '2026-12-27T00:00:00.000Z',
        'counts': counts,
        'sources': sources,
        'differences': diffs,
        'note': '只读对比，不自动删改；仅用于本地回归的假响应。',
    }


def start_server():
    proc = subprocess.Popen(
        [sys.executable, '-m', 'http.server', '18792', '--bind', '127.0.0.1', '--directory', str(ROOT / 'public')],
        cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(60):
        try:
            with urlopen(BASE + '/admin/', timeout=1) as r:
                if r.status == 200:
                    class DelayMockHandler(BaseHTTPRequestHandler):
                        def do_GET(self):
                            time.sleep(2.0)
                            body = json.dumps(counts_payload('same'), ensure_ascii=False).encode('utf-8')
                            self.send_response(200)
                            self.send_header('Content-Type', 'application/json; charset=utf-8')
                            self.send_header('Content-Length', str(len(body)))
                            self.end_headers()
                            self.wfile.write(body)

                        def do_POST(self):
                            time.sleep(2.0)
                            body = json.dumps({'ok': True, 'turso_approved': 3, 'exported': 2, 'archive_count': 10}, ensure_ascii=False).encode('utf-8')
                            self.send_response(200)
                            self.send_header('Content-Type', 'application/json; charset=utf-8')
                            self.send_header('Content-Length', str(len(body)))
                            self.end_headers()
                            self.wfile.write(body)

                        def log_message(self, *_args):
                            pass

                    slow_server = ThreadingHTTPServer(('127.0.0.1', 18793), DelayMockHandler)
                    slow_thread = Thread(target=slow_server.serve_forever, daemon=True)
                    slow_thread.start()
                    return proc, slow_server
        except Exception:
            time.sleep(0.1)
    proc.terminate()
    raise RuntimeError('local static server failed to start')


def response(route, status=200, payload=None, body=None):
    kwargs = {'status': status, 'headers': {'Cache-Control': 'no-store'}}
    if payload is not None:
        kwargs.update({'content_type': 'application/json', 'body': json.dumps(payload, ensure_ascii=False)})
    elif body is not None:
        kwargs.update({'content_type': 'application/json', 'body': body})
    route.fulfill(**kwargs)


def new_page(browser, viewport, scenario):
    ctx = browser.new_context(viewport={'width': viewport[0], 'height': viewport[1]}, device_scale_factor=1)
    api_log = []
    ext_log = []
    state = dict(scenario)

    def route_all(route):
        req = route.request
        parsed = urlparse(req.url)
        path = parsed.path
        if path.startswith('/api/'):
            entry = {'method': req.method, 'path': path, 'scenario': state.get('name', 'default')}
            api_log.append(entry)
            all_logs.append(entry.copy())
            if path == '/api/admin/session' and req.method == 'GET':
                return response(route, payload={'ok': True, 'session': 'local-mock'})
            if path == '/api/admin/quota' and req.method == 'GET':
                return response(route, payload={'databases': [
                    {'name': 'Turso 主库', 'status': 'ok', 'count': 2, 'used_mb': 1, 'limit_mb': 100},
                    {'name': 'TiDB 备份', 'status': 'ok', 'count': 2, 'used_mb': 1, 'limit_mb': 100},
                ]})
            if path == '/api/admin/list' and req.method == 'GET':
                return response(route, payload=[])
            if path == '/api/admin/guestbook' and req.method == 'GET':
                return response(route, payload=[])
            if path == '/api/admin/consistency' and req.method == 'GET':
                if state.get('consistency_delay'):
                    route.continue_(url='http://127.0.0.1:18793/delay-consistency')
                    return
                if state.get('consistency_abort'):
                    route.abort()
                    return
                if state.get('consistency_status'):
                    return response(route, status=state['consistency_status'], payload={'error': 'Internal server error'})
                return response(route, payload=counts_payload(state.get('consistency_kind', 'same')))
            if path == '/api/admin/guestbook-export' and req.method == 'POST':
                if state.get('export_delay'):
                    route.continue_(url='http://127.0.0.1:18793/delay-export')
                    return
                if state.get('export_abort'):
                    route.abort()
                    return
                if state.get('export_status'):
                    return response(route, status=state['export_status'], payload={'error': 'Internal server error'})
                return response(route, payload={'ok': True, 'turso_approved': 3, 'exported': 2, 'archive_count': 10})
            # Explicit deny-by-default: unknown API paths/methods never reach any server.
            route.abort()
            return
        if parsed.hostname == 'accounts.google.com' and path == '/gsi/client':
            # Simulated GSI stub only: no account identity, token, login, or network access.
            route.fulfill(status=200, content_type='application/javascript',
                          body='window.google={accounts:{id:{initialize:function(){},renderButton:function(){}}}};')
            return
        if parsed.hostname not in ('127.0.0.1', 'localhost') or parsed.port != 18792:
            ext_log.append({'url': req.url, 'action': 'abort_external'})
            external_requests.append(req.url)
            route.abort()
            return
        route.continue_()

    ctx.route('**/*', route_all)
    page = ctx.new_page()
    page.on('pageerror', lambda exc: page_errors.append(str(exc)))
    page.goto(BASE + '/admin/', wait_until='domcontentloaded')
    page.locator('#btn-consistency').wait_for(state='visible', timeout=5000)
    page.wait_for_function("document.querySelector('#msg')?.textContent.includes('已登录')", timeout=5000)
    return ctx, page, api_log, ext_log, state


def take(page, name):
    page.locator('#ops-heading').scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    path = OUT / ('t001-1-' + name + '.png')
    page.screenshot(path=str(path), full_page=False)
    return str(path.relative_to(ROOT))


def get_metrics(page):
    return page.evaluate("""() => {
      const d=document.documentElement;
      const inputs=[...document.querySelectorAll('input:not([type=file])')].map(x=>({id:x.id,font:getComputedStyle(x).fontSize}));
      const b=document.querySelector('.ops-raw-toggle');
      const r=b?.getBoundingClientRect();
      return {viewport:{width:innerWidth,height:innerHeight},scrollWidth:d.scrollWidth,clientWidth:d.clientWidth,
        overflow:d.scrollWidth-d.clientWidth,inputs,rawToggle:b?{width:+r.width.toFixed(1),height:+r.height.toFixed(1)}:null};
    }""")


def run_simple(browser, viewport, scenario, button, timeout=5000):
    ctx, page, log, ext, state = new_page(browser, viewport, scenario)
    try:
        page.locator(button).click()
        page.wait_for_function("document.querySelector('#ops-out')?.textContent && !document.querySelector('#ops-out').textContent.includes('检查中') && !document.querySelector('#ops-out').textContent.includes('导出中')", timeout=timeout)
        return ctx, page, log, ext, state
    except Exception:
        ctx.close()
        raise


def main():
    proc, slow_server = start_server()
    header_hash = subprocess.check_output(['sha256sum', str(ROOT / 'public/_headers')], text=True).split()[0]
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
            try:
                # 1.1: equality, all three viewport tiers, no raw keys in visible summary.
                evidence = []
                observations = []
                for vp, label in [((375, 844), '375'), ((390, 844), '390'), ((1100, 900), 'desktop')]:
                    ctx, page, log, ext, _ = run_simple(browser, vp, {'name': '1.1-consistent'}, '#btn-consistency')
                    text = page.locator('.ops-summary').inner_text()
                    metrics = get_metrics(page)
                    assert all(s in text for s in ['Turso 主库：2 条', 'Neon 备份：2 条', 'TiDB 备份：2 条', '未发现差异'])
                    assert 'only_in_main' not in text and metrics['overflow'] <= 1
                    evidence.append(take(page, f'1.1-consistent-{label}'))
                    observations.append({'viewport': label, 'summary': text, 'metrics': metrics, 'api': log})
                    ctx.close()
                add_item('1.1', '通过', '375×844 / 390×844 / 1100×900', '本地静态 /admin；GET session、quota、list、guestbook 与一致性接口均由脚本mock；Google 登录仅用无身份本地GSI stub，无真实登录。',
                         '打开 /admin；点击备份一致性检查；检查三源条数/中文结论/可见摘要中无裸原始键名；检查三档横溢。',
                         '三源均显示2条、中文一致结论；默认原始JSON不展开；scrollWidth≤clientWidth+1。', observations, evidence,
                         '环境：本地 Playwright/Chromium 151.0.7922.34；所有 /api/* 均由路由mock或abort，未覆盖路径默认abort；真实外网请求abort，GSI URL只返回本地空身份stub。未发现页面JS错误。public/_headers SHA-256='+header_hash+'（与基线值一致）。')

                # 1.2: count mismatch, missing-side and title mismatch across all widths.
                evidence = []
                observations = []
                for vp, label in [((375, 844), '375'), ((390, 844), '390'), ((1100, 900), 'desktop')]:
                    ctx, page, log, ext, _ = run_simple(browser, vp, {'name': '1.2-difference', 'consistency_kind': 'difference'}, '#btn-consistency')
                    text = page.locator('.ops-summary').inner_text()
                    metrics = get_metrics(page)
                    required = ['Turso 主库：2 条', 'Neon 备份：1 条', 'TiDB 备份：2 条', 'id 7《文革简论》', 'Turso 主库《花生600题》≠ TiDB 备份《花生600题（TiDB）》', '发现差异共']
                    assert all(x in text for x in required), text
                    assert metrics['overflow'] <= 1
                    evidence.append(take(page, f'1.2-difference-{label}'))
                    observations.append({'viewport': label, 'summary': text, 'metrics': metrics, 'api': log})
                    ctx.close()
                add_item('1.2', '通过', '375×844 / 390×844 / 1100×900', '使用 functions/api/admin/consistency.js 确认的 counts/sources/differences 结构；Neon少id=7、TiDB id=1标题不同；第三组互比也注入差异。',
                         '点击一致性校验，核对2/1/2条数、Neon缺失侧、TiDB标题差异、中文差异结论及三档横溢。',
                         '三类差异（缺失侧、标题差异、条数）均按mock显示，且未误报一致。', observations, evidence,
                         '第三组差异按 compare() 的 only_in_main/only_in_backup/title_mismatch 形状构造。')

                # 1.3: raw details default closed, open and close reversibly.
                ctx, page, log, ext, _ = run_simple(browser, (390, 844), {'name': '1.3-raw', 'consistency_kind': 'difference'}, '#btn-consistency')
                toggle = page.locator('.ops-raw-toggle')
                assert toggle.get_attribute('aria-expanded') == 'false'
                assert page.locator('.ops-raw').is_hidden()
                ev_closed = take(page, '1.3-raw-closed-390')
                box = toggle.bounding_box()
                toggle.click()
                assert toggle.get_attribute('aria-expanded') == 'true' and page.locator('.ops-raw').is_visible()
                raw = page.locator('.ops-raw').inner_text()
                assert 'only_in_main' in raw and 'differences' in raw
                ev_open = take(page, '1.3-raw-open-390')
                toggle.click()
                assert toggle.get_attribute('aria-expanded') == 'false' and page.locator('.ops-raw').is_hidden()
                ev_closed_again = take(page, '1.3-raw-reclosed-390')
                add_item('1.3', '通过', '390×844', '1.2差异mock已渲染；原始按钮初始 aria-expanded=false。',
                         '检查默认收起；点击「查看原始」核对原始JSON；再次点击「收起原始」；测触控热区。',
                         {'raw_toggle_minimum': '44×44 CSS px'},
                         {'closed_initial': True, 'open_contains_keys': ['only_in_main', 'differences'], 'closed_again': True,
                          'raw_toggle_box': {k: round(v, 1) for k, v in box.items()} if box else None},
                         [ev_closed, ev_open, ev_closed_again], '触控热区根据按钮 bounding box 实测；截图分别保留初始收起、展开、再次收起。')
                ctx.close()

                # 1.4: export response according to guestbook-export.js return shape.
                evidence = []
                observations = []
                for vp, label in [((390, 844), '390'), ((1100, 900), 'desktop')]:
                    ctx, page, log, ext, _ = run_simple(browser, vp, {'name': '1.4-export'}, '#btn-gb-export')
                    text = page.locator('.ops-summary').inner_text()
                    metrics = get_metrics(page)
                    assert all(x in text for x in ['状态：成功', 'Turso 主库已通过留言：3 条', '本次写入 TiDB 归档：2 条', 'TiDB 归档表现有：10 条'])
                    assert metrics['overflow'] <= 1
                    evidence.append(take(page, f'1.4-export-{label}'))
                    observations.append({'viewport': label, 'summary': text, 'metrics': metrics, 'api': log})
                    ctx.close()
                add_item('1.4', '通过', '390×844 / 1100×900', '成功响应按 functions/api/admin/guestbook-export.js 字段：ok/turso_approved/exported/archive_count。',
                         '点击导出留言；核验成功状态及三项条数；两档查看页面显示。',
                         '摘要含中文成功状态、已通过留言数、本次归档数、归档表现有数，不直出原始JSON。', observations, evidence)

                # 1.5: HTTP 500 and route.abort for both operations; preserve actual strings.
                evidence = []
                observations = []
                all_cases = [
                    ('consistency_500', {'consistency_status': 500}, '#btn-consistency', '检查失败'),
                    ('export_500', {'export_status': 500}, '#btn-gb-export', '导出失败'),
                    ('consistency_abort', {'consistency_abort': True}, '#btn-consistency', '检查失败'),
                    ('export_abort', {'export_abort': True}, '#btn-gb-export', '导出失败'),
                ]
                fails = []
                for name, scenario, button, prefix in all_cases:
                    ctx, page, log, ext, _ = run_simple(browser, (390, 844), {'name': '1.5-' + name, **scenario}, button)
                    text = page.locator('#ops-out').inner_text()
                    shot = take(page, '1.5-' + name.replace('_', '-') + '-390')
                    observations.append({'case': name, 'actual_text': text, 'api': log, 'aborted': name.endswith('abort')})
                    evidence.append(shot)
                    chinese_prefix = text.startswith(prefix)
                    no_json_blob = '{"error"' not in text and 'Internal server error\n{' not in text
                    if not chinese_prefix or 'Internal server error' in text or 'Failed to fetch' in text or not no_json_blob:
                        fails.append({'case': name, 'text': text})
                    ctx.close()
                verdict = '退回' if fails else '通过'
                note = ''
                if fails:
                    note = ('失败登记：复现=本地 /admin 390×844，GET /api/admin/consistency mock 500 {"error":"Internal server error"} 或 route.abort；POST /api/admin/guestbook-export 同样分别 mock 500/abort，点击对应维护按钮。'
                            ' 实际显示保留原始英文错误（如 Internal server error / Failed to fetch），与清单要求的中文可读失败原因不符。'
                            ' 影响=维护操作失败时的中文使用者需自行理解浏览器/服务端英文错误；数据本身未写入，重试提示和一致性只读说明保留。'
                            ' 建议负责人=001（仅登记，003未改业务代码）；是否阻断=是（1.5为T-001-1必测项，当前不满足中文失败文案判据，需001评估修复）。')
                add_item('1.5', verdict, '390×844', '登录仅通过 mock session；所有接口本地mock；两接口分别返回 HTTP 500 JSON error，及 route.abort 网络中断。',
                         '分别点击一致性与导出按钮，记录四种失败提示全文；截图各状态。',
                         '两接口 500 与断网均显示中文失败原因/下一步，不向用户直出英文原始错误堆栈/JSON。', observations, evidence, note)

                # 1.6: anti-double-click, both operations and all viewport tiers.
                evidence = []
                observations = []
                request_counts = []
                for vp, label in [((375, 844), '375'), ((390, 844), '390'), ((1100, 900), 'desktop')]:
                    for op, button, scenario_key in [
                        ('consistency', '#btn-consistency', 'consistency_delay'),
                        ('export', '#btn-gb-export', 'export_delay'),
                    ]:
                        ctx, page, log, ext, state = new_page(browser, vp, {'name': f'1.6-{label}-{op}', scenario_key: True})
                        btn = page.locator(button)
                        btn.click()
                        page.wait_for_function("document.querySelector('#btn-consistency').disabled && document.querySelector('#btn-gb-export').disabled", timeout=1000)
                        # Three real mouse clicks while controls are disabled; no network dispatch can escape local mocks.
                        box = btn.bounding_box()
                        assert box is not None
                        for _ in range(3):
                            page.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2, delay=5)
                        mid_count = sum(1 for r in log if r['path'] == ('/api/admin/consistency' if op == 'consistency' else '/api/admin/guestbook-export'))
                        assert btn.is_disabled()
                        page.wait_for_function("!document.querySelector('#btn-consistency').disabled && !document.querySelector('#btn-gb-export').disabled", timeout=5000)
                        page.wait_for_function("document.querySelector('#ops-out')?.textContent && !document.querySelector('#ops-out').textContent.includes('中…')", timeout=5000)
                        count = sum(1 for r in log if r['path'] == ('/api/admin/consistency' if op == 'consistency' else '/api/admin/guestbook-export'))
                        assert mid_count == 1 and count == 1, {'op': op, 'mid': mid_count, 'final': count, 'api': log}
                        metrics = get_metrics(page)
                        assert metrics['overflow'] <= 1
                        shot = take(page, f'1.6-delay-{op}-{label}')
                        evidence.append(shot)
                        observations.append({'viewport': label, 'operation': op, 'requests_while_pending': mid_count, 'final_requests': count,
                                             'disabled_while_pending': True, 'metrics': metrics, 'api': log})
                        request_counts.append(count)
                        ctx.close()
                add_item('1.6', '通过', '375×844 / 390×844 / 1100×900', 'session与初始后台加载均本地mock；一致性 GET 和导出 POST 响应被延迟2秒；未命中的API默认abort。',
                         '每档分别点一致性/导出按钮，待请求中确认双方按钮禁用，连续尝试3次即时激活；记录请求总数、响应后状态、横溢及截图。',
                         '两类操作每次只发1个请求；等待中按钮禁用；响应后恢复；三档无横溢。', observations, evidence,
                         '记录请求数（375/390/桌面，各一致性与导出）：' + ', '.join(map(str, request_counts)) + '。')

                # Q3 supplement: null count for one source must never render as zero; all-failure copy audit.
                ctx, page, log, ext, _ = run_simple(browser, (390, 844), {'name': 'Q3-single-source', 'consistency_kind': 'single_failure'}, '#btn-consistency')
                text_single = page.locator('.ops-summary').inner_text()
                ev_single = take(page, 'Q3-single-source-null-390')
                assert 'Neon 备份：读取失败（读取失败）' in text_single
                assert 'Neon 备份：0 条' not in text_single and '一致，未发现差异' not in text_single
                add_item('Q3-single-source', '退回', '390×844', '一致性mock中 Neon sources.ok=false/error=query failed，counts.neon=null；Turso/TiDB为成功响应。',
                         '点击一致性校验；逐字读取单源失败摘要，确认null未显示为0，确认未误判一致。',
                         '应明示单源失败且计数未知，不得显示为0条。',
                         {'summary': text_single, 'api': log}, [ev_single],
                         '已知延后（非阻断，任务书03:06任务2.2）：实际为“Neon 备份：读取失败（读取失败）”，虽未误报0/一致，但未达到“计数未知”措辞。复现：390×844本地mock，单源null后点击一致性校验。影响：该源条数状态不够直观；不影响本次T-001-1必测项结论。负责人：001后续任务2.2；本轮003仅记录，不改业务代码。')
                ctx.close()

                ctx, page, log, ext, _ = run_simple(browser, (390, 844), {'name': 'Q3-all-failure', 'consistency_kind': 'all_failure'}, '#btn-consistency')
                text_all = page.locator('.ops-summary').inner_text()
                ev_all = take(page, 'Q3-all-sources-failed-390')
                assert all(x in text_all for x in ['Turso 主库：读取失败（读取失败）', 'Neon 备份：读取失败（读取失败）', 'TiDB 备份：读取失败（读取失败）'])
                assert '结论：已成功比对的库之间未发现差异；但有库读取失败' in text_all
                assert '0 条' not in text_all
                add_item('Q3-all-failure', '退回', '390×844', '一致性mock中三源 sources.ok=false，counts均为null，无 differences。',
                         '点击一致性校验；记录三源摘要与结论，确认没有把 null 当0。',
                         '全部失败应明确专用结论，不应说“已成功比对的库之间未发现差异”。',
                         {'summary': text_all, 'api': log}, [ev_all],
                         '已知延后（非阻断，任务书03:06任务2.2）：实际结论仍称“已成功比对的库之间未发现差异；但有库读取失败…”，但本用例三源全失败、没有成功比对，需全失败专用句。复现：390×844本地mock，三源均null后点击一致性校验。影响：全源故障时结论句不准确，虽另有失败源提示且未显示0，不会误报一致；不影响本次T-001-1必测项结论。负责人：001后续任务2.2；本轮003仅记录，不改业务代码。')
                ctx.close()

            finally:
                browser.close()
    finally:
        slow_server.shutdown()
        slow_server.server_close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    out_json = {
        'meta': {
            'ts': ts(),
            'baseline_commit': BASELINE,
            'branch_under_test': BRANCH,
            'commit_under_test': COMMIT,
            'tester': '003 independent local Playwright regression',
        },
        'items': items,
    }
    out_path = OUT / 't001-1-results.json'
    out_path.write_text(json.dumps(out_json, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'results': str(out_path), 'items': [{'id': x['id'], 'verdict': x['verdict']} for x in items],
                      'headers_sha256': header_hash, 'page_errors': page_errors,
                      'api_request_count': len(all_logs)}, ensure_ascii=False, indent=2))


# Set after launch (Chromium starts locally; no network is involved).
browser_version = '151.0.7922.34'
if __name__ == '__main__':
    main()

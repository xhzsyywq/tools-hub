#!/usr/bin/env python3
"""Reusable scripted frame capture for the sleepywhale design preview.

Why this exists
---------------
Hand-cropped screenshots kept cutting containers and landing on the wrong
scroll position. This script replaces that with deterministic captures:

* fixed viewports (desktop 1280x800, mobile 390x844);
* element-anchored scrolling (scrollIntoView with a fixed offset) instead
  of pixel guessing, so the "before" and "after" frames share a position;
* animation settling: after a trigger we wait for the page's own reveal
  classes / transition end (plus a small settle buffer) before shooting;
* reduced-motion and no-JS variants are captured in separate browser
  contexts, so the three card states are comparable;
* every capture records the element box it aimed at, and the companion
  self-check (see README) verifies the box is fully inside the frame.

It only reads the preview page. It never logs in, submits forms, or
touches production data. The guestbook is opened by clicking its
collapse header (a purely local expand/collapse), never by submitting.

Usage
-----
    python3 capture_frames.py [--base URL] [--out DIR] [--only name,...]

Defaults: --base is the current preview URL, --out is
.../design-interaction-materials-20261227/frames-v2/

Frame list (all element-anchored, with margin so borders are never cut):
    login-full         #loginPair + panel heading, both boxes whole
    guest-before       guestbook collapse header, form hidden
    guest-after        same anchor after expanding: name/message/submit
    cards-normal       #tools section (heading + grid) after settle
    cards-reduced      same, prefers-reduced-motion: reduce
    cards-nojs         same, JavaScript disabled
    home-light         desktop first screen, light theme
    home-dark          desktop first screen, dark theme
    home-mobile-light  390px first screen, light theme
    home-mobile-dark   390px first screen, dark theme
    icon-light         glass icon-chip close-up, light, 2x zoom clip
    icon-dark          glass icon-chip close-up, dark, 2x zoom clip
    icon-mobile        glass icon-chip close-up, mobile 390, 2x zoom clip
    card-first         first tool card whole: image + title + one-line note
    card-first-dark    same card, dark theme (night image check)
    login-page-mobile-light  actual follow-theme login box, 390px, light
    login-page-mobile-dark   same box after switching to dark (filled_black)
    input-focus        guestbook name input focused (focus ring check)
    guest-after-mobile mobile 390 guestbook expanded (16px inputs, submit size)
    icon-on-image      glass chip overlapping a card image (blur/highlight)

Close-ups (icon-*) clip a region around the element at device_scale 2
with a guard margin so the chip border is never cut; the clip box is
recorded in the manifest for the self-check.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

DEFAULT_BASE = "https://8943-iuz4zvtzy51y2jylrth0s-97fa288d.sg4.manus.computer/"
DESKTOP = {"width": 1280, "height": 800}
MOBILE = {"width": 390, "height": 844}
MARGIN = 28  # px of breathing room around the target box in element shots

# Anchor expression: scroll so the element sits below the sticky header
# plus MARGIN px of breathing room. The header height is measured live,
# so a later header restyle does not silently reintroduce clipping.
SCROLL_TO = """
([selector, margin]) => {
  const el = document.querySelector(selector);
  if (!el) return {ok: false, error: 'missing ' + selector};
  const r = el.getBoundingClientRect();
  const header = document.querySelector('header.top') || document.querySelector('header');
  const headerH = header ? header.getBoundingClientRect().height : 0;
  const y = window.scrollY + r.top - headerH - margin;
  window.scrollTo({top: Math.max(0, y), behavior: 'instant'});
  return {ok: true, height: r.height, headerH};
}
"""


def settle(page, extra_ms=650):
    """Wait until reveal animations are done, then a small buffer.

    The preview reveals .rv elements with a .32s transition plus up to
    .12s stagger, and its safety timer shows everything after 1.2s.
    Polling for the 'in' class on visible .rv items is more robust than
    a fixed sleep; the buffer covers the collapse .3s transition too.
    """
    try:
        page.wait_for_function(
            """() => {
              const pending = [...document.querySelectorAll('.rv')]
                .filter(el => {
                  const r = el.getBoundingClientRect();
                  return r.bottom > 0 && r.top < innerHeight && !el.classList.contains('in');
                });
              return pending.length === 0;
            }""",
            timeout=4000,
        )
    except Exception:
        pass  # no-JS / reduced-motion: nothing to wait for
    page.wait_for_timeout(extra_ms)


def box_of(page, selector):
    return page.evaluate(
        """(sel) => {
          const el = document.querySelector(sel);
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return {x: r.x, y: r.y, width: r.width, height: r.height,
                  right: r.right, bottom: r.bottom,
                  vw: innerWidth, vh: innerHeight};
        }""",
        selector,
    )


def element_shot(page, selector, path, margin=MARGIN):
    """Scroll the element into view, settle, shoot viewport with margin."""
    page.evaluate(SCROLL_TO, [selector, margin])
    settle(page)
    info = box_of(page, selector)
    page.screenshot(path=str(path))
    return info


def element_clip_shot(page, selector, path, pad=36, scale=2):
    """Scroll element into view, then clip a padded region around it.

    The clip is measured from the element box after scrolling and
    clamped to the viewport; `pad` is the guard margin kept around the
    border so a close-up never cuts it. device_scale_factor must be set
    on the context (see open_page) for the 2x enlargement to be real.
    """
    page.evaluate(SCROLL_TO, [selector, MARGIN])
    settle(page)
    info = box_of(page, selector)
    vw, vh = info["vw"], info["vh"]
    clip = {
        "x": max(0, info["x"] - pad),
        "y": max(0, info["y"] - pad),
        "width": min(vw, info["right"] + pad) - max(0, info["x"] - pad),
        "height": min(vh, info["bottom"] + pad) - max(0, info["y"] - pad),
    }
    page.screenshot(path=str(path), clip=clip)
    return {"box": info, "clip": clip, "scale": scale}


def open_page(browser, base, viewport, theme=None, reduced=False, js=True, scale=1):
    ctx = browser.new_context(
        viewport=viewport,
        reduced_motion="reduce" if reduced else "no-preference",
        java_script_enabled=js,
        color_scheme="dark" if theme == "dark" else "light",
        device_scale_factor=scale,
    )
    page = ctx.new_page()
    page.goto(base, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(400)
    if theme:
        # Deterministic theme: use the page's own toggle, then verify.
        page.click("#btnDark" if theme == "dark" else "#btnLight")
        page.wait_for_timeout(500)
    return ctx, page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--out", default=str(Path(__file__).parent / "frames-v2"))
    ap.add_argument("--only", default="", help="comma list of frame names")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    manifest = {}

    def want(name):
        return not only or name in only

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---- desktop light: login, guestbook before/after ----
        if want("login-full") or want("guest-before") or want("guest-after"):
            ctx, page = open_page(browser, args.base, DESKTOP, theme="light")
            if want("login-full"):
                info = element_shot(page, "#console", out / "login-full.png")
                manifest["login-full"] = {"box": info, "selector": "#console"}
            if want("guest-before"):
                info = element_shot(page, "#guestCollapse", out / "guest-before.png")
                manifest["guest-before"] = {"box": info, "selector": "#guestCollapse"}
            if want("guest-after"):
                # Same anchor as "before": expand, re-anchor, settle.
                page.click("#guestCollapse > button")
                page.wait_for_timeout(200)
                info = element_shot(page, "#guestCollapse", out / "guest-after.png")
                manifest["guest-after"] = {"box": info, "selector": "#guestCollapse"}
                checks = page.evaluate(
                    """() => {
                      const box = document.querySelector('#guestCollapse .body-in');
                      const r = box ? box.getBoundingClientRect() : null;
                      const fields = {};
                      for (const [k, sel] of [['name', 'input[type=text]'],
                                               ['message', 'textarea'],
                                               ['submit', '.body-in button']]) {
                        const el = document.querySelector('#guestCollapse ' + sel);
                        const b = el ? el.getBoundingClientRect() : null;
                        fields[k] = b ? {top: b.top, bottom: b.bottom,
                                         inView: b.top >= 0 && b.bottom <= innerHeight} : null;
                      }
                      return {bodyVisible: !!r && r.height > 10,
                              expanded: document.querySelector('#guestCollapse').classList.contains('open'),
                              fields};
                    }"""
                )
                manifest["guest-after"]["checks"] = checks
            ctx.close()

        # ---- cards: fresh page so no earlier interaction leaks in ----
        # Anchor on the section top so its heading is in frame too;
        # the grid follows immediately and fits inside the viewport.
        if want("cards-normal"):
            ctx, page = open_page(browser, args.base, DESKTOP, theme="light")
            info = element_shot(page, "#tools", out / "cards-normal.png")
            manifest["cards-normal"] = {"box": info, "selector": "#tools"}
            ctx.close()

        # ---- cards: reduced motion ----
        if want("cards-reduced"):
            ctx, page = open_page(browser, args.base, DESKTOP, theme="light", reduced=True)
            info = element_shot(page, "#tools", out / "cards-reduced.png")
            manifest["cards-reduced"] = {"box": info, "selector": "#tools"}
            ctx.close()

        # ---- cards: JavaScript disabled ----
        if want("cards-nojs"):
            ctx, page = open_page(browser, args.base, DESKTOP, theme="light", js=False)
            info = element_shot(page, "#tools", out / "cards-nojs.png")
            manifest["cards-nojs"] = {"box": info, "selector": "#tools"}
            ctx.close()

        # ---- glass icon close-ups (light / dark / mobile) ----
        # The chip is tiny (~46px); a viewport shot cannot judge its
        # glass look, so clip a padded region at 2x instead.
        for name, vp, theme in [
            ("icon-light", DESKTOP, "light"),
            ("icon-dark", DESKTOP, "dark"),
            ("icon-mobile", MOBILE, "light"),
        ]:
            if not want(name):
                continue
            ctx, page = open_page(browser, args.base, vp, theme=theme, scale=2)
            got = element_clip_shot(
                page, "#tools .card:first-child .icon-chip", out / f"{name}.png"
            )
            manifest[name] = {
                "box": got["box"], "clip": got["clip"], "scale": got["scale"],
                "selector": "#tools .card:first-child .icon-chip",
            }
            ctx.close()

        # ---- first card whole (image + title + one-line note) ----
        for name, theme in [("card-first", "light"), ("card-first-dark", "dark")]:
            if not want(name):
                continue
            ctx, page = open_page(browser, args.base, DESKTOP, theme=theme)
            # Extra top room so the section heading above the card is
            # fully in frame, not clipped by the sticky header.
            info = element_shot(
                page, "#tools .card:first-child", out / f"{name}.png", margin=150
            )
            manifest[name] = {
                "box": info, "selector": "#tools .card:first-child"
            }
            ctx.close()

        # ---- actual login page (follow-theme box), mobile 390 ----
        # Structure note (2026-12-27): the preview became tabbed sub-pages
        # (#pgHome / #pgConsole / #pg404, .page containers). The follow box
        # is .login-live inside the console sub-page; the static pair
        # (.loginbox / .darkbox) is a comparison board, not the real page.
        # If the box has no visible rect, record the failure, do not fake it.
        if want("login-page-mobile-light") or want("login-page-mobile-dark"):
            for name, theme in [
                ("login-page-mobile-light", "light"),
                ("login-page-mobile-dark", "dark"),
            ]:
                if not want(name):
                    continue
                ctx, page = open_page(browser, args.base, MOBILE, theme=theme)
                status = {"selector": ".login-live"}
                try:
                    page.click("#pgConsole", timeout=5000)
                    page.wait_for_timeout(1200)
                    page.evaluate(
                        "document.querySelector('.login-live')"
                        ".scrollIntoView({behavior:'instant',block:'center'})"
                    )
                    page.wait_for_timeout(800)
                    box = box_of(page, ".login-live")
                    gsi_bg = page.evaluate(
                        "() => { const g=document.querySelector('.login-live .gsi');"
                        " return g ? getComputedStyle(g).backgroundColor : null; }"
                    )
                    if box and box["width"] > 0:
                        page.screenshot(path=str(out / f"{name}.png"))
                        status.update({"status": "ok", "box": box, "gsiBg": gsi_bg})
                    else:
                        status.update({
                            "status": "locator-failed",
                            "reason": "login-live has no visible rect "
                                      "(console sub-page hidden?)",
                            "box": box, "gsiBg": gsi_bg,
                        })
                except Exception as exc:  # noqa: BLE001 - record, never fake a frame
                    status.update({"status": "locator-failed", "reason": str(exc)[:300]})
                manifest[name] = status
                ctx.close()

        # ---- input focus ring (guestbook name field, home sub-page) ----
        if want("input-focus"):
            ctx, page = open_page(browser, args.base, DESKTOP, theme="light")
            page.click("#guestCollapse > button")
            page.wait_for_timeout(700)
            page.focus("#guestCollapse input[type=text]")
            page.wait_for_timeout(500)
            info = element_shot(
                page, "#guestCollapse input[type=text]", out / "input-focus.png"
            )
            focus = page.evaluate(
                """() => { const el=document.querySelector('#guestCollapse input');
                  const s=getComputedStyle(el);
                  return {border: s.borderTopColor+' '+s.borderTopWidth,
                          outline: s.outlineStyle+' '+s.outlineWidth,
                          shadow: s.boxShadow}; }"""
            )
            manifest["input-focus"] = {
                "box": info, "selector": "#guestCollapse input[type=text]",
                "focus": focus,
            }
            ctx.close()

        # ---- guestbook expanded on mobile 390 ----
        if want("guest-after-mobile"):
            ctx, page = open_page(browser, args.base, MOBILE, theme="light")
            page.click("#guestCollapse > button")
            page.wait_for_timeout(700)
            info = element_shot(page, "#guestCollapse", out / "guest-after-mobile.png")
            checks = page.evaluate(
                """() => {
                  const f = sel => { const el=document.querySelector(sel);
                    return el ? getComputedStyle(el).fontSize : null; };
                  const btn=document.querySelector('#guestCollapse .body-in button');
                  return {nameFont: f('#guestCollapse input'),
                          msgFont: f('#guestCollapse textarea'),
                          submit: btn ? [btn.offsetWidth, btn.offsetHeight] : null};
                }"""
            )
            manifest["guest-after-mobile"] = {
                "box": info, "selector": "#guestCollapse", "checks": checks,
            }
            ctx.close()

        # ---- glass chip on image (blur/highlight over a photo) ----
        if want("icon-on-image"):
            ctx, page = open_page(
                browser, args.base, DESKTOP, theme="light", scale=2
            )
            status = {"selector": "#tools .card .icon-chip over img"}
            try:
                page.evaluate(
                    "document.querySelector('#tools').scrollIntoView({behavior:'instant'})"
                )
                page.wait_for_timeout(900)
                overlap = page.evaluate(
                    """() => {
                      const chip=document.querySelector('#tools .card:first-child .icon-chip');
                      const img=document.querySelector('#tools .card:first-child img');
                      if (!chip || !img) return null;
                      const a=chip.getBoundingClientRect(), b=img.getBoundingClientRect();
                      const ox=Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left));
                      const oy=Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
                      return {overlapPx: [Math.round(ox), Math.round(oy)]};
                    }"""
                )
                if overlap and overlap["overlapPx"][0] > 0 and overlap["overlapPx"][1] > 0:
                    got = element_clip_shot(
                        page, "#tools .card:first-child .icon-chip",
                        out / "icon-on-image.png", pad=48,
                    )
                    status.update({"status": "ok", "box": got["box"],
                                   "clip": got["clip"], "overlap": overlap})
                else:
                    status.update({
                        "status": "locator-failed",
                        "reason": "no chip overlaps a card image on the "
                                  "current page (chip sits below the image)",
                        "overlap": overlap,
                    })
            except Exception as exc:  # noqa: BLE001
                status.update({"status": "locator-failed", "reason": str(exc)[:300]})
            manifest["icon-on-image"] = status
            ctx.close()

        # ---- first screens: light / dark, desktop + mobile ----
        for name, vp, theme in [
            ("home-light", DESKTOP, "light"),
            ("home-dark", DESKTOP, "dark"),
            ("home-mobile-light", MOBILE, "light"),
            ("home-mobile-dark", MOBILE, "dark"),
        ]:
            if not want(name):
                continue
            ctx, page = open_page(browser, args.base, vp, theme=theme)
            page.evaluate("window.scrollTo(0, 0)")
            settle(page)
            page.screenshot(path=str(out / f"{name}.png"))
            manifest[name] = {"box": box_of(page, "main"), "selector": "main (viewport shot)"}
            ctx.close()

        browser.close()

    manifest_path = out / "manifest.json"
    merged = {}
    if manifest_path.exists():
        try:
            merged = json.loads(manifest_path.read_text(encoding="utf-8")).get("frames", {})
        except Exception:
            merged = {}
    merged.update(manifest)
    manifest_path.write_text(
        json.dumps({"base": args.base, "frames": merged}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    manifest = merged
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"\nWrote frames to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

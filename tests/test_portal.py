# -*- coding: utf-8 -*-
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
import oracle  # noqa: E402

DATA = oracle.load_data(ROOT / "input")


def wait_count(page, count: int):
    page.wait_for_function(
        "(n) => (document.querySelector('#result-count')?.textContent || '').startsWith(`显示 ${n} / 24`)",
        arg=count,
    )


def wait_cards(page, count: int):
    wait_count(page, count)
    page.wait_for_function(
        "(n) => document.querySelectorAll('#story-grid .story-card').length === n",
        arg=count,
    )


def set_data(page, as_of=None, window=None, site=None, species=None):
    if as_of:
        page.locator("#asof-select").select_option(as_of)
    if window:
        page.locator(f"[data-window='{window}']").click()
    if site:
        page.locator("#site-select").select_option(site)
    if species:
        page.locator("#species-select").select_option(species)


def table_cells(page):
    return [row.locator("td").all_inner_texts() for row in page.locator("#data-table tbody tr").all()]


def parse_number(text: str):
    text = text.strip().replace(",", "")
    return None if text == "—" else int(text)


# --- C: delivery and compliance -------------------------------------------------

def test_c1_four_parts_in_one_repo():
    for relative in [
        "brief.md",
        "input/articles.json",
        "input/observations.csv",
        "reference/index.html",
        "rubric.md",
        "README.md",
        "SOURCES.md",
        "LICENSE-CODE",
        "LICENSE-CONTENT",
    ]:
        assert (ROOT / relative).is_file(), relative
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for term in ["brief.md", "input/", "reference/", "rubric.md", "tests/", "evidence/"]:
        assert term in readme


def test_c2_clean_start_package():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert package["scripts"]["start"] == "node server.mjs"
    assert "dependencies" not in package
    assert "devDependencies" not in package
    assert package["engines"]["node"].startswith(">=")


def test_c3_readme_build_instructions():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "npm start" in readme
    assert "npm install" in readme
    assert "http://127.0.0.1:4173/reference/" in readme
    assert "pytest" in readme


def test_c4_synthetic_source_disclosure(page, server):
    text = (ROOT / "brief.md").read_text(encoding="utf-8") + (ROOT / "input" / "README.md").read_text(encoding="utf-8")
    assert "虚构" in text and "非真实观测" in text
    page.goto(server, wait_until="networkidle")
    assert page.locator(".synthetic-badge").inner_text().strip() == "虚构数据 · 非真实观测"
    assert "虚构数据" in page.locator(".site-footer").inner_text()
    assert "AI" in page.locator(".site-footer").inner_text()


def test_c5_license_coverage():
    code = (ROOT / "LICENSE-CODE").read_text(encoding="utf-8")
    content = (ROOT / "LICENSE-CONTENT").read_text(encoding="utf-8")
    sources = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
    assert "MIT License" in code
    assert "Creative Commons Attribution 4.0" in content
    assert "AI" in sources and "训练" in sources and "改写" in sources
    assert "CC BY 4.0" in sources


def test_c6_unique_content_and_roles():
    articles = DATA["articles"]
    assert len({article["id"] for article in articles}) == 24
    assert len({article["title"] for article in articles}) == 24
    assert len({article["body"][0] for article in articles}) == 24
    assert all(len(article["body"]) == 3 for article in articles)
    roles = {article["byline"] for article in articles}
    assert len(roles) == 8
    assert roles == {"要闻编辑", "保护编辑", "观测编辑", "数据编辑", "社区编辑", "科普编辑", "视觉编辑", "值班编辑"}


def test_c7_public_scope_no_internal_files():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "https://github.com/laisy25/clawhunt-8427" in readme
    forbidden = ["submission.json", "pricing_basis", "review_response"]
    for name in forbidden:
        assert not list(ROOT.rglob(name)), name
    local_marker = "C:" + "\\" + "Users" + "\\" + "36315"
    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".json", ".js", ".mjs", ".html", ".css"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            assert local_marker not in text, path


# --- V: visual -----------------------------------------------------------------

def test_v1_no_overflow_1440(page, server):
    page.goto(server, wait_until="networkidle")
    assert page.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 1


def test_v2_no_overflow_768(page, server):
    page.set_viewport_size({"width": 768, "height": 1024})
    page.goto(server, wait_until="networkidle")
    assert page.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 1


def test_v3_no_overflow_390(mobile, server):
    mobile.goto(server, wait_until="networkidle")
    assert mobile.evaluate("document.documentElement.scrollWidth - window.innerWidth") <= 1
    assert mobile.evaluate("document.body.scrollWidth - window.innerWidth") <= 1
    mobile.locator(".heat-details summary").click()
    mobile.wait_for_selector("#heat-table-wrap table")
    table_info = mobile.evaluate(
        """() => {
          const wrap = document.querySelector('#heat-table-wrap');
          const table = wrap.querySelector('table');
          const style = getComputedStyle(wrap);
          return {
            overflowX: style.overflowX,
            clientWidth: wrap.clientWidth,
            scrollWidth: wrap.scrollWidth,
            tableWidth: table.getBoundingClientRect().width,
            pageOverflow: document.documentElement.scrollWidth - window.innerWidth,
            bodyOverflow: document.body.scrollWidth - window.innerWidth
          };
        }"""
    )
    assert table_info["overflowX"] in {"auto", "scroll"}, table_info
    assert table_info["scrollWidth"] > table_info["clientWidth"], table_info
    assert table_info["tableWidth"] > table_info["clientWidth"], table_info
    assert table_info["pageOverflow"] <= 1 and table_info["bodyOverflow"] <= 1, table_info
    scrolled = mobile.evaluate(
        "() => { const wrap = document.querySelector('#heat-table-wrap'); wrap.scrollLeft = wrap.scrollWidth; return wrap.scrollLeft; }"
    )
    assert scrolled > 0


def test_v4_contrast(page, server):
    page.goto(server, wait_until="networkidle")
    results = page.evaluate(
        """() => {
          const parse = (value) => {
            const m = String(value).match(/rgba?\\(([^)]+)\\)/);
            if (!m) return null;
            const p = m[1].split(/[,\\s/]+/).map(Number);
            return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
          };
          const channel = (v) => {
            const s = v / 255;
            return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
          };
          const lum = (c) => 0.2126 * channel(c.r) + 0.7152 * channel(c.g) + 0.0722 * channel(c.b);
          const ratio = (a, b) => {
            const la = lum(a), lb = lum(b);
            return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
          };
          const bgOf = (el) => {
            let node = el;
            while (node) {
              const c = parse(getComputedStyle(node).backgroundColor);
              if (c && c.a > 0.9) return c;
              node = node.parentElement;
            }
            return { r: 255, g: 255, b: 255, a: 1 };
          };
          const selectors = [
            '.lead-dek', '.lead-kicker', '.brand-kicker', '.flash-time', '.snapshot-copy',
            '.data-caption', '.kpi-label', '.kpi-note', '.chart-note', '.chart-legacy',
            '.heat-caption', '.story-dek', '.story-byline', '.footer-copy', '.footer-notes p',
            '.data-intro', '.heat-day-label', '.heat-species-label'
          ];
          return selectors.map((selector) => {
            const el = document.querySelector(selector);
            if (!el) return { selector, missing: true };
            const fg = parse(getComputedStyle(el).color);
            const bg = bgOf(el);
            return { selector, ratio: Number(ratio(fg, bg).toFixed(2)) };
          });
        }"""
    )
    assert all(not item.get("missing") and item["ratio"] >= 4.5 for item in results), results


def test_v5_focus_ring_and_skip_link(page, server):
    page.goto(server, wait_until="networkidle")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement?.className") == "skip-link"
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement?.id") == "main"
    page.locator("#search-input").focus()
    info = page.evaluate(
        "() => { const el = document.querySelector('#search-input'); const s = getComputedStyle(el); return {width: s.outlineWidth, style: s.outlineStyle, visible: el.matches(':focus-visible')}; }"
    )
    assert info["visible"] is True
    assert info["width"] == "3px" and info["style"] == "solid"


def test_v6_hierarchy(page, server, mobile):
    page.goto(server, wait_until="networkidle")
    assert page.locator("h1").count() == 1
    assert page.locator(".lead-title").bounding_box()["height"] > 60
    desktop_size = page.locator(".lead-title").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    assert desktop_size >= 60
    mobile.goto(server, wait_until="networkidle")
    mobile_size = mobile.locator(".lead-title").evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
    assert mobile_size >= 32


def test_v7_palette_tokens(page, server):
    page.goto(server, wait_until="networkidle")
    tokens = page.evaluate(
        "() => { const s = getComputedStyle(document.documentElement); return ['--paper','--ink','--rust','--tide','--sand'].map(name => s.getPropertyValue(name).trim()); }"
    )
    assert tokens == ["#f4eedf", "#143b36", "#b44930", "#2f6f77", "#c39a4d"]
    assert page.locator(".synthetic-badge").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(180, 73, 48)"
    assert page.locator(".data-desk").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(20, 59, 54)"


def test_v8_chart_and_matrix_fit(page, server, mobile):
    for target in (page, mobile):
        target.goto(server, wait_until="networkidle")
        assert target.locator("#chart-svg [data-bar]").count() == 14
        assert target.locator("#heat-grid .heat-cell").count() == 112
        assert target.locator(".chart-card").evaluate("e => e.scrollWidth - e.clientWidth") <= 1
        assert target.locator(".heat-card").evaluate("e => e.scrollWidth - e.clientWidth") <= 1
        boxes = target.locator("#chart-labels span").evaluate_all(
            "els => els.filter(e => e.textContent.trim()).map(e => { const r = e.getBoundingClientRect(); return {x1: r.left, x2: r.right}; })"
        )
        for left, right in zip(boxes, boxes[1:]):
            assert right["x1"] >= left["x2"] - 1, boxes


def test_v9_reduced_motion(browser, server):
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    page.goto(server, wait_until="networkidle")
    duration = page.locator(".story-card").first.evaluate("e => getComputedStyle(e).transitionDuration")
    scroll_behavior = page.evaluate("getComputedStyle(document.documentElement).scrollBehavior")
    assert duration.split(",")[0].strip() in {"0.001ms", "1e-06s", "0s"}
    assert scroll_behavior == "auto"
    context.close()


# --- F: functional -------------------------------------------------------------

def test_f1_dataset_and_controls(page, server):
    page.goto(server, wait_until="networkidle")
    assert page.locator("#story-grid .story-card").count() == 24
    assert page.locator("#section-filters .chip").count() == 6
    assert page.locator("#tag-filters .chip").count() == 9
    assert page.locator("#site-select option").count() == 7
    assert page.locator("#species-select option").count() == 9
    assert page.locator("#asof-select option").count() == 30
    counts = page.locator("#section-filters .chip-count").all_inner_texts()
    assert counts == ["24", "5", "5", "5", "4", "5"]


def test_f2_section_filter(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator('#section-filters [data-section="保护"]').click()
    wait_cards(page, 5)
    assert all("保护" in label for label in page.locator("#story-grid .section-label").all_inner_texts())
    assert page.locator('#section-filters [data-section="保护"]').get_attribute("aria-pressed") == "true"


def test_f3_tag_filter(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator('#tag-filters [data-tag="blackface"]').click()
    wait_cards(page, 2)
    assert all("黑脸琵鹭" in markup for markup in page.locator("#story-grid .card-tags").all_inner_texts())


def test_f4_search_fields_and_empty(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator("#search-input").fill("勺嘴鹬")
    wait_cards(page, 4)
    page.locator("#search-input").fill("潮水退到第二道刻度")
    wait_cards(page, 1)
    assert page.locator('#story-grid .story-card[data-article-id="A01"]').count() == 1
    page.locator("#search-input").fill("互花米草")
    wait_cards(page, 1)
    assert page.locator('#story-grid .story-card[data-article-id="A07"]').count() == 1
    page.locator("#search-input").fill("不存在的关键词")
    wait_cards(page, 0)
    assert page.locator("#empty-state").is_visible()
    page.locator("#empty-reset").click()
    wait_cards(page, 24)


def test_f5_combined_filters_and_reset(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator('#section-filters [data-section="科普"]').click()
    page.locator('#tag-filters [data-tag="spoonbill"]').click()
    page.locator("#search-input").fill("勺子嘴")
    wait_cards(page, 1)
    assert page.locator('#story-grid .story-card[data-article-id="A05"]').count() == 1
    page.locator("#reset-filters").click()
    wait_cards(page, 24)
    assert page.locator("#search-input").input_value() == ""
    assert page.locator('#section-filters [data-section="all"]').get_attribute("aria-pressed") == "true"


def test_f6_sort_newest_oldest(page, server):
    page.goto(server, wait_until="networkidle")
    first_newest = page.locator("#story-grid .story-card").first.get_attribute("data-article-id")
    assert first_newest == "A02"
    page.locator("#sort-select").select_option("oldest")
    wait_cards(page, 24)
    first_oldest = page.locator("#story-grid .story-card").first.get_attribute("data-article-id")
    assert first_oldest == "A24"


def test_f7_saved_persistence(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator("#story-grid .save-button").first.click()
    assert page.locator("#story-grid .save-button").first.get_attribute("aria-pressed") == "true"
    assert page.locator("#saved-count").inner_text() == "1"
    page.reload(wait_until="networkidle")
    assert page.locator("#saved-count").inner_text() == "1"
    page.locator("#saved-filter").click()
    wait_cards(page, 1)
    assert "仅收藏" in page.locator("#result-count").inner_text()
    page.locator("#story-grid .save-button").first.click()
    wait_cards(page, 0)
    assert page.locator("#empty-state").is_visible()
    page.locator("#reset-filters").click()
    wait_cards(page, 24)


def test_f8_article_route_content(page, server):
    page.goto(server + "#/article/A18", wait_until="networkidle")
    page.wait_for_selector(".article-title")
    assert page.locator(".article-title").inner_text() == "一份被潮水改写的样线表"
    assert page.locator(".article-body p").count() == 3
    assert page.locator(".correction").is_visible()
    assert page.locator(".related .story-card").count() == 3
    assert page.locator(".article-tags .chip").count() == 3
    assert "观测编辑" in page.locator(".article-head").inner_text()
    body_text = page.locator(".article-body").inner_text()
    assert "十月五日" in body_text and "两格" in body_text and "缺测" in body_text
    observed = [
        row
        for row in DATA["rows"]
        if row["date"] == "2026-10-05" and row["site"] == "ST04" and row["species"] == "SP01"
    ]
    assert len(observed) == 2 and all(row["count"] is None for row in observed)


def test_f9_invalid_article_route(page, server):
    page.goto(server + "#/article/not-a-real-article", wait_until="networkidle")
    page.wait_for_selector(".not-found")
    assert page.locator(".not-found h1").inner_text() == "没有这篇报道"
    page.locator(".not-found a").click()
    wait_cards(page, 24)


def test_f10_back_restores_filters_and_scroll(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator('#section-filters [data-section="保护"]').click()
    page.locator("#search-input").fill("互花米草")
    wait_cards(page, 1)
    page.locator("#library").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    scroll_before = page.evaluate("window.scrollY")
    page.locator('#story-grid a[href="#/article/A07"]').first.click()
    page.wait_for_selector(".article-title")
    page.go_back()
    page.wait_for_selector("#story-grid .story-card")
    page.wait_for_timeout(500)
    assert page.locator("#search-input").input_value() == "互花米草"
    assert page.locator('#section-filters [data-section="保护"]').get_attribute("aria-pressed") == "true"
    assert abs(page.evaluate("window.scrollY") - scroll_before) <= 5


def test_f11_mobile_navigation(mobile, server):
    mobile.goto(server, wait_until="networkidle")
    assert mobile.locator("#nav-toggle").is_visible()
    assert not mobile.locator("#primary-nav").is_visible()
    mobile.locator("#nav-toggle").click()
    assert mobile.locator("#primary-nav").is_visible()
    assert mobile.locator("#nav-toggle").get_attribute("aria-expanded") == "true"
    mobile.keyboard.press("Escape")
    assert not mobile.locator("#primary-nav").is_visible()
    mobile.locator("#nav-toggle").click()
    mobile.locator('#primary-nav [data-nav-section="观测"]').click()
    assert not mobile.locator("#primary-nav").is_visible()
    wait_cards(mobile, 5)


def test_f12_data_filters(page, server):
    page.goto(server, wait_until="networkidle")
    set_data(page, as_of="2026-10-24", window=7, site="ST04", species="SP01")
    assert page.locator("#kpi-total").inner_text() == "73"
    assert page.locator("#chart-svg [data-bar]").count() == 7
    assert page.locator("#heat-grid .heat-cell").count() == 7
    assert "碱蓬滩" not in page.locator("#data-caption").inner_text()
    assert "潮沟北" in page.locator("#data-caption").inner_text()


def test_f13_table_and_csv(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator("#table-toggle").click()
    assert page.locator("#data-table-wrap").is_visible()
    assert page.locator("#table-toggle").get_attribute("aria-expanded") == "true"
    rows = table_cells(page)
    assert len(rows) == 14
    with page.expect_download() as download_info:
        page.locator("#csv-button").click()
    download = download_info.value
    data = Path(download.path()).read_bytes()
    assert data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8-sig")
    parsed = list(csv.DictReader(io.StringIO(text)))
    assert len(parsed) == 14
    assert parsed[0]["date"] == "2026-10-11"
    assert sum(int(row["total"]) for row in parsed if row["total"]) == 61563


def test_f14_no_external_requests_console_or_http_errors(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator('#story-grid a[href="#/article/A01"]').first.click()
    page.wait_for_selector(".article-title")
    page.goto(server, wait_until="networkidle")
    page.locator("#data-desk").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    external = [
        url
        for url in page._requests
        if not url.startswith(server) and not url.startswith("data:") and not url.startswith("blob:")
    ]
    assert external == []
    assert page._console_errors == []
    assert page._page_errors == []
    assert page._bad_responses == []


# --- Q: quantitative -----------------------------------------------------------

def test_q1_dataset_counts():
    assert len(DATA["rows"]) == 2880
    assert len(DATA["dates"]) == 30
    assert len(DATA["site_ids"]) == 6
    assert len(DATA["species_ids"]) == 8
    assert sum(1 for row in DATA["rows"] if row["count"] is None) == 57
    assert sum(1 for row in DATA["rows"] if row["count"] == 0) == 27
    articles = DATA["articles"]
    assert [sum(1 for article in articles if article["section"] == section) for section in ["要闻", "保护", "观测", "社区", "科普"]] == [5, 5, 5, 4, 5]
    assert sum(1 for article in articles if article.get("correction")) == 1


def test_q2_max_of_am_pm_not_sum(page, server):
    rows = [
        row
        for row in DATA["rows"]
        if row["date"] == "2026-10-24" and row["site"] == "ST02" and row["species"] == "SP01"
    ]
    assert sorted(row["count"] for row in rows) == [7, 14]
    page.goto(server, wait_until="networkidle")
    set_data(page, as_of="2026-10-24", window=7, site="ST02", species="SP01")
    page.locator("#table-toggle").click()
    last = table_cells(page)[-1]
    assert last[1] == "14"
    assert last[2] == "1/1"


def test_q3_daily_all_species_total(page, server):
    assert oracle.daily(DATA, "2026-10-24")["total"] == 4624
    assert oracle.daily(DATA, "2026-10-24", "all", "SP02")["total"] == 66
    page.goto(server, wait_until="networkidle")
    assert page.locator("#kpi-total").inner_text() == "61,563"


def test_q4_default_window_total(page, server):
    stats = oracle.window_stats(DATA, "2026-10-24", 14)
    assert stats["total"] == 61563
    assert stats["validDays"] == 14
    page.goto(server, wait_until="networkidle")
    assert page.locator("#kpi-total").inner_text() == "61,563"
    assert page.locator("#kpi-valid").inner_text() == "14/14"


def test_q5_peak_and_tie_earliest(page, server):
    stats = oracle.window_stats(DATA, "2026-10-24", 14)
    assert stats["peak"] == {"date": "2026-10-21", "total": 5388}
    page.goto(server, wait_until="networkidle")
    assert page.locator("#kpi-peak").inner_text() == "10/21"
    assert "5,388" in page.locator("#kpi-peak-card .kpi-note").inner_text()

    fixture = {
        "dates": ["2026-01-01", "2026-01-02"],
        "site_ids": ["S"],
        "species_ids": ["P"],
        "cells": {
            ("2026-01-01", "S", "P"): 5,
            ("2026-01-02", "S", "P"): 5,
        },
    }
    tie = oracle.window_stats(fixture, "2026-01-02", 7)
    assert tie["peak"] == {"date": "2026-01-01", "total": 5}


def test_q6_previous_window_and_insufficient_window(page, server):
    stats = oracle.window_stats(DATA, "2026-10-24", 14)
    assert stats["previousTotal"] == 24878
    assert round(stats["delta"] * 100, 1) == 147.5
    page.goto(server, wait_until="networkidle")
    assert page.locator("#kpi-delta").inner_text() == "+147.5%"
    assert "24,878" in page.locator("#kpi-delta-note").inner_text()
    page.locator("[data-window='30']").click()
    assert page.locator("#kpi-delta").inner_text() == "—"


def test_q7_zero_is_not_missing(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator("#table-toggle").click()
    set_data(page, as_of="2026-10-03", window=7, site="all", species="SP01")
    assert table_cells(page)[-1] == ["2026年10月3日", "0", "6/6", "完整"]
    set_data(page, as_of="2026-10-05", window=7, site="all", species="SP01")
    assert table_cells(page)[-1] == ["2026年10月5日", "—", "0/6", "缺测"]


def test_q8_partial_coverage(page, server):
    page.goto(server, wait_until="networkidle")
    page.locator("#table-toggle").click()
    set_data(page, as_of="2026-10-01", window=14, site="all", species="SP04")
    rows = table_cells(page)
    target = next(row for row in rows if row[0] == "2026年10月1日")
    assert target == ["2026年10月1日", "39", "5/6", "部分"]


def test_q9_window_clipped_and_previous_unavailable(page, server):
    stats = oracle.window_stats(DATA, "2026-09-27", 7)
    assert len(stats["rows"]) == 3
    assert stats["total"] == 4700
    assert stats["previousTotal"] is None
    page.goto(server, wait_until="networkidle")
    set_data(page, as_of="2026-09-27", window=7, site="all", species="all")
    assert page.locator("#kpi-total").inner_text() == "4,700"
    assert page.locator("#kpi-valid").inner_text() == "3/3"
    assert page.locator("#kpi-delta").inner_text() == "—"


def test_q10_twenty_filter_combinations(page, server):
    combos = [
        (14, "2026-10-24", "all", "all"),
        (7, "2026-10-24", "all", "all"),
        (30, "2026-10-24", "all", "all"),
        (14, "2026-10-24", "ST04", "SP01"),
        (7, "2026-10-24", "ST04", "SP01"),
        (14, "2026-10-24", "ST05", "SP04"),
        (7, "2026-10-24", "ST02", "SP06"),
        (14, "2026-10-24", "all", "SP08"),
        (30, "2026-10-24", "all", "SP02"),
        (7, "2026-10-08", "all", "all"),
        (14, "2026-10-01", "all", "SP04"),
        (7, "2026-10-03", "all", "SP01"),
        (7, "2026-10-05", "all", "SP01"),
        (14, "2026-10-15", "ST01", "SP03"),
        (7, "2026-09-27", "all", "all"),
        (30, "2026-10-10", "ST06", "all"),
        (14, "2026-10-20", "ST03", "SP07"),
        (7, "2026-10-20", "ST05", "SP02"),
        (30, "2026-10-07", "all", "SP05"),
        (14, "2026-09-30", "ST02", "SP06"),
    ]
    page.goto(server, wait_until="networkidle")
    for window, as_of, site, species in combos:
        set_data(page, as_of=as_of, window=window, site=site, species=species)
        stats = oracle.window_stats(DATA, as_of, window, site, species)
        assert parse_number(page.locator("#kpi-total").inner_text()) == stats["total"], (window, as_of, site, species)
        expected_peak = stats["peak"]["date"][5:7].lstrip("0") + "/" + stats["peak"]["date"][8:10].lstrip("0") if stats["peak"] else "—"
        assert page.locator("#kpi-peak").inner_text() == expected_peak, (window, as_of, site, species)


# Supporting check outside the 40-item rubric: the embedded reference also runs
# from a local file without any server or network.
def test_reference_runs_from_file_url(browser):
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((ROOT / "reference" / "index.html").resolve().as_uri(), wait_until="load")
    assert page.locator("#story-grid .story-card").count() == 24
    assert page.locator("#kpi-total").inner_text() == "61,563"
    assert errors == []
    context.close()

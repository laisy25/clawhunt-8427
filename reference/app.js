/* TIDELINE — reference interaction layer.
   No framework, no fetch, no external requests.  All data is embedded in data.js. */
(() => {
  "use strict";

  const DATA = window.TIDELINE;
  if (!DATA) {
    return;
  }

  const { meta, sections, tags, species, sites, articles, observations } = DATA;
  const articleById = new Map(articles.map((item) => [item.id, item]));
  const siteById = new Map(sites.map((item) => [item.id, item]));
  const speciesById = new Map(species.map((item) => [item.id, item]));
  const tagById = new Map(tags.map((item) => [item.id, item]));
  const siteIds = sites.map((item) => item.id);
  const speciesIds = species.map((item) => item.id);
  const dateKeys = [...new Set(observations.map((row) => row[0]))].sort();
  const latestDate = dateKeys[dateKeys.length - 1];
  const storageKey = "tideline:saved:v1";
  const returnKey = "tideline:return:v1";

  const state = {
    view: "home",
    filters: {
      section: "all",
      tag: "all",
      query: "",
      sort: "newest",
      savedOnly: false,
    },
    data: {
      asOf: latestDate,
      window: 14,
      site: "all",
      species: "all",
    },
  };

  const dom = {
    homeView: document.getElementById("home-view"),
    articleView: document.getElementById("article-view"),
    storyGrid: document.getElementById("story-grid"),
    emptyState: document.getElementById("empty-state"),
    resultCount: document.getElementById("result-count"),
    searchInput: document.getElementById("search-input"),
    sortSelect: document.getElementById("sort-select"),
    sectionFilters: document.getElementById("section-filters"),
    tagFilters: document.getElementById("tag-filters"),
    savedFilter: document.getElementById("saved-filter"),
    savedFilterCount: document.getElementById("saved-filter-count"),
    savedCount: document.getElementById("saved-count"),
    resetFilters: document.getElementById("reset-filters"),
    emptyReset: document.getElementById("empty-reset"),
    nav: document.getElementById("primary-nav"),
    navToggle: document.getElementById("nav-toggle"),
    leadStory: document.getElementById("lead-story"),
    flashList: document.getElementById("flash-list"),
    snapshot: document.getElementById("snapshot"),
    asOfSelect: document.getElementById("asof-select"),
    siteSelect: document.getElementById("site-select"),
    speciesSelect: document.getElementById("species-select"),
    tableToggle: document.getElementById("table-toggle"),
    csvButton: document.getElementById("csv-button"),
    dataCaption: document.getElementById("data-caption"),
    kpiTotal: document.getElementById("kpi-total"),
    kpiPeak: document.getElementById("kpi-peak"),
    kpiDelta: document.getElementById("kpi-delta"),
    kpiValid: document.getElementById("kpi-valid"),
    kpiDeltaNote: document.getElementById("kpi-delta-note"),
    chartSvg: document.getElementById("chart-svg"),
    chartLabels: document.getElementById("chart-labels"),
    chartEmpty: document.getElementById("chart-empty"),
    chartNote: document.getElementById("chart-note"),
    chartLegacy: document.getElementById("chart-legacy"),
    heatGrid: document.getElementById("heat-grid"),
    heatCaption: document.getElementById("heat-caption"),
    heatTableWrap: document.getElementById("heat-table-wrap"),
    dataTableWrap: document.getElementById("data-table-wrap"),
    dataTable: document.getElementById("data-table"),
    dataTableNote: document.getElementById("data-table-note"),
    toast: document.getElementById("toast"),
  };

  let saved = loadSaved();
  let suppressRestore = false;
  let pendingHomeScroll = null;
  let toastTimer = null;

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (char) => {
      switch (char) {
        case "&":
          return "&amp;";
        case "<":
          return "&lt;";
        case ">":
          return "&gt;";
        case '"':
          return "&quot;";
        default:
          return "&#39;";
      }
    });
  }

  function loadSaved() {
    try {
      const raw = window.localStorage.getItem(storageKey);
      if (!raw) {
        return new Set();
      }
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        return new Set();
      }
      return new Set(parsed.filter((id) => typeof id === "string" && articleById.has(id)));
    } catch (error) {
      return new Set();
    }
  }

  function persistSaved() {
    try {
      window.localStorage.setItem(storageKey, JSON.stringify([...saved]));
      return true;
    } catch (error) {
      return false;
    }
  }

  function showToast(message) {
    if (!dom.toast) {
      return;
    }
    dom.toast.textContent = message;
    dom.toast.hidden = false;
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      dom.toast.hidden = true;
    }, 2800);
  }

  function fullDate(iso) {
    const [year, month, day] = iso.slice(0, 10).split("-");
    return `${year}年${Number(month)}月${Number(day)}日`;
  }

  function shortDate(iso) {
    const [, month, day] = iso.slice(0, 10).split("-");
    return `${Number(month)}月${Number(day)}日`;
  }

  function compactDate(iso) {
    const [, month, day] = iso.slice(0, 10).split("-");
    return `${Number(month)}/${Number(day)}`;
  }

  function isoTime(iso) {
    return iso.slice(11, 16);
  }

  function formatNumber(value) {
    return Number(value).toLocaleString("en-US");
  }

  function signedPercent(value) {
    if (value === null || value === undefined || !Number.isFinite(value)) {
      return "—";
    }
    const percent = value * 100;
    return `${percent >= 0 ? "+" : "-"}${Math.abs(percent).toFixed(1)}%`;
  }

  function statusLabel(status) {
    if (status === "complete") {
      return "完整";
    }
    if (status === "partial") {
      return "部分";
    }
    return "缺测";
  }

  function tagNames(article) {
    return article.tags.map((id) => tagById.get(id)?.name || id);
  }

  function scrollToInstant(top) {
    const root = document.documentElement;
    const previous = root.style.scrollBehavior;
    root.style.scrollBehavior = "auto";
    window.scrollTo(0, top);
    root.style.scrollBehavior = previous;
  }

  function coverAlt(article) {
    const match = article.cover.match(/sp(\d+)\.svg/i);
    if (match) {
      const item = speciesById.get(`SP${match[1].padStart(2, "0")}`);
      if (item) {
        return `${item.name}剪影插画`;
      }
    }
    if (article.cover.includes("reeds")) {
      return "东汀湿地芦苇与潮沟的原创插画";
    }
    if (article.cover.includes("flock")) {
      return "迁徙鸟群的原创插画";
    }
    return "东汀湿地潮汐等高线的原创插画";
  }

  function sortArticles(list, direction = "newest") {
    return [...list].sort((a, b) => {
      const dateOrder = b.publishedAt.localeCompare(a.publishedAt);
      const tieOrder = b.id.localeCompare(a.id);
      if (dateOrder !== 0) {
        return direction === "newest" ? dateOrder : -dateOrder;
      }
      return direction === "newest" ? tieOrder : -tieOrder;
    });
  }

  function saveButton(article) {
    const active = saved.has(article.id);
    return `<button class="save-button" type="button" data-save data-article-id="${escapeHtml(article.id)}" aria-pressed="${active}" aria-label="收藏《${escapeHtml(article.title)}》">${active ? "已收藏" : "收藏"}</button>`;
  }

  function storyCard(article, options = {}) {
    const href = `#/article/${encodeURIComponent(article.id)}`;
    const tagsMarkup = article.tags
      .map((id) => tagById.get(id))
      .filter(Boolean)
      .map((tag) => `<span class="chip tag-chip">${escapeHtml(tag.name)}</span>`)
      .join("");
    return `<article class="story-card" data-article-id="${escapeHtml(article.id)}">
      <a class="story-cover" href="${href}" tabindex="-1" aria-hidden="true"><img src="${escapeHtml(article.cover)}" alt=""></a>
      <div class="story-meta"><span class="section-label">${escapeHtml(article.section)}</span><time datetime="${escapeHtml(article.publishedAt)}">${shortDate(article.publishedAt)}</time></div>
      <h3 class="story-title"><a href="${href}">${escapeHtml(article.title)}</a></h3>
      <p class="story-dek">${escapeHtml(article.dek)}</p>
      <div class="card-tags">${tagsMarkup}</div>
      <div class="story-footer"><span class="story-byline">${escapeHtml(article.byline)}</span>${options.related ? "" : saveButton(article)}</div>
    </article>`;
  }

  function renderLead() {
    const lead = articles.find((article) => article.lead) || sortArticles(articles, "newest")[0];
    const href = `#/article/${encodeURIComponent(lead.id)}`;
    dom.leadStory.innerHTML = `
      <a class="lead-cover" href="${href}" tabindex="-1" aria-hidden="true"><img src="${escapeHtml(lead.cover)}" alt=""></a>
      <div class="lead-kicker"><span class="section-label">${escapeHtml(lead.section)}</span><span>${escapeHtml(lead.byline)}</span><span class="meta-dot" aria-hidden="true"></span><time datetime="${escapeHtml(lead.publishedAt)}">${fullDate(lead.publishedAt)} ${isoTime(lead.publishedAt)}</time></div>
      <h1 class="lead-title" id="lead-title"><a href="${href}">${escapeHtml(lead.title)}</a></h1>
      <p class="lead-dek">${escapeHtml(lead.dek)}</p>
      <div class="meta-line"><span>${lead.readingMinutes} 分钟阅读</span><span class="meta-dot" aria-hidden="true"></span><span>${lead.body.length} 段</span></div>
      <a class="read-link" href="${href}">读全文</a>`;
  }

  function renderFlash() {
    const lead = articles.find((article) => article.lead);
    const latest = sortArticles(articles, "newest")
      .filter((article) => article.id !== lead?.id)
      .slice(0, 4);
    dom.flashList.innerHTML = latest
      .map(
        (article) => `<article class="flash-item">
          <div class="flash-time">${shortDate(article.publishedAt)}<br>${isoTime(article.publishedAt)}</div>
          <div class="flash-copy"><h3 class="flash-title"><a href="#/article/${escapeHtml(article.id)}">${escapeHtml(article.title)}</a></h3><span class="flash-section">${escapeHtml(article.section)}</span></div>
        </article>`,
      )
      .join("");
  }

  function renderSnapshot() {
    const stats = summarizeWindow({
      asOf: latestDate,
      window: 14,
      site: "all",
      species: "all",
    });
    const peakText = stats.peak
      ? `峰值 ${shortDate(stats.peak.date)} · ${formatNumber(stats.peak.total)} 鸟次`
      : "窗口内暂无有效记录";
    dom.snapshot.innerHTML = `<p class="snapshot-label">近14日 · 全站</p>
      <p class="snapshot-value">${stats.total === null ? "—" : formatNumber(stats.total)}</p>
      <p class="snapshot-copy">记录鸟次<br>${peakText} · 有效日 ${stats.validDays}/${stats.rows.length}</p>
      <p class="snapshot-copy"><a href="#data-desk">查看迁徙数据台</a></p>`;
  }

  function renderStaticControls() {
    dom.sectionFilters.innerHTML = [
      `<button class="chip" type="button" data-section="all">全部 <span class="chip-count">${articles.length}</span></button>`,
      ...sections.map((section) => {
        const count = articles.filter((article) => article.section === section).length;
        return `<button class="chip" type="button" data-section="${escapeHtml(section)}">${escapeHtml(section)} <span class="chip-count">${count}</span></button>`;
      }),
    ].join("");

    dom.tagFilters.innerHTML = [
      `<button class="chip tag-chip" type="button" data-tag="all">全部标签</button>`,
      ...tags.map((tag) => {
        const count = articles.filter((article) => article.tags.includes(tag.id)).length;
        return `<button class="chip tag-chip" type="button" data-tag="${escapeHtml(tag.id)}">#${escapeHtml(tag.name)} <span class="chip-count">${count}</span></button>`;
      }),
    ].join("");

    dom.siteSelect.innerHTML = [
      `<option value="all">全部站点</option>`,
      ...sites.map((site) => `<option value="${escapeHtml(site.id)}">${escapeHtml(site.name)}</option>`),
    ].join("");

    dom.speciesSelect.innerHTML = [
      `<option value="all">全部物种</option>`,
      ...species.map((item) => `<option value="${escapeHtml(item.id)}">${escapeHtml(item.name)}</option>`),
    ].join("");

    dom.asOfSelect.innerHTML = [...dateKeys]
      .reverse()
      .map((day) => `<option value="${escapeHtml(day)}">${fullDate(day)}</option>`)
      .join("");

    renderLead();
    renderFlash();
    renderSnapshot();
    syncDataControls();
  }

  function syncDataControls() {
    dom.asOfSelect.value = state.data.asOf;
    dom.siteSelect.value = state.data.site;
    dom.speciesSelect.value = state.data.species;
    document.querySelectorAll(".window-button").forEach((button) => {
      button.setAttribute("aria-pressed", String(Number(button.dataset.window) === state.data.window));
    });
  }

  function selectedSiteIds() {
    return state.data.site === "all" ? siteIds : [state.data.site];
  }

  function selectedSpeciesIds() {
    return state.data.species === "all" ? speciesIds : [state.data.species];
  }

  function currentDateList() {
    const index = dateKeys.indexOf(state.data.asOf);
    if (index < 0) {
      return [];
    }
    const start = Math.max(0, index - state.data.window + 1);
    return dateKeys.slice(start, index + 1);
  }

  function previousDateList() {
    const index = dateKeys.indexOf(state.data.asOf);
    const start = index - (2 * state.data.window) + 1;
    if (start < 0) {
      return null;
    }
    return dateKeys.slice(start, index - state.data.window + 1);
  }

  function maxCell(day, siteId, speciesId) {
    return maxima.get(`${day}|${siteId}|${speciesId}`);
  }

  function dailyFor(day, siteList, speciesList) {
    const validSites = new Set();
    let total = 0;
    for (const siteId of siteList) {
      for (const speciesId of speciesList) {
        const value = maxCell(day, siteId, speciesId);
        if (value !== null && value !== undefined) {
          validSites.add(siteId);
          total += value;
        }
      }
    }
    if (validSites.size === 0) {
      return { date: day, total: null, valid_sites: 0, status: "missing" };
    }
    return {
      date: day,
      total,
      valid_sites: validSites.size,
      status: validSites.size === siteList.length ? "complete" : "partial",
    };
  }

  function summarizeWindow(filters) {
    const siteList = filters.site === "all" ? siteIds : [filters.site];
    const speciesList = filters.species === "all" ? speciesIds : [filters.species];
    const index = dateKeys.indexOf(filters.asOf);
    const currentStart = Math.max(0, index - filters.window + 1);
    const current = dateKeys.slice(currentStart, index + 1);
    const rows = current.map((day) => dailyFor(day, siteList, speciesList));
    const validRows = rows.filter((row) => row.total !== null);
    const total = validRows.length ? validRows.reduce((sum, row) => sum + row.total, 0) : null;

    let peak = null;
    for (const row of validRows) {
      if (peak === null || row.total > peak.total) {
        peak = { date: row.date, total: row.total };
      }
    }

    const previousStart = index - (2 * filters.window) + 1;
    let previousDates = null;
    let previousTotal = null;
    if (previousStart >= 0) {
      previousDates = dateKeys.slice(previousStart, index - filters.window + 1);
      const previousRows = previousDates.map((day) => dailyFor(day, siteList, speciesList));
      const previousValid = previousRows.filter((row) => row.total !== null);
      if (previousValid.length) {
        previousTotal = previousValid.reduce((sum, row) => sum + row.total, 0);
      }
    }

    const delta =
      total !== null && previousTotal !== null && previousTotal !== 0
        ? (total - previousTotal) / previousTotal
        : null;

    return {
      asOf: filters.asOf,
      window: filters.window,
      site: filters.site,
      species: filters.species,
      siteList,
      speciesList,
      rows,
      total,
      validDays: validRows.length,
      peak,
      previousDates,
      previousTotal,
      delta,
    };
  }

  function scopeLabel(siteId, speciesId) {
    const siteName = siteId === "all" ? "全部站点" : siteById.get(siteId)?.name || siteId;
    const speciesName = speciesId === "all" ? "全部物种" : speciesById.get(speciesId)?.name || speciesId;
    return `${siteName} · ${speciesName}`;
  }

  function renderDataDesk() {
    const stats = summarizeWindow(state.data);
    const siteName = state.data.site === "all" ? "全部站点" : siteById.get(state.data.site)?.name || state.data.site;
    const speciesName = state.data.species === "all" ? "全部物种" : speciesById.get(state.data.species)?.name || state.data.species;

    dom.dataCaption.textContent = `${siteName} · ${speciesName} · 近${state.data.window}日 · 截至 ${fullDate(state.data.asOf)}`;

    dom.kpiTotal.textContent = stats.total === null ? "—" : formatNumber(stats.total);
    dom.kpiPeak.textContent = stats.peak ? compactDate(stats.peak.date) : "—";
    dom.kpiDelta.textContent = signedPercent(stats.delta);
    dom.kpiValid.textContent = `${stats.validDays}/${stats.rows.length}`;

    const peakCardNote = document.querySelector("#kpi-peak-card .kpi-note");
    if (peakCardNote) {
      peakCardNote.textContent = stats.peak
        ? `峰值 ${formatNumber(stats.peak.total)} 鸟次 · 并列取最早`
        : "窗口内暂无有效记录";
    }
    dom.kpiDeltaNote.textContent =
      stats.previousTotal === null
        ? "无完整前窗"
        : stats.previousTotal === 0
          ? "前窗为 0，无法比较"
          : `前窗 ${formatNumber(stats.previousTotal)} 鸟次`;

    renderChart(stats);
    renderHeat(stats);
    renderDataTable(stats);
  }

  function renderChart(stats) {
    const rows = stats.rows;
    const n = rows.length;
    const peakDate = stats.peak?.date || null;
    const validCount = stats.validDays;
    const max = Math.max(...rows.map((row) => row.total ?? 0), 1);
    const top = 16;
    const baseline = 234;
    const plotHeight = baseline - top;
    const barWidth = 1000 / n;
    const gap = Math.min(9, barWidth * 0.23);

    const grid = [0.25, 0.5, 0.75]
      .map((ratio) => {
        const y = baseline - plotHeight * ratio;
        return `<line x1="0" x2="1000" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="rgba(244,238,223,0.16)" stroke-width="1" stroke-dasharray="3 5" vector-effect="non-scaling-stroke"></line>`;
      })
      .join("");

    const bars = rows
      .map((row, index) => {
        const x = index * barWidth + gap / 2;
        const width = Math.max(1, barWidth - gap);
        let height = 0;
        let y = baseline;
        let classes = "bar";
        if (row.total === null) {
          classes += " is-missing";
        } else {
          if (row.total === 0) {
            classes += " is-zero";
            height = 2;
            y = baseline - 2;
          } else {
            height = Math.max(2, (row.total / max) * plotHeight);
            y = baseline - height;
          }
          if (row.date === peakDate) {
            classes += " is-peak";
          }
        }
        const label =
          row.total === null
            ? `${fullDate(row.date)}：缺测`
            : `${fullDate(row.date)}：${formatNumber(row.total)} 记录鸟次`;
        return `<g role="img" aria-label="${escapeHtml(label)}" data-bar data-date="${escapeHtml(row.date)}" data-value="${row.total === null ? "" : row.total}">
          <rect class="${classes}" x="${x.toFixed(2)}" y="${y.toFixed(2)}" width="${width.toFixed(2)}" height="${height.toFixed(2)}"></rect>
          <title>${escapeHtml(label)}</title>
        </g>`;
      })
      .join("");

    dom.chartSvg.innerHTML = `${grid}<line x1="0" x2="1000" y1="${baseline}" y2="${baseline}" stroke="rgba(244,238,223,0.45)" stroke-width="1" vector-effect="non-scaling-stroke"></line>${bars}`;
    dom.chartSvg.setAttribute(
      "aria-label",
      validCount
        ? `逐日记录鸟次柱状图，${shortDate(rows[0].date)}至${shortDate(rows[rows.length - 1].date)}，共 ${validCount} 个有效日，峰值 ${formatNumber(stats.peak.total)} 鸟次。`
        : "逐日记录鸟次柱状图，窗口内没有有效记录。",
    );

    const step = n <= 7 ? 1 : Math.ceil(n / 5);
    const labelIndices = [];
    for (let index = 0; index < n; index += step) {
      labelIndices.push(index);
    }
    if (labelIndices[labelIndices.length - 1] !== n - 1 && n - 1 - labelIndices[labelIndices.length - 1] >= Math.ceil(step / 2)) {
      labelIndices.push(n - 1);
    }
    const labels = rows
      .map((row, index) => {
        if (!labelIndices.includes(index)) {
          return "";
        }
        const left = ((index + 0.5) / n) * 100;
        return `<span class="${row.date === peakDate ? "is-peak" : ""}" style="left:${left.toFixed(2)}%">${compactDate(row.date)}</span>`;
      })
      .join("");
    dom.chartLabels.innerHTML = labels;
    dom.chartEmpty.hidden = validCount !== 0;
    dom.chartNote.textContent = stats.peak
      ? `峰值 ${compactDate(stats.peak.date)} · ${formatNumber(stats.peak.total)} 鸟次`
      : "无有效记录";
    dom.chartLegacy.textContent =
      "同站点、同物种、同日取早晚最大值，再跨站点与物种求和；空白为缺测，0 为记录为零。";
  }

  function renderHeat(stats) {
    const dates = stats.rows.map((row) => row.date);
    const siteList = stats.siteList;
    const speciesList = stats.speciesList;
    const rows = speciesList.map((speciesId) => ({
      speciesId,
      values: dates.map((day) => {
        let total = 0;
        let valid = false;
        for (const siteId of siteList) {
          const value = maxCell(day, siteId, speciesId);
          if (value !== null && value !== undefined) {
            total += value;
            valid = true;
          }
        }
        return valid ? total : null;
      }),
    }));

    const allValues = rows.flatMap((row) => row.values).filter((value) => value !== null);
    const max = allValues.length ? Math.max(...allValues) : 0;
    const step = dates.length <= 7 ? 1 : Math.ceil(dates.length / 6);

    const header = [
      `<span class="heat-species-label">物种 / 日</span>`,
      ...dates.map((day, index) => {
        const show = index % step === 0 || index === dates.length - 1;
        return `<span class="heat-day-label">${show ? Number(day.slice(8, 10)) : ""}</span>`;
      }),
    ].join("");

    const body = rows
      .map((row) => {
        const speciesName = speciesById.get(row.speciesId)?.name || row.speciesId;
        return [
          `<span class="heat-species-label">${escapeHtml(speciesName)}</span>`,
          ...row.values.map((value, index) => {
            const day = dates[index];
            if (value === null) {
              return `<span class="heat-cell is-missing" role="img" aria-label="${escapeHtml(`${speciesName}，${fullDate(day)}：缺测`)}" data-date="${escapeHtml(day)}" data-species="${escapeHtml(row.speciesId)}" data-value=""></span>`;
            }
            let level = 4;
            if (value === 0) {
              level = 0;
            } else if (max > 0) {
              const ratio = value / max;
              if (ratio <= 0.25) {
                level = 1;
              } else if (ratio <= 0.5) {
                level = 2;
              } else if (ratio <= 0.75) {
                level = 3;
              }
            }
            const label = `${speciesName}，${fullDate(day)}：${formatNumber(value)} 鸟次`;
            return `<span class="heat-cell level-${level}" role="img" aria-label="${escapeHtml(label)}" data-date="${escapeHtml(day)}" data-species="${escapeHtml(row.speciesId)}" data-value="${value}"></span>`;
          }),
        ].join("");
      })
      .join("");

    dom.heatGrid.style.setProperty("--day-count", String(dates.length));
    dom.heatGrid.innerHTML = `${header}${body}`;
    dom.heatCaption.textContent = `${scopeLabel(state.data.site, state.data.species)} · ${fullDate(dates[0])} 至 ${fullDate(dates[dates.length - 1])}；缺测以斜线表示，0 为空心格。`;

    const tableHeader = `<tr><th scope="col">日期</th>${rows
      .map((row) => `<th scope="col">${escapeHtml(speciesById.get(row.speciesId)?.name || row.speciesId)}</th>`)
      .join("")}</tr>`;
    const tableRows = dates
      .map((day, index) => {
        const cells = rows
          .map((row) => {
            const value = row.values[index];
            return `<td>${value === null ? "缺测" : formatNumber(value)}</td>`;
          })
          .join("");
        return `<tr><th scope="row">${compactDate(day)}</th>${cells}</tr>`;
      })
      .join("");
    dom.heatTableWrap.innerHTML = `<table class="heat-details-table" aria-label="物种与日期的记录鸟次矩阵"><thead>${tableHeader}</thead><tbody>${tableRows}</tbody></table>`;
  }

  function renderDataTable(stats) {
    const siteList = stats.siteList;
    const rows = stats.rows;
    dom.dataTableNote.textContent = `${scopeLabel(state.data.site, state.data.species)} · 近${stats.window}日 · 截至 ${fullDate(stats.asOf)}`;
    const markup = `<table aria-label="窗口逐日数据表">
      <thead><tr><th scope="col">日期</th><th scope="col">记录鸟次</th><th scope="col">有效站点</th><th scope="col">状态</th></tr></thead>
      <tbody>${rows
        .map(
          (row) => `<tr class="${row.total === null ? "is-missing" : ""}"><td>${fullDate(row.date)}</td><td>${row.total === null ? "—" : formatNumber(row.total)}</td><td>${row.valid_sites}/${siteList.length}</td><td>${statusLabel(row.status)}</td></tr>`,
        )
        .join("")}</tbody>
    </table>`;
    dom.dataTable.innerHTML = markup;
  }

  function buildCsvCell(value) {
    const text = String(value);
    if (/[",\r\n]/.test(text)) {
      return `"${text.replace(/"/g, '""')}"`;
    }
    return text;
  }

  function downloadCsv() {
    const stats = summarizeWindow(state.data);
    const siteName = state.data.site === "all" ? "全部站点" : siteById.get(state.data.site)?.name || state.data.site;
    const speciesName = state.data.species === "all" ? "全部物种" : speciesById.get(state.data.species)?.name || state.data.species;
    const lines = [["date", "site", "species", "total", "valid_sites", "status"]];
    for (const row of stats.rows) {
      lines.push([
        row.date,
        siteName,
        speciesName,
        row.total === null ? "" : row.total,
        row.valid_sites,
        statusLabel(row.status),
      ]);
    }
    const csv = `\ufeff${lines.map((line) => line.map(buildCsvCell).join(",")).join("\r\n")}\r\n`;
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `tideline-${state.data.asOf}-${state.data.window}d-${state.data.site}-${state.data.species}.csv`;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function articleForHash() {
    const match = window.location.hash.match(/^#\/article\/([^/?#]+)/);
    return match ? decodeURIComponent(match[1]) : null;
  }

  function relatedArticles(article) {
    return articles
      .filter((candidate) => candidate.id !== article.id)
      .map((candidate) => {
        const overlap = candidate.tags.filter((tag) => article.tags.includes(tag)).length;
        const sectionScore = candidate.section === article.section ? 3 : 0;
        return { candidate, score: sectionScore + overlap * 2 };
      })
      .sort((a, b) => {
        if (b.score !== a.score) {
          return b.score - a.score;
        }
        return b.candidate.publishedAt.localeCompare(a.candidate.publishedAt);
      })
      .slice(0, 3)
      .map((item) => item.candidate);
  }

  function renderArticle(id) {
    const article = articleById.get(id);
    state.view = "article";
    dom.homeView.hidden = true;
    dom.articleView.hidden = false;
    if (!article) {
      dom.articleView.innerHTML = `<div class="not-found"><p class="eyebrow">404 / NOT FOUND</p><h1>没有这篇报道</h1><p>报道编号“${escapeHtml(id)}”不在本题包中。</p><a class="filter-button" href="#/">返回报道库</a></div>`;
      document.title = "没有这篇报道 · 潮线 TIDELINE";
      renderNav();
      return;
    }

    const tagMarkup = article.tags
      .map((tagId) => `<button class="chip tag-chip" type="button" data-article-tag="${escapeHtml(tagId)}">#${escapeHtml(tagById.get(tagId)?.name || tagId)}</button>`)
      .join("");
    const correction = article.correction
      ? `<aside class="correction" aria-label="更正说明"><strong>更正</strong>：${escapeHtml(article.correction.text.replace(/^更正：/, ""))}<br><time datetime="${escapeHtml(article.correction.date)}">${fullDate(article.correction.date)} ${isoTime(article.correction.date)}</time></aside>`
      : "";
    const related = relatedArticles(article)
      .map((item) => storyCard(item, { related: true }))
      .join("");

    dom.articleView.innerHTML = `<div class="article-shell">
      <a class="article-back" href="#/" data-article-back>返回报道库</a>
      <article>
        <header class="article-head">
          <p class="eyebrow">${escapeHtml(article.section)} · ${escapeHtml(article.byline)}</p>
          <h1 class="article-title" id="article-title">${escapeHtml(article.title)}</h1>
          <p class="article-standfirst">${escapeHtml(article.dek)}</p>
          <div class="meta-line"><time datetime="${escapeHtml(article.publishedAt)}">${fullDate(article.publishedAt)} ${isoTime(article.publishedAt)}</time><span class="meta-dot" aria-hidden="true"></span><span>${article.readingMinutes} 分钟阅读</span><span class="meta-dot" aria-hidden="true"></span><span>${article.body.length} 段</span></div>
        </header>
        <figure class="article-cover"><img src="${escapeHtml(article.cover)}" alt="${escapeHtml(coverAlt(article))}"></figure>
        <div class="article-body">${article.body.map((paragraph) => `<p>${escapeHtml(paragraph)}</p>`).join("")}</div>
        ${correction}
        <div class="article-tags">${tagMarkup}</div>
        <div class="article-actions">${saveButton(article)}<span class="story-byline">来源：潮线编辑部（虚构）</span></div>
      </article>
      <section class="related" aria-labelledby="related-title">
        <div class="related-head"><h2 id="related-title">相关阅读</h2><span class="section-count">同栏目与标签优先</span></div>
        <div class="story-grid">${related}</div>
      </section>
    </div>`;
    document.title = `${article.title} · 潮线 TIDELINE`;
    renderNav();
    scrollToInstant(0);
    const heading = document.getElementById("article-title");
    if (heading) {
      heading.setAttribute("tabindex", "-1");
      heading.focus({ preventScroll: true });
    }
  }

  function filteredArticles() {
    const query = state.filters.query.trim().toLowerCase();
    return sortArticles(
      articles.filter((article) => {
        if (state.filters.section !== "all" && article.section !== state.filters.section) {
          return false;
        }
        if (state.filters.tag !== "all" && !article.tags.includes(state.filters.tag)) {
          return false;
        }
        if (state.filters.savedOnly && !saved.has(article.id)) {
          return false;
        }
        if (query) {
          const haystack = [article.title, article.dek, ...article.body, ...tagNames(article)].join(" ").toLowerCase();
          if (!haystack.includes(query)) {
            return false;
          }
        }
        return true;
      }),
      state.filters.sort,
    );
  }

  function applyFiltersToControls() {
    if (dom.searchInput.value !== state.filters.query) {
      dom.searchInput.value = state.filters.query;
    }
    if (dom.sortSelect.value !== state.filters.sort) {
      dom.sortSelect.value = state.filters.sort;
    }
    dom.savedFilter.setAttribute("aria-pressed", String(state.filters.savedOnly));
    dom.sectionFilters.querySelectorAll("[data-section]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.section === state.filters.section));
    });
    dom.tagFilters.querySelectorAll("[data-tag]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.tag === state.filters.tag));
    });
  }

  function renderNav() {
    document.querySelectorAll("[data-nav-section], [data-nav-saved]").forEach((button) => {
      button.removeAttribute("aria-current");
    });
    if (state.view !== "home") {
      return;
    }
    if (state.filters.savedOnly) {
      document.querySelector("[data-nav-saved]")?.setAttribute("aria-current", "page");
    } else if (state.filters.section !== "all") {
      document.querySelector(`[data-nav-section="${CSS.escape(state.filters.section)}"]`)?.setAttribute("aria-current", "page");
    } else {
      document.querySelector('[data-nav-section="all"]')?.setAttribute("aria-current", "page");
    }
  }

  function updateSavedIndicators() {
    dom.savedCount.textContent = String(saved.size);
    dom.savedFilterCount.textContent = String(saved.size);
  }

  function updateSaveButtons(articleId) {
    document.querySelectorAll(`[data-save][data-article-id="${CSS.escape(articleId)}"]`).forEach((button) => {
      const active = saved.has(articleId);
      button.setAttribute("aria-pressed", String(active));
      button.textContent = active ? "已收藏" : "收藏";
    });
  }

  function toggleSaved(articleId) {
    if (saved.has(articleId)) {
      saved.delete(articleId);
    } else {
      saved.add(articleId);
    }
    if (!persistSaved()) {
      showToast("本地存储不可用：收藏仅在当前页面有效");
    }
    updateSaveButtons(articleId);
    updateSavedIndicators();
    if (state.view === "home" && state.filters.savedOnly) {
      renderLibrary();
      dom.savedFilter.focus();
    }
  }

  function renderLibrary() {
    const list = filteredArticles();
    dom.storyGrid.innerHTML = list.map((article) => storyCard(article)).join("");
    dom.emptyState.hidden = list.length !== 0;
    dom.resultCount.textContent = `显示 ${list.length} / ${articles.length}${state.filters.savedOnly ? " · 仅收藏" : ""}`;
    applyFiltersToControls();
    updateSavedIndicators();
    renderNav();
  }

  function resetFilters() {
    state.filters = {
      section: "all",
      tag: "all",
      query: "",
      sort: "newest",
      savedOnly: false,
    };
    applyFiltersToControls();
    renderLibrary();
  }

  function renderHome() {
    state.view = "home";
    dom.articleView.hidden = true;
    dom.homeView.hidden = false;
    applyFiltersToControls();
    renderLibrary();
    document.title = "潮线 TIDELINE · 东汀湿地迁徙季新闻资讯门户";
  }

  function closeNav() {
    dom.nav.classList.remove("is-open");
    dom.navToggle.setAttribute("aria-expanded", "false");
  }

  function openNav() {
    dom.nav.classList.add("is-open");
    dom.navToggle.setAttribute("aria-expanded", "true");
  }

  function scrollToHomeTarget(target) {
    if (target === "library") {
      document.getElementById("library")?.scrollIntoView({ block: "start", behavior: "smooth" });
    } else {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
    pendingHomeScroll = null;
  }

  function setHomeFilters(filters, scrollTarget) {
    state.filters = {
      section: "all",
      tag: "all",
      query: "",
      sort: "newest",
      savedOnly: false,
      ...filters,
    };
    closeNav();
    const inArticle = state.view === "article";
    pendingHomeScroll = scrollTarget || null;
    if (inArticle) {
      suppressRestore = true;
      clearReturnState();
      if (window.location.hash && window.location.hash !== "#/") {
        window.location.hash = "#/";
      } else {
        renderHome();
        if (pendingHomeScroll) {
          window.requestAnimationFrame(() => scrollToHomeTarget(pendingHomeScroll));
        }
      }
    } else {
      applyFiltersToControls();
      renderLibrary();
      if (pendingHomeScroll) {
        window.requestAnimationFrame(() => scrollToHomeTarget(pendingHomeScroll));
      }
    }
  }

  function applyRoute(restore) {
    const articleId = articleForHash();
    if (articleId) {
      renderArticle(articleId);
      return;
    }
    if (restore) {
      const savedState = readReturnState();
      if (savedState) {
        state.filters = { ...state.filters, ...savedState.filters };
        renderHome();
        if (state.filters.savedOnly) {
          dom.savedFilter.focus({ preventScroll: true });
        }
        window.requestAnimationFrame(() => {
          window.requestAnimationFrame(() => {
            scrollToInstant(savedState.scrollY || 0);
            clearReturnState();
          });
        });
        return;
      }
    }
    renderHome();
    if (pendingHomeScroll) {
      window.requestAnimationFrame(() => scrollToHomeTarget(pendingHomeScroll));
    }
  }

  function saveReturnState() {
    if (state.view !== "home") {
      return;
    }
    try {
      window.sessionStorage.setItem(
        returnKey,
        JSON.stringify({
          filters: { ...state.filters },
          scrollY: window.scrollY,
        }),
      );
    } catch (error) {
      // Return-state persistence is a convenience; the page still works.
    }
  }

  function readReturnState() {
    try {
      const raw = window.sessionStorage.getItem(returnKey);
      if (!raw) {
        return null;
      }
      const parsed = JSON.parse(raw);
      return parsed && parsed.filters ? parsed : null;
    } catch (error) {
      return null;
    }
  }

  function clearReturnState() {
    try {
      window.sessionStorage.removeItem(returnKey);
    } catch (error) {
      // Ignore storage restrictions.
    }
  }

  function bindEvents() {
    dom.navToggle.addEventListener("click", () => {
      if (dom.nav.classList.contains("is-open")) {
        closeNav();
      } else {
        openNav();
        dom.nav.querySelector("button")?.focus();
      }
    });

    document.querySelectorAll("[data-nav-section]").forEach((button) => {
      button.addEventListener("click", () => {
        const section = button.dataset.navSection;
        setHomeFilters({ section }, section === "all" ? "top" : "library");
      });
    });

    document.querySelector("[data-nav-saved]")?.addEventListener("click", () => {
      setHomeFilters({ savedOnly: true }, "library");
    });

    dom.searchInput.addEventListener("input", () => {
      state.filters.query = dom.searchInput.value;
      applyFiltersToControls();
      renderLibrary();
    });

    dom.sortSelect.addEventListener("change", () => {
      state.filters.sort = dom.sortSelect.value;
      applyFiltersToControls();
      renderLibrary();
    });

    dom.savedFilter.addEventListener("click", () => {
      state.filters.savedOnly = !state.filters.savedOnly;
      applyFiltersToControls();
      renderLibrary();
    });

    dom.resetFilters.addEventListener("click", resetFilters);
    dom.emptyReset.addEventListener("click", resetFilters);

    dom.sectionFilters.addEventListener("click", (event) => {
      const button = event.target.closest("[data-section]");
      if (!button) {
        return;
      }
      state.filters.section = button.dataset.section;
      applyFiltersToControls();
      renderLibrary();
    });

    dom.tagFilters.addEventListener("click", (event) => {
      const button = event.target.closest("[data-tag]");
      if (!button) {
        return;
      }
      state.filters.tag = button.dataset.tag;
      applyFiltersToControls();
      renderLibrary();
    });

    document.addEventListener("click", (event) => {
      const tagButton = event.target.closest("[data-article-tag]");
      if (tagButton) {
        setHomeFilters({ tag: tagButton.dataset.articleTag }, "library");
        return;
      }

      const saveButtonElement = event.target.closest("[data-save]");
      if (saveButtonElement) {
        event.preventDefault();
        toggleSaved(saveButtonElement.dataset.articleId);
        return;
      }

      const articleLink = event.target.closest('a[href^="#/article/"]');
      if (articleLink && state.view === "home" && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
        saveReturnState();
      }
    });

    document.querySelector(".brand")?.addEventListener("click", () => {
      if (state.view === "article") {
        suppressRestore = true;
        pendingHomeScroll = "top";
        clearReturnState();
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && dom.nav.classList.contains("is-open")) {
        closeNav();
        dom.navToggle.focus();
      }
    });

    dom.asOfSelect.addEventListener("change", () => {
      state.data.asOf = dom.asOfSelect.value;
      renderDataDesk();
    });

    dom.siteSelect.addEventListener("change", () => {
      state.data.site = dom.siteSelect.value;
      renderDataDesk();
    });

    dom.speciesSelect.addEventListener("change", () => {
      state.data.species = dom.speciesSelect.value;
      renderDataDesk();
    });

    document.querySelectorAll(".window-button").forEach((button) => {
      button.addEventListener("click", () => {
        state.data.window = Number(button.dataset.window);
        syncDataControls();
        renderDataDesk();
      });
    });

    dom.tableToggle.addEventListener("click", () => {
      const open = dom.dataTableWrap.hidden;
      dom.dataTableWrap.hidden = !open;
      dom.tableToggle.setAttribute("aria-expanded", String(open));
      dom.tableToggle.textContent = open ? "收起数据表" : "查看数据表";
    });

    dom.csvButton.addEventListener("click", downloadCsv);

    window.addEventListener("hashchange", () => {
      const restore = !suppressRestore;
      suppressRestore = false;
      applyRoute(restore);
    });
  }

  function init() {
    if ("scrollRestoration" in window.history) {
      window.history.scrollRestoration = "manual";
    }

    // Build the cell index once.  Missing rows are retained as nulls so that
    // an unrecorded period is never silently turned into a zero.
    maxima = new Map();
    const grouped = new Map();
    for (const [date, siteId, speciesId, period, count] of observations) {
      const key = `${date}|${siteId}|${speciesId}`;
      let pair = grouped.get(key);
      if (!pair) {
        pair = { AM: null, PM: null };
        grouped.set(key, pair);
      }
      pair[period] = count;
    }
    for (const [key, pair] of grouped) {
      const values = [pair.AM, pair.PM].filter((value) => value !== null && value !== undefined);
      maxima.set(key, values.length ? Math.max(...values) : null);
    }

    renderStaticControls();
    renderDataDesk();
    updateSavedIndicators();
    bindEvents();
    applyRoute(false);
    window.addEventListener("load", () => {
      window.setTimeout(() => {
        renderSnapshot();
      }, 0);
    });
  }

  // Declared here so init can assign before any interaction can call it.
  let maxima = new Map();

  init();
})();

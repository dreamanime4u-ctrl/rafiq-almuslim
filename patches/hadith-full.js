/* 2,328 Arabic narrations from HadeethEnc; source text is rendered unchanged. */
(function () {
  const originalMore = window.more;
  let corpus = null;
  let categoryTree = null;
  let rootCategories = [];
  let selectedRoot = "all";
  let query = "";
  let shown = 20;
  const $ = (s) => document.querySelector(s);

  const esc = (value) => String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[c]);

  const norm = (value) => String(value || "")
    .replace(/[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه")
    .toLowerCase();

  function rootOf(id, byId) {
    let node = byId.get(String(id));
    let guard = 0;
    while (node && node.parent && guard++ < 8) node = byId.get(String(node.parent));
    return node ? String(node.id) : "";
  }

  async function loadCorpus() {
    if (corpus) return;
    const [narrationsResponse, categoriesResponse] = await Promise.all([
      fetch("data/hadeethenc-narrations.json"),
      fetch("data/hadeethenc-categories.json")
    ]);
    if (!narrationsResponse.ok || !categoriesResponse.ok) throw new Error("HADITH_DATA_MISSING");
    const narrations = await narrationsResponse.json();
    categoryTree = await categoriesResponse.json();
    const tree = categoryTree.tree || [];
    const byId = new Map(tree.map((node) => [String(node.id), node]));
    rootCategories = tree.filter((node) => node.parent == null);
    corpus = (narrations.narrations || []).map((item) => ({
      item,
      roots: [...new Set((item.categories || []).map((id) => rootOf(id, byId)).filter(Boolean))]
    }));
  }

  function renderHadith(host) {
    host.innerHTML = `
      <div class="card">
        <div class="mut">الموسوعة الحديثية — نصوص كاملة مع التخريج والدرجة والشرح</div>
        <div style="display:flex;gap:6px;align-items:center;margin:8px 0">
          <select id="hadithRoot" style="flex:1;min-width:0">
            <option value="all">جميع الأبواب</option>
            ${rootCategories.map((cat) => `<option value="${esc(cat.id)}">${esc(cat.labels && cat.labels.ar || "")}</option>`).join("")}
          </select>
        </div>
        <input id="hadithSearch" type="text" placeholder="ابحث في نص الحديث أو التخريج أو الدرجة" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--bd);background:var(--card);color:var(--tx);font:inherit">
        <div class="mut" style="margin-top:8px">عدد الروايات في هذه المكتبة: ${corpus.length.toLocaleString("ar")} · الإصدار ${esc(categoryTree.version)}</div>
      </div>
      <div id="hadithResults"></div>
      <div id="hadithMore" style="text-align:center"></div>
      <div class="mut" style="padding:8px 4px;line-height:1.8">المصدر: الموسوعة الحديثية HadeethEnc.com، بإشراف الجهات العلمية الناشرة. النصوص معروضة دون تعديل، وفق شروط المصدر.</div>`;

    $("#hadithRoot").value = selectedRoot;
    $("#hadithRoot").addEventListener("change", (event) => {
      selectedRoot = event.target.value; shown = 20; renderResults();
    });
    $("#hadithSearch").value = query;
    $("#hadithSearch").addEventListener("input", (event) => {
      query = event.target.value; shown = 20; renderResults();
    });
    renderResults();
  }

  function renderResults() {
    const host = $("#hadithResults");
    if (!host || !corpus) return;
    const needle = norm(query);
    const filtered = corpus.filter(({ item, roots }) => {
      if (selectedRoot !== "all" && !roots.includes(selectedRoot)) return false;
      const ar = item.arabic || {};
      if (!needle) return true;
      return norm([
        ar.title, ar.intro, ar.body, ar.attribution, ar.grade, ar.reference, ar.explanation
      ].join(" ")).includes(needle);
    });
    host.innerHTML = `<div class="mut" style="margin:6px 4px 10px">${filtered.length.toLocaleString("ar")} نتيجة</div>` +
      filtered.slice(0, shown).map(({ item }) => {
        const ar = item.arabic || {};
        const benefits = Array.isArray(ar.benefits) ? ar.benefits : [];
        return `<article class="card">
          <div class="hadith-head" style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px">
            <button class="btn o" type="button" onclick="go(0)">رجوع</button>
            <strong>الحديث رقم ${esc(item.id)}</strong>
          </div>
          <div class="a" style="white-space:pre-wrap">${esc(ar.body || "")}</div>
          <div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:12px">
            <span style="border:1px solid var(--bd);border-radius:20px;padding:4px 10px;font-size:13px">المخرّج: ${esc(ar.attribution || "غير مذكور")}</span>
            <span style="border:1px solid var(--bd);border-radius:20px;padding:4px 10px;font-size:13px">الدرجة: ${esc(ar.grade || "غير مذكورة")}</span>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
            <details style="flex:1;min-width:145px">
              <summary class="btn o" style="display:block;text-align:center;cursor:pointer">التخريج والمراجع</summary>
              <div style="white-space:pre-wrap;line-height:1.9;margin-top:8px">${esc(ar.attribution || "غير مذكور")}
${esc(ar.reference || "لا توجد مراجع إضافية في سجل المصدر.")}</div>
            </details>
            <details style="flex:1;min-width:145px">
              <summary class="btn o" style="display:block;text-align:center;cursor:pointer">الشرح والفوائد</summary>
              <div style="white-space:pre-wrap;line-height:1.9;margin-top:8px">${esc(ar.explanation || "لا يوجد شرح في سجل المصدر.")}</div>
              ${benefits.length ? `<ul>${benefits.map((benefit) => `<li>${esc(benefit)}</li>`).join("")}</ul>` : ""}
            </details>
          </div>
          <div class="mut" style="margin-top:10px">المصدر: HadeethEnc.com · الإصدار ${esc(categoryTree.version)}</div>
        </article>`;
      }).join("") || '<div class="card mut">لا توجد نتائج. جرّب عبارة أخرى.</div>';
    $("#hadithMore").innerHTML = filtered.length > shown
      ? '<button class="btn o" id="hadithShowMore">عرض المزيد</button>' : "";
    const more = $("#hadithShowMore");
    if (more) more.addEventListener("click", () => { shown += 20; renderResults(); });
  }

  window.more = function () {
    originalMore();
    if (sub !== "h") return;
    const host = $("#sb");
    if (!host) return;
    host.innerHTML = '<div class="card mut">جارٍ تحميل مكتبة الأحاديث المحلية…</div>';
    loadCorpus().then(() => {
      if (sub === "h" && $("#sb") === host) renderHadith(host);
    }).catch(() => {
      if (sub === "h" && $("#sb") === host) {
        host.innerHTML = '<div class="card">تعذّر تحميل قاعدة الأحاديث المحلية. تحقق من ملفات النسخة.</div>';
      }
    });
  };
})();

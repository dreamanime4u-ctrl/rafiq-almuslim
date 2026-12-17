/* مكتبة حصن المسلم الكاملة — بيانات محلية للأذكار والأدعية */
(function () {
  const $ = (s) => document.querySelector(s);
  let entries = null;
  let categories = [];
  let selected = 0;
  let navigationVersion = 0;
  const originalGo = window.go;
  if (typeof originalGo === "function") {
    window.go = function () {
      navigationVersion++;
      return originalGo.apply(this, arguments);
    };
  }

  const esc = (value) => String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[c]);

  const norm = (value) => String(value || "")
    .replace(/[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه")
    .toLowerCase();

  function renderItems() {
    const host = $("#hisnItems");
    if (!host || !categories.length) return;
    const category = categories[selected];
    const query = norm($("#hisnSearch") ? $("#hisnSearch").value : "");
    const items = category.Adhkar || [];
    const filtered = items.map((item, index) => ({ item, index }))
      .filter(({ item }) => !query || norm(item.Text).includes(query) || norm(item.Reference).includes(query));

    host.innerHTML = filtered.length ? filtered.map(({ item, index }) => {
      return `<article class="card" data-hisn-card="${index}">
        <div class="a" style="white-space:pre-wrap">${esc(item.Text)}</div>
        <details style="margin-top:8px">
          <summary style="cursor:pointer;color:var(--pri);font-size:13px;font-weight:700">المرجع</summary>
          <div class="mut" style="margin-top:6px;line-height:1.8">${esc(item.Reference || "غير مذكور في ملف المصدر")}</div>
        </details>
      </article>`;
    }).join("") : '<div class="card mut">لا توجد نتائج في هذا الباب.</div>';


  }

  function renderShell() {
    const main = $("#m");
    main.innerHTML = `
      <div class="card">
        <div class="mut">حصن المسلم — الأذكار والأدعية</div>
        <div class="mut" style="margin:4px 0 10px">133 باباً · 302 ذكر ودعاء · يعمل دون اتصال بالإنترنت</div>
        <div style="display:flex;gap:6px;align-items:center">
          <button class="btn o" id="hisnPrev" type="button">السابق</button>
          <select id="hisnCategory" style="flex:1;min-width:0"></select>
          <button class="btn o" id="hisnNext" type="button">التالي</button>
        </div>
        <input id="hisnSearch" type="text" placeholder="ابحث في نصوص الأذكار والمراجع" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--bd);background:var(--card);color:var(--tx);font:inherit">
      </div>
      <div id="hisnItems"></div>
      <div class="mut" style="padding:8px 4px;line-height:1.8">المصدر: كتاب حصن المسلم، سعيد بن علي بن وهف القحطاني. بيانات JSON: Abdellah Sellam، مستودع HisnElMuslim (MIT). يُعرض مرجع كل ذكر كما ورد في ملف المصدر.<br>حقوق الطبع محفوظة للمؤلف، ويجيز بيان الطبعة الأولى إعادة طبع الكتاب وتوزيعه مجاناً.</div>`;
    const select = $("#hisnCategory");
    select.innerHTML = categories.map((category, index) => `<option value="${index}">${esc(category.name)}</option>`).join("");
    select.value = String(selected);
    select.addEventListener("change", () => { selected = Number(select.value) || 0; renderItems(); });
    $("#hisnPrev").addEventListener("click", () => {
      selected = (selected - 1 + categories.length) % categories.length;
      select.value = String(selected); renderItems();
    });
    $("#hisnNext").addEventListener("click", () => {
      selected = (selected + 1) % categories.length;
      select.value = String(selected); renderItems();
    });
    $("#hisnSearch").addEventListener("input", renderItems);
    renderItems();
  }

  window.adhkar = async function () {
    const requestVersion = navigationVersion;
    const main = $("#m");
    main.innerHTML = '<div class="card mut">جارٍ تحميل مكتبة الأذكار المحلية…</div>';
    try {
      if (!entries) {
        const response = await fetch("data/hisn-al-muslim.json");
        if (!response.ok) throw new Error("DATA_NOT_FOUND");
        entries = await response.json();
        categories = Object.entries(entries).map(([name, value]) => ({
          name: name,
          Adhkar: Array.isArray(value.Adhkar) ? value.Adhkar : []
        }));
      }
      if (requestVersion !== navigationVersion) return;
      selected = Math.min(selected, Math.max(0, categories.length - 1));
      renderShell();
    } catch (e) {
      if (requestVersion === navigationVersion) {
        main.innerHTML = '<div class="card">تعذّر تحميل مكتبة حصن المسلم. أعد فتح التطبيق أو تحقق من ملفات النسخة.</div>';
      }
    }
  };
})();

/* مكتبة حصن المسلم الكاملة — بيانات محلية، عدّاد محفوظ، وقراءة صوتية */
(function () {
  const $ = (s) => document.querySelector(s);
  let entries = null;
  let categories = [];
  let selected = 0;
  let activeButton = null;
  let progress = {};
  let navigationVersion = 0;
  const originalGo = window.go;
  if (typeof originalGo === "function") {
    window.go = function () {
      navigationVersion++;
      return originalGo.apply(this, arguments);
    };
  }
  try { progress = JSON.parse(localStorage.getItem("hisnProgress") || "{}") || {}; } catch (e) {}

  const esc = (value) => String(value == null ? "" : value).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[c]);

  const norm = (value) => String(value || "")
    .replace(/[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه")
    .toLowerCase();

  async function stopReading() {
    try {
      const plugin = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.TextToSpeech;
      if (plugin) await plugin.stop();
    } catch (e) {}
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    if (activeButton) activeButton.textContent = "🔊 استماع";
    activeButton = null;
  }

  async function speak(text, button) {
    if (activeButton === button) {
      await stopReading();
      return;
    }
    await stopReading();
    activeButton = button;
    button.textContent = "⏹ إيقاف";
    try {
      const plugin = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.TextToSpeech;
      if (plugin) {
        await plugin.speak({ text: text, lang: "ar-SA" });
      } else if (window.speechSynthesis && window.SpeechSynthesisUtterance) {
        await new Promise((resolve, reject) => {
          const utterance = new SpeechSynthesisUtterance(text);
          utterance.lang = "ar-SA";
          utterance.rate = 0.88;
          utterance.onend = resolve;
          utterance.onerror = reject;
          window.speechSynthesis.cancel();
          window.speechSynthesis.speak(utterance);
        });
      } else {
        throw new Error("TTS_UNAVAILABLE");
      }
    } catch (e) {
      const message = String(e && (e.message || e));
      if (message.includes("LANG_MISSING") || message.includes("صوت اللغة العربية")) {
        alert("صوت اللغة العربية غير مثبت. افتح إعدادات الهاتف ثم تحويل النص إلى كلام وثبّت بيانات اللغة العربية.");
      } else {
        alert("تعذّرت القراءة الصوتية. تحقق من تفعيل محرك تحويل النص إلى كلام وتثبيت صوت اللغة العربية.");
      }
    } finally {
      if (activeButton === button) {
        button.textContent = "🔊 استماع";
        activeButton = null;
      }
    }
  }

  function saveProgress() {
    try { localStorage.setItem("hisnProgress", JSON.stringify(progress)); } catch (e) {}
  }

  function renderItems() {
    const host = $("#hisnItems");
    if (!host || !categories.length) return;
    const category = categories[selected];
    const query = norm($("#hisnSearch") ? $("#hisnSearch").value : "");
    const items = category.Adhkar || [];
    const filtered = items.map((item, index) => ({ item, index }))
      .filter(({ item }) => !query || norm(item.Text).includes(query) || norm(item.Reference).includes(query));

    host.innerHTML = filtered.length ? filtered.map(({ item, index }) => {
      const key = category.name + "|" + index;
      const target = Math.max(1, Number(item.Count) || 1);
      const current = Math.min(target, Math.max(0, Number(progress[key]) || 0));
      return `<article class="card" data-hisn-card="${index}">
        <div class="a" style="white-space:pre-wrap">${esc(item.Text)}</div>
        <div class="mut" style="margin-top:8px">التكرار: ${target} · أنجزت: <span data-progress>${current}</span> / ${target}</div>
        <div class="mut" style="margin-top:6px;line-height:1.8">المرجع: ${esc(item.Reference || "غير مذكور في ملف المصدر")}</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
          <button class="btn o" type="button" data-speak="${index}">🔊 استماع</button>
          <button class="btn" type="button" data-count="${index}">تسبيح</button>
          <button class="btn o" type="button" data-reset="${index}">إعادة</button>
        </div>
      </article>`;
    }).join("") : '<div class="card mut">لا توجد نتائج في هذا الباب.</div>';

    host.querySelectorAll("[data-speak]").forEach((button) => {
      button.addEventListener("click", () => {
        const item = items[Number(button.dataset.speak)];
        if (item) speak(item.Text, button);
      });
    });
    host.querySelectorAll("[data-count]").forEach((button) => {
      button.addEventListener("click", () => {
        const index = Number(button.dataset.count);
        const item = items[index];
        const key = category.name + "|" + index;
        const target = Math.max(1, Number(item.Count) || 1);
        progress[key] = Math.min(target, (Number(progress[key]) || 0) + 1);
        saveProgress();
        const card = button.closest("[data-hisn-card]");
        const value = card && card.querySelector("[data-progress]");
        if (value) value.textContent = progress[key];
      });
    });
    host.querySelectorAll("[data-reset]").forEach((button) => {
      button.addEventListener("click", () => {
        const index = Number(button.dataset.reset);
        delete progress[category.name + "|" + index];
        saveProgress();
        renderItems();
      });
    });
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
        <button class="btn o" id="hisnStop" type="button">⏹ إيقاف القراءة</button>
      </div>
      <div id="hisnItems"></div>
      <div class="mut" style="padding:8px 4px;line-height:1.8">المصدر: كتاب حصن المسلم، سعيد بن علي بن وهف القحطاني. بيانات JSON: Abdellah Sellam، مستودع HisnElMuslim (MIT). يُعرض مرجع كل ذكر كما ورد في ملف المصدر.<br>حقوق الطبع محفوظة للمؤلف، ويسمح بإعادة الطبع والتوزيع مجاناً دون حذف أو إضافة أو تغيير، وفق بيان حقوق الكتاب.</div>`;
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
    $("#hisnStop").addEventListener("click", stopReading);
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

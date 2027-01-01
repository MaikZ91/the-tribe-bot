/* THE TRIBE · Begrüßungs-Chat vor dem WhatsApp-Beitritt (Maik, 04.12.2026; umgebaut 16.12.2026)
   Jeder Beitreten-Knopf (a[data-cta] auf /v2, a[data-join] auf /story/) öffnet erst einen kurzen Chat:
   Die Community begrüßt in Wir-Form (Maik, 01.01.2027; keine erfundene Person, fester Text, kein Bot) und bittet, sich in der WhatsApp-Gruppe vorzustellen.
   Gleich danach der Knopf in die Gruppe. Optional eine Vorlage (Name, Alter, Job, Lust, neu in der Stadt),
   die kopiert wird und in der Gruppe eingefügt werden kann. Nichts wird gespeichert (keine Datenbank mehr).
   Gilt gleich für Anzeigen- und Profil-Besucher. Der Knopf löst den Original-Link samt Tracking aus
   (PostHog whatsapp_cta_click, Meta-Lead nur bei Anzeigen-Besuchern).
   PostHog: tribe_intro_open, tribe_intro_vorlage_open, tribe_intro_copy, tribe_intro_join (mit_vorlage).
   Einbinden: <script src="…/tribe-intro.js" data-seite="v7-onepager" defer></script>
   data-direkt="1" (Maik, 23.12.2026): Beitreten-Knöpfe gehen ohne Fenster direkt zu WhatsApp; das Fenster öffnet sich
   nur noch über [data-vorstellen] mit aufgeklappter Vorlage. Die Begrüßung steht dann auf der Seite selbst. */
(function () {
  var me = document.currentScript, SEITE = (me && me.dataset.seite) || location.pathname;
  var AVATAR = (me && me.src ? me.src.replace(/[^/]*$/, "") : "") + "assets/tribe-gruss.webp";
  var LOGO = (me && me.src ? me.src.replace(/[^/]*$/, "") : "") + "blinddate/logo-klein.png";
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var q = new URLSearchParams(location.search);
  var DIREKT = !!(me && me.dataset.direkt === "1");
  var passed = false, started = false, origin = null;
  function cap(ev, props) { try { window.posthog && posthog.capture(ev, Object.assign({ landing_variant: SEITE, stadt: city() }, props || {}), { send_instantly: true }); } catch (e) {} }
  function city() {
    if (me && me.dataset.stadt) return me.dataset.stadt;
    var on = document.querySelector("[data-city].on");
    return on ? on.getAttribute("data-city") : "bielefeld";
  }

  var css = document.createElement("style");
  css.textContent =
    ".ti{position:fixed;inset:0;z-index:9999;display:none;align-items:flex-end;justify-content:center;background:rgba(0,0,0,.72);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}" +
    ".ti.open{display:flex}" +
    ".ti-box{width:min(520px,100%);max-height:92svh;display:flex;flex-direction:column;background:#0c0b0a;color:#fff;border:1px solid rgba(226,167,122,.45);border-radius:22px 22px 0 0;box-shadow:0 -20px 80px rgba(226,167,122,.18);overflow:hidden;font:16px/1.45 Inter,system-ui,sans-serif;animation:tiUp .35s cubic-bezier(.2,.8,.2,1)}" +
    "@media(min-width:600px){.ti{align-items:center}.ti-box{border-radius:22px}}" +
    "@keyframes tiUp{from{transform:translateY(40px);opacity:0}to{transform:none;opacity:1}}" +
    ".ti-head{display:flex;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid rgba(255,255,255,.12)}" +
    ".ti-head img{width:44px;height:44px;border-radius:50%;object-fit:contain;background:#000;box-shadow:0 0 0 1.5px #E2A77A;padding:5px}" +
    ".ti-head b{display:block;font:600 18px Oswald,Inter,sans-serif;text-transform:uppercase;letter-spacing:.02em}" +
    ".ti-head small{font:600 11px Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#7fd69a}" +
    ".ti-x{margin-left:auto;width:44px;height:44px;border:0;border-radius:50%;background:rgba(255,255,255,.08);color:#fff;font-size:22px;cursor:pointer}" +
    ".ti-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px}" +
    ".ti-m{align-self:flex-start;max-width:86%;padding:10px 14px;border-radius:4px 18px 18px 18px;background:rgba(255,255,255,.08);color:#fff;animation:tiIn .25s ease both}" +
    ".ti-m.me{align-self:flex-end;border-radius:18px 4px 18px 18px;background:#E2A77A;color:#000}" +
    ".ti-m.typing i{display:inline-block;width:6px;height:6px;margin:0 2px;border-radius:50%;background:rgba(255,255,255,.6);animation:tiDot 1s infinite}" +
    ".ti-m.typing i:nth-child(2){animation-delay:.15s}.ti-m.typing i:nth-child(3){animation-delay:.3s}" +
    "@keyframes tiDot{0%,80%,100%{opacity:.3}40%{opacity:1}}@keyframes tiIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}" +
    ".ti-f{padding:12px 14px 16px;border-top:1px solid rgba(255,255,255,.12);display:grid;gap:8px}.ti-f[hidden]{display:none}" +
    ".ti-f textarea{width:100%;min-height:96px;resize:vertical;padding:12px 14px;border-radius:14px;border:1.5px solid rgba(255,255,255,.25);background:rgba(255,255,255,.05);color:#fff;font:400 16px/1.4 Inter,system-ui,sans-serif;box-sizing:border-box}" +
    ".ti-f textarea:focus{outline:none;border-color:#E2A77A}" +
    ".ti-row{display:flex;align-items:center;justify-content:space-between;gap:10px}" +
    ".ti-row small{font:400 12px/1.35 Inter,sans-serif;color:rgba(255,255,255,.55)}.ti-row small a{color:rgba(255,255,255,.8)}" +
    ".ti-send,.ti-go{min-height:46px;padding:0 22px;border:0;border-radius:999px;background:#fff;color:#000;font:700 15px Inter,sans-serif;cursor:pointer;white-space:nowrap;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}" +
    ".ti-send:disabled{opacity:.5;cursor:default}.ti-send:focus-visible,.ti-go:focus-visible,.ti-x:focus-visible{outline:3px solid #E2A77A;outline-offset:2px}" +
    ".ti-err{margin:0;font:500 13px Inter,sans-serif;color:#ff9b8a}" +
    ".ti-go{align-self:stretch;margin-top:4px;background:#25D366;color:#06210f;white-space:normal;text-align:center;padding:10px 18px;animation:tiIn .3s ease both}" +
    ".ti-join{margin-top:0}" +
    ".ti-head img.ti-ava{width:60px;height:60px;object-fit:cover;padding:0;background:#141210}" +
    ".ti-v{border:1px solid rgba(255,255,255,.14);border-radius:16px;padding:0 14px}" +
    ".ti-v summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font:600 14px Inter,sans-serif;color:#E2A77A;list-style:none}" +
    ".ti-v summary::-webkit-details-marker{display:none}.ti-v summary:before{content:\"+ \";margin-right:4px}.ti-v[open] summary:before{content:\"– \"}" +
    ".ti-v[open]{padding-bottom:14px}.ti-grid{display:grid;grid-template-columns:1fr 90px;gap:8px;margin-bottom:8px}" +
    ".ti-v label{display:grid;gap:4px;font:500 12px Inter,sans-serif;color:rgba(255,255,255,.6)}.ti-v .w{grid-column:1/-1}" +
    ".ti-v input:not([type=checkbox]),.ti-v textarea{width:100%;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1.5px solid rgba(255,255,255,.22);background:rgba(255,255,255,.05);color:#fff;font:400 16px/1.35 Inter,system-ui,sans-serif}" +
    ".ti-v input:focus,.ti-v textarea:focus{outline:none;border-color:#E2A77A}" +
    ".ti-v .ti-neu{display:flex;align-items:center;gap:8px;font-size:14px;color:#fff}.ti-v .ti-neu input{width:20px;height:20px;accent-color:#E2A77A}" +
    ".ti-hint{display:block;margin:6px 0 2px;font:400 12px Inter,sans-serif;color:rgba(255,255,255,.5)}" +
    ".ti-box{overflow-y:auto}" +
    "@media(prefers-reduced-motion:reduce){.ti-box,.ti-m,.ti-go{animation:none}.ti-m.typing i{animation:none}}";
  document.head.appendChild(css);

  var box = document.createElement("div");
  box.className = "ti"; box.hidden = true;
  box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-labelledby", "ti-name");
  box.innerHTML =
    '<div class="ti-box"><div class="ti-head"><img class="ti-ava" src="' + AVATAR + '" alt="" width="60" height="60"><div><b id="ti-name">THE TRIBE</b><small>Deine Leute zum Ausgehen</small></div>' +
    '<button class="ti-x" type="button" aria-label="Schließen">×</button></div>' +
    '<div class="ti-log" aria-live="polite"></div>' +
    '<div class="ti-f" hidden>' +
    '<a class="ti-go ti-join" href="#">In die WhatsApp-Gruppe →</a>' +
    '<details class="ti-v"><summary>Vorstellung vorbereiten (optional)</summary>' +
    '<div class="ti-grid">' +
    '<label>Vorname<input data-f="name" maxlength="40" autocomplete="given-name" placeholder="z. B. Lena"></label>' +
    '<label>Alter<input data-f="alter" maxlength="3" inputmode="numeric" placeholder="optional"></label>' +
    '<label class="w">Was machst du?<input data-f="job" maxlength="80" placeholder="z. B. Pflegerin, studiere BWL"></label>' +
    '<label class="w">Worauf hast du Lust?<input data-f="lust" maxlength="100" placeholder="z. B. Konzerte, Bars, neue Leute"></label>' +
    '<label class="w ti-neu"><input type="checkbox" data-f="neu"> Ich bin neu in der Stadt</label>' +
    '</div>' +
    '<label class="w">Deine Nachricht<textarea class="ti-prev" maxlength="600" rows="4"></textarea></label>' +
    '<small class="ti-hint">Wird nirgends gespeichert. Du fügst sie selbst in der Gruppe ein.</small>' +
    '<a class="ti-go ti-copy" href="#">Kopieren &amp; in die Gruppe →</a>' +
    '</details></div></div>';
  function mount() { document.body.appendChild(box); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);

  var log = box.querySelector(".ti-log"), form = box.querySelector(".ti-f"), prev = box.querySelector(".ti-prev"),
      det = box.querySelector(".ti-v"), handEdit = false;
  function wait(ms) { return new Promise(function (r) { setTimeout(r, calm.matches ? 0 : ms); }); }
  function say(text, pause) {
    var t = document.createElement("div"); t.className = "ti-m typing"; t.innerHTML = "<i></i><i></i><i></i>";
    log.appendChild(t); log.scrollTop = log.scrollHeight;
    return wait(pause || 700).then(function () { t.className = "ti-m"; t.textContent = text; log.scrollTop = log.scrollHeight; return wait(200); });
  }
  function cityName() { return city() === "muenster" ? "Münster" : "Bielefeld"; }
  function val(k) { var e = box.querySelector('[data-f="' + k + '"]'); return e.type === "checkbox" ? e.checked : e.value.trim(); }
  // Vorlage zum Ausfuellen; leere Felder bleiben als [Platzhalter] stehen.
  function vorlage() {
    var name = val("name") || "[Name]", alter = val("alter"), job = val("job") || "[was du machst]", lust = (val("lust") || "[worauf du Lust hast]").replace(/\.$/, "");
    return "Hey zusammen 👋 Ich bin " + name + (alter ? " (" + alter + ")" : "") + "." +
      (val("neu") ? " Ich bin neu in " + cityName() + "." : "") +
      " Was ich mache: " + job.replace(/^ich\s+/i, "").replace(/\.$/, "") + "." +
      " Lust hab ich auf " + lust + "." +
      " Freu mich, euch kennenzulernen!";
  }
  function refresh() { if (!handEdit) prev.value = vorlage(); }
  box.querySelectorAll("[data-f]").forEach(function (e) { e.addEventListener("input", refresh); e.addEventListener("change", refresh); });
  prev.addEventListener("input", function () { handEdit = true; });
  det.addEventListener("toggle", function () { if (det.open) { refresh(); cap("tribe_intro_vorlage_open"); } });

  function open(hilfe) {
    box.hidden = false; box.classList.add("open"); document.body.style.overflow = "hidden";
    if (started) return;
    started = true;
    if (hilfe) {
      form.hidden = false; det.open = true;
      say("Füll kurz aus, was du magst. Dann kopierst du den Text und fügst ihn in der Gruppe ein 🙂", 300);
      cap("tribe_intro_open", { cta_location: "vorstellen" });
      return;
    }
    form.hidden = false;   // Knopf sofort sichtbar (Maik, 16.12.2026); die Begruessung tippt sich darueber ein
    say("Hey, schön, dass du da bist! Wir sind THE TRIBE und gehen freitags zusammen raus. Du kannst auch einfach allein kommen.", 450)
      .then(function () { return say("Lies erst mal einfach mit, du musst nichts schreiben. Vorstellen kannst du dich später, wenn du magst 🙂", 800); })
      .then(function () { log.scrollTop = log.scrollHeight; });
    cap("tribe_intro_open", { cta_location: origin && (origin.getAttribute("data-cta") || origin.getAttribute("data-join")) });
  }
  function close() { box.classList.remove("open"); box.hidden = true; document.body.style.overflow = ""; }
  box.querySelector(".ti-x").addEventListener("click", close);
  box.addEventListener("click", function (e) { if (e.target === box) close(); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && box.classList.contains("open")) close(); });

  // Opens the original link synchronously (popup blockers) - its own click handlers do the tracking.
  function join(mitVorlage) {
    cap("tribe_intro_join", { mit_vorlage: mitVorlage, cta_location: origin && (origin.getAttribute("data-cta") || origin.getAttribute("data-join")) });
    passed = true; close();
    if (origin) origin.click();
    passed = false;
  }
  function copy(text) {
    var ok = false;
    try { prev.focus(); prev.select(); prev.setSelectionRange(0, text.length); ok = document.execCommand("copy"); } catch (e) {}
    try { navigator.clipboard && navigator.clipboard.writeText(text); ok = true; } catch (e) {}
    return ok;
  }
  box.querySelector(".ti-join").addEventListener("click", function (ev) { ev.preventDefault(); join(false); });
  box.querySelector(".ti-copy").addEventListener("click", function (ev) {
    ev.preventDefault();
    var text = prev.value.trim() || vorlage();
    cap("tribe_intro_copy", { kopiert: copy(text), platzhalter: /\[/.test(text) });
    join(true);
  });

  // Android (Instagram/Facebook in-app browser): open the WhatsApp app directly instead of a web tab that often hangs.
  // Bubble phase on the document, so the page's own tracking handlers on the link have already run (Maik, 18.12.2026).
  document.addEventListener("click", function (e) {
    if ((!passed && !DIREKT) || !/Android/i.test(navigator.userAgent)) return;
    var a = e.target.closest && e.target.closest("a[data-cta],a[data-join]");
    var m = a && a.href.match(/chat\.whatsapp\.com\/([A-Za-z0-9]+)/);
    if (!m || e.defaultPrevented) return;
    e.preventDefault();
    location.href = "intent://chat.whatsapp.com/" + m[1] + "#Intent;scheme=https;package=com.whatsapp;S.browser_fallback_url=" + encodeURIComponent(a.href) + ";end";
  });

  // Vor allen anderen Klick-Handlern abfangen (Capture-Phase am Dokument)
  document.addEventListener("click", function (e) {
    var h = DIREKT && e.target.closest && e.target.closest("[data-vorstellen]");
    if (h) { e.preventDefault(); origin = document.getElementById("join"); open(true); return; }
    if (passed || DIREKT) return;
    var a = e.target.closest && e.target.closest("a[data-cta],a[data-join]");
    if (!a || !/chat\.whatsapp\.com/.test(a.href)) return;
    e.preventDefault(); e.stopImmediatePropagation();
    origin = a; open();
  }, true);
})();

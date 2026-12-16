/* THE TRIBE · Begrüßungs-Chat vor dem WhatsApp-Beitritt (Maik, 04.12.2026)
   Jeder Beitreten-Knopf (a[data-cta] auf /v2, a[data-join] auf /muenster/) öffnet erst einen kurzen Chat:
   Maik begrüßt (fester Text, kein Bot), fragt nach einer kurzen Vorstellung (freiwillig, mind. 15 Zeichen; seit 08.12.2026 daneben "Ohne Vorstellung beitreten", PostHog tribe_intro_skip).
   Die Antwort landet in Supabase tribe_community_intro (anonym nur Einfügen). Erst danach kommt der
   WhatsApp-Knopf; der löst den ursprünglichen Link samt bisherigem Tracking aus (PostHog whatsapp_cta_click,
   Meta-Lead nur bei Anzeigen-Besuchern). PostHog: tribe_intro_open, tribe_intro_sent.
   Ausnahme seit 16.12.2026: Besucher aus einer Anzeige (fbclid im Link) sehen keinen Chat, der Knopf geht direkt zu WhatsApp.
   Einbinden: <script src="…/tribe-intro.js" data-seite="v7-onepager" defer></script> */
(function () {
  var me = document.currentScript, SEITE = (me && me.dataset.seite) || location.pathname;
  var SB = "https://ykleosfvtqcmqxqihnod.supabase.co";
  var KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlrbGVvc2Z2dHFjbXF4cWlobm9kIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDA5MzQ0NjIsImV4cCI6MjA1NjUxMDQ2Mn0.70wsZ-c7poYFnbTyXbKrG0b6YPSe-BonMN6kjZ2a2Wo";
  var DS = (me && me.src ? me.src.replace(/[^/]*$/, "") : "") + "datenschutz.html#community-intro";
  var LOGO = (me && me.src ? me.src.replace(/[^/]*$/, "") : "") + "blinddate/logo-klein.png";
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var q = new URLSearchParams(location.search);
  var passed = false, started = false, sent = false, origin = null;
  // Seit 16.12.2026 (Maik): Besucher aus einer Anzeige (fbclid im Link) gehen ohne Chat direkt zu WhatsApp.
  // Grund: 43 % brachen im Chat ab, und Meta bekam fuer sie keinen Beitritt gemeldet. Organisch bleibt der Chat.
  // Instagram haengt auch an Bio-Links manchmal ein fbclid an - Links mit quelle= (z. B. Profil) gelten darum immer als organisch.
  var OHNE_CHAT = !!q.get("fbclid") && !q.get("quelle");
  try { window.posthog && posthog.register({ intro_chat: OHNE_CHAT ? "aus_anzeige" : "an" }); } catch (e) {}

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
    "@media(prefers-reduced-motion:reduce){.ti-box,.ti-m,.ti-go{animation:none}.ti-m.typing i{animation:none}}";
  document.head.appendChild(css);

  var box = document.createElement("div");
  box.className = "ti"; box.hidden = true;
  box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-labelledby", "ti-name");
  box.innerHTML =
    '<div class="ti-box"><div class="ti-head"><img src="' + LOGO + '" alt="" width="44" height="44"><div><b id="ti-name">Maik · THE TRIBE</b><small>● online</small></div>' +
    '<button class="ti-x" type="button" aria-label="Schließen">×</button></div>' +
    '<div class="ti-log" aria-live="polite"></div>' +
    '<form class="ti-f" hidden novalidate><label for="ti-text" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Stell dich kurz vor</label>' +
    '<textarea id="ti-text" maxlength="1000" placeholder="z. B. Ich bin Lena, 29, neu in der Stadt, arbeite in der Pflege. Hab Lust auf Konzerte und neue Leute, Freitag bin ich dabei."></textarea>' +
    '<p class="ti-err" role="alert"></p>' +
    '<div class="ti-row"><small>Liest nur Maik. <a href="' + DS + '" target="_blank" rel="noopener">Datenschutz</a></small><button class="ti-send" type="submit">Senden</button></div>' +
    '<a class="ti-go ti-skip" href="#">Ohne Vorstellung beitreten →</a></form></div>';
  function mount() { document.body.appendChild(box); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);

  var log = box.querySelector(".ti-log"), form = box.querySelector(".ti-f"), ta = box.querySelector("textarea"),
      err = box.querySelector(".ti-err"), btn = box.querySelector(".ti-send");
  function wait(ms) { return new Promise(function (r) { setTimeout(r, calm.matches ? 0 : ms); }); }
  function say(text, pause) {
    var t = document.createElement("div"); t.className = "ti-m typing"; t.innerHTML = "<i></i><i></i><i></i>";
    log.appendChild(t); log.scrollTop = log.scrollHeight;
    return wait(pause || 700).then(function () { t.className = "ti-m"; t.textContent = text; log.scrollTop = log.scrollHeight; return wait(250); });
  }
  function open() {
    box.hidden = false; box.classList.add("open"); document.body.style.overflow = "hidden";
    if (started) { if (!sent) ta.focus(); return; }
    started = true;
    say("Hey, schön, dass du da bist! Ich bin Maik, ich hab THE TRIBE gegründet.", 500)
      .then(function () { return say("Bei uns treffen sich Leute, die wirklich rausgehen: jeden Freitag Weekend Starter, dazu Dinner, Konzerte und spontane Abende.", 1100); })
      .then(function () { return say("Magst du dich kurz vorstellen? Wer bist du, was machst du, und worauf hast du Lust? Wenn nicht, kannst du auch direkt rein.", 1000); })
      .then(function () { form.hidden = false; ta.focus({ preventScroll: true }); log.scrollTop = log.scrollHeight; });
    cap("tribe_intro_open", { cta_location: origin && (origin.getAttribute("data-cta") || origin.getAttribute("data-join")) });
  }
  function close() { box.classList.remove("open"); box.hidden = true; document.body.style.overflow = ""; }
  box.querySelector(".ti-x").addEventListener("click", close);
  box.addEventListener("click", function (e) { if (e.target === box) close(); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && box.classList.contains("open")) close(); });

  // Join without an intro: same original link and tracking as after the intro
  box.querySelector(".ti-skip").addEventListener("click", function (ev) {
    ev.preventDefault();
    cap("tribe_intro_skip", { cta_location: origin && (origin.getAttribute("data-cta") || origin.getAttribute("data-join")) });
    passed = true; close();
    if (origin) origin.click();
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = ta.value.trim(); err.textContent = "";
    if (text.length < 15) { err.textContent = "Erzähl noch ein bisschen mehr, ein, zwei Sätze reichen."; return; }
    btn.disabled = true; btn.textContent = "…";
    var cta = origin && (origin.getAttribute("data-cta") || origin.getAttribute("data-join"));
    fetch(SB + "/rest/v1/tribe_community_intro", {
      method: "POST",
      headers: { apikey: KEY, Authorization: "Bearer " + KEY, "Content-Type": "application/json", Prefer: "return=minimal" },
      body: JSON.stringify({ stadt: city(), text: text, cta: (cta || "").slice(0, 40) || null, seite: String(SEITE).slice(0, 40),
        utm_content: (q.get("utm_content") || "").slice(0, 80) || null, ueber_anzeige: !!q.get("fbclid") })
    }).then(function (r) { if (!r.ok) throw 0; }).then(function () {
      sent = true; form.hidden = true;
      var m = document.createElement("div"); m.className = "ti-m me"; m.textContent = text; log.appendChild(m);
      cap("tribe_intro_sent", { laenge: text.length, cta_location: cta });
      return say("Danke dir! Freu mich, dich kennenzulernen.", 700)
        .then(function () { return say("Eine Bitte: Stell dich in der Gruppe kurz vor, mit Name, was du machst und worauf du Lust hast. Dann kennen dich alle schon beim ersten Treffen.", 1100); })
        .then(function () {
          var go = document.createElement("a"); go.className = "ti-go"; go.href = origin ? origin.href : "#"; go.textContent = "Jetzt in die Community →";
          go.addEventListener("click", function (ev) {
            ev.preventDefault(); passed = true; close();
            if (origin) origin.click();   // löst den Original-Link inkl. bisherigem Tracking aus
          });
          log.appendChild(go); log.scrollTop = log.scrollHeight; go.focus({ preventScroll: true });
        });
    }).catch(function () { err.textContent = "Das hat gerade nicht geklappt. Versuch es bitte noch einmal."; btn.disabled = false; btn.textContent = "Senden"; });
  });

  // Vor allen anderen Klick-Handlern abfangen (Capture-Phase am Dokument)
  document.addEventListener("click", function (e) {
    if (passed || OHNE_CHAT) return;
    var a = e.target.closest && e.target.closest("a[data-cta],a[data-join]");
    if (!a || !/chat\.whatsapp\.com/.test(a.href)) return;
    e.preventDefault(); e.stopImmediatePropagation();
    origin = a; open();
  }, true);
})();

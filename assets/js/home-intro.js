/* Home intro video: desktop only, once per session, sound on.
   Autoplay is attempted unmuted. If the browser's autoplay policy
   blocks it, a "Play with sound" button is shown over the poster --
   the video is never silently muted. ?intro=1 forces a replay
   (testing), ?intro=0 suppresses it. */
(function () {
  "use strict";
  var overlay = document.getElementById("home-intro");
  if (!overlay) return;
  var video = document.getElementById("home-intro-video");
  var skip = document.getElementById("home-intro-skip");
  var playBtn = document.getElementById("home-intro-play");
  var KEY = "babb-intro-seen";
  var params = new URLSearchParams(window.location.search);
  var force = params.get("intro") === "1";

  function eligible() {
    if (params.get("intro") === "0") return false;
    if (!window.matchMedia("(min-width: 1024px) and (hover: hover) and (pointer: fine)").matches) return false;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return false;
    var conn = navigator.connection;
    if (conn && (conn.saveData || /^(slow-)?2g$/.test(conn.effectiveType || ""))) return false;
    if (!force) {
      try { if (window.sessionStorage.getItem(KEY)) return false; } catch (e) { /* private mode: still show once */ }
    }
    return true;
  }
  if (!eligible()) { overlay.remove(); return; }

  try { window.sessionStorage.setItem(KEY, "1"); } catch (e) {}

  var main = document.getElementById("main");
  var footer = document.querySelector("footer");
  var dismissed = false;
  var guard = null;

  function setTop() {
    var bar = document.getElementById("sysbar");
    var top = bar ? Math.round(bar.getBoundingClientRect().bottom) : 34;
    overlay.style.setProperty("--home-intro-top", top + "px");
  }

  function dismiss() {
    if (dismissed) return;
    dismissed = true;
    window.clearTimeout(guard);
    window.removeEventListener("resize", setTop);
    document.removeEventListener("keydown", onKey);
    try { video.pause(); } catch (e) {}
    overlay.classList.add("is-blinking-out");
    window.setTimeout(function () {
      overlay.remove();
      document.documentElement.classList.remove("home-intro-active");
      if (main) { main.inert = false; }
      if (footer) { footer.inert = false; }
      if (main && document.activeElement === document.body) {
        main.setAttribute("tabindex", "-1");
        main.focus({ preventScroll: true });
      }
    }, 500);
  }

  function onKey(event) {
    if (event.key === "Escape") dismiss();
  }

  function startPlayback() {
    video.muted = false; /* sound on, always; never silently mute */
    var attempt = video.play();
    if (attempt && attempt.catch) {
      attempt.catch(function () {
        /* Autoplay policy blocked unmuted playback: offer the
           explicit sound-on affordance over the poster. */
        playBtn.hidden = false;
        playBtn.focus({ preventScroll: true });
      });
    }
  }

  playBtn.addEventListener("click", function () {
    playBtn.hidden = true;
    startPlayback();
    skip.focus({ preventScroll: true });
  });
  skip.addEventListener("click", dismiss);
  video.addEventListener("ended", dismiss); /* blinks out after the final dot */
  video.addEventListener("playing", function () {
    window.clearTimeout(guard);
    guard = window.setTimeout(dismiss, 35000);
  });
  video.addEventListener("error", dismiss, true);
  document.addEventListener("keydown", onKey);
  window.addEventListener("resize", setTop);

  /* Fail-safe: never trap the visitor behind a stalled intro. */
  guard = window.setTimeout(dismiss, 45000);

  setTop();
  video.poster = video.dataset.poster;
  video.src = video.dataset.src;
  overlay.hidden = false;
  document.documentElement.classList.add("home-intro-active");
  if (main) { main.inert = true; }
  if (footer) { footer.inert = true; }
  skip.focus({ preventScroll: true });
  startPlayback();
})();

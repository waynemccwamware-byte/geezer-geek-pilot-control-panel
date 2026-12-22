/* GeezerGeek Pilot full-screen helper v1.1 (21-Dec-2026). The one copy, loaded by each app served under the Control Panel's own address.
 * In the Home Screen app there is no browser bar, so:
 *  1. a file made on the page (KML, X-Plane zip, video) goes to the iOS share sheet (Save to Files, AirDrop, Mail) instead of
 *     a download, which can open the file over the app with no way back (WebKit bug 290847);
 *  2. expanded maps keep clear of the status bar and the home indicator.
 * In a browser tab this does nothing. */
(function () {
  'use strict';
  var home = navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
  if (!home || window.top !== window) return;   // not inside another app's preview pop-up
  // v1.1: the share sheet is for iPhone and iPad only; computers and Android save files normally
  var IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  document.documentElement.classList.add('ggp-home');
  var st = document.createElement('style');
  st.textContent =
    'html.ggp-home .map3d.big, html.ggp-home .map.big{ top:env(safe-area-inset-top, 0px) !important; bottom:auto !important;' +
    ' height:calc(100dvh - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px)) !important; box-shadow:0 0 0 120px #10141a; }' +
    '.ggp-save{ position:fixed; z-index:6000; left:50%; transform:translateX(-50%); bottom:calc(env(safe-area-inset-bottom, 0px) + 24px);' +
    ' padding:12px 18px; border:0; border-radius:20px; background:#f5a623; color:#10141a; font:600 15px "IBM Plex Sans", system-ui, sans-serif; }';
  document.head.appendChild(st);
  var L = function (en, es) { return window.ggpLang && window.ggpLang.es ? es : en; };
  var share = function (file) { return navigator.share({ files: [file] }); };
  // iOS only opens the share sheet right after a tap; when building the file took too long, offer a button for a fresh tap.
  function offer(file) {
    var old = document.querySelector('.ggp-save'); if (old) old.remove();
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'ggp-save'; b.textContent = L('Save ', 'Guardar ') + file.name;
    b.onclick = function () { share(file).then(function () { b.remove(); }, function () { b.remove(); }); };
    document.body.appendChild(b);
  }
  if (IOS) document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[download][href^="blob:"]');
    if (!a || !navigator.canShare) return;
    var probe = new File(['x'], a.download || 'file', { type: 'application/octet-stream' });
    if (!navigator.canShare({ files: [probe] })) return;
    e.preventDefault(); e.stopPropagation();
    var name = a.download || 'file';
    fetch(a.href).then(function (r) { return r.blob(); }).then(function (b) {
      var f = new File([b], name, { type: b.type || 'application/octet-stream' });
      if (!navigator.canShare({ files: [f] })) f = new File([b], name, { type: 'application/octet-stream' });
      return share(f).catch(function (err) { if (!err || err.name !== 'AbortError') offer(f); });
    });
  }, true);
})();

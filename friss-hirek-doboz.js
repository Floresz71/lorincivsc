/* Friss internetes hírek doboz – csak akkor látszik, ha van friss hír */
(function () {
  var NAPOK = 3; // ennyi napig számít frissnek (0 = csak a mai)
  var hirek = [];

  function napKora(datum) {
    var d = new Date(datum), ma = new Date();
    if (isNaN(d)) return Infinity;
    return Math.round((ma.setHours(0, 0, 0, 0) - d.setHours(0, 0, 0, 0)) / 864e5);
  }

  function elem(tag, szoveg, stilus) {
    var e = document.createElement(tag);
    if (szoveg) e.textContent = szoveg;
    if (stilus) e.style.cssText = stilus;
    return e;
  }

  function rajzol() {
    var hely = document.getElementById('friss-net-hirek');
    if (!hely || hely.firstChild || !hirek.length) return;
    var doboz = elem('section', '', 'margin:16px 0;padding:14px 16px;border:1px solid rgba(128,128,128,.35);border-radius:8px;text-align:left');
    doboz.appendChild(elem('h3', 'Friss hírek az internetről', 'margin:0 0 4px'));
    hirek.forEach(function (h) {
      var sor = elem('p', '', 'margin:10px 0 0;line-height:1.4');
      var a = elem('a', h.cim, 'color:inherit;font-weight:600;overflow-wrap:anywhere');
      a.href = h.link; a.target = '_blank'; a.rel = 'noopener';
      sor.appendChild(a);
      var datum = new Date(h.datum).toLocaleDateString('hu-HU');
      sor.appendChild(elem('small', 'Forrás: ' + h.forras + ', ' + datum, 'display:block;opacity:.75'));
      doboz.appendChild(sor);
    });
    hely.appendChild(doboz);
  }

  function betolt(fajl) {
    return fetch(fajl + '?t=' + Date.now())
      .then(function (r) { return r.ok ? r.json() : []; })
      .catch(function () { return []; });
  }

  Promise.all([betolt('friss_hirek.json'), betolt('kezi_hirek.json')]).then(function (l) {
    var latott = {};
    hirek = l[0].concat(l[1]).filter(function (h) {
      var kor = napKora(h.datum);
      if (!h.cim || !/^https?:\/\//.test(h.link) || kor < 0 || kor > NAPOK || latott[h.link]) return false;
      return (latott[h.link] = true);
    }).sort(function (a, b) { return new Date(b.datum) - new Date(a.datum); }).slice(0, 8);
    rajzol();
    // az oldal JavaScripttel épül fel, ezért újrarajzoljuk, ha a hely később jelenik meg
    new MutationObserver(rajzol).observe(document.body, { childList: true, subtree: true });
  });
})();

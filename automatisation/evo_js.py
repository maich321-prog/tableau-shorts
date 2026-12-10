"""Graphiques d'évolution (JS dans la page).
- « Normal » (par défaut) : du premier au dernier point, valeurs totales, zoom sur la courbe.
- 12h / 1j / 7j / 15j / 30j : axe gradué fixe, courbe = gain depuis le début de la période.
Chaque graphique a sa propre échelle (graduations « rondes » adaptées : vues, abonnés, likes, commentaires).
"""

EVO_JS = r"""
<script>
(function(){
const H = JSON.parse(document.getElementById('hist-data').textContent); // [[t_ms, vues, abonnés, likes, coms], ...]
const M = [["Vues",1],["Abonnés",2],["J'aime",3],["Commentaires",4]];
// « Depuis dernière publi » = depuis la sortie de 13h (heure de référence de toutes les chaînes), pas le dernier clip publié
const LP = (() => { const n = new Date(), d = new Date(n); d.setHours(13,0,0,0); if (n < d) d.setDate(d.getDate()-1); return d.getTime(); })();
const R = {"normal":"depuis le début","pub":"depuis 13h","per":"de 13h à 13h","12h":"12 h","1j":"1 jour","7j":"7 jours","15j":"15 jours","30j":"30 jours"};
// Période (Moha, 01/12) : menu « Période » = une journée de 13h à 13h le lendemain : hier, avant-hier, puis les dates (7 max)
const perSel = document.getElementById("evo-per");
let perOff = 1; // 1 = hier (13h hier → 13h aujourd'hui), 2 = avant-hier, ...
const p2 = x => String(x).padStart(2,"0"), jj = n => { const d = new Date(LP - n*864e5); return p2(d.getDate())+"/"+p2(d.getMonth()+1); };
const perLab = n => n===1 ? "Hier ("+jj(1)+")" : n===2 ? "Avant-hier ("+jj(2)+")" : "Le "+jj(n);
const hierBtn = document.getElementById("evo-hier");
if (hierBtn) hierBtn.addEventListener("click", () => { perOff = 1; cur = "per"; try { localStorage.setItem("evo-range2", cur); localStorage.setItem("evo-per", 1); } catch(e) {} draw(); });
const perBtn = perSel && perSel.querySelector(".pbtn"), perList = perSel && perSel.querySelector(".plist");
if (perSel) {
  perList.innerHTML = [2,3,4,5,6,7].map(n => `<div class="pit" data-n="${n}">${perLab(n)}</div>`).join("");
  perBtn.addEventListener("click", ev => { ev.stopPropagation(); perSel.classList.toggle("open"); });
  document.addEventListener("click", () => perSel.classList.remove("open"));
}
let cur = "pub";
try { const s = localStorage.getItem("evo-range2"); if (R[s] && s !== "normal") cur = s; } catch(e) {}
const fmt = n => Math.round(n).toLocaleString("fr-FR");
const short = n => Math.abs(n) >= 1e6 ? (n/1e6).toLocaleString("fr-FR",{maximumFractionDigits:1})+" M" : Math.abs(n) >= 1e4 ? Math.round(n/1e3)+" k" : fmt(n);
const pad = n => String(n).padStart(2,"0");
function niceStep(range){ // pas « rond » : 1, 2, 5, 10, 20, 50...
  const raw = Math.max(range, 1) / 4, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p;
  return Math.max(1, (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p);
}
function bounds(r){
  const now = new Date(), d0 = new Date(now); d0.setHours(0,0,0,0);
  if (r === "normal") {
    const S = H.length ? H[0][0] : now.getTime() - 3600e3, E = Math.max(H.length ? H[H.length-1][0] : now.getTime(), S + 3600e3);
    const span = (E - S) / 3600e3;
    return [new Date(S), new Date(E), span <= 36 ? Math.max(1, Math.ceil(span/6)) : Math.max(1, Math.ceil(span/24/6)), span <= 36 ? "h" : "d", true];
  }
  if (r === "pub") { // de la dernière mise en ligne jusqu'à maintenant
    const S = LP || now.getTime() - 3600e3, E = Math.max(now.getTime(), S + 3600e3), span = (E - S) / 3600e3;
    return [new Date(S), new Date(E), span <= 36 ? Math.max(1, Math.ceil(span/6)) : Math.max(1, Math.ceil(span/24/6)), span <= 36 ? "h" : "d", false];
  }
  if (r === "per") {
    const S = LP - perOff*864e5, E = S + 864e5;
    const span = (E - S) / 3600e3;
    return [new Date(S), new Date(E), span <= 36 ? Math.max(1, Math.ceil(span/6)) : Math.max(1, Math.ceil(span/24/6)), span <= 36 ? "h" : "d", false];
  }
  if (r === "12h") { const s = new Date(d0); if (now.getHours() >= 12) s.setHours(12); const e = new Date(s); e.setHours(s.getHours()+12); return [s,e,2,"h",false]; }
  if (r === "1j") { const e = new Date(d0); e.setDate(e.getDate()+1); return [d0,e,3,"h",false]; }
  const n = parseInt(r), s = new Date(d0); s.setDate(s.getDate()-(n-1)); const e = new Date(d0); e.setDate(e.getDate()+1);
  return [s,e, n===7?1:(n===15?2:5), "d", false];
}
function ticks(s,e,step,unit,auto){
  const out = [], t = new Date(s);
  if (auto) { if (unit==="h") t.setMinutes(0,0,0), t.setHours(t.getHours()+1); else t.setHours(0,0,0,0), t.setDate(t.getDate()+1); }
  while (t.getTime() <= e.getTime()) {
    const isEnd = t.getTime() === e.getTime() && !auto;
    let txt = unit==="h" ? (isEnd && t.getHours()===0 ? "24h" : pad(t.getHours())+"h") : pad(t.getDate())+"/"+pad(t.getMonth()+1);
    if (auto && unit==="h" && t.getHours()===0) txt = pad(t.getDate())+"/"+pad(t.getMonth()+1);
    out.push([t.getTime(), txt]);
    if (unit==="h") t.setHours(t.getHours()+step); else t.setDate(t.getDate()+step);
  }
  return out;
}
function draw(){
  const [s,e,step,unit,auto] = bounds(cur), S = s.getTime(), E = e.getTime();
  const W=600, Hh=200, L=46, Rm=14, T=12, B=26, now = Date.now();
  document.querySelectorAll(".rg button").forEach(b => b.classList.toggle("on", b.dataset.r===cur));
  if (perSel) { perBtn.textContent = perLab(Math.max(perOff,2)) + " ▾"; perBtn.classList.toggle("on", cur === "per" && perOff >= 2); hierBtn.classList.toggle("on", cur === "per" && perOff === 1); perList.querySelectorAll(".pit").forEach(x => x.classList.toggle("sel", cur === "per" && +x.dataset.n === perOff)); }
  const from = auto ? "le début du suivi" : cur==="per" ? pad(s.getDate())+"/"+pad(s.getMonth()+1)+" "+pad(s.getHours())+"h"+pad(s.getMinutes())+" jusqu'au "+pad(e.getDate())+"/"+pad(e.getMonth()+1)+" "+pad(e.getHours())+"h"+pad(e.getMinutes()) : cur==="pub" ? "la publication de 13h (" + pad(s.getDate())+"/"+pad(s.getMonth()+1)+")" : unit==="h" ? (s.getHours()===0 ? "minuit" : "midi") : "le " + pad(s.getDate())+"/"+pad(s.getMonth()+1);
  document.getElementById("evo-sub").textContent = (auto ? "Totaux, " : (cur==="per" ? "Gagné du " : "Gagné depuis ") + from + " · ") + "période : " + R[cur];
  let html = ""; const CH = [];
  for (const [lab, k] of M) {
    let pts = [], base = 0;
    if (auto) {
      pts = H.map(p => [p[0], p[k]]);
      base = pts.length ? pts[0][1] : 0;
    } else {
      const before = H.filter(p => p[0] <= S), inside = H.filter(p => p[0] > S && p[0] <= E);
      base = before.length ? before[before.length-1][k] : (inside.length ? inside[0][k] : 0);
      if (before.length) pts.push([S, 0]);
      for (const p of inside) pts.push([p[0], p[k]-base]);
    }
    // Chiffre en gros = total à la FIN de la période choisie (Moha, 01/12), pas le total d'aujourd'hui
    const last = auto || !pts.length ? (H.length ? H[H.length-1][k] : 0) : base + pts[pts.length-1][1];
    const gain = pts.length ? (auto ? pts[pts.length-1][1] - pts[0][1] : pts[pts.length-1][1]) : 0;
    // échelle propre à CE graphique : on zoome sur ses valeurs, graduations rondes
    const vals = pts.map(p => p[1]);
    let vmin = vals.length ? Math.min(...vals) : 0, vmax = vals.length ? Math.max(...vals) : 1;
    if (!auto) vmin = Math.min(0, vmin);
    const st = niceStep(vmax - vmin);
    let lo = Math.floor(vmin / st) * st, hi = Math.ceil(vmax / st) * st;
    if (vmax === vmin) { lo = vmin - st; hi = vmax + st; }  // valeur qui ne bouge pas : ligne au milieu
    if (hi === lo) hi = lo + st;
    if (hi - vmax < st * 0.15) hi += st;
    if (auto && lo < 0) lo = 0;
    const X = t => L + (W-L-Rm)*(t-S)/((E-S)||1), Y = v => T + (Hh-T-B)*(1-(v-lo)/((hi-lo)||1));
    let g = "";
    for (let v = lo; v <= hi + 1e-9; v += st) {
      const y = Y(v).toFixed(1);
      g += `<line x1="${L}" x2="${W-Rm}" y1="${y}" y2="${y}" stroke="#ffffff" stroke-opacity="${v===0 && !auto ? .22 : .07}"/>`;
      g += `<text x="${L-8}" y="${(+y+4).toFixed(1)}" text-anchor="end" class="tk">${auto ? short(v) : (v>0?"+":"")+short(v)}</text>`;
    }
    for (const [t,txt] of ticks(s,e,step,unit,auto)) {
      const x = X(t).toFixed(1);
      g += `<line x1="${x}" x2="${x}" y1="${T}" y2="${Hh-B}" stroke="#ffffff" stroke-opacity=".05"/>`;
      const anchor = t===S ? "start" : (t===E ? "end" : "middle");
      g += `<text x="${x}" y="${Hh-8}" text-anchor="${anchor}" class="tk">${txt}</text>`;
    }
    if (!auto && now > S && now < E) g += `<line x1="${X(now).toFixed(1)}" x2="${X(now).toFixed(1)}" y1="${T}" y2="${Hh-B}" stroke="#4ade80" stroke-opacity=".55" stroke-dasharray="3 4"/>`;
    if (pts.length >= 2) {
      const line = pts.map(p => X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1)).join(" ");
      const yb = Y(lo).toFixed(1);
      const a = `${X(pts[0][0]).toFixed(1)},${yb} ${line} ${X(pts[pts.length-1][0]).toFixed(1)},${yb}`;
      g += `<polygon points="${a}" fill="url(#ga)"/><polyline points="${line}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>`;
      const lp = pts[pts.length-1];
      g += `<circle cx="${X(lp[0]).toFixed(1)}" cy="${Y(lp[1]).toFixed(1)}" r="5" fill="#fff"/>`;
    } else {
      g += `<text x="${(L+W-Rm)/2}" y="${(Hh-B)/2+T}" text-anchor="middle" class="tk">pas encore assez de points sur cette période</text>`;
    }
    CH.push({lab, pts, base, auto, X, Y, S, E, W, Hh, T, B, L, Rm});
    g += `<g class="hv" style="display:none;pointer-events:none"><line y1="${T}" y2="${Hh-B}" stroke="#fff" stroke-opacity=".45" stroke-dasharray="2 3"/><circle r="5" fill="#4ade80" stroke="#0b0d12" stroke-width="2"/></g>`;
    const cls = gain >= 0 ? "up" : "down";
    html += `<div class="chart" style="position:relative"><div class="ch-h"><span>${lab}</span>${auto ? "" : `<small style="margin-left:auto;margin-right:8px;font-size:12px;color:#97a0b3;white-space:nowrap" title="au début de la période">début ${fmt(base)} →</small>`}<b>${fmt(last)}</b><em class="${cls}">${gain>=0?"+":"−"}${fmt(Math.abs(gain))}</em></div>`
      + `<svg viewBox="0 0 ${W} ${Hh}" preserveAspectRatio="none" role="img" aria-label="${lab} : ${gain>=0?"+":"−"}${fmt(Math.abs(gain))}, ${R[cur]}">`
      + `<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>${g}</svg><div class="tip" style="display:none;position:absolute;pointer-events:none;background:#0b0d12f2;border:1px solid #ffffff30;border-radius:8px;padding:5px 9px;font-size:12px;line-height:1.35;white-space:nowrap;z-index:5"></div></div>`;
  }
  document.getElementById("charts").innerHTML = html;
  // Survol (Moha, 30/11) : la souris montre où on en était à ce moment-là
  const JOURS = ["dim.","lun.","mar.","mer.","jeu.","ven.","sam."];
  document.querySelectorAll("#charts .chart").forEach((box, i) => {
    const c = CH[i], svg = box.querySelector("svg"), hv = svg.querySelector(".hv"), tip = box.querySelector(".tip");
    const hide = () => { hv.style.display = "none"; tip.style.display = "none"; };
    const move = ev => {
      if (c.pts.length < 1) return hide();
      const r = svg.getBoundingClientRect(), cx = (ev.touches ? ev.touches[0].clientX : ev.clientX);
      const xs = (cx - r.left) / r.width * c.W;
      const t = c.S + (xs - c.L) / (c.W - c.L - c.Rm) * (c.E - c.S);
      // Survol heure par heure (Moha, 07/12 ; le tableau se refait 1 fois par heure) : 18h, 19h… ; « + » = gagné pendant l'heure d'avant
      const P = c.pts, M = 36e5, t0 = P[0][0], t1 = P[P.length-1][0];
      const at = T => { if (T <= t0) return P[0][1]; if (T >= t1) return P[P.length-1][1];
        for (let j = 1; j < P.length; j++) if (P[j][0] >= T) { const [xa,ya] = P[j-1], [xb,yb] = P[j]; return xb === xa ? yb : ya + (yb-ya) * (T-xa) / (xb-xa); } return P[P.length-1][1]; };
      let T = Math.round(t / M) * M;
      if (T < t0) T = Math.ceil(t0 / M) * M; if (T > t1) T = Math.floor(t1 / M) * M;
      if (T < t0 || T > t1) T = Math.abs(t - t0) < Math.abs(t - t1) ? t0 : t1;
      const v = Math.round(at(T)), vp = Math.round(at(T - M));
      const x = c.X(T), y = c.Y(v);
      hv.style.display = ""; const ln = hv.querySelector("line"), ci = hv.querySelector("circle");
      ln.setAttribute("x1", x); ln.setAttribute("x2", x); ci.setAttribute("cx", x); ci.setAttribute("cy", y);
      const d = new Date(T), dp = new Date(T - M), hm = z => pad(z.getHours()) + "h" + pad(z.getMinutes());
      const quand = `${JOURS[d.getDay()]} ${pad(d.getDate())}/${pad(d.getMonth()+1)} à ${hm(d)}`;
      const total = c.auto ? v : c.base + v;
      const gain = T - M < t0 ? null : v - vp;
      tip.innerHTML = `<div style="opacity:.7">${quand}</div><b>${fmt(total)}</b> ${c.lab.toLowerCase()}${gain === null ? "" : ` <span style="color:${gain>=0?"#4ade80":"#f87171"}">(${gain>=0?"+":"−"}${fmt(Math.abs(gain))} entre ${hm(dp)} et ${hm(d)})</span>`}`;
      tip.style.display = "";
      const px = x / c.W * r.width + (r.left - box.getBoundingClientRect().left), py = y / c.Hh * r.height + (r.top - box.getBoundingClientRect().top);
      const w = tip.offsetWidth, bw = box.clientWidth;
      tip.style.left = Math.min(Math.max(4, px - w / 2), bw - w - 4) + "px";
      tip.style.top = Math.max(0, py - tip.offsetHeight - 12) + "px";
    };
    svg.addEventListener("mousemove", move); svg.addEventListener("touchmove", move, {passive:true}); svg.addEventListener("touchstart", move, {passive:true});
    svg.addEventListener("mouseleave", hide); svg.addEventListener("touchend", hide);
  });
}
document.querySelectorAll(".rg button").forEach(b => b.addEventListener("click", () => {
  cur = b.dataset.r; try { localStorage.setItem("evo-range2", cur); } catch(e) {} draw();
}));
if (perSel) perList.querySelectorAll(".pit").forEach(x => x.addEventListener("click", () => { perOff = +x.dataset.n; perSel.classList.remove("open"); cur = "per"; try { localStorage.setItem("evo-range2", cur); localStorage.setItem("evo-per", perOff); } catch(e) {} draw(); }));
try { const o = +localStorage.getItem("evo-per"); if (o >= 1 && o <= 7) perOff = o; } catch(e) {}
// Record (Moha, 10/12) : la journée (13h → 13h le lendemain) où les chaînes ont gagné le plus de vues
(function(){
  const box = document.getElementById("evo-rec"); if (!box || H.length < 2) return;
  const at = T => { for (let j = 1; j < H.length; j++) if (H[j][0] >= T) { const a = H[j-1], b = H[j]; return b[0] === a[0] ? b[1] : a[1] + (b[1]-a[1]) * (T-a[0]) / (b[0]-a[0]); } return H[H.length-1][1]; };
  let best = null;
  for (let n = 1; n < 400; n++) { const S = LP - n*864e5; if (S < H[0][0]) break; const g = at(S + 864e5) - at(S); if (!best || g > best.g) best = {n, S, g}; }
  if (!best || best.g <= 0) return;
  const JR = ["dimanche","lundi","mardi","mercredi","jeudi","vendredi","samedi"], d = new Date(best.S);
  box.innerHTML = `🏆 <span>Meilleur jour : <strong>${JR[d.getDay()]} ${pad(d.getDate())}/${pad(d.getMonth()+1)}</strong></span><b>+${fmt(best.g)} vues</b>` + (best.n <= 7 ? `<small>voir ›</small>` : "");
  box.title = "Vues gagnées (toutes les chaînes) du " + pad(d.getDate())+"/"+pad(d.getMonth()+1) + " 13h au lendemain 13h";
  box.style.display = "";
  if (best.n <= 7) { box.classList.add("go"); box.addEventListener("click", () => { perOff = best.n; cur = "per"; try { localStorage.setItem("evo-range2", cur); localStorage.setItem("evo-per", perOff); } catch(e) {} draw(); }); }
})();
draw();
})();
</script>
"""

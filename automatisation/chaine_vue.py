"""Vue « chaîne » du tableau de bord (dessin de Moha, 29/11/2026).

Clic sur le nom d'une chaîne (« Objectif de vues par chaîne » ou en-tête de colonne) → une page s'ouvre par-dessus :
- le NOM de la chaîne en grand ;
- une carte par épisode, dans l'ordre (ép. 1, ép. 2, …) avec ses stats ;
- l'épisode publié le plus récemment est un peu plus grand que les autres ;
- contour doré pour le TOP épisode (celui qui a généré le plus de stats).
Échap, la croix ou un clic sur le fond ferment la vue.
"""
import json


def score(v):
    """« Le plus de stats » : vues d'abord, puis j'aime et commentaires."""
    return v["views"] + 10 * v["likes"] + 20 * v["comments"]


def data_json(data, look):
    out = {}
    for d in data:
        vids = sorted([v for v in d["videos"] if v["privacy"] == "public" or v["publishAt"]],  # on cache les vidéos privées non programmées
                      key=lambda v: v["publishAt"] or v["published"])  # ép. 1 → dernier
        pub = [v for v in vids if v["privacy"] == "public"]
        top = max(pub, key=score)["id"] if pub and max(score(v) for v in pub) > 0 else None
        last = pub[-1]["id"] if pub else None
        # « Jour N » seulement si chaque Short a son propre jour (Malik, Jace, Kai, Tiny Spoon City) ; sinon (Gorilles,
        # Island Of One : 2 Shorts par jour, certains sans « Day ») on numérote les épisodes, sans mélange (Moha, 05/12).
        jours = [v["day"] for v in vids]
        par_jour = bool(jours) and None not in jours and len(set(jours)) == len(jours)
        out[d["key"]] = {
            "name": d["name"], "handle": d["handle"], "c": look[d["key"]]["c"], "c2": look[d["key"]]["c2"],
            "subs": d["subs"], "views": d["views"],
            "top": top, "last": last,
            "eps": [{"id": v["id"], "t": v["title"], "day": v["day"] if par_jour else None, "p": v["privacy"],
                     "date": v["publishAt"] if v["privacy"] != "public" and v["publishAt"] else v["published"], "sched": bool(v["privacy"] != "public" and v["publishAt"]),
                     "v": v["views"], "l": v["likes"], "c": v["comments"],
                     "r": round(v["ret"]["pct"]) if v.get("ret") else None} for v in vids],
        }
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


CSS = """
.shn{all:unset;cursor:pointer;color:var(--txt);border-bottom:1px dashed #ffffff40}
.shn:hover,.shn:focus-visible{color:#fff;border-bottom-color:#fff}
.col header h2 .shn{border-bottom:none}
.chv{position:fixed;inset:0;z-index:50;background:#06080d;overflow:auto;overscroll-behavior:contain;padding:34px 22px 60px;display:none}
.chv.on{display:block}
.chv-in{max-width:1500px;margin:auto}
.chv-top{display:flex;align-items:center;gap:16px;margin-bottom:6px}
.chv-top img{width:64px;height:64px;border-radius:50%;border:3px solid var(--c)}
.chv h2{font-size:40px;font-weight:800;letter-spacing:-1px}
.chv-sub{color:var(--mut);font-size:14px;margin-bottom:26px}
.chv-x{margin-left:auto;background:#141821;border:1px solid var(--line);color:var(--txt);border-radius:12px;padding:8px 14px;font:600 14px Inter,system-ui;cursor:pointer}
.eps{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:16px;align-items:start;padding:8px 4px 18px}
.ep{background:var(--card);border:2px solid var(--line);border-radius:18px;overflow:hidden;color:inherit;text-decoration:none;transition:border-color .15s}
.ep:hover{border-color:var(--c)}
.ep.ep-last{outline:2px solid var(--c);outline-offset:2px}
.ep.ep-top{border-color:#f5c542;box-shadow:0 0 0 2px #f5c54255,0 0 26px #f5c54255}
.ep .th{aspect-ratio:9/12;background:#0f1320 center/cover no-repeat;position:relative}
.ep .badge{position:absolute;top:8px;left:8px;font-size:12px;font-weight:800;padding:3px 9px;border-radius:99px;background:#0b0d12cc}
.ep .badge.gold{background:#f5c542;color:#1a1300}
.ep .badge.new{left:auto;right:8px;background:var(--c);color:#fff}
.ep .bd{padding:10px 12px 12px}
.ep .tt{font-size:13px;font-weight:700;line-height:1.3;height:34px;overflow:hidden;margin-bottom:8px}
.ep .dt{font-size:12px;color:var(--mut);margin-bottom:8px}
.ep .st{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.ep .st div{background:var(--card2);border-radius:9px;padding:6px 8px}
.ep .st span{display:block;font-size:11px;color:var(--mut)}
.ep .st b{font-size:16px}
.ep.ep-last .st b{font-size:19px}
"""

JS = r"""
<script>
(function(){
const CH = JSON.parse(document.getElementById("ch-data").textContent);
const box = document.getElementById("chv");
const n = x => Number(x||0).toLocaleString("fr-FR");
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const dd = s => { const d = new Date(s); return d.toLocaleDateString("fr-FR",{day:"2-digit",month:"2-digit"}) + " " + d.toLocaleTimeString("fr-FR",{hour:"2-digit",minute:"2-digit"}); };
function open(k){
  const c = CH[k]; if (!c) return;
  const logo = (document.querySelector(`[data-logo="${k}"]`) || {}).src || "";
  const cards = c.eps.map((e,i) => {
    const pub = e.p === "public", cls = ["ep", e.id === c.last ? "ep-last" : "", e.id === c.top ? "ep-top" : ""].join(" ");
    const lab = e.day ? "Jour " + e.day : "Ép. " + (i+1);
    return `<a class="${cls}" href="https://youtube.com/shorts/${e.id}" target="_blank">
      <div class="th"><img loading="lazy" decoding="async" src="https://i.ytimg.com/vi/${e.id}/hqdefault.jpg" alt="" style="width:100%;height:100%;object-fit:cover;display:block">
        <span class="badge${e.id === c.top ? " gold" : ""}">${e.id === c.top ? "🏆 " : ""}${lab}</span>
        ${e.id === c.last ? '<span class="badge new">Dernier</span>' : ""}</div>
      <div class="bd"><div class="tt">${esc(e.t)}</div>
        <div class="dt">${pub ? "en ligne · " + dd(e.date) : e.sched ? "programmé · " + dd(e.date) : "privé (pas programmé)"}</div>
        <div class="st"><div><span>Vues</span><b>${n(e.v)}</b></div><div><span>J'aime</span><b>${n(e.l)}</b></div>
          <div><span>Commentaires</span><b>${n(e.c)}</b></div><div><span>Rétention</span><b>${e.r == null ? "—" : e.r + " %"}</b></div></div></div></a>`;
  }).join("");
  box.style.setProperty("--c", c.c);
  box.innerHTML = `<div class="chv-in"><div class="chv-top">${logo ? `<img src="${logo}" alt="">` : ""}<div><h2>${esc(c.name)}</h2></div>
    <button class="chv-x" type="button">✕ Fermer</button></div>
    <div class="chv-sub">${esc(c.handle)} · ${n(c.subs)} abonnés · ${n(c.views)} vues · ${c.eps.length} Short(s)${c.top ? " · contour doré = top épisode" : ""}</div>
    <div class="eps">${cards || '<div class="muted">Aucun Short pour l’instant.</div>'}</div></div>`;
  box.classList.add("on"); document.body.style.overflow = "hidden";
  box.querySelector(".chv-x").onclick = close;
  history.replaceState(null, "", "#" + k);
}
function close(){ box.classList.remove("on"); document.body.style.overflow = ""; history.replaceState(null, "", location.pathname); }
document.querySelectorAll("[data-ch]").forEach(b => b.addEventListener("click", ev => { ev.preventDefault(); open(b.dataset.ch); }));
box.addEventListener("click", ev => { if (ev.target === box) close(); });
addEventListener("keydown", ev => { if (ev.key === "Escape" && box.classList.contains("on")) close(); });
if (location.hash && CH[location.hash.slice(1)]) open(location.hash.slice(1));
})();
</script>
"""

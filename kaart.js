// Opmaak van de afbeeldingen, 1080 × 1350. kaart(k, f) geeft HTML; f(pad) geeft het adres van een foto.
const KAART_CSS = `
.k{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Figtree,"Helvetica Neue",sans-serif;color:#161616;background:#F4F2ED}
.k *{box-sizing:border-box;margin:0}
.k h1{font-weight:600;font-size:70px;line-height:1.08;letter-spacing:-1.8px;text-wrap:balance}
.k .v{position:absolute;left:72px;right:72px;bottom:64px;display:flex;justify-content:space-between;font-size:28px;font-weight:500}
.k .v b{font-weight:700}
.k .vol{width:100%;height:100%;object-fit:cover;display:block}
.k .sch{position:absolute;inset:45% 0 0;background:linear-gradient(transparent,rgba(0,0,0,.28) 35%,rgba(0,0,0,.74))}
.k.op{color:#fff}.k.op h1{position:absolute;left:72px;right:120px;bottom:142px}
.k.kader img{position:absolute;left:72px;top:72px;width:936px;height:936px;object-fit:cover}
.k.kader h1{position:absolute;left:72px;right:72px;top:1056px;font-size:64px}
.k.boven img{display:block;width:1080px;height:1040px;object-fit:cover}
.k.boven h1{position:absolute;left:72px;right:72px;top:1088px;font-size:64px}
.k.tek h1{position:absolute;left:72px;right:72px;top:72px}
.k svg{position:absolute;inset:0}
.k.vn img{position:absolute;left:0;width:1080px;height:560px;object-fit:cover}
.k.vn span{position:absolute;left:72px;font-size:30px;font-weight:600;color:#fff;background:rgba(0,0,0,.55);padding:8px 18px}
.k.vn h1{position:absolute;left:72px;right:72px;top:1156px;font-size:58px}`;

const T = (x, y, s, t, o = {}) => `<text x="${x}" y="${y}" font-size="${s}" font-weight="${o.w || 500}" fill="${o.c || "#161616"}" text-anchor="${o.a || "start"}">${t}</text>`;
const SVG = i => `<svg width="1080" height="1350" viewBox="0 0 1080 1350">${i}</svg>`;
const ROOD = "#D9481C", BLAUW = "#1270B3", GRIJS = "#D8D3C8";

const TEKENING = {
  // Hoogtes op schaal: 3.030 W tegenover 1.022 W
  staven() {
    const b = 1200, h = 780, l = h * 1022 / 3030;
    return SVG(`<rect x="72" y="${b - h}" width="456" height="${h}" fill="${ROOD}"/><rect x="552" y="${b - l}" width="456" height="${l}" fill="${BLAUW}"/>`
      + T(104, b - h + 98, 84, "3.030 W", {w: 600, c: "#fff"}) + T(104, b - h + 150, 34, "klassieke ketel, 75/65 °C", {c: "#fff"})
      + T(584, b - l + 98, 84, "1.022 W", {w: 600, c: "#fff"}) + T(584, b - l + 150, 34, "warmtepomp, 45/40 °C", {c: "#fff"}));
  },
  vloer() {
    let r = "", f = "";
    for (let x = 416; x < 724; x += 18) r += `<rect x="${x}" y="780" width="8" height="20" fill="#F4F2ED"/>`;
    for (let x = 452; x < 690; x += 14) f += `<rect x="${x}" y="880" width="5" height="92" fill="${ROOD}"/>`;
    return SVG(`<rect y="780" width="1080" height="22" fill="#A67C52"/><rect y="802" width="1080" height="210" fill="${GRIJS}"/><rect y="1012" width="1080" height="150" fill="#8C877E"/>`
      + `<rect x="400" y="780" width="340" height="232" fill="#161616"/>${r}${f}<rect x="432" y="918" width="276" height="14" fill="#C98A5B"/>`
      + `<rect x="850" y="330" width="16" height="450" fill="#9CC7E3"/><rect x="838" y="318" width="40" height="14" fill="#161616"/><rect x="838" y="766" width="40" height="14" fill="#161616"/>`
      + T(820, 400, 32, "raam", {a: "end"}) + T(72, 920, 34, "chape", {w: 600}) + T(72, 1100, 34, "betonplaat", {w: 600, c: "#fff"})
      + `<path d="M570 760V600" stroke="#161616" stroke-width="3"/>` + T(570, 574, 34, "vloerput", {a: "middle", w: 600}));
  },
  // Zelfde voorkant, andere diepte
  type() {
    const toestel = (y, d, n, t) => `<rect x="72" y="${y}" width="470" height="300" fill="#fff" stroke="#161616" stroke-width="3"/>`
      + `<path d="M690 ${y - 26}V${y + 326}" stroke="#8C877E" stroke-width="10"/><rect x="700" y="${y}" width="${d}" height="300" fill="#fff" stroke="#161616" stroke-width="3"/>`
      + Array.from({length: n}, (_, i) => `<rect x="${716 + i * 46}" y="${y + 190}" width="30" height="84" fill="${ROOD}"/>`).join("") + T(307, y + 164, 40, t, {a: "middle", w: 600});
    return SVG(T(72, 340, 32, "voorkant") + T(690, 340, 32, "zijkant") + toestel(390, 62, 1, "lager type") + toestel(800, 154, 3, "hoger type"));
  },
  koelen() {
    const kol = (x, c, k, g, r) => T(x, 440, 38, k, {w: 600, c}) + T(x - 4, 580, 124, g, {w: 600, c}) + T(x, 634, 32, "°C water", {c})
      + r.map((t, i) => `<path d="M${x} ${726 + i * 124}H${x + 396}" stroke="${c}" stroke-opacity=".35" stroke-width="2"/>` + T(x, 786 + i * 124, 34, t, {c})).join("");
    return SVG(`<rect y="340" width="540" height="1010" fill="#D6E8F3"/><rect x="540" y="340" width="540" height="1010" fill="#0B4A75"/>`
      + kol(72, "#161616", "Light cooling", "16/18", ["enkele graden koeler", "geen condensafvoer", "Jaga Hybrid"]) + kol(612, "#fff", "Deep cooling", "7/12", ["vaste temperatuur", "met condensafvoer", "Jaga Briza"]));
  },
  pijpen() {
    const toestel = (y, l, t) => `<rect x="560" y="${y}" width="448" height="230" fill="#fff" stroke="#161616" stroke-width="3"/>` + T(784, y + 128, 40, t, {a: "middle", w: 600})
      + l.map(([dy, c]) => `<path d="M72 ${y + dy}H558" stroke="${c}" stroke-width="14"/>`).join("");
    return SVG(toestel(390, [[90, "#7A4A78"], [150, "#7A4A78"]], "2-pijps") + T(72, 672, 32, "Eén kring: warm of koud water")
      + toestel(790, [[45, ROOD], [85, ROOD], [150, BLAUW], [190, BLAUW]], "4-pijps") + T(72, 1072, 32, "Twee kringen: warm en koud apart"));
  }
};

function kaart(k, f) {
  const voet = `<div class="v"><b>kotallo.be</b><span>${k.bij || ""}</span></div>`, h = `<h1>${k.kop}</h1>`;
  const img = (p, c = "") => `<img class="${c}" src="${f(p)}" style="object-position:${k.pos || "50% 50%"}">`;
  if (k.stijl === "vol") return `<div class="k op">${img(k.foto, "vol")}<div class="sch"></div>${h}${voet}</div>`;
  if (k.stijl === "boven") return `<div class="k boven">${img(k.foto)}${h}${voet}</div>`;
  if (k.stijl === "kader") return `<div class="k kader">${img(k.foto)}${h}${voet}</div>`;
  if (k.stijl === "voorna") return `<div class="k vn">${img(k.foto)}${img(k.foto2).replace('style="', 'style="top:568px;')}<span style="top:474px">voor</span><span style="top:1042px">na</span>${h}${voet}</div>`;
  return `<div class="k tek">${TEKENING[k.stijl]()}${h}${k.stijl === "koelen" ? '<div class="v"><b>kotallo.be</b></div>' : voet}</div>`;
}

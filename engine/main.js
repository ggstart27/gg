import f1 from "@fontsource/rubik/files/rubik-cyrillic-900-normal.woff2";
import f2 from "@fontsource/rubik/files/rubik-latin-900-normal.woff2";
import { flatten, makeCaptions, oneWord, lowWord } from "./common.js";
import roblox from "./roblox.js";
import toon from "./toon.js";
import blocks from "./blocks.js";
import night from "./night.js";
const T = { roblox, toon, blocks, night };
window.init = async (proj, tl) => {
  for (const [f, r] of [[f1, "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116"], [f2, "U+0000-00FF,U+2000-206F"]]) {
    const ff = new FontFace("Rubik", `url(${f})`, { weight: "900", unicodeRange: r }); await ff.load(); document.fonts.add(ff);
  }
  const c = document.createElement("canvas"); c.width = 1080; c.height = 1920; document.body.append(c);
  const g = c.getContext("2d"), shots = flatten(proj, tl), cap = proj.caps === "low" ? lowWord(proj, tl) : proj.caps === "one" ? oneWord(proj, tl) : makeCaptions(tl), draw = T[proj.template](proj, tl, shots);
  window.shotTimes = shots.map((s) => [s.s, s.e]);
  window.frame = (t, q = 0.93) => {
    const s = shots.findLast((x) => x.s <= t) || shots[0];
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; draw(g, t, s); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; cap(g, t, undefined, s);
    return c.toDataURL("image/jpeg", q).slice(23);
  };
};

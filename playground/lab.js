"use strict";
const el = id => document.getElementById(id);
const english = "https://example.invalid/en/";
const vietnamese = "https://example.invalid/vi/";
const template = [
  '<html lang="en">',
  '<title>Tea trails in the hills</title>',
  '<meta name="description" content="Plan a walk through the tea gardens.">',
  '<meta name="robots" content="index, follow">',
  '<meta name="googlebot" content="index">',
  '<link rel="canonical" href="' + english + '">',
  '<link rel="alternate" hreflang="vi" href="' + vietnamese + '">'
];
const cases = [
  ["Search visibility", 3, 'content="noindex"', "NOINDEX", "The page blocks indexing", 'Set robots to "index, follow" or remove that tag. The English page is meant to be public.'],
  ["Canonical URL", 5, vietnamese, "CANONICAL_MISMATCH", "The canonical points elsewhere", "Use the English page as its own canonical URL. Set href to " + english],
  ["Page title", 1, "", "TITLE_MISSING_OR_AMBIGUOUS", "Give the page one title", "Add a single non-empty title element that describes the walk."],
  ["Page language", 0, "fr", "HTML_LANGUAGE_MISMATCH", "The language should be English", 'Set lang="en" on the opening html tag.'],
  ["Search description", 2, "", "DESCRIPTION_MISSING_OR_AMBIGUOUS", "Write a search description", 'Use one meta tag with name="description" and a short, non-empty content value.'],
  ["Googlebot override", 4, 'content="noindex"', "GOOGLEBOT_NOINDEX", "Googlebot sees a separate block", 'The general rule allows indexing. Remove the Googlebot tag or set its content to "index".'],
  ["Alternate language", 6, "de", "HREFLANG_EXPECTED_MISMATCH", "The Vietnamese alternate is missing", 'Use hreflang="vi" and point the alternate to ' + vietnamese]
];
const solved = new Set();
const source = el("source");
const selector = el("scenario");
let current = 0;
let report;
const clip = text => text.length > 120 ? text.slice(0,117) + "…" : text;
function initial(i) {
  const lines = template.slice();
  const [, row, change] = cases[i];
  const old = ['content="index, follow"', english, "", 'lang="en"', "", 'content="index"', 'hreflang="vi"'][i];
  const value = i === 3 ? 'lang="fr"' : i === 6 ? 'hreflang="de"' : change;
  lines[row] = old ? lines[row].replace(old, value) : "";
  return lines.join("\n");
}
// A deliberately small grammar. No HTML fragment is inserted into the DOM.
function parse(text) {
  const tags = [];
  for (const [index,line] of text.split("\n").entries()) {
    const raw = line.trim();
    if (!raw) continue;
    const title = raw.match(/^<title>([^<>]*)<\/title>$/i);
    const tag = raw.match(/^<(html|meta|link)((?:\s+[\w-]+="[^"<>]*")*)\s*\/?>$/i);
    if (!title && !tag) return {invalid:index+1};
    const attrs = Object.create(null);
    if (tag) {
      for (const pair of tag[2].matchAll(/([\w-]+)="([^"]*)"/g)) {
        const key = pair[1].toLowerCase();
        if (Object.hasOwn(attrs,key)) return {invalid:index+1};
        attrs[key] = pair[2];
      }
    }
    tags.push({type:title ? "title" : tag[1].toLowerCase(), text:title?.[1].trim(), attrs, line:index+1});
  }
  const find = (type, key, value) => tags.filter(t => t.type === type && (!key || t.attrs[key]?.toLowerCase() === value));
  const one = (list, test) => list.length === 1 && test(list[0]);
  const titles = find("title");
  const desc = find("meta","name","description");
  const robots = name => find("meta","name",name).filter(t => /(?:^|[\s,])(noindex|none)(?:$|[\s,])/i.test(t.attrs.content || ""));
  const checks = [
    [robots("robots"), list => !list.length],
    [find("link","rel","canonical"), list => one(list,t => t.attrs.href === english)],
    [titles, list => one(list,t => !!t.text)],
    [find("html"), list => one(list,t => t.attrs.lang?.toLowerCase() === "en")],
    [desc, list => one(list,t => !!t.attrs.content?.trim())],
    [robots("googlebot"), list => !list.length],
    [find("link","rel","alternate"), list => one(list,t => t.attrs.hreflang === "vi" && t.attrs.href === vietnamese)]
  ];
  const issues = [];
  checks.forEach(([list,pass],i) => {
    if (!pass(list)) issues.push({index:i,rule:cases[i][3],lines:list.map(t => t.line)});
  });
  return {issues, title:titles[0]?.text, description:desc[0]?.attrs.content};
}
function updatePreview(parsed) {
  el("previewTitle").textContent = clip(parsed.title || "No title");
  el("previewDesc").textContent = clip(parsed.description || "No description");
}
function feedback(status,heading,hint,ok=false) {
  el("verdict").textContent = status;
  el("verdict").classList.toggle("ok",ok);
  el("problem").textContent = heading;
  el("hint").textContent = hint;
  el("next").hidden = !ok;
  el("apply").disabled = ok;
  el("save").disabled = !report;
}
function check() {
  const parsed = parse(source.value);
  updatePreview(parsed);
  const rule = cases[current][3];
  const issues = parsed.issues || [];
  const state = parsed.invalid ? "INVALID" : !issues.length ? "VERIFIED" :
    issues.some(issue => issue.index !== current) ? "REGRESSION" : "UNRESOLVED";
  report = {format:"wgg-exercise/v1",exercise:rule,result:state,findings:issues,invalidLine:parsed.invalid || null};
  if (parsed.invalid) {
    feedback("Line " + parsed.invalid, "Check the tag format", "Use html, title, meta or link, one per line. Wrap attribute values in double quotes.");
  } else if (issues.length) {
    const first = issues.find(i => i.index !== current) || issues[0];
    const item = cases[first.index];
    const where = first.lines.length ? " · Line " + first.lines.join(", ") : "";
    feedback((state === "REGRESSION" ? "New issue" : "Needs a fix") + where, item[4], item[5] + (issues.length > 1 ? " Check again for more issues." : ""));
  } else {
    solved.add(current);
    feedback("Verified ✓", "The repair passes", "All seven checks pass for this example. You can download the result or try another exercise.",true);
    el("next").textContent = solved.size === cases.length ? "Explore again ↻" : "Next exercise →";
  }
  el("score").textContent = solved.size + " of 7 solved";
  el("meter").value = solved.size;
}
function reset() {
  current = Number(selector.value);
  source.value = initial(current);
  check();
}
cases.forEach(([name],i) => selector.add(new Option((i+1) + ". " + name,i)));
selector.addEventListener("change",reset);
el("reset").onclick = reset;
source.oninput = () => {
  report = null;
  updatePreview(parse(source.value));
  feedback("Edited", "Ready to check?", "Run the checks to see what changed.");
};
el("apply").onclick = () => {
  const lines = source.value.split("\n");
  const original = initial(current).split("\n");
  const index = cases[current][1];
  if (lines[index] !== original[index] || lines.length !== original.length) {
    feedback("Manual edit", "Keep your changes", "The example has moved. Edit it by hand or reset before applying the suggested fix.");
    return;
  }
  lines[index] = template[index];
  source.value = lines.join("\n");
  check();
};
el("check").onclick = check;
el("next").onclick = () => {
  let n = (current+1)%cases.length;
  while (solved.size < cases.length && solved.has(n)) n = (n+1)%cases.length;
  selector.value = String(n);
  reset();
  selector.focus();
};
el("save").onclick = () => {
  if (!report) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));
  const a = document.createElement("a");
  a.href = url;
  a.download = "wgg-exercise.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url),1000);
};
reset();

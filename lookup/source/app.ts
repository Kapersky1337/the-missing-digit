type Hit = [
  string,
  string,
  number,
  string,
  string,
  number,
  string,
  number,
  number,
];
const get = (id: string) => document.getElementById(id)!;
const [data, objects]: [Hit[], [number, number][]] = JSON.parse(
  get("records").textContent!,
);
const fmt = (n: number) => n.toLocaleString("en-US");
const base = "https://www.metmuseum.org/art/collection/search/";
const url = "https://kapersky1337.github.io/the-missing-digit/lookup/";
const search = get("search") as HTMLInputElement;
const byObject = new Map(objects);
const fold = (s: string) =>
  s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const index = data.map(([k, a, b, , c, d]) =>
  fold([a, c, k, k.slice(0, -1), b, d].join(" ")),
);
function change(drop: boolean) {
  get("last").classList.toggle("line-through", drop);
  get("last").classList.toggle("decoration-[4px]", drop);
  get("last").classList.toggle("opacity-50", drop);
  get("last").setAttribute("aria-hidden", String(drop));
  get("time").textContent = drop ? "22:20 UTC" : "12:05 UTC";
  get("change").textContent = drop ? "Restore 3" : "Drop the 3";
  get("name").textContent = drop ? "Myer Myers" : "Han Gan";
  get("role").textContent = drop ? "MAKER · 1157" : "ARTIST · 11573";
  const obj = drop ? 364 : 39901;
  const image = get("thumb") as HTMLImageElement;
  image.src = obj + ".jpg";
  image.alt = drop ? "Enlarge the silver basket" : "Enlarge the horse";
  (get("thumbLink") as HTMLAnchorElement).href = obj + ".jpg";
  (get("result") as HTMLAnchorElement).href = base + obj;
  get("result").textContent = drop
    ? "Basket, New York, 1770 to 1776"
    : "China, about 750";
  get("explain").textContent = drop
    ? "1157 passes the check. It belongs to Myer Myers, who made this silver basket over a thousand years later. What went wrong?"
    : "It’s June 14, 2021. The first file lists Han Gan as 11573. Keep this directory. Now try the number from the second file, released ten hours later.";
  get("change").onclick = () => change(!drop);
}
change(false);
const make = <K extends keyof HTMLElementTagNameMap>(
  k: K,
  cls: string,
  s = "",
) => {
  const el = document.createElement(k);
  el.className = cls;
  el.textContent = s;
  return el;
};
async function copy(el: HTMLElement, text: string) {
  const old = el.textContent;
  try {
    await navigator.clipboard.writeText(text);
    el.textContent = "Link copied";
    window.setTimeout(() => {
      el.textContent = old;
    }, 1700);
  } catch {
    const field = make("input", "w-full bg-white rounded p-2 mt-2 text-sm");
    field.value = text;
    field.readOnly = true;
    field.setAttribute("aria-label", "Copy link manually");
    el.after(field);
    field.select();
    field.onblur = () => field.remove();
  }
}
get("copy").onclick = () => copy(get("copy"), url);
function credit(
  id: string,
  artist: string,
  object: number,
  role: string,
  tag: string,
) {
  const cell = make("div", "min-w-0 [overflow-wrap:anywhere]");
  const link = make(
    "a",
    "block underline decoration-black/40 hover:decoration-black w-fit sm:text-xl font-medium",
    artist,
  );
  link.href = base + object;
  cell.append(
    make("p", "text-[11px] font-mono mb-2 text-[#5b534b]", tag + "  " + id),
    link,
    make(
      "p",
      "mt-1 text-sm text-[#58534b]",
      (role ? role + " · " : "") + "Object " + object,
    ),
  );
  return cell;
}
let filtered = data;
let visible = 0;
function render() {
  const batch = filtered.slice(visible, visible + 8);
  for (const [k, a, b, r, c, d, f, n, z] of batch) {
    const item = make("article", "py-5 border-b border-black/25");
    const cols = make("div", "grid grid-cols-[1fr_auto_1fr] gap-2 sm:gap-6");
    cols.append(
      credit(k, a, b, r, "BEFORE"),
      make("span", "pt-5 text-lg text-[#922b14]", "→"),
      credit(k.slice(0, -1), c, d, f, "LOOKUP"),
    );
    const meta = make(
      "div",
      "mt-4 text-[13px] flex flex-wrap gap-x-4 gap-y-2 items-baseline",
    );
    const share = make(
      "button",
      "underline underline-offset-4 text-[#842911] font-semibold",
      "Copy link",
    );
    share.setAttribute("aria-label", "Copy link for " + a);
    share.onclick = () => copy(share, url + "#id-" + k);
    meta.append(
      make(
        "span",
        "text-[#58534b]",
        fmt(n) +
          (n === 1 ? " object" : " objects") +
          " in 2021 · " +
          fmt(z) +
          " with same credit and short ID in 2026",
      ),
      share,
    );
    item.append(cols, meta);
    get("hits").append(item);
  }
  visible += batch.length;
  get("more").hidden = filtered.length <= visible;
  get("count").textContent = filtered.length
    ? fmt(visible) +
      " of " +
      fmt(filtered.length) +
      (filtered.length === 1 ? " ID" : " IDs")
    : "No matches. Try a surname or clear the search.";
}
function filter(key?: string) {
  const term = fold(search.value.trim());
  const object = byObject.get(Number(term));
  filtered = key
    ? data.filter((row) => row[0] === key)
    : data.filter(
        ([k], i) => !term || index[i].includes(term) || object === Number(k),
      );
  get("hits").replaceChildren();
  visible = 0;
  render();
}
function select(key: string) {
  const entry = data.find((r) => r[0] === key);
  search.value = entry?.[1] ?? "";
  filter(entry?.[0]);
  try {
    history.replaceState(null, "", entry ? "#id-" + key : "#find");
  } catch {}
}
get("more").onclick = render;
search.oninput = () => {
  filter();
  if (location.hash.startsWith("#id-")) history.replaceState(null, "", "#find");
};
document
  .querySelectorAll<HTMLButtonElement>("[data-id]")
  .forEach((b) => (b.onclick = () => select(b.dataset.id ?? "")));
get("draw").onclick = () =>
  select(data[Math.floor(Math.random() * data.length)][0]);
function openShared() {
  const found = location.hash.match(/^#id-([0-9]+)$/);
  if (found) {
    select(found[1]);
    get("find").scrollIntoView();
  } else filter();
}
openShared();
window.addEventListener("hashchange", () => {
  if (location.hash.startsWith("#id-")) openShared();
});

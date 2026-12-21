type Row = [number, number[], string, string, number];
const get = <T extends HTMLElement = HTMLElement>(id: string) =>
  document.getElementById(id) as T;
const input = get<HTMLInputElement>("q"),
  filter = get<HTMLSelectElement>("filter"),
  statusText = get("status"),
  results = get("results"),
  more = get<HTMLButtonElement>("more");
function key(s: string) {
  return s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "").trim();
}
function text(tag: string, copy: string, style = "") {
  const el = document.createElement(tag);
  el.textContent = copy;
  el.className = style;
  return el;
}
async function init() {
  const byteString = atob(get("db").textContent || "");
  const zipped = Uint8Array.from(byteString, (c) => c.charCodeAt(0));
  const raw = new Blob([zipped])
    .stream()
    .pipeThrough(new DecompressionStream("gzip"));
  const [names, rows]: [string[], Row[]] = await new Response(raw).json();
  const ten = [
    189410, 437373, 487409, 346968, 267271, 339671, 481518, 438379, 459586,
    11861,
  ];
  const links = new Map(
    rows.filter((r) => r[2] === "16229" && r[4] === 3).map((r) => [r[0], r]),
  );
  for (const [i, oid] of ten.entries()) {
    const rec = links.get(oid);
    if (!rec || rec[3] !== "16229" + i) throw Error("Unverified ID");
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = String(i);
    b.setAttribute("aria-pressed", String(i === 7));
    b.onclick = () => {
      for (const other of get("digits").children)
        other.setAttribute("aria-pressed", String(b === other));
      get("digit").textContent = String(i);
      get("artist").textContent = names[rec[1][0]];
      get<HTMLAnchorElement>("proof").href =
        "https://collectionapi.metmuseum.org/public/collection/v1/objects/" +
        oid;
    };
    get("digits").append(b);
  }
  const normalized = names.map(key);
  const params = new URLSearchParams(location.search);
  let scope = "csv";
  for (const field of ["csv", "object", "both"]) {
    const value = params.get(field);
    if (value && /^\d+$/.test(value)) {
      input.value = value;
      scope = field;
      break;
    }
  }
  let hits: Row[] = [];
  let loaded = 0;
  function show() {
    const batch = document.createDocumentFragment();
    for (const [oid, artists, token, ids, kind] of hits.slice(
      loaded,
      loaded + 30,
    )) {
      const section = text(
        "article",
        "",
        "grid gap-4 sm:grid-cols-[1fr_2fr] py-5 border-b border-black/15",
      );
      const aside = text("div", "", "min-w-0");
      const link = document.createElement("a");
      link.href = "https://www.metmuseum.org/art/collection/search/" + oid;
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = "Object " + oid + " ↗";
      link.className = "font-medium";
      aside.append(
        link,
        text(
          "div",
          "CSV  " + token,
          "font-mono text-sm break-all mt-1 text-black/75",
        ),
        text(
          "div",
          [
            "Unresolved",
            "Known credits",
            "Inferred",
            "API match",
            "2021 · Same object",
            "2021 · Same credits",
          ][kind],
          "text-sm mt-2 text-[#853923]",
        ),
      );
      const credits = text("div", "", "min-w-0");
      const values = ids.split("|");
      artists.forEach((a, i) => {
        const pair = text(
          "div",
          "",
          "flex items-baseline justify-between gap-3 pb-1.5",
        );
        const code = text("code", "", "font-mono text-lg whitespace-nowrap");
        const id = values[i];
        if (id && i === artists.length - 1) {
          code.textContent = id.slice(0, -1);
          code.append(
            text("b", id.at(-1) ?? "", "bg-[#f0d6bf] text-[#913d1d] px-1"),
          );
        } else code.textContent = id || "—";
        pair.append(text("span", names[a], "break-words min-w-0"), code);
        credits.append(pair);
      });
      section.append(aside, credits);
      batch.append(section);
    }
    results.append(batch);
    loaded = Math.min(hits.length, loaded + 30);
    more.hidden = loaded >= hits.length;
    statusText.textContent = hits.length
      ? "Showing " +
        loaded.toLocaleString("en-US") +
        " of " +
        hits.length.toLocaleString("en-US") +
        " records"
      : "No match. Try a surname, object number or another filter.";
  }
  function search() {
    const q = key(input.value);
    const numeric = /^\d+$/.test(q);
    const include = numeric ? [] : normalized.map((n) => n.includes(q));
    hits = rows.filter(
      ([oid, ids, t, , kind]) =>
        (filter.value === "all" || kind === Number(filter.value)) &&
        (!q ||
          (numeric
            ? String(oid) === q || q === t
            : ids.some((a) => include[a]))),
    );
    get("scope").hidden = !numeric;
    if (numeric) {
      const csv = hits.filter((r) => r[2] === q);
      const object = hits.filter((r) => String(r[0]) === q);
      for (const [field, label, matches] of [
        ["both", "Both", hits],
        ["csv", "CSV number", csv],
        ["object", "Object ID", object],
      ] as const) {
        get(field).textContent = label + " · " + matches.length.toLocaleString("en-US");
        get(field).setAttribute("aria-pressed", String(field === scope));
        if (field === scope) hits = matches;
      }
      hits.sort(
        (a, b) =>
          Number(String(b[0]) === q) - Number(String(a[0]) === q) ||
          a[3].localeCompare(b[3]) ||
          a[0] - b[0],
      );
    }
    if (location.protocol === "https:" || location.protocol === "http:") {
      const query = numeric ? "?" + scope + "=" + q : "";
      history.replaceState(null, "", location.pathname + query + location.hash);
    }
    if (q === "16229" || q === "16194") {
      const first = new Map<string, Row>();
      for (const row of hits)
        if (row[4] === 3 && row[2] === q) first.set(row[3], row);
      const chosen = new Set(first.values());
      hits = [...chosen, ...hits.filter((row) => !chosen.has(row))];
    }
    loaded = 0;
    results.replaceChildren();
    show();
  }
  input.disabled = false;
  let timer = 0;
  input.oninput = () => {
    clearTimeout(timer);
    scope = "both";
    timer = window.setTimeout(search, 80);
  };
  for (const field of ["csv", "object", "both"]) {
    get(field).onclick = () => {
      scope = field;
      search();
    };
  }
  filter.onchange = search;
  more.onclick = show;
  get("samples")
    .querySelectorAll("button")
    .forEach(
      (b) =>
        (b.onclick = () => {
          filter.value = "all";
          scope = b.dataset.scope || "object";
          input.value = b.dataset.query || "";
          search();
        }),
    );
  search();
}
init().catch(() => {
  statusText.textContent =
    "Could not open the local index. Use a current browser or open repair.csv.gz and supplement.csv in the study folder.";
});

let turn = 0;
const assets = new Map(),
  requests = new Map();
window.KindredLoad = (name, value) => assets.set(name, value);
function loadAsset(name) {
  if (assets.has(name)) return Promise.resolve(assets.get(name));
  if (!requests.has(name))
    requests.set(
      name,
      new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "assets/" + name + ".js";
        script.onload = () =>
          assets.has(name) ? resolve(assets.get(name)) : script.onerror();
        script.onerror = () => {
          requests.delete(name);
          reject(new Error("Unable to load " + name));
        };
        document.head.append(script);
      }),
    );
  return requests.get(name);
}
const E = encodeURIComponent;
function decode(s) {
  try {
    return decodeURIComponent(s || "")
      .trim()
      .slice(0, 120);
  } catch {
    return "";
  }
}
function wordURL(l, w) {
  return l === "English"
    ? "#word/" + E(w.toLowerCase())
    : "#node/" + E(l) + "/" + E(w);
}
function go(hash, text) {
  return '<a href="' + esc(hash) + '">' + esc(text) + "</a>";
}
function outside(url, text) {
  return (
    '<a href="' +
    esc(url) +
    '" target="_blank" rel="noopener noreferrer">' +
    esc(text) +
    " ↗</a>"
  );
}
function wiki(l, w) {
  return (
    "https://en.wiktionary.org/wiki/" +
    E(
      (w.startsWith("*") ? "Reconstruction:" + l + "/" : "") +
        w.replace(/^\*/, ""),
    ).replaceAll("%20", "_") +
    "#" +
    E(l.replaceAll(" ", "_"))
  );
}
function chips(items) {
  return '<div class="chips">' + items.join("") + "</div>";
}
function examples(items) {
  return (
    '<div class="chips samples">' +
    items.map(([link, text]) => go(link, text)).join("") +
    "</div>"
  );
}
function caption(text) {
  return '<div class="caption">' + esc(text) + "</div>";
}
function panel(label, body) {
  return (
    '<section class="slab"><h2>' + esc(label) + "</h2>" + body + "</section>"
  );
}
function field(name, value, hint) {
  return (
    '<input type="search" required name="' +
    name +
    '" value="' +
    esc(value) +
    '" placeholder="' +
    hint +
    '" maxlength="100" aria-label="' +
    hint +
    '" autocomplete="off">'
  );
}
const collection = new Map();
function collect(t, k) {
  const key = t.l + "|" + t.w;
  if (!collection.has(key)) collection.set(key, []);
  collection.get(key).push([k, t]);
  t.c.forEach((c) => collect(c, k));
}
families.forEach((t, k) => collect(t, k));
function familyLink(k, w, v) {
  const words = ends(families[k]);
  if (!words.includes(w)) return "#family-" + (k + 1) + "/all";
  return (
    "#family-" + (k + 1) + "/" + E(w) + "/" + E(v || words.find((x) => x !== w))
  );
}
function entryLink(n) {
  return go(wordURL(n[0], n[1]), n[1]);
}
function shared(a, b) {
  const results = [];
  for (const [k] of collection.get("English|" + a) || []) {
    if (ends(families[k]).includes(b))
      results.push(
        go(
          familyLink(k, a, b),
          "Explore " + families[k].w + " · " + families[k].m + " →",
        ),
      );
  }
  data.forEach((p, j) => {
    if (p.words.includes(a) && p.words.includes(b))
      results.push(
        go("#pair-" + (j + 1), "Open the " + p.root[0] + " diagram →"),
      );
  });
  return results;
}
const sourceText =
  "<footer>Dictionary entries and historical quotations from " +
  outside("https://en.wiktionary.org/", "Wiktionary contributors") +
  " via " +
  outside("https://kaikki.org/dictionary/rawdata.html", "Kaikki") +
  ". Additional links from " +
  outside(
    "https://huggingface.co/datasets/lukeslp/etymology-atlas",
    "Etymology Atlas",
  ) +
  " via etymology-db. Adapted data · " +
  outside("https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 4.0") +
  "</footer>";
function senses(groups) {
  return groups
    .map(
      ([pos, id, now, old]) =>
        '<section class="slab"><div class="kicker">' +
        esc(pos) +
        (id ? " · Etymology " + id : "") +
        "</div><h3>Earlier uses</h3>" +
        old
          .map(
            ([desc, tag, date, q]) =>
              '<div class="entry"><div class="kicker">' +
              esc(date || (q ? "Example · " + q[0] : "Undated")) +
              " · " +
              esc(tag) +
              "</div><p>" +
              esc(desc) +
              "</p>" +
              (q
                ? "<blockquote>“" +
                  esc(q[1]) +
                  "”<cite>" +
                  esc(q[2]) +
                  "</cite></blockquote>"
                : "") +
              "</div>",
          )
          .join("") +
        (now.length
          ? "<h3>Other uses in this entry</h3>" +
            now.map((m) => "<p>" + esc(m) + "</p>").join("")
          : "") +
        "</section>",
    )
    .join("");
}
function step(n, rel) {
  const [l, w, m] = n;
  const label = {
    root: "distant root",
    bor: "borrowed",
    inh: "inherited",
    affix: "word formation",
    prose: "source text",
    der: "derived",
  }[rel];
  return (
    '<div class="step">' +
    caption(l + (label ? " · " + label : "")) +
    entryLink(n) +
    (m ? "<em>" + esc(m) + "</em>" : "") +
    "</div>"
  );
}
function fork(root, left, right) {
  return (
    '<div class="fork">' +
    step(root) +
    '<div class="arms">' +
    [left, right]
      .map(
        (branch) =>
          "<div>" + branch.map(([n, r]) => step(n, r)).join("") + "</div>",
      )
      .join("") +
    "</div>"
  );
}
const own = (obj, key) => (Object.hasOwn(obj, key) ? obj[key] : []);
function connect(a, b, net, atlas) {
  if (!a || !b)
    return panel(
      "Suggested connections",
      caption(
        "Start with a pair and follow the paths back to their meeting point.",
      ) +
        [
          ["doctor", "doctrine"],
          ["weird", "divorce"],
          ["astronaut", "disaster"],
          ["camera", "comrade"],
          ["history", "video"],
        ]
          .map(
            ([x, y]) =>
              '<div class="samplepair">' +
              go("#connect/" + x + "/" + y, x + " & " + y + " →") +
              "</div>",
          )
          .join(""),
    );
  if (a === b) return caption("Choose two different words.");
  const known = shared(a, b),
    [ns, paths] = net,
    [an, ap] = atlas;
  const p = own(paths, a),
    q = own(paths, b);
  let out = known.length ? panel("In the collection", chips(known)) : "";
  const candidates = [];
  for (const x of p)
    for (const y of q) {
      for (let u = 0; u < x.length; u++) {
        const v = y.findIndex((z) => z[0] === x[u][0]);
        if (v < 0) continue;
        const branch = (path, d) =>
          path
            .slice(0, d)
            .map(([id], j) => [ns[id], path[j + 1][1]])
            .reverse();
        candidates.push([u + v, x[u][0], branch(x, u), branch(y, v)]);
      }
    }
  candidates.sort((x, y) => x[0] - y[0]);
  const unique = [
    ...new Map(
      candidates
        .slice()
        .reverse()
        .map((c) => [c[1], c]),
    ).values(),
  ].reverse();
  const first = unique[0];
  if (first) {
    const [, root, l, r] = first;
    out += panel(
      "Possible link through " + ns[root][1],
      caption(
        "Shortest shared route in the dictionary index. Steps can skip generations. Check the senses, especially when words have several origins.",
      ) +
        fork(ns[root], l, r) +
        (unique.length > 1
          ? "Other shared forms" +
            chips(unique.slice(1).map((x) => entryLink(ns[x[1]])))
          : ""),
    );
  }
  const hits = own(ap, a).filter((k) => own(ap, b).includes(k));
  if (hits.length && !first) {
    const n = an[hits[0]];
    out += panel(
      "Possible link in Etymology Atlas",
      caption(
        "Both entries list this earlier form. The atlas can combine unrelated senses and omit steps.",
      ) +
        fork(n, [[["English", a]]], [[["English", b]]]) +
        (hits.length > 1
          ? chips(hits.slice(1).map((k) => entryLink(an[k])))
          : ""),
    );
  }
  if (first && (!first[2].length || !first[3].length)) {
    out = out.replace('<div class="arms">', '<div class="arms direct">');
  }
  if (!known.length && !first && !hits.length) {
    const missing = [a, b].filter(
      (w) =>
        !own(paths, w).length &&
        !own(ap, w).length &&
        !collection.has("English|" + w),
    );
    out += panel(
      "No shared path found",
      caption(
        (missing.length
          ? "Missing from the ancestry index — " + missing.join(", ") + ". "
          : "") +
          "These records are incomplete. A missing link does not rule out a relationship.",
      ),
    );
  }
  out += panel(
    "Check the entries",
    chips(
      [a, b].flatMap((w) => [
        go(wordURL("English", w), "Explore " + w),
        outside(wiki("English", w), w + " · Wiktionary"),
      ]),
    ),
  );
  return out;
}
function branches(l, w, net, atlas) {
  const [nodes, paths, rank] = net,
    [atlasNodes, atlasWords] = atlas;
  const same = (n) => n[0].toLowerCase() === l.toLowerCase() && n[1] === w;
  const selected = nodes.flatMap((n, i) => (same(n) ? [i] : []));
  const links = new Set();
  const routes = own(paths, w);
  let body = "";
  const matches = collection.get(l + "|" + w) || [];
  for (const [k, t] of matches) {
    const descent = t.c.length ? ends(t) : ends(families[k]);
    for (const x of descent) if (x !== w) links.add(x);
    body +=
      '<div class="trail">' +
      go(familyLink(k, w), families[k].w + " · " + families[k].m + " →") +
      caption(t.m) +
      chips(
        descent
          .filter((x) => x !== w)
          .map((x) =>
            go(
              familyLink(k, x, l === "English" ? w : null),
              l === "English" ? w + " & " + x : x,
            ),
          ),
      ) +
      "</div>";
  }
  if (l === "English") {
    const pairs = data.flatMap((o, i) =>
      o.words.includes(w) ? [go("#pair-" + (i + 1), o.words.join(" & "))] : [],
    );
    if (pairs.length) body += chips(pairs);
    for (const path of routes) {
      const ancestors = path.slice(1);
      body +=
        "<details open><summary>" +
        esc(nodes[path[0][0]][2] || w) +
        "</summary>" +
        caption("Earlier forms, nearest first") +
        chips(ancestors.map(([i]) => entryLink(nodes[i]))) +
        "</details>";
      for (const [id] of ancestors) selected.push(id);
    }
  }
  const ids = new Set(selected);
  if (ids.size)
    for (const key of rank)
      if (key !== w && paths[key].some((r) => r.some(([id]) => ids.has(id))))
        links.add(key);
  const ai = new Set(
    l === "English"
      ? own(atlasWords, w)
      : atlasNodes.flatMap((n, k) => (same(n) ? [k] : [])),
  );
  if (l === "English" && ai.size && !routes.length)
    body +=
      caption("Forms listed by Etymology Atlas") +
      chips([...ai].map((i) => entryLink(atlasNodes[i])));
  if (ai.size)
    for (const key in atlasWords)
      if (key !== w && atlasWords[key].some((id) => ai.has(id))) links.add(key);
  if (l !== "English") {
    const descendants = nodes
      .filter(same)
      .map((n) => n[2])
      .filter(Boolean);
    if (descendants.length)
      body = caption([...new Set(descendants)].join(" · ")) + body;
  }
  if (links.size)
    body +=
      "<h3>" +
      links.size +
      " possible relatives</h3>" +
      caption(
        l === "English"
          ? "Choose a word to compare its route. Different senses can have different origins."
          : "Choose an English word to follow its branch.",
      ) +
      chips(
        [...links]
          .slice(0, 40)
          .map((x) =>
            go(
              l === "English"
                ? "#connect/" + E(w) + "/" + E(x)
                : wordURL("English", x),
              x,
            ),
          ),
      );
  if (links.size > 40)
    body +=
      "<details><summary>Show all " +
      links.size +
      " relatives</summary>" +
      chips(
        [...links]
          .slice(40)
          .map((x) =>
            go(
              l === "English"
                ? "#connect/" + E(w) + "/" + E(x)
                : wordURL("English", x),
              x,
            ),
          ),
      ) +
      "</details>";
  return body || caption("No matching branches in this index.");
}
function options(id, items, title) {
  return (
    '<select aria-label="' +
    title +
    '" id="' +
    id +
    '"><option value="">' +
    title +
    "</option>" +
    items.map((x) => "<option>" + esc(x) + "</option>").join("") +
    "</select>"
  );
}
function table(page, rows, q, filters) {
  const ticketForTable = turn;
  const shifts = page === "shifts",
    list = $("#labresults");
  const unique = (i) =>
    [...new Set(rows.map((r) => r[i]))].filter(Boolean).sort();
  const languages = shifts
    ? [...new Set([...unique(4), ...unique(8)])].sort()
    : [];
  list.innerHTML =
    '<div class="filters">' +
    (shifts
      ? options("firstFilter", unique(1), "All link types") +
        options("secondFilter", languages, "All languages") +
        options("thirdFilter", unique(2), "All statuses")
      : options("firstFilter", ["English", "Old English"], "Both maps") +
        options("secondFilter", unique(6), "All strengths") +
        options("thirdFilter", unique(7), "All eras")) +
    '</div><div id="countRows" class="count" aria-live="polite"></div><div id="cards"></div><button id="moreRows">Show more ↓</button>';
  const selects = [...list.querySelectorAll("select")];
  selects.forEach((el, i) => {
    if (filters[i] && [...el.options].some((o) => o.value === filters[i]))
      el.value = filters[i];
    el.onchange = refresh;
  });
  const query = $("#labform input");
  let hits = [],
    limit = 25;
  const prepared = rows.map((r) => clean(r.join(" ")));
  function refresh() {
    const [f, g, h] = selects.map((x) => x.value);
    const term = query.value.trim();
    const terms = clean(term).split(/\s+/);
    hits = [];
    rows.forEach((r, i) => {
      if (
        shifts
          ? (f && r[1] !== f) ||
            (g && r[4] !== g && r[8] !== g) ||
            (h && r[2] !== h)
          : (f && r[0] !== f.toLowerCase().replace(" ", "-")) ||
            (g && r[6] !== g) ||
            (h && r[7] !== h)
      )
        return;
      if (terms.every((t) => prepared[i].includes(t))) hits.push(r);
    });
    if (term) {
      const exact = (r) =>
        shifts
          ? [r[5], r[9], r[7], r[11]].some((x) => clean(x) === clean(term))
          : r[8].split(";").some((x) => clean(x) === clean(term));
      const scores = new Map(
        hits.map((r) => [
          r,
          Number(exact(r)) * 2 +
            Number(shifts ? r[2] === "ACCEPTED" : r[6] === "Strong"),
        ]),
      );
      hits.sort((a, b) => scores.get(b) - scores.get(a));
    }
    limit = 25;
    updateLink(
      "#" + page + "/" + [term, f, g, h].map(E).join("/").replace(/\/+$/, ""),
      shifts ? "Meaning shifts" : "Metaphors",
    );
    render();
  }
  function render() {
    $("#countRows").textContent =
      hits.length.toLocaleString("en") +
      " matches · " +
      Math.min(limit, hits.length) +
      " shown";
    $("#cards").innerHTML =
      hits
        .slice(0, limit)
        .map(shifts ? shiftCard : mapCard)
        .join("") || caption("Try a shorter search or clear a filter.");
    $("#moreRows").hidden = hits.length <= limit;
  }
  let wait;
  query.oninput = () => {
    clearTimeout(wait);
    wait = setTimeout(() => {
      if (ticketForTable === turn && list.isConnected) refresh();
    }, 180);
  };
  $("#labform").onsubmit = (e) => {
    e.preventDefault();
    refresh();
  };
  $("#moreRows").onclick = () => {
    limit += 25;
    render();
  };
  refresh();
}
function relatedRecords(container, l, w) {
  const row = document.createElement("details");
  row.className = "trail";
  row.innerHTML =
    "<summary>Meaning shifts & metaphors for this word</summary><div></div>";
  container.prepend(row);
  const inner = row.querySelector("div");
  row.ontoggle = async () => {
    if (!row.open || inner.childElementCount) return;
    inner.textContent = "Looking for matching examples…";
    try {
      const [shifts, maps] = await Promise.all([
        loadAsset("shifts"),
        loadAsset("maps"),
      ]);
      const exact = shifts.filter((r) =>
        [4, 8].some(
          (j) => r[j] === l && r[j + 1].toLowerCase() === w.toLowerCase(),
        ),
      );
      const examples = maps.filter(
        (r) =>
          (r[0] === "english" ? "English" : "Old English") === l &&
          r[8]
            .split(";")
            .some((x) => x.trim().toLowerCase() === w.toLowerCase()),
      );
      inner.innerHTML =
        caption(
          "These records match the spelling and language. A record can refer to another sense.",
        ) +
        (exact.length
          ? "<h3>DatSemShift · " +
            exact.length +
            "</h3>" +
            exact.slice(0, 4).map(shiftCard).join("") +
            go("#shifts/" + E(w) + "//" + E(l), "Search the database →")
          : "") +
        (examples.length
          ? "<h3>Mapping Metaphor · " +
            examples.length +
            "</h3>" +
            examples.slice(0, 4).map(mapCard).join("") +
            go("#metaphors/" + E(w) + "/" + E(l), "Explore the map →")
          : "") +
        (!exact.length && !examples.length
          ? caption("No exact matches in these two datasets.")
          : "");
    } catch {
      inner.textContent = "Records unavailable. Close and reopen to retry.";
    }
  };
}
function shiftCard([id, kind, status, dir, l, a, m, c, l2, b, m2, c2]) {
  const link = (lang, word, meaning, concept) =>
    "<div>" +
    caption(lang) +
    (word ? go(wordURL(lang, word), word) + " · " : "") +
    esc(meaning || concept) +
    "</div>";
  return (
    '<article class="slab"><div class="kicker">' +
    esc(kind) +
    " · " +
    esc(status) +
    "</div><h3>" +
    link(l, a, m, c) +
    '<span class="arrow">' +
    ({ "→": "↓", "←": "↑", "↔": "↕", "?": "?", "—": "—" }[dir] || "—") +
    "</span>" +
    link(l2, b, m2, c2) +
    "</h3>" +
    outside("https://datsemshift.ru/" + E(id), id) +
    "</article>"
  );
}
function mapCard([tag, i, a, dir, j, b, strength, era, words]) {
  const examples = [
    ...new Set(
      words
        .split(";")
        .map((s) => s.trim())
        .filter(Boolean),
    ),
  ];
  return (
    '<article class="slab"><div class="kicker">' +
    (tag === "english" ? "English" : "Old English") +
    " · " +
    esc(strength) +
    " · " +
    esc(era) +
    "</div><h3>" +
    go("#metaphors/" + E(a), a) +
    '<span class="arrow">' +
    { ">": "→", "<": "←", "<>": "↔", "-": "—" }[dir] +
    "</span>" +
    go("#metaphors/" + E(b), b) +
    "</h3>" +
    chips(
      examples.map((w) =>
        go(
          wordURL(
            tag === "english" ? "English" : "Old English",
            w.split(" < ").at(-1),
          ),
          w,
        ),
      ),
    ) +
    "</article>"
  );
}
async function explore(page) {
  const ticket = ++turn,
    host = $("#explorer");
  const [a = "", b = "", ...rest] = location.hash
    .slice(1)
    .split("/")
    .slice(1)
    .map(decode);
  const node = page === "node",
    word = page === "word" || node,
    compare = page === "connect",
    shifts = page === "shifts";
  const w = node ? b : a.toLowerCase(),
    l = node ? a : "English";
  const title = word
    ? w || "Word history"
    : compare
      ? "Are they related?"
      : shifts
        ? "Shifts in meaning"
        : "Mapping metaphor";
  document.title = title + " · Kindred";
  const desc = word
    ? node
      ? l
      : "Find earlier meanings, historical quotations and related words."
    : compare
      ? "Trace two English words back to a possible common ancestor. The two indexes cover 51,625 English words."
      : shifts
        ? "Explore how languages connect ideas. Polysemy means one word carries several senses. Arrows show the database’s proposed direction, which can be unknown."
        : "See how one area of life lends its vocabulary to another. Dates mark the first evidence for a link between categories. Individual examples may be later.";
  const sampleLinks = word
    ? ["nice", "engine", "secretary", "prevent", "weird"].map((x) => [
        wordURL("English", x),
        x,
      ])
    : compare
      ? [
          ["#connect/hotel/hospital", "hotel & hospital"],
          ["#connect/history/envy", "history & envy"],
          ["#connect/flower/flour", "flower & flour"],
        ]
      : shifts
        ? [
            ["#shifts/tongue", "tongue"],
            ["#shifts/road", "road"],
            ["#shifts/heavy", "heavy"],
            ["#shifts//Semantic%20evolution", "Semantic evolution"],
          ]
        : ["light", "time", "anger", "journey", "love"].map((x) => [
            "#metaphors/" + x,
            x,
          ]);
  const input = word
    ? field("a", node ? "" : w, "Look up an English word")
    : compare
      ? field("a", a, "First word") + field("b", b, "Second word")
      : field(
          "a",
          a,
          shifts ? "Word, idea or language" : "Word or category",
        ).replace("required", "");
  const source =
    word || compare
      ? sourceText
      : shifts
        ? "<footer>Zalizniak et al. (2024), Database of Semantic Shifts, Institute of Linguistics, Russian Academy of Sciences. Adapted from the " +
          outside("https://zenodo.org/records/11041625", "Lexibank dataset") +
          " · " +
          outside("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0") +
          ". NEW records await review. Suspended records are excluded.</footer>"
        : "<footer>Adapted from " +
          outside(
            "https://mappingmetaphor.arts.gla.ac.uk/",
            "Mapping Metaphor with the Historical Thesaurus",
          ) +
          ", University of Glasgow · " +
          outside("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0") +
          ". " +
          outside(
            "https://mappingmetaphor.arts.gla.ac.uk/how-to-use/glossary/",
            "How to read link strength and dates",
          ) +
          "</footer>";
  host.innerHTML =
    "<h1>" +
    esc(title) +
    '</h1><p class="intro">' +
    esc(desc) +
    '</p><form id="labform">' +
    input +
    "<button>" +
    (compare ? "Trace" : "Search") +
    "</button></form>" +
    examples(sampleLinks) +
    '<div id="labresults"><p class="status" role="status">Loading records…</p></div>' +
    source;
  const form = $("#labform"),
    results = $("#labresults");
  form.onsubmit = (e) => {
    e.preventDefault();
    const vals = [...form.querySelectorAll("input")].map((x) =>
      E(x.value.trim().toLowerCase()),
    );
    location.hash = (node ? "word" : page) + "/" + vals.join("/");
  };
  try {
    if (!word && !compare) {
      const rows = await loadAsset(shifts ? "shifts" : "maps");
      if (ticket === turn) table(page, rows, a, [b, ...rest]);
      return;
    }
    const [net, atlas, words] = await Promise.all(
      (compare ? ["network", "atlas"] : ["network", "atlas", "words"]).map(
        loadAsset,
      ),
    );
    if (ticket !== turn) return;
    const keys = [
      ...new Set([
        ...net[2],
        ...families.flatMap(ends),
        ...data.flatMap((o) => o.words),
        ...(compare ? [] : words),
        ...Object.keys(atlas[1]),
      ]),
    ];
    const suggest = document.createElement("datalist");
    suggest.id = "suggestions";
    form.append(suggest);
    form.querySelectorAll("input").forEach((input) => {
      input.setAttribute("list", "suggestions");
      input.oninput = () => {
        const q = input.value.trim().toLowerCase();
        suggest.innerHTML = q
          ? keys
              .filter((k) => k.startsWith(q))
              .slice(0, 24)
              .map((k) => '<option value="' + esc(k) + '"></option>')
              .join("")
          : "";
      };
    });
    if (compare) {
      results.innerHTML = connect(a.toLowerCase(), b.toLowerCase(), net, atlas);
      return;
    }
    if (!w) {
      results.innerHTML = caption("Enter a word or pick an example.");
      return;
    }
    const records =
      !node && words.includes(w) ? (await loadAsset("history-" + w[0]))[w] : [];
    if (ticket !== turn) return;
    const nav = [
      outside(wiki(l, w), "Wiktionary"),
      go("#shifts/" + E(w), "Meaning shifts"),
      go("#metaphors/" + E(w), "Metaphors"),
    ];
    if (!node) nav.unshift(go("#connect/" + E(w), "Compare…"));
    const cards = branches(l, w, net, atlas);
    const history = records.length
      ? caption(
          "Examples are dated by the cited text. Older uses can overlap and may come from separate origins.",
        ) + senses(records)
      : node
        ? ""
        : caption(
            "No archaic or obsolete sense is indexed here. The word may still have changed meaning.",
          );
    results.innerHTML =
      chips(nav) +
      (node
        ? panel("Explore branches", cards)
        : '<details class="trail" ' +
          (records.length ? "" : "open") +
          "><summary>Explore branches & relatives</summary>" +
          cards +
          "</details>") +
      history;
    relatedRecords(results, l, w);
    results.insertBefore(results.querySelector(".chips"), results.firstChild);
  } catch (error) {
    if (ticket === turn)
      results.innerHTML =
        caption("This data didn’t load. Check your connection and try again.") +
        '<button id="retry">Retry</button>';
    if (ticket === turn) $("#retry").onclick = () => explore(page);
    console.error(error);
  }
}

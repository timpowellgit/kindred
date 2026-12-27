const folded = new Set();
let family = 0,
  wide = true,
  treeSVG = "",
  notes = true;
function ends(t) {
  return t.c.length ? t.c.flatMap(ends) : [t.w];
}
const names = families.map((f, k) => num(k) + " · " + f.w + "  /  " + f.m);
$("#choose").innerHTML = names
  .map((n, k) => '<option value="' + k + '">' + esc(n) + "</option>")
  .join("");
function initTree(j, matched) {
  folded.clear();
  family = (j + families.length) % families.length;
  let f = families[family],
    words = ends(f);
  $("#choose").value = family;
  $("#matches").innerHTML = "";
  $("#query").value = "";
  let pair = sample(f);
  if (matched && words.includes(matched) && !pair.includes(matched))
    pair[0] = matched;
  $("#forest p").textContent = f.pair
    ? "These words may share a root meaning “" + f.m + "”."
    : f.story;
  $("#left").innerHTML = $("#right").innerHTML = words
    .map((w) => "<option>" + esc(w) + "</option>")
    .join("");
  $("#left").value = pair[0];
  $("#right").value = pair[1];
  drawTree();
}
$("#backF").onclick = () => initTree(family - 1);
$("#nextF").onclick = () => initTree(family + 1);
$("#choose").onchange = (e) => initTree(+e.target.value);
$("#shuffleF").onclick = () =>
  initTree(family + 1 + Math.floor(Math.random() * (families.length - 1)));
function searchable(t) {
  return clean([t.w, t.m, t.l, ...t.c.map(searchable)].join(" "));
}
const terms = families.map(searchable);
$("#query").oninput = (e) => {
  const q = clean(e.target.value.trim());
  const hits = [];
  if (q) {
    families.forEach((f, k) => {
      const ws = ends(f);
      const w =
        ws.find((w) => clean(w) === q) || ws.find((w) => clean(w).includes(q));
      if (w || terms[k].includes(q))
        hits.push([
          w ? (clean(w) === q ? 0 : 1) : 2,
          '<button data-f="' +
            k +
            '" data-w="' +
            esc(w || "") +
            '">' +
            esc(names[k]) +
            " · " +
            esc(ws.join(", ")) +
            "</button>",
        ]);
    });
    data.forEach((o, k) => {
      const ws = o.words.map(clean);
      if (
        ws.some((w) => w.includes(q)) ||
        clean([...o.root, o.gloss, ...o.meanings].join(" ")).includes(q)
      )
        hits.push([
          ws.includes(q) ? 0 : 2,
          '<button data-p="' +
            k +
            '">Pair · ' +
            esc(o.words.join(" & ")) +
            "</button>",
        ]);
    });
  }
  $("#matches").innerHTML =
    hits
      .sort((a, b) => a[0] - b[0])
      .map((h) => h[1])
      .join("") +
    (q
      ? '<button data-more="1">Look up “' +
        esc(e.target.value.trim()) +
        "” in Word history →</button>"
      : "");
};
$("#query").onkeydown = (e) => {
  if (e.key === "Enter") $("#matches button")?.click();
  if (e.key === "Escape") $("#matches").innerHTML = "";
};
$("#matches").onclick = (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.more) {
    location.hash = wordURL("English", $("#query").value.trim());
    return;
  }
  if (b.dataset.p !== undefined) {
    viewTrees(false);
    $("#find").value = "";
    show(+b.dataset.p, false);
  } else {
    wide = !b.dataset.w;
    initTree(+b.dataset.f, b.dataset.w);
  }
};
$("#why").onclick = () => {
  notes = !notes;
  $("#why").textContent = notes ? "Hide notes" : "Show notes";
  drawTree();
};
function esc(s) {
  return s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('\"', "&quot;");
}
const measure = document.createElement("canvas").getContext("2d");
function wrap(s, font, width) {
  measure.font = font;
  let lines = [""];
  for (let w of s.split(" ")) {
    let n = lines.length - 1,
      v = (lines[n] + " " + w).trim();
    if (lines[n] && measure.measureText(v).width > width) lines.push(w);
    else lines[n] = v;
  }
  return lines;
}
function drawTree() {
  let f = families[family],
    pair = [$("#left").value, $("#right").value],
    nodes = [],
    lines = [],
    leaves = 0,
    depth = 0;
  $("#forest h1").textContent = wide ? f.w + " · " + f.m : pair.join(" & ");
  const column = !wide && $("#pan").clientWidth < 500 ? 230 : 290;
  function layout(t, n) {
    let children = (wide && folded.has(t) ? [] : t.c)
      .filter((c) => wide || ends(c).some((w) => pair.includes(w)))
      .sort((a, b) =>
        wide
          ? 0
          : Number(ends(b).includes(pair[0])) -
            Number(ends(a).includes(pair[0])),
      )
      .map((c) => layout(c, n + 1));
    let x = children.length
      ? (children[0].x + children.at(-1).x) / 2
      : column * (0.5 + leaves++);
    depth = Math.max(depth, n);
    let pt = {
      x,
      n,
      t,
      gl: wrap(t.m, "italic 19px Georgia", column - 23),
      why: notes && t.note ? wrap(t.note, "16px Arial", column - 32) : [],
    };
    nodes.push(pt);
    for (let c of children) lines.push([pt, c]);
    return pt;
  }
  layout(f, 0);
  let W = column * leaves,
    H = 30;
  for (let n = 0; n <= depth; n++) {
    let level = nodes.filter((p) => p.n === n);
    let extra = Math.max(...level.map((p) => p.why.length)) * 19;
    H += extra + (extra ? 12 : 0);
    for (let p of level) p.y = H;
    H += Math.max(...level.map((p) => p.gl.length)) * 22 + 119;
  }
  let svg =
    '<svg xmlns="http://www.w3.org/2000/svg" width="' +
    W +
    '" height="' +
    H +
    '" viewBox="0 0 ' +
    W +
    " " +
    H +
    '" role="img" aria-label="Word family of ' +
    esc(f.w) +
    '"><rect width="100%" height="100%" fill="#f8f5eb"/>';
  for (let [a, b] of lines) {
    let y = a.y + 53 + 22 * a.gl.length,
      z = b.y - 24 - b.why.length * 19 - (b.why.length ? 12 : 0),
      m = (y + z) / 2;
    svg +=
      '<path d="M' +
      a.x +
      " " +
      y +
      " C" +
      a.x +
      " " +
      m +
      " " +
      b.x +
      " " +
      m +
      " " +
      b.x +
      " " +
      z +
      (b.t.via === "root" ? '" stroke-dasharray="6 6' : "") +
      '" fill="none" stroke="#799586" stroke-width="1.6"/><path fill="#799586" d="M' +
      (b.x - 4) +
      " " +
      (z - 3) +
      'h8l-4 7Z"/>';
  }
  for (let { x, y, t, gl, why } of nodes) {
    measure.font = "bold 28px Georgia";
    let z = Math.min(
      28,
      Math.floor((28 * (column - 28)) / measure.measureText(t.w).width),
    );
    svg +=
      '<g transform="translate(' +
      x +
      " " +
      y +
      ')" text-anchor="middle" font-family="Georgia,serif" fill="#173f36">';
    why.forEach(
      (s, k) =>
        (svg +=
          '<text font-family="Arial,sans-serif" font-size="16" fill="#99411e" y="' +
          (-21 - 19 * (why.length - k)) +
          '">' +
          esc(s) +
          "</text>"),
    );
    svg +=
      '<text font-family="Arial,sans-serif" font-size="16">' +
      esc(t.l) +
      '</text><text y="34" font-size="' +
      z +
      '" fill="' +
      (t.c.length ? ink : rust) +
      '" font-weight="bold">' +
      esc(t.w) +
      "</text>";
    gl.forEach(
      (s, k) =>
        (svg +=
          '<text y="' +
          (60 + 22 * k) +
          '" font-size="19" font-style="italic">' +
          esc(s) +
          "</text>"),
    );
    svg += "</g>";
  }
  treeSVG =
    svg +
    '<text x="' +
    W / 2 +
    '" y="' +
    (H - 12) +
    '" font-size="13" text-anchor="middle" fill="#506759">Kindred · ' +
    num(family) +
    " · Wiktionary contributors · CC BY-SA 4.0</text></svg>";
  $("#pan").innerHTML = treeSVG;
  // Add controls to the live SVG only. A saved diagram stays self-contained.
  let interactive = false;
  const groups = $("#pan").querySelectorAll("g");
  for (const [parent, child] of lines) {
    if (!child.why.length || !child.t.changes?.length) continue;
    interactive = true;
    const g = groups[nodes.indexOf(child)];
    const button = document.createElementNS("http://www.w3.org/2000/svg", "g");
    button.setAttribute("role", "button");
    button.setAttribute("tabindex", "0");
    button.setAttribute("class", "explain");
    button.setAttribute(
      "aria-label",
      "Sources for " + child.t.w + ". " + child.t.note,
    );
    const labels = [...g.children].slice(0, child.why.length);
    g.prepend(button);
    button.append(...labels);
    const box = button.getBBox();
    const hit = document.createElementNS(button.namespaceURI, "rect");
    for (const [k, v] of Object.entries({
      x: box.x - 4,
      y: box.y - 6,
      width: box.width + 8,
      height: box.height + 12,
      fill: "transparent",
    }))
      hit.setAttribute(k, v);
    button.prepend(hit);
    button.onclick = () => showChange(parent.t, child.t);
    button.onkeydown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        button.onclick();
      }
    };
  }
  nodes.forEach(({ t }, idx) => {
    const g = groups[idx];
    const label = document.createElementNS(g.namespaceURI, "g");
    label.setAttribute("class", "inspect");
    label.setAttribute("tabindex", "0");
    label.setAttribute("role", "link");
    label.setAttribute("aria-label", "Explore " + t.w + " in " + t.l);
    label.append(...[...g.children].filter((el) => el.tagName === "text"));
    g.append(label);
    if (wide && t.c.length) {
      const toggle = document.createElementNS(g.namespaceURI, "g");
      toggle.setAttribute(
        "transform",
        "translate(0," + (73 + nodes[idx].gl.length * 22) + ")",
      );
      toggle.setAttribute("class", "fold");
      toggle.setAttribute("role", "button");
      toggle.setAttribute("tabindex", "0");
      toggle.setAttribute("aria-expanded", String(!folded.has(t)));
      toggle.setAttribute(
        "aria-label",
        (folded.has(t) ? "Expand " : "Collapse ") + t.w,
      );
      toggle.innerHTML =
        '<circle r="15" fill="#f8f5eb" stroke="#799586"/><text y="7" font-family="Arial" font-size="22">' +
        (folded.has(t) ? "+" : "−") +
        "</text>";
      g.append(toggle);
      toggle.onclick = () => {
        const x = toggle.getBoundingClientRect().x;
        if (folded.has(t)) folded.delete(t);
        else folded.add(t);
        drawTree();
        const next = [...$("#pan").querySelectorAll(".fold")].find(
          (z) => z.ref === t,
        );
        if (next) {
          $("#pan").scrollLeft += next.getBoundingClientRect().x - x;
          next.focus({ preventScroll: true });
        }
      };
      toggle.ref = t;
      toggle.onkeydown = (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          toggle.onclick();
        }
      };
    }
    label.onclick = () => {
      location.hash = wordURL(t.l, t.w);
    };
    label.onkeydown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        label.onclick();
      }
    };
  });
  $("#tip").hidden = false;
  $("#tip").textContent =
    "Tap any word to explore its branches." +
    (interactive ? " Underlined notes open sources." : "");
  $("#pan svg").style.width = wide ? W + "px" : "min(100%, 690px)";
  $("#pan").scrollLeft = wide
    ? Math.max(0, nodes.at(-1).x - $("#pan").clientWidth / 2)
    : 0;
  $("#hint").textContent = wide
    ? ends(f).length + " words · Use + and − to expand or fold branches"
    : "Two paths · " + ends(f).length + " words in the full tree";
  $("#all").textContent = wide ? "Compare two" : "Full tree";
  showReferences(f, pair);
}
$("#all").onclick = () => {
  folded.clear();
  wide = !wide;
  drawTree();
};
for (let id of ["#left", "#right"])
  $(id).onchange = () => {
    wide = false;
    if ($("#left").value === $("#right").value) {
      let other = $(id === "#left" ? "#right" : "#left");
      other.selectedIndex = (other.selectedIndex + 1) % other.length;
    }
    drawTree();
  };
$("#download").onclick = () => {
  let a = document.createElement("a");
  a.download = "kindred-family-" + (family + 1) + ".svg";
  a.href = URL.createObjectURL(new Blob([treeSVG], { type: "image/svg+xml" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};

function showChange(parent, child) {
  $("#change-title").textContent = parent.w + " → " + child.w;
  const body = $("#change-body");
  body.replaceChildren();
  for (const item of child.changes) {
    const panel = document.createElement("section");
    body.append(panel);
    function add(tag, text) {
      const el = document.createElement(tag);
      el.textContent = text;
      panel.append(el);
      return el;
    }
    const entry = item.url.startsWith("https://en.wiktionary.org/wiki/");
    add("small", item.kind);
    add("p", item.text);
    if (item.evidence && item.evidence !== item.text)
      add(entry ? "blockquote" : "p", item.evidence).className = "basis";
    const link = add(
      "a",
      entry ? "Read the dictionary entry ↗" : "Read the rule ↗",
    );
    link.href = item.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
  }
  $("#change").showModal();
}

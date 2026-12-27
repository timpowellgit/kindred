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
  family = (j + families.length) % families.length;
  let f = families[family],
    words = ends(f);
  $("#choose").value = family;
  $("#matches").innerHTML = "";
  $("#query").value = "";
  let pair = sample(f);
  if (matched && words.includes(matched) && !pair.includes(matched))
    pair[0] = matched;
  $("#forest p").textContent = f.story;
  $("#left").innerHTML = $("#right").innerHTML = words
    .map((w) => "<option>" + w + "</option>")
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
$("#query").oninput = (e) => {
  let q = clean(e.target.value.trim()),
    hits = [];
  if (q)
    families.forEach((f, k) => {
      let ws = ends(f),
        w = ws.find((w) => clean(w).includes(q));
      if (w || clean(JSON.stringify(f)).includes(q))
        hits.push([w ? 0 : 1, k, w || ""]);
    });
  $("#matches").innerHTML =
    hits
      .sort((a, b) => a[0] - b[0])
      .map(
        ([_, k, w]) =>
          '<button data-f="' +
          k +
          '" data-w="' +
          w +
          '">' +
          esc(names[k]) +
          " · " +
          ends(families[k]).join(", ") +
          "</button>",
      )
      .join("") || (q ? "No families found" : "");
};
$("#matches").onclick = (e) => {
  let b = e.target.closest("button");
  if (b) {
    if (b.dataset.w) wide = false;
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
  function layout(t, n) {
    let children = t.c
      .filter((c) => wide || ends(c).some((w) => pair.includes(w)))
      .map((c) => layout(c, n + 1));
    let x = children.length
      ? (children[0].x + children.at(-1).x) / 2
      : 145 + 290 * leaves++;
    depth = Math.max(depth, n);
    let pt = {
      x,
      n,
      t,
      gl: wrap(t.m, "italic 19px Georgia", 267),
      why: notes && t.note ? wrap(t.note, "15px Arial", 258) : [],
    };
    nodes.push(pt);
    for (let c of children) lines.push([pt, c]);
    return pt;
  }
  layout(f, 0);
  let W = 290 * leaves,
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
      Math.floor((28 * 262) / measure.measureText(t.w).width),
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
          '<text font-family="Arial,sans-serif" font-size="15" fill="#99411e" y="' +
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
  $("#pan svg").style.width = wide ? W + "px" : "min(100%, 690px)";
  $("#pan").scrollLeft = wide
    ? Math.max(0, nodes.at(-1).x - $("#pan").clientWidth / 2)
    : 0;
  $("#hint").textContent = wide
    ? leaves + " words · Scroll sideways to follow each branch"
    : "Two paths · " + ends(f).length + " words in the full tree";
  $("#all").textContent = wide ? "Compare two" : "Full tree";
  showReferences(f, pair);
}
$("#all").onclick = () => {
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

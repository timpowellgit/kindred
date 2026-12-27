const data = DATASET,
  $ = (s) => document.querySelector(s),
  num = (i) => String(i + 1).padStart(3, "0"),
  lang = (s) => s.replace(/\b[a-z]/g, (v) => v.toUpperCase()),
  ink = "#173f36",
  rust = "#a44221";
let i = 0,
  guess = false;
function diagram(o) {
  let n = Math.max(...o.arms.map((a) => a.length)),
    end = 231 + n * 174,
    H = end + 169;
  let svg =
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 ' +
    H +
    '" width="620" height="' +
    H +
    '" style="height:auto" role="img" aria-label="' +
    o.words.join(" and ") +
    " share " +
    o.root[0] +
    '"><rect width="100%" height="100%" fill="#f8f5eb"/>';
  function t(x, y, s, z, col = ink, style = "") {
    svg +=
      '<text x="' +
      x +
      '" y="' +
      y +
      '" text-anchor="middle" font-family="Georgia,serif" font-size="' +
      z +
      '" fill="' +
      col +
      '" ' +
      style +
      ">" +
      s +
      "</text>";
  }
  function tag(x, y, s) {
    t(
      x,
      y,
      lang(s),
      20,
      "#506759",
      'style="font-family:Arial,sans-serif;letter-spacing:.4px"',
    );
  }
  tag(310, 29, o.root[1]);
  t(310, 84, o.root[0], 44, ink, 'font-weight="bold"');
  t(310, 125, "“" + o.gloss + "”", 26, rust, 'font-style="italic"');
  o.arms.forEach((a, j) => {
    let x = j ? 465 : 155,
      top = 125;
    function link(y, first) {
      let path = first
        ? "M310 142 Q310 155 " + (j ? 350 : 270) + " 162 L" + x + " 185 V" + y
        : "M" + x + " " + top + " V" + y;
      svg +=
        '<path d="' +
        path +
        '" stroke="#698073" stroke-width="1.6" fill="none" ' +
        ((i === 100 ? y === end - 28 : first) && o.weak === j
          ? 'stroke-dasharray="6 5"'
          : "") +
        '/><path fill="#698073" d="M' +
        (x - 4) +
        " " +
        (y - 5) +
        'h8l-4 8Z"/>';
    }
    function meaning(y, s) {
      let lines = [""];
      for (let word of s.split(" ")) {
        let k = lines.length - 1,
          v = (lines[k] + " " + word).trim();
        if (v.length > 21 && lines[k]) lines.push(word);
        else lines[k] = v;
      }
      lines.forEach((line, k) =>
        t(
          x,
          y + k * 30,
          line,
          24,
          "#3f554a",
          'font-style="italic" class="meaning"',
        ),
      );
      return y + (lines.length - 1) * 27 + 11;
    }
    a.forEach(([w, l, m], k) => {
      let y = 227 + k * 174 + (n - a.length) * 87;
      link(y - 28, !k);
      tag(x, y, l);
      t(x, y + 40, w, l === "arabic" ? 27 : 32, ink, 'font-weight="bold"');
      top = meaning(y + 76, m);
    });
    link(end - 28, !a.length);
    tag(x, end, "English");
    t(
      x,
      end + 43,
      o.words[j],
      Math.min(40, 445 / o.words[j].length),
      rust,
      'font-weight="bold"',
    );
    meaning(end + 82, o.meanings[j]);
  });
  t(
    310,
    H - 10,
    "Kindred  ·  " + num(i) + "   /   Wiktionary contributors  ·  CC BY-SA 4.0",
    13,
    "#607668",
  );
  return svg + "</svg>";
}
function clean(s) {
  return s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}
function list() {
  let s = clean($("#find").value);
  $("#rows").innerHTML =
    data
      .map((o, k) =>
        clean(num(k) + " " + JSON.stringify(o)).includes(s)
          ? '<button data-i="' +
            k +
            '" class="' +
            (i === k ? "active" : "") +
            '"><small>' +
            num(k) +
            "</small>" +
            o.words.join(" &amp; ") +
            "</button>"
          : "",
      )
      .join("") || "No matching pairs";
}
function show(k, hide = guess) {
  i = (Math.trunc(k) + data.length) % data.length;
  let o = data[i];
  $("#count").textContent = "Pair " + num(i) + " / " + data.length;
  $("#art").innerHTML = diagram(o);
  $("#story").textContent = o.story;
  $("#note").textContent = o.note;
  $("#answer").hidden = hide;
  $("#quiz").hidden = !hide;
  $("h1").textContent = o.words.join(" & ");
  $("#mode").textContent = guess ? "Read mode" : "Guess first";
  $("#links").innerHTML = [
    "https://en.wiktionary.org/wiki/",
    "https://www.etymonline.com/word/",
  ]
    .map(
      (u, j) =>
        (j ? "Compare" : "Wiktionary") +
        " · " +
        o.words
          .map(
            (w) =>
              '<a href="' +
              u +
              w +
              '" target="_blank" rel="noopener">' +
              w +
              "</a>",
          )
          .join(" / "),
    )
    .join("<br>");
  list();
  let b = $(".active");
  if (b) $("#rows").scrollTop = b.offsetTop - $("#rows").offsetTop - 100;
}
$("#new").onclick = () => {
  $("#find").value = "";
  $("aside").classList.remove("open");
  show(100);
};
$("#rows").onclick = (e) => {
  let b = e.target.closest("button");
  if (b) {
    $("aside").classList.remove("open");
    show(+b.dataset.i);
  }
};
$("#browse").onclick = () => $("aside").classList.toggle("open");
$("#find").oninput = list;
$("#prev").onclick = () => show(i - 1);
$("#next").onclick = () => show(i + 1);
$("#random").onclick = () =>
  show(i + 1 + Math.floor(Math.random() * (data.length - 1)));
$("#mode").onclick = () => {
  guess = !guess;
  show(i);
};
$("#reveal").onclick = () => show(i, false);
$("#save").onclick = () => {
  let a = document.createElement("a");
  a.download = data[i].words.join("-") + ".svg";
  a.href = URL.createObjectURL(
    new Blob([diagram(data[i])], { type: "image/svg+xml" }),
  );
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
document.onkeydown = (e) => {
  if (["INPUT", "SELECT"].includes(e.target.tagName)) return;
  if (document.body.classList.contains("view")) {
    if (e.key === "ArrowLeft") initTree(family - 1);
    if (e.key === "ArrowRight") initTree(family + 1);
    return;
  }
  if (e.key === "ArrowRight") show(i + 1);
  if (e.key === "ArrowLeft") show(i - 1);
};
show(Math.max(0, parseInt(location.hash.slice(1), 10) - 1 || 0));
const families = FAMILY_DATA;
let family = 0,
  wide = true,
  treeSVG = "",
  notes = true;
function ends(t) {
  return t.c.length ? t.c.flatMap(ends) : [t.w];
}
const names = families.map((f, k) => num(k) + " · " + f.w + "  /  " + f.m);
$("#choose").innerHTML = names
  .map((n, k) => '<option value="' + k + '">' + n + "</option>")
  .join("");
function sample(f) {
  let w = ends(f);
  return (
    {
      "*weyd-": ["history", "envy"],
      "*bʰer-": ["euphoria", "burden"],
      "*ǵenh₁-": ["engine", "oxygen"],
      "*h₃okʷ-": ["window", "autopsy"],
      "*sed-": ["chair", "cathedral"],
      "*ḱḗr": ["record", "heart"],
      "*h₂stḗr": ["astronaut", "disaster"],
      "*peh₃-": ["poison", "symposium"],
      "*h₃dónts": ["tooth", "dandelion"],
    }[f.w] || [w[0], w.at(-1)]
  );
}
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
  initTree(family + 1 + Math.floor(Math.random() * 99));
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
          names[k] +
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
const esc = (s) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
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
    f.w +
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
  let ref = (w, label) =>
    '<a target="_blank" rel="noopener" href="https://en.wiktionary.org/wiki/' +
    encodeURIComponent(w) +
    '">' +
    label +
    "</a>";
  $("#refs").innerHTML =
    '<a href="https://en.wiktionary.org/wiki/Special:Search?search=' +
    encodeURIComponent("Reconstruction:Proto-Indo-European/" + f.w.slice(1)) +
    '" target="_blank">' +
    f.w +
    "</a> · " +
    (wide ? ends(f) : pair)
      .map(
        (w) =>
          '<a target="_blank" href="https://www.etymonline.com/word/' +
          encodeURIComponent(w) +
          '">' +
          w +
          "</a>",
      )
      .join(" ") +
    (f.sources
      ? "<br>Greek path · " +
        ref("Reconstruction:Proto-Indo-European/wéydtōr", "*wéydtōr") +
        ref("ἵστωρ", "ἵστωρ") +
        ' <a href="https://services.perseids.org/sg/body.1_div1.1_div2.3.html">Greek sound changes</a>'
      : "");
}
$("#trees").onclick = () => {
  let v = document.body.classList.toggle("view");
  $("#trees").textContent = v ? "Back to pairs" : "Family trees";
  if (v) {
    wide = window.innerWidth >= 1100;
    initTree(family);
  }
};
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

if (
  !location.hash ||
  location.hash === "#families" ||
  location.hash.startsWith("#family-")
) {
  family = Number(location.hash.split("-")[1] || 1) - 1;
  if (!Number.isInteger(family) || family < 0 || family >= 100) family = 0;
  $("#trees").click();
}

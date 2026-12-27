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
  if (ready && !document.body.classList.contains("view"))
    updateLink("#pair-" + (i + 1), o.words.join(" & "));
  $("#count").textContent = "Pair " + num(i) + " / " + data.length;
  $("#art").innerHTML = diagram(o);
  $("#story").textContent = o.story;
  $("#note").textContent = o.note;
  $("#answer").hidden = hide;
  $("#quiz").hidden = !hide;
  $("#quiz h1").textContent = o.words.join(" & ");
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
  if ($("#change").open || document.body.classList.contains("exploring"))
    return;
  if (["INPUT", "SELECT"].includes(e.target.tagName)) return;
  if (document.body.classList.contains("view")) {
    if (e.key === "ArrowLeft") initTree(family - 1);
    if (e.key === "ArrowRight") initTree(family + 1);
    return;
  }
  if (e.key === "ArrowRight") show(i + 1);
  if (e.key === "ArrowLeft") show(i - 1);
};
let ready = false;
function updateLink(hash, title) {
  document.title = title + " · Kindred";
  if (location.hash !== hash) history.replaceState(null, "", hash);
}
const families = FAMILY_DATA;
/*FOREST*/
function sample(f) {
  if (f.pair) return [...f.pair];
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
function evidence(f, pair) {
  const paths = [];
  function walk(t, p) {
    if (!t.c.length && (wide || pair.includes(t.w))) paths.push([...p, t]);
    for (const c of t.c) walk(c, [...p, t]);
  }
  walk(f, []);
  const ref = (url, text) =>
    '<a href="' +
    esc(url) +
    '" target="_blank" rel="noopener">' +
    esc(text) +
    "</a>";
  $("#refs").innerHTML = paths
    .map((path) => {
      const leaf = path.at(-1);
      return (
        "<details><summary>" +
        esc(leaf.w) +
        " · " +
        esc(leaf.pos) +
        " · " +
        (path.length - 1) +
        " steps</summary><p>" +
        esc(
          leaf.text ||
            "See the linked dictionary entries for the proposed path.",
        ) +
        "</p><ol>" +
        path
          .map(
            (n) =>
              "<li>" +
              esc(n.l) +
              " " +
              ref(n.src, n.w) +
              " — " +
              esc(n.m) +
              (n.ref
                ? " · " +
                  ref(
                    n.ref,
                    {
                      root: "root tag",
                      inh: "inheritance",
                      bor: "borrowing",
                      prose: "source text",
                      affix: "affix analysis",
                      der: "derivation",
                    }[n.via] || "source",
                  )
                : "") +
              "</li>",
          )
          .join("") +
        "</ol></details>"
      );
    })
    .join("");
}
function showReferences(f, pair) {
  updateLink(
    "#family-" +
      (family + 1) +
      (wide ? "/all" : "/" + pair.map(encodeURIComponent).join("/")),
    $("#forest h1").textContent,
  );
  $("#caution").hidden = !f.pair;
  if (f.pair) return evidence(f, pair);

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

function viewTrees(on) {
  document.body.classList.toggle("view", on);
  $("#trees").textContent = on ? "Word pairs" : "Family trees";
  $("aside").classList.remove("open");
}
$("#trees").onclick = () => {
  if (document.body.classList.contains("exploring")) {
    location.hash = "pair-1";
    return;
  }
  if (document.body.classList.contains("view")) {
    viewTrees(false);
    show(i);
  } else {
    viewTrees(true);
    initTree(family);
  }
};
/*EXPLORE*/
function openLink() {
  if ($("#change").open) $("#change").close();
  const page = location.hash.slice(1).split("/")[0];
  const exploring = ["connect", "word", "shifts", "metaphors", "node"].includes(
    page,
  );
  document.body.classList.toggle("exploring", exploring);
  document
    .querySelectorAll("#sections a")
    .forEach((a) =>
      a.toggleAttribute(
        "aria-current",
        a.dataset.page ===
          (exploring ? (page === "node" ? "word" : page) : "families") &&
          !page.startsWith("pair-"),
      ),
    );
  window.scrollTo(0, 0);
  if (exploring) {
    viewTrees(true);
    ready = true;
    return explore(page);
  }
  turn++;

  const [key, a, b] = location.hash.slice(1).split("/");
  const pair = key.match(/^(?:pair-)?(\d+)$/);
  ready = false;
  show(pair ? Number(pair[1]) - 1 : i);
  ready = true;
  viewTrees(!pair);
  if (pair) return show(i);
  const n = Number(key.match(/^family-(\d+)$/)?.[1]) - 1;
  wide = a === "all";
  initTree(families[n] ? n : 0);
  const words = ends(families[family]);
  if (
    a &&
    b &&
    a !== b &&
    words.map(encodeURIComponent).includes(a) &&
    words.map(encodeURIComponent).includes(b)
  ) {
    $("#left").value = decodeURIComponent(a);
    $("#right").value = decodeURIComponent(b);
    drawTree();
  }
}
window.addEventListener("hashchange", openLink);
openLink();
$("#share").onclick = async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    $("#share").textContent = "Copied!";
    setTimeout(() => ($("#share").textContent = "Copy link"), 1600);
  } catch {
    window.prompt("Copy this link", location.href);
  }
};

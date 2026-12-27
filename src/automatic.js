const $ = (s) => document.querySelector(s),
  num = (i) => String(i + 1).padStart(3, "0"),
  ink = "#173f36",
  rust = "#a44221";
function clean(s) {
  return s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}
const families = FAMILY_DATA;
/*FOREST*/
function sample(f) {
  return [...f.pair];
}
function showReferences(f, pair) {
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
  history.replaceState(null, "", "#family-" + (family + 1));
}
document.addEventListener("keydown", (e) => {
  if (["SELECT", "INPUT"].includes(e.target.tagName)) return;
  if (e.key === "ArrowLeft") initTree(family - 1);
  if (e.key === "ArrowRight") initTree(family + 1);
});
wide = false;
initTree(
  Math.max(
    0,
    Math.min(
      families.length - 1,
      (parseInt(location.hash.slice(8), 10) || 1) - 1,
    ),
  ),
);

const fs = require("fs-extra");
const path = require("path");

async function readJsonSafe(
  filePath
) {
  try {
    return await fs.readJson(
      filePath
    );
  } catch (e) {
    return null;
  }
}

function niceNameFromFile(
  file
) {
  const base = path
    .basename(file)
    .replace(
      /artillery-|\.json$/g,
      ""
    );
  const map = {
    api: "API",
    angular:
      "Angular CSR",
    "angular-ssr":
      "Angular SSR",
    nextjs:
      "Next.js",
    react:
      "React CSR",
  };
  return (
    map[base] ||
    base
  );
}

function extractAggregate(
  doc
) {
  if (!doc)
    return {};
  if (doc.aggregate)
    return doc.aggregate;
  if (
    doc.report &&
    doc.report
      .aggregate
  )
    return doc
      .report
      .aggregate;
  if (
    Array.isArray(
      doc.intermediate
    ) &&
    doc.intermediate
      .length > 0
  ) {
    return doc
      .intermediate[
      doc
        .intermediate
        .length - 1
    ];
  }
  return doc;
}

function getNumber(
  obj,
  pathArr,
  fallback = 0
) {
  try {
    return (
      pathArr.reduce(
        (o, k) =>
          o &&
          o[k] !==
            undefined
            ? o[k]
            : undefined,
        obj
      ) ?? fallback
    );
  } catch {
    return fallback;
  }
}

function buildHtmlReport(
  title,
  agg
) {
  const scenariosCreated =
    getNumber(agg, [
      "scenariosCreated",
    ]);
  const scenariosCompleted =
    getNumber(agg, [
      "scenariosCompleted",
    ]);
  const requestsCompleted =
    getNumber(agg, [
      "requestsCompleted",
    ]);
  const errorsCount =
    (() => {
      if (
        !agg.errors
      )
        return 0;
      return Object.values(
        agg.errors
      ).reduce(
        (s, v) =>
          s +
          Number(
            v || 0
          ),
        0
      );
    })();

  const latency =
    agg.latency ||
    {};
  const rps =
    agg.rps || {};
  const codes =
    agg.codes ||
    agg.httpCodes ||
    agg[
      "http.codes"
    ] ||
    {};

  const tableRows =
    Object.entries(
      codes
    )
      .map(
        ([
          code,
          count,
        ]) =>
          `<tr><td>${code}</td><td>${count}</td></tr>`
      )
      .join("") ||
    '<tr><td colspan="2">Brak danych</td></tr>';

  return `<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Raport Artillery – ${title}</title>
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, 'Helvetica Neue', Arial, 'Noto Sans', 'Apple Color Emoji', 'Segoe UI Emoji'; margin: 24px; color: #111; }
    h1 { margin: 0 0 8px; }
    h2 { margin-top: 28px; }
    .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
    .card { border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px 14px; background: #fafafa; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; }
    th, td { border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; }
    th { background: #f3f4f6; }
    .muted { color: #6b7280; }
    .ok { color: #065f46; }
    .warn { color: #92400e; }
    .err { color: #7f1d1d; }
    footer { margin-top: 24px; color: #6b7280; font-size: 12px; }
  </style>
  </head>
  <body>
    <h1>Raport Artillery – ${title}</h1>
    <p class="muted">Podsumowanie obciążenia i jakości odpowiedzi</p>

    <div class="summary">
      <div class="card"><strong>Scenariusze utworzone</strong><br/>${scenariosCreated}</div>
      <div class="card"><strong>Scenariusze ukończone</strong><br/>${scenariosCompleted}</div>
      <div class="card"><strong>Żądania ukończone</strong><br/>${requestsCompleted}</div>
      <div class="card"><strong>Błędy</strong><br/><span class="${
        errorsCount
          ? "err"
          : "ok"
      }">${errorsCount}</span></div>
    </div>

    <h2>Wydajność</h2>
    <div class="summary">
      <div class="card"><strong>RPS (średnio)</strong><br/>${
        getNumber(
          rps,
          ["mean"],
          0
        ).toFixed
          ? getNumber(
              rps,
              [
                "mean",
              ],
              0
            ).toFixed(
              2
            )
          : getNumber(
              rps,
              [
                "mean",
              ],
              0
            )
      }</div>
      <div class="card"><strong>Opóźnienie p50</strong><br/>${getNumber(
        latency,
        ["median"],
        getNumber(
          latency,
          ["p50"],
          0
        )
      )} ms</div>
      <div class="card"><strong>Opóźnienie p95</strong><br/>${getNumber(
        latency,
        ["p95"],
        0
      )} ms</div>
      <div class="card"><strong>Opóźnienie p99</strong><br/>${getNumber(
        latency,
        ["p99"],
        0
      )} ms</div>
    </div>

    <h2>Kody HTTP</h2>
    <table>
      <thead><tr><th>Kod</th><th>Liczba</th></tr></thead>
      <tbody>${tableRows}</tbody>
    </table>

    ${
      agg.errors
        ? `<h2>Błędy</h2><ul>${Object.entries(
            agg.errors
          )
            .map(
              ([
                k,
                v,
              ]) =>
                `<li><strong>${k}:</strong> ${v}</li>`
            )
            .join(
              ""
            )}</ul>`
        : ""
    }

    <footer>Raport wygenerowany automatycznie – Artillery JSON → Raport PL</footer>
  </body>
</html>`;
}

function buildMarkdownReport(
  title,
  agg
) {
  const scenariosCreated =
    getNumber(agg, [
      "scenariosCreated",
    ]);
  const scenariosCompleted =
    getNumber(agg, [
      "scenariosCompleted",
    ]);
  const requestsCompleted =
    getNumber(agg, [
      "requestsCompleted",
    ]);
  const latency =
    agg.latency ||
    {};
  const rps =
    agg.rps || {};
  const codes =
    agg.codes ||
    agg.httpCodes ||
    agg[
      "http.codes"
    ] ||
    {};
  const errors =
    agg.errors ||
    {};

  const lines = [];
  lines.push(
    `# Raport Artillery – ${title}`
  );
  lines.push("");
  lines.push(
    "## Podsumowanie"
  );
  lines.push(
    `- Scenariusze utworzone: ${scenariosCreated}`
  );
  lines.push(
    `- Scenariusze ukończone: ${scenariosCompleted}`
  );
  lines.push(
    `- Żądania ukończone: ${requestsCompleted}`
  );
  lines.push("");
  lines.push(
    "## Wydajność"
  );
  lines.push(
    `- RPS (średnio): ${getNumber(
      rps,
      ["mean"],
      0
    )}`
  );
  lines.push(
    `- Opóźnienie p50: ${getNumber(
      latency,
      ["median"],
      getNumber(
        latency,
        ["p50"],
        0
      )
    )} ms`
  );
  lines.push(
    `- Opóźnienie p95: ${getNumber(
      latency,
      ["p95"],
      0
    )} ms`
  );
  lines.push(
    `- Opóźnienie p99: ${getNumber(
      latency,
      ["p99"],
      0
    )} ms`
  );
  lines.push("");
  lines.push(
    "## Kody HTTP"
  );
  if (
    Object.keys(
      codes
    ).length === 0
  ) {
    lines.push(
      "- Brak danych"
    );
  } else {
    Object.entries(
      codes
    ).forEach(
      ([
        code,
        count,
      ]) =>
        lines.push(
          `- ${code}: ${count}`
        )
    );
  }
  if (
    Object.keys(
      errors
    ).length > 0
  ) {
    lines.push("");
    lines.push(
      "## Błędy"
    );
    Object.entries(
      errors
    ).forEach(
      ([
        err,
        count,
      ]) =>
        lines.push(
          `- ${err}: ${count}`
        )
    );
  }
  return lines.join(
    "\n"
  );
}

async function main() {
  const reportsDir =
    path.join(
      __dirname,
      "reports"
    );
  await fs.ensureDir(
    reportsDir
  );

  const files = (
    await fs.readdir(
      reportsDir
    )
  ).filter((f) =>
    /^artillery-.*\.json$/i.test(
      f
    )
  );

  if (
    files.length ===
    0
  ) {

    process.exit(1);
  }

  const indexItems =
    [];

  for (const file of files) {
    const filePath =
      path.join(
        reportsDir,
        file
      );
    const data =
      await readJsonSafe(
        filePath
      );
    if (!data) {

      continue;
    }

    const title =
      niceNameFromFile(
        file
      );
    const agg =
      extractAggregate(
        data
      );
    const html =
      buildHtmlReport(
        title,
        agg
      );
    const md =
      buildMarkdownReport(
        title,
        agg
      );

    const outHtml =
      path.join(
        reportsDir,
        file.replace(
          /\.json$/i,
          "-pl.html"
        )
      );
    const outMd =
      path.join(
        reportsDir,
        file.replace(
          /\.json$/i,
          "-pl.md"
        )
      );
    await fs.writeFile(
      outHtml,
      html,
      "utf8"
    );
    await fs.writeFile(
      outMd,
      md,
      "utf8"
    );

    indexItems.push(
      {
        title,
        html: path.basename(
          outHtml
        ),
        md: path.basename(
          outMd
        ),
      }
    );

  }

  const indexHtml = `<!doctype html>
<html lang="pl"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Raporty Artillery (PL)</title>
<style>body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Ubuntu,Cantarell,'Helvetica Neue',Arial;margin:24px}h1{margin:0 0 12px}ul{padding-left:18px}li{margin:6px 0}</style>
</head><body>
<h1>Raporty Artillery (PL)</h1>
<ul>
${indexItems
  .map(
    (i) =>
      `<li><a href="${i.html}">${i.title}</a> <span style="color:#6b7280">(Markdown: <a href="${i.md}">${i.md}</a>)</span></li>`
  )
  .join("\n")}
</ul>
<p style="color:#6b7280">Wyniki bazują na JSON wygenerowanym przez Artillery</p>
</body></html>`;

  await fs.writeFile(
    path.join(
      reportsDir,
      "artillery-pl-index.html"
    ),
    indexHtml,
    "utf8"
  );

}

if (
  require.main ===
  module
) {
  main().catch(
    (err) => {

      process.exit(
        1
      );
    }
  );
}

module.exports = {
  main,
};

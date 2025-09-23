function metric(
  data,
  key
) {
  return (
    (data &&
      data.metrics &&
      data.metrics[
        key
      ]) ||
    {}
  );
}

function fmtNumber(
  value,
  digits = 2
) {
  if (
    value ===
      undefined ||
    value ===
      null ||
    Number.isNaN(
      value
    )
  )
    return "-";
  const num =
    Number(value);
  if (
    !Number.isFinite(
      num
    )
  )
    return String(
      value
    );
  return num.toFixed(
    digits
  );
}

export function htmlReportPL(
  title,
  data
) {
  const httpReqs =
    metric(
      data,
      "http_reqs"
    );
  const httpReqDuration =
    metric(
      data,
      "http_req_duration"
    );
  const httpReqFailed =
    metric(
      data,
      "http_req_failed"
    );
  const iterations =
    metric(
      data,
      "iterations"
    );
  const checks =
    metric(
      data,
      "checks"
    );
  const dataReceived =
    metric(
      data,
      "data_received"
    );
  const dataSent =
    metric(
      data,
      "data_sent"
    );
  const vus =
    metric(
      data,
      "vus"
    );
  const vusMax =
    metric(
      data,
      "vus_max"
    );

  const p95 =
    httpReqDuration[
      "p(95)"
    ];
  const p99 =
    httpReqDuration[
      "p(99)"
    ];

  return `<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Raport k6 – ${title}</title>
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, 'Helvetica Neue', Arial; margin: 24px; color: #111; }
    h1 { margin: 0 0 8px; }
    h2 { margin-top: 28px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
    .card { border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px 14px; background: #fafafa; }
    .muted { color: #6b7280; }
    .ok { color: #065f46; }
    .err { color: #7f1d1d; }
    footer { margin-top: 24px; color: #6b7280; font-size: 12px; }
  </style>
</head>
<body>
  <h1>Raport k6 – ${title}</h1>
  <p class="muted">Podsumowanie testu obciążeniowego</p>

  <div class="grid">
    <div class="card"><strong>Iteracje</strong><br/>${
      iterations.count ??
      "-"
    }</div>
    <div class="card"><strong>Żądania HTTP</strong><br/>${
      httpReqs.count ??
      "-"
    }</div>
    <div class="card"><strong>Sprawdzenia (checks)</strong><br/>✅ ${
      checks.passes ??
      0
    } / ❌ ${
    checks.fails ??
    0
  }</div>
    <div class="card"><strong>Błędy HTTP</strong><br/><span class="${
      (httpReqFailed.rate ??
        0) > 0
        ? "err"
        : "ok"
    }">${fmtNumber(
    httpReqFailed.rate *
      100 || 0,
    2
  )}%</span></div>
  </div>

  <h2>Opóźnienia (http_req_duration)</h2>
  <div class="grid">
    <div class="card"><strong>Średnia</strong><br/>${fmtNumber(
      httpReqDuration.avg,
      1
    )} ms</div>
    <div class="card"><strong>P95</strong><br/>${fmtNumber(
      p95,
      1
    )} ms</div>
    <div class="card"><strong>P99</strong><br/>${fmtNumber(
      p99,
      1
    )} ms</div>
    <div class="card"><strong>Max</strong><br/>${fmtNumber(
      httpReqDuration.max,
      1
    )} ms</div>
  </div>

  <h2>Zasoby i wątki</h2>
  <div class="grid">
    <div class="card"><strong>Dane pobrane</strong><br/>${fmtNumber(
      dataReceived.bytes ||
        dataReceived.total,
      0
    )} B</div>
    <div class="card"><strong>Dane wysłane</strong><br/>${fmtNumber(
      dataSent.bytes ||
        dataSent.total,
      0
    )} B</div>
    <div class="card"><strong>VU (aktualne)</strong><br/>${
      vus.value ??
      "-"
    }</div>
    <div class="card"><strong>VU (maks.)</strong><br/>${
      vusMax.value ??
      "-"
    }</div>
  </div>

  <footer>Raport wygenerowany automatycznie – k6 (PL)</footer>
</body>
</html>`;
}

export function mdReportPL(
  title,
  data
) {
  const httpReqs =
    metric(
      data,
      "http_reqs"
    );
  const httpReqDuration =
    metric(
      data,
      "http_req_duration"
    );
  const httpReqFailed =
    metric(
      data,
      "http_req_failed"
    );
  const iterations =
    metric(
      data,
      "iterations"
    );
  const checks =
    metric(
      data,
      "checks"
    );

  const lines = [];
  lines.push(
    `# Raport k6 – ${title}`
  );
  lines.push("");
  lines.push(
    "## Podsumowanie"
  );
  lines.push(
    `- Iteracje: ${
      iterations.count ??
      "-"
    }`
  );
  lines.push(
    `- Żądania HTTP: ${
      httpReqs.count ??
      "-"
    }`
  );
  lines.push(
    `- Checks: ✅ ${
      checks.passes ??
      0
    } / ❌ ${
      checks.fails ??
      0
    }`
  );
  lines.push(
    `- Błędy HTTP: ${fmtNumber(
      (httpReqFailed.rate ||
        0) * 100,
      2
    )}%`
  );
  lines.push("");
  lines.push(
    "## Opóźnienia (http_req_duration)"
  );
  lines.push(
    `- Średnia: ${fmtNumber(
      httpReqDuration.avg,
      1
    )} ms`
  );
  lines.push(
    `- P95: ${fmtNumber(
      httpReqDuration[
        "p(95)"
      ],
      1
    )} ms`
  );
  lines.push(
    `- P99: ${fmtNumber(
      httpReqDuration[
        "p(99)"
      ],
      1
    )} ms`
  );
  lines.push(
    `- Max: ${fmtNumber(
      httpReqDuration.max,
      1
    )} ms`
  );
  return lines.join(
    "\n"
  );
}

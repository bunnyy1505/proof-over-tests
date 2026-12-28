"use strict";

const $ = (id) => document.getElementById(id);
const node = (tag, text, className) => {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
};

const reference = window.REFERENCE;
let rows = reference.rows;
let selected = rows.find(row => category(row) === "properties")?.mutant || rows[0].mutant;
let filter = "all";
let lastFinished = null;
let connected = false;
let starting = false;
let polling = false;

function category(row) {
  if (row.examples === "caught" && row.properties === "caught") return "both";
  if (row.properties === "caught") return "properties";
  if (row.examples === "caught") return "examples";
  return "missed";
}

const categoryInfo = {
  both: {className: "both", label: "Both caught"},
  properties: {className: "properties-only", label: "Properties only"},
  examples: {className: "examples-only", label: "Examples only"},
  missed: {className: "missed", label: "Both missed"}
};

function shortId(id) {
  const match = id.split("ǁ").at(-1).match(/^(.*)__mutmut_(\d+)$/);
  return match ? match[1] + " #" + match[2] : id;
}

function percent(value, total) {
  return total ? value / total * 100 : 0;
}
function signed(value) { return value > 0 ? "+" : ""; }
function countText(value, total) { return value + " of " + total + " caught"; }

function renderMetrics() {
  const total = rows.length;
  const examples = rows.filter(row => row.examples === "caught").length;
  const properties = rows.filter(row => row.properties === "caught").length;
  const a = percent(examples, total), b = percent(properties, total);
  $("total").textContent = total;
  $("example-score").textContent = a.toFixed(1) + "%";
  $("property-score").textContent = b.toFixed(1) + "%";
  $("delta").textContent = signed(b - a) + (b - a).toFixed(1) + " pp";
  $("example-count").textContent = countText(examples, total);
  $("property-count").textContent = countText(properties, total);
  $("extra-count").textContent = (properties >= examples ?
    (properties - examples) + " more caught by properties" :
    (examples - properties) + " more caught by examples");
  $("example-bar").value = a;
  $("property-bar").value = b;
  $("example-bar-label").textContent = examples + " / " + total;
  $("property-bar-label").textContent = properties + " / " + total;
}

function renderMap() {
  const cells = rows.map(row => {
    const info = categoryInfo[category(row)];
    const label = shortId(row.mutant) + " — " + info.label;
    const button = node("button", "", "map-cell " + info.className +
      (row.mutant === selected ? " selected" : ""));
    button.type = "button";
    button.title = label;
    button.dataset.mutant = row.mutant;
    button.setAttribute("aria-label", label);
    button.setAttribute("aria-pressed", String(row.mutant === selected));
    button.addEventListener("click", () => {
      filter = "all";
      $("search").value = "";
      renderFilters();
      selected = row.mutant;
      renderAll();
      document.getElementById("mutations").scrollIntoView();
    });
    return button;
  });
  $("mutation-map").replaceChildren(...cells);
  $("map-legend").replaceChildren(...Object.entries(categoryInfo).map(([key, info]) => {
    const wrapper = node("span");
    const swatch = node("i", "", "swatch " + info.className);
    const count = node("b", String(rows.filter(row => category(row) === key).length));
    wrapper.append(swatch, count, document.createTextNode(info.label));
    return wrapper;
  }));
}

function statusTag(status) {
  return node("span", status === "caught" ? "Caught" : "Missed",
    "result-tag " + (status === "caught" ? "caught-tag" : "missed-tag"));
}

function displayedRows() {
  const term = $("search").value.trim().toLowerCase();
  return rows.filter(row => (filter === "all" || category(row) === filter) &&
    (!term || (row.mutant + " " + row.edit).toLowerCase().includes(term)));
}

function renderFilters() {
  $("filters").querySelectorAll("button").forEach(button => {
    const active = button.dataset.filter === filter;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
}

function renderTable() {
  const visible = displayedRows();
  $("row-count").textContent = visible.length + " / " + rows.length + " changes";
  if (!visible.some(row => row.mutant === selected)) selected = visible[0]?.mutant || null;
  const body = visible.map(row => {
    const tr = node("tr", undefined, row.mutant === selected ? "selected" : "");
    const id = node("td");
    const button = node("button", shortId(row.mutant), "mutation-link");
    button.type = "button";
    button.title = row.mutant;
    button.setAttribute("aria-pressed", String(row.mutant === selected));
    button.addEventListener("click", () => selectMutation(row.mutant));
    id.append(button);
    const ex = node("td"), prop = node("td");
    ex.append(statusTag(row.examples));
    prop.append(statusTag(row.properties));
    tr.append(id, ex, prop);
    return tr;
  });
  if (!body.length) {
    const tr = node("tr"), td = node("td", "No mutations match these filters.", "muted");
    td.colSpan = 3;
    tr.append(td);
    body.push(tr);
  }
  $("mutation-table").replaceChildren(...body);
}

function renderDetails() {
  const row = rows.find(row => row.mutant === selected);
  if (!row) {
    $("mutation-details").replaceChildren(node("p", "Select a mutation to see its code change.", "muted"));
    return;
  }
  const heading = node("h3", shortId(row.mutant));
  const summary = node("div", undefined, "detail-meta");
  for (const [label, status] of [["Examples", row.examples], ["Properties", row.properties]]) {
    const item = node("span", label);
    item.append(statusTag(status));
    summary.append(item);
  }
  // compare.py renders the removed and inserted lines using the diff markers.
  const parts = row.edit.match(/^- (.*?) \+ (.*)$/s);
  const details = [heading, summary];
  if (parts) {
    details.push(node("p", "ORIGINAL", "diff-label"), node("pre", parts[1], "diff-code before"),
      node("p", "CHANGED", "diff-label"), node("pre", parts[2], "diff-code after"));
  } else {
    details.push(node("pre", row.edit, "diff-code"));
  }
  const message = {
    both: "Both suites detected this change.",
    properties: "The property suite detected this change. The example suite still passed.",
    examples: "The example suite detected this change. The property suite still passed.",
    missed: "Both suites passed with this change. Inspect the rule to decide whether the change matters."
  };
  details.push(node("p", message[category(row)], "info"));
  $("mutation-details").replaceChildren(...details);
}

function selectMutation(id) {
  selected = id;
  // Update the selected row without replacing the focused button.
  $("mutation-table").querySelectorAll("tr").forEach(tr => {
    const button = tr.querySelector("button");
    const active = button?.title === id;
    tr.classList.toggle("selected", active);
    button?.setAttribute("aria-pressed", String(active));
  });
  $("mutation-map").querySelectorAll("button").forEach(button => {
    const active = button.dataset.mutant === id;
    button.classList.toggle("selected", active);
    button.setAttribute("aria-pressed", String(active));
  });
  renderDetails();
}

function renderAll() {
  renderMetrics();
  renderTable();
  renderMap();
  renderDetails();
}

$("filters").addEventListener("click", event => {
  const button = event.target.closest("[data-filter]");
  if (!button) return;
  filter = button.dataset.filter;
  renderFilters();
  renderAll();
});
$("search").addEventListener("input", renderAll);
$("rule-list").replaceChildren(...reference.rules.map(rule => node("li", rule)));

function updateDemo() {
  const amount = Number($("amount").value);
  const original = amount > 500 ? "Rejected" : "Allowed";
  const mutant = amount >= 500 ? "Rejected" : "Allowed";
  $("amount-value").textContent = "₹" + amount;
  for (const [id, result] of [["original-result", original], ["mutant-result", mutant]]) {
    $(id).textContent = result;
    $(id).className = result.toLowerCase();
  }
  $("demo-note").textContent = amount === 500 ?
    "The original ledger allows this transfer. The mutation rejects it, even though the account has enough money." :
    "Both conditions agree at this amount. Try ₹500 to see the boundary defect.";
}
$("amount").addEventListener("input", updateDemo);
document.querySelectorAll("[data-amount]").forEach(button => button.addEventListener("click", () => {
  $("amount").value = button.dataset.amount;
  updateDemo();
}));

$("export").addEventListener("click", () => {
  const fields = ["mutant", "edit", "examples", "properties"];
  const quote = value => '"' + String(value ?? "").replaceAll('"', '""') + '"';
  const csv = [fields.join(","), ...rows.map(row => fields.map(field => quote(row[field])).join(","))].join("\r\n") + "\r\n";
  const url = URL.createObjectURL(new Blob([csv], {type: "text/csv;charset=utf-8"}));
  const link = node("a");
  link.href = url;
  link.download = "proof-over-tests-results.csv";
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

document.querySelectorAll(".nav-link").forEach(link => link.addEventListener("click", () => {
  document.querySelectorAll(".nav-link").forEach(item => item.classList.toggle("active", item === link));
}));

function connectionStatus(online) {
  connected = online;
  $("connection-dot").className = "dot " + (online ? "online" : "offline");
  $("connection").textContent = online ? "Local runner connected" : "Saved report";
  $("connection-help").textContent = online ? "Run the original tests and replay the exported mutations on this computer." :
    "Open Launch-Dashboard.cmd on Windows to run a new verification.";
  $("run").disabled = !online || starting;
}

function updateRunState(state) {
  const running = state.status === "running";
  $("run").disabled = running || !connected || starting;
  $("run").textContent = running ? "Verification running…" : "▶ Run verification";
  $("run-banner").classList.toggle("error", state.status === "error");
  $("progress-wrap").hidden = !running;
  $("run-progress").max = state.total || rows.length || 1;
  $("run-progress").value = state.done || 0;
  $("progress-label").textContent = state.total ? state.done + " / " + state.total + " mutations" : "Preparing…";
  if (state.status === "complete") {
    $("run-title").textContent = "Verification complete";
    $("run-message").textContent = state.message + " " + new Date(state.finished).toLocaleTimeString();
  } else if (state.status === "error") {
    $("run-title").textContent = "Verification error";
    $("run-message").textContent = state.error || state.message;
  } else if (running) {
    $("run-title").textContent = "Testing both suites";
    $("run-message").textContent = state.message + " The chart shows the last completed report.";
  } else {
    $("run-title").textContent = "Reference results";
    $("run-message").textContent = "Ready. Run verification to check the original tests and all exported mutations again.";
  }
  if (state.rows && state.finished !== lastFinished) {
    rows = state.rows;
    lastFinished = state.finished;
    $("data-source").textContent = "Local run";
    renderAll();
  }
}

async function poll() {
  if (polling) return;
  polling = true;
  try {
    const response = await fetch("/api/state", {cache: "no-store"});
    if (!response.ok) throw new Error("Local runner unavailable.");
    const state = await response.json();
    if (typeof state.status !== "string") throw new Error("Unexpected runner response.");
    connectionStatus(true);
    updateRunState(state);
  } catch (error) {
    connectionStatus(false);
    $("run-title").textContent = "Saved report";
    $("run-message").textContent = "Local runner is unavailable. Double-click Launch-Dashboard.cmd to run tests.";
    $("progress-wrap").hidden = true;
  } finally {
    polling = false;
  }
}
$("run").addEventListener("click", async () => {
  if (!connected || starting) return;
  starting = true;
  $("run").disabled = true;
  try {
    const response = await fetch("/api/run", {method: "POST"});
    if (!response.ok && response.status !== 409) {
      const error = await response.json();
      throw new Error(error.error || "Unable to start verification.");
    }
  } catch (error) {
    $("run-title").textContent = "Could not start";
    $("run-message").textContent = error.message;
  } finally {
    starting = false;
    await poll();
  }
});

renderAll();
updateDemo();
if (location.protocol === "http:" && location.hostname === "127.0.0.1") {
  poll();
  setInterval(poll, 900);
} else {
  connectionStatus(false);
  $("run-title").textContent = "Saved reference report";
  $("run-message").textContent = "Explore the results without installing anything. To run fresh tests, double-click Launch-Dashboard.cmd on Windows.";
}

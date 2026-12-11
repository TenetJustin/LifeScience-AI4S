import { findNode, queryCatalog, validateCatalog } from "./catalog-core.mjs";

const byId = (id) => document.getElementById(id);
const inputs = ["query", "format", "release", "reset-filters", "modes", "import-button", "export-button"];
const ui = {
  query: byId("query"),
  format: byId("format"),
  release: byId("release"),
  taxonomy: byId("taxonomy"),
  status: byId("status"),
  results: byId("results"),
  detail: byId("detail-content"),
  importFile: byId("import-file"),
};
const state = { catalog: null, mode: "A", node: null, recordId: null, expanded: new Map() };
const relationLabels = {
  supersedes: "替代旧版",
  derived_from: "派生自",
  describes: "描述",
  references: "参见",
};

function element(tag, content, className) {
  const node = document.createElement(tag);
  if (content !== undefined) node.textContent = content;
  if (className) node.className = className;
  return node;
}

function button(content, className, run) {
  const node = element("button", content, className);
  node.type = "button";
  node.addEventListener("click", run);
  return node;
}

function setStatus(message) {
  ui.status.textContent = message;
}

function setSelect(select, values, label) {
  const choices = [...new Set(values)].sort((a, b) => a.localeCompare(b, "zh-CN", { numeric: true }));
  select.replaceChildren(new Option(label, ""), ...choices.map((value) => new Option(value, value)));
}

function installCatalog(candidate) {
  const catalog = validateCatalog(candidate);
  state.catalog = catalog;
  state.mode = "A";
  state.node = null;
  state.recordId = null;
  state.expanded = new Map();
  byId("modes").querySelector('input[value="A"]').checked = true;
  byId("snapshot-name").textContent = catalog.label + " · " + catalog.snapshot;
  ui.query.value = "";
  setSelect(ui.format, catalog.records.map((record) => record.format), "全部格式");
  setSelect(ui.release, catalog.records.map((record) => record.release), "全部版本");
  inputs.forEach((id) => { byId(id).disabled = false; });
  renderTree();
  renderResults();
  renderDetail();
}

function updateTreeSelection() {
  for (const control of ui.taxonomy.querySelectorAll(".tree-button")) {
    control.setAttribute("aria-pressed", String(control.dataset.nodeId === (state.node ?? "")));
  }
}

function browseNode(nodeId) {
  state.node = nodeId;
  updateTreeSelection();
  renderResults();
}

function renderTree() {
  if (state.mode === "metadata") {
    byId("track-information").textContent = "可检索尚未分类的公开题录。";
    ui.taxonomy.replaceChildren();
    return;
  }
  const track = state.catalog.tracks[state.mode];
  byId("track-information").textContent = track.label + " · " + track.version;
  if (!state.expanded.has(state.mode)) state.expanded.set(state.mode, new Set());
  const expanded = state.expanded.get(state.mode);
  const children = new Map();
  track.nodes.forEach((node, ordinal) => {
    if (!children.has(node.parent)) children.set(node.parent, []);
    children.get(node.parent).push({ node, ordinal });
  });

  function branch(parent) {
    const list = element("ul", undefined, parent === null ? "tree" : "");
    for (const { node, ordinal } of children.get(parent) ?? []) {
      const item = element("li");
      const row = element("div", undefined, "tree-row");
      const select = button(node.name, "tree-button", () => browseNode(node.id));
      select.dataset.nodeId = node.id;
      select.append(element("span", node.code, "tree-code"));
      if (children.has(node.id)) {
        const nested = branch(node.id);
        nested.id = "tree-children-" + ordinal;
        const toggle = button("", "tree-toggle", () => {
          if (expanded.has(node.id)) expanded.delete(node.id);
          else expanded.add(node.id);
          showChildren();
        });
        toggle.setAttribute("aria-controls", nested.id);

        function showChildren() {
          const open = expanded.has(node.id);
          nested.hidden = !open;
          toggle.textContent = open ? "−" : "+";
          toggle.setAttribute("aria-expanded", String(open));
          toggle.setAttribute("aria-label", (open ? "折叠 " : "展开 ") + node.name);
        }

        showChildren();
        row.append(toggle, select);
        item.append(row, nested);
      } else {
        row.append(element("span", undefined, "tree-spacer"), select);
        item.append(row);
      }
      list.append(item);
    }
    return list;
  }

  const all = button("本轨全部", "tree-button", () => browseNode(null));
  all.dataset.nodeId = "";
  ui.taxonomy.replaceChildren(all, branch(null));
  updateTreeSelection();
}

function chooseRecord(recordId, focusDetail = false) {
  state.recordId = recordId;
  for (const card of ui.results.querySelectorAll(".record-card")) {
    card.setAttribute("aria-pressed", String(card.dataset.recordId === recordId));
  }
  renderDetail();
  if (focusDetail) byId("detail-heading").focus();
}

function renderResults() {
  const records = queryCatalog(state.catalog, {
    mode: state.mode,
    node: state.node,
    query: ui.query.value,
    format: ui.format.value,
    release: ui.release.value,
  });
  const cards = records.map((record) => {
    const item = element("li");
    const card = button(undefined, "record-card", () => chooseRecord(record.id, true));
    const node = findNode(state.catalog, state.mode, record.classification[state.mode]);
    card.dataset.recordId = record.id;
    card.setAttribute("aria-pressed", String(record.id === state.recordId));
    const attrs = [record.release, record.format, node?.code].filter(Boolean).join(" · ");
    card.append(element("strong", record.title), element("span", attrs, "record-meta"),
                element("span", record.summary, "record-abstract"));
    item.append(card);
    return item;
  });
  ui.results.replaceChildren(...cards);
  byId("count").textContent = records.length + " 条题录";
  byId("empty").hidden = records.length !== 0;
}

function resolvePointer(pointer) {
  if (!pointer.startsWith("/")) return undefined;
  let value = state.catalog;
  for (const part of pointer.slice(1).split("/")) {
    const key = part.replace(/~1/g, "/").replace(/~0/g, "~");
    if (value === null || typeof value !== "object" || !Object.hasOwn(value, key)) return undefined;
    value = value[key];
  }
  if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") return value;
  return undefined;
}

function evidenceList(record) {
  const list = element("ul", undefined, "detail-list");
  for (const proof of record.evidence) {
    const entry = element("li");
    const group = element("details", undefined, "evidence-row");
    group.append(element("summary", proof.label), element("code", proof.locator), element("p", proof.note, "muted"));
    const value = resolvePointer(proof.locator);
    if (value !== undefined) group.append(element("p", String(value)));
    else group.append(element("p", "本快照无可定位的对应字段。", "muted"));
    if (proof.url) {
      const link = element("a", "规范参考");
      link.href = proof.url;
      link.rel = "noopener noreferrer";
      link.target = "_blank";
      group.append(link);
    }
    entry.append(group);
    list.append(entry);
  }
  return list;
}

function makeRecordLinks(list, emptyLabel) {
  if (!list.length) return element("p", emptyLabel, "muted");
  const links = element("ul", undefined, "detail-list");
  for (const { name, target } of list) {
    const item = element("li");
    if (target) item.append(button(name, "link-button", () => chooseRecord(target.id, true)));
    else item.append(element("span", name, "muted"));
    links.append(item);
  }
  return links;
}

function renderDetail() {
  const record = state.catalog.records.find((item) => item.id === state.recordId);
  if (!record) {
    ui.detail.replaceChildren(element("p", "从检索结果选择一条题录，查看版本、证据和关联。", "muted"));
    return;
  }
  const specification = element("dl");
  const fields = [["记录标识", record.id], ["资产标识", record.asset_id], ["发行版", record.release],
                  ["数据格式", record.format]];
  for (const mode of ["A", "E"]) {
    const node = findNode(state.catalog, mode, record.classification[mode]);
    fields.push([mode + " 轨", node ? node.name + " · " + node.code : "待分类"]);
  }
  if (record.previous_release) fields.push(["上一个发行版", record.previous_release]);
  for (const [key, value] of fields) specification.append(element("dt", key), element("dd", value));

  const otherReleases = state.catalog.records.filter((item) => item.asset_id === record.asset_id && item.id !== record.id);
  const versions = otherReleases.map((target) => ({ name: "查看 " + target.release, target }));
  const relations = record.relations.map(({ kind, target: id }) => {
    const target = state.catalog.records.find((item) => item.id === id);
    return { name: (relationLabels[kind] ?? kind) + " · " + (target?.title ?? id), target };
  });
  ui.detail.replaceChildren(
    element("h3", record.title, "record-title"), element("p", record.summary), specification,
    element("h3", "版本记录"), makeRecordLinks(versions, "此快照没有该资产的其他发行版。"),
    element("h3", "合成证据"), record.evidence.length ? evidenceList(record) : element("p", "此题录暂未提供证据定位。", "muted"),
    element("h3", "相关题录"), makeRecordLinks(relations, "此题录没有已登记关联。"),
  );
}

ui.query.addEventListener("input", renderResults);
ui.format.addEventListener("change", renderResults);
ui.release.addEventListener("change", renderResults);
byId("filters").addEventListener("submit", (event) => event.preventDefault());
byId("modes").addEventListener("change", (event) => {
  state.mode = event.target.value;
  state.node = null;
  renderTree();
  renderResults();
});
byId("reset-filters").addEventListener("click", () => {
  ui.query.value = "";
  ui.format.value = "";
  ui.release.value = "";
  browseNode(null);
});

byId("import-button").addEventListener("click", () => ui.importFile.click());
ui.importFile.addEventListener("change", async () => {
  const file = ui.importFile.files[0];
  if (!file) return;
  try {
    if (file.size > 2 * 1024 * 1024) throw new Error("文件超过 2 MiB。");
    installCatalog(JSON.parse(await file.text()));
    setStatus("已导入合成目录 " + state.catalog.snapshot + "。");
  } catch (error) {
    setStatus("导入未完成，原目录已保留。 " + error.message);
  } finally {
    ui.importFile.value = "";
  }
});

byId("export-button").addEventListener("click", () => {
  const data = new Blob([JSON.stringify(state.catalog, null, 2) + "\n"], { type: "application/json" });
  const uri = URL.createObjectURL(data);
  const link = element("a");
  link.href = uri;
  link.download = state.catalog.snapshot.replace(/[^A-Za-z0-9_.-]/g, "_") + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(uri), 1000);
  setStatus("已导出合成目录 " + state.catalog.snapshot + "。");
});

try {
  const response = await fetch("./catalog.fixture.json");
  if (!response.ok) throw new Error("目录返回 HTTP " + response.status + "。");
  installCatalog(await response.json());
} catch (error) {
  byId("snapshot-name").textContent = "目录暂不可用";
  byId("count").textContent = "加载未完成";
  setStatus(error.message);
}

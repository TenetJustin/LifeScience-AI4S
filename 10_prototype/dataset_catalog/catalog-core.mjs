const TRACKS = ["A", "E"];

function requireObject(value, path) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    throw new Error(`${path} 必须是对象。`);
  }
  const prototype = Object.getPrototypeOf(value);
  if (prototype !== Object.prototype && prototype !== null) {
    throw new Error(`${path} 必须是 JSON 对象。`);
  }
  return value;
}

function requireArray(value, path) {
  if (!Array.isArray(value)) {
    throw new Error(`${path} 必须是数组。`);
  }
  return value;
}

function requireText(value, path, allowEmpty = false) {
  if (typeof value !== "string" || (!allowEmpty && !value.trim())) {
    throw new Error(`${path} 必须是${allowEmpty ? "" : "非空"}文本。`);
  }
  return value.trim();
}

function nullableText(value, path) {
  return value === null ? null : requireText(value, path);
}

function collectDescendants(nodes, root) {
  const children = new Map();
  for (const { id, parent } of nodes) {
    if (!children.has(parent)) children.set(parent, []);
    children.get(parent).push(id);
  }

  const descendants = new Set();
  const pending = [root];
  while (pending.length) {
    const parent = pending.pop();
    if (descendants.has(parent)) continue;
    descendants.add(parent);
    for (const child of children.get(parent) ?? []) pending.push(child);
  }
  return descendants;
}

function validateTrack(input, name) {
  const path = `tracks.${name}`;
  const track = requireObject(input, path);
  const ids = new Set();
  const codes = new Set();
  const nodes = Array.from(requireArray(track.nodes, `${path}.nodes`), (value, index) => {
    const nodePath = `${path}.nodes[${index}]`;
    const node = requireObject(value, nodePath);
    const id = requireText(node.id, `${nodePath}.id`);
    const code = requireText(node.code, `${nodePath}.code`);
    if (ids.has(id)) throw new Error(`${path} 有重复节点 ID。`);
    if (codes.has(code)) throw new Error(`${path} 有重复索书号。`);
    ids.add(id);
    codes.add(code);
    return {
      id,
      parent: nullableText(node.parent, `${nodePath}.parent`),
      name: requireText(node.name, `${nodePath}.name`),
      code,
    };
  });

  for (const node of nodes) {
    if (node.parent !== null && !ids.has(node.parent)) {
      throw new Error(`${path} 的节点 ${node.id} 引用了不存在的父节点。`);
    }
  }
  if (collectDescendants(nodes, null).size !== nodes.length + 1) {
    throw new Error(`${path} 的分类层级存在循环。`);
  }
  return {
    version: requireText(track.version, `${path}.version`),
    label: requireText(track.label, `${path}.label`),
    nodes,
  };
}

function validateClassification(input, path, nodeIds) {
  const assignments = requireObject(input, path);
  const classification = {};
  for (const [track, value] of Object.entries(assignments)) {
    if (!TRACKS.includes(track)) throw new Error(`${path} 含未识别的分类轨道。`);
    const nodeId = requireText(value, `${path}.${track}`);
    if (!nodeIds[track].has(nodeId)) {
      throw new Error(`${path}.${track} 引用了本轨中不存在的分类节点。`);
    }
    classification[track] = nodeId;
  }
  return classification;
}

function evidenceUrl(value, path) {
  const text = requireText(value, path);
  const url = new URL(text);
  if (url.protocol !== "https:" || url.username || url.password) {
    throw new Error(`${path} 必须是不含登录信息的 HTTPS 链接。`);
  }
  return url.href;
}

function validateEvidence(value, path) {
  const entry = requireObject(value, path);
  const evidence = {
    label: requireText(entry.label, `${path}.label`),
    locator: requireText(entry.locator, `${path}.locator`),
    note: requireText(entry.note, `${path}.note`, true),
  };
  if (entry.url !== undefined) evidence.url = evidenceUrl(entry.url, `${path}.url`);
  return evidence;
}

function validateRelation(value, path) {
  const entry = requireObject(value, path);
  return {
    kind: requireText(entry.kind, `${path}.kind`),
    target: requireText(entry.target, `${path}.target`),
  };
}

function validateRecord(input, path, nodeIds) {
  const record = requireObject(input, path);
  if (record.visibility !== "public") throw new Error(`${path} 必须是公开展示记录。`);

  const release = requireText(record.release, `${path}.release`);
  const previousRelease = nullableText(record.previous_release, `${path}.previous_release`);
  if (previousRelease === release) throw new Error(`${path} 的上一发行版不能指向自身。`);

  return {
    id: requireText(record.id, `${path}.id`),
    asset_id: requireText(record.asset_id, `${path}.asset_id`),
    release,
    previous_release: previousRelease,
    title: requireText(record.title, `${path}.title`),
    summary: requireText(record.summary, `${path}.summary`, true),
    format: requireText(record.format, `${path}.format`),
    visibility: "public",
    classification: validateClassification(record.classification, `${path}.classification`, nodeIds),
    evidence: Array.from(requireArray(record.evidence, `${path}.evidence`), (entry, index) =>
      validateEvidence(entry, `${path}.evidence[${index}]`),
    ),
    relations: Array.from(requireArray(record.relations, `${path}.relations`), (entry, index) =>
      validateRelation(entry, `${path}.relations[${index}]`),
    ),
  };
}

export function validateCatalog(input) {
  const catalog = requireObject(input, "目录");
  if (catalog.schema_version !== "catalog-fixture-1" || catalog.synthetic !== true) {
    throw new Error("只接受 catalog-fixture-1 版合成目录快照。");
  }

  const trackInput = requireObject(catalog.tracks, "tracks");
  const tracks = { A: validateTrack(trackInput.A, "A"), E: validateTrack(trackInput.E, "E") };
  const nodeIds = {
    A: new Set(tracks.A.nodes.map(({ id }) => id)),
    E: new Set(tracks.E.nodes.map(({ id }) => id)),
  };

  const recordIds = new Set();
  const releaseKeys = new Set();
  const records = Array.from(requireArray(catalog.records, "records"), (inputRecord, index) => {
    const record = validateRecord(inputRecord, `records[${index}]`, nodeIds);
    const releaseKey = JSON.stringify([record.asset_id, record.release]);
    if (recordIds.has(record.id)) throw new Error("存在重复的记录 ID。");
    if (releaseKeys.has(releaseKey)) throw new Error("同一资产的同一发行版出现多次。");
    recordIds.add(record.id);
    releaseKeys.add(releaseKey);
    return record;
  });

  return {
    schema_version: "catalog-fixture-1",
    snapshot: requireText(catalog.snapshot, "snapshot"),
    label: requireText(catalog.label, "label"),
    synthetic: true,
    tracks,
    records,
  };
}

export function findNode(catalog, mode, nodeId) {
  if (!TRACKS.includes(mode)) return null;
  return catalog.tracks[mode].nodes.find((node) => node.id === nodeId) ?? null;
}

function searchText(value) {
  return value.normalize("NFKC").toLowerCase();
}

export function queryCatalog(
  catalog,
  { mode = "metadata", node = null, query = "", format = "", release = "" } = {},
) {
  if (mode !== "metadata" && !TRACKS.includes(mode)) throw new Error("未识别的目录查询模式。");
  const track = mode === "metadata" ? null : catalog.tracks[mode];
  const codeById = new Map(track?.nodes.map(({ id, code }) => [id, code]));

  if (track && node !== null && !codeById.has(node)) return [];
  const subtree = track && node !== null ? collectDescendants(track.nodes, node) : null;
  const words = searchText(requireText(query, "query", true)).split(/\s+/u).filter(Boolean);
  const formatFilter = requireText(format, "format", true);
  const releaseFilter = requireText(release, "release", true);

  return catalog.records.filter((record) => {
    if (record.visibility !== "public") return false;
    if (formatFilter && record.format !== formatFilter) return false;
    if (releaseFilter && record.release !== releaseFilter) return false;

    const trackNode = track ? record.classification[mode] : undefined;
    if (track && !codeById.has(trackNode)) return false;
    if (subtree && !subtree.has(trackNode)) return false;

    const fields = [record.title, record.summary, record.id, record.asset_id, record.release];
    if (track) fields.push(codeById.get(trackNode));
    const searchable = searchText(fields.join(" "));
    return words.every((word) => searchable.includes(word));
  });
}

(() => {
  "use strict";
  const $ = (id) => document.getElementById("bq-" + id);
  const panel = $("overview");
  if (!panel) return;
  const fields = {
    HOLD:["Hold","wait"],NOT_STARTED:["Not started","quiet"],NOT_CHECKED:["Not checked","quiet"],
    UNASSIGNED:["Unassigned","quiet"],QUEUED:["Queued","quiet"],READY:["Ready","good"],ACTIVE:["Active","progress"],
    IN_PROGRESS:["In progress","progress"],MODELING:["Modeling","progress"],CHECKPOINT:["Checkpoint","progress"],
    READY_FOR_QA:["Ready for QA","progress"],IN_QA:["In QA","progress"],VERIFIED:["Verified","good"],
    FAILED:["Failed","bad"],REJECTED:["Rejected","bad"],BLOCKED:["Blocked","bad"],
    PASS:["Passed","good"],PASSED:["Passed","good"],NEEDS_FIX:["Needs fixes","wait"],CHECKED:["Checked","good"],
    TRANSFER_PENDING:["Transfer pending","wait"],TRANSFER_FAILED:["Transfer failed","bad"],UNKNOWN:["Unknown","quiet"]
  };
  const labels = { BUILDINGS:"Building image", MASTER_LANDMARK:"Master landmark image" };
  const slots = Array.from({length:6}, (_,i) => "SLOT-0" + (i + 1));
  const safeId = (s) => typeof s === "string" && /^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(s);
  const field = (s) => Object.prototype.hasOwnProperty.call(fields,s) ? fields[s] : fields.UNKNOWN;
  const val = (s, limit = 150) => typeof s === "string" && s.trim() ? s.trim().slice(0, limit) : "";
  const count = (n) => Number.isSafeInteger(n) && n >= 0;
  const countOrNull = (n) => n === null || count(n);
  const plain = (o) => !!o && typeof o === "object" && !Array.isArray(o);
  const localNumber = new Intl.NumberFormat("en");
  let images = [];
  function el(tag, text, className) {
    const e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (className) e.className = className;
    return e;
  }
  function badge(s) {
    const pair = field(s);
    const e = el("span", pair[0], "bq-badge");
    e.dataset.tone = pair[1];
    return e;
  }
  function safeArtifact(s) {
    if (typeof s !== "string" || !/^(?:building-queue\/evidence|renders)\/[a-zA-Z0-9_-]{1,104}\.(?:html|json|png|webp|jpg|jpeg)$/.test(s)) return null;
    return new URL(s, new URL("./", document.baseURI)).href;
  }
  function requireStatus(data) {
    const p = data?.production, g = p?.gates, s = data?.counts, a = s?.assetSheet, v = s?.verified,
      l = s?.separateMasterLandmarks, q = data?.queue;
    if (data?.schemaVersion !== 1 || data?.project !== "Skykeeper" || !plain(p) || !plain(g) ||
        typeof g.directorSheet !== "boolean" || typeof g.workspace !== "boolean" || typeof g.directorRelease !== "boolean" || !["HOLD","READY","ACTIVE"].includes(p.state) ||
        !plain(a) || !plain(v) || !plain(l) ||
        ![a.images,a.buildings,a.rooms].every(countOrNull) || ![v.images,v.buildings,v.rooms,v.renders,l.intended,l.verified].every(count) ||
        !Array.isArray(q) || !Array.isArray(data.slots) || data.slots.length !== 6 || !plain(data.qa) || !plain(data.storage) ||
        !Array.isArray(data.qa.flags) || !Array.isArray(data.failures)) throw new Error("snapshot schema");
    if (data.slots.some((x,i) => !plain(x) || x.id !== slots[i] || !(x.imageId === null || safeId(x.imageId)))) throw new Error("slot schema");
    const ids = new Set();
    for (const row of q) {
      if (!plain(row) || !safeId(row.id) || ids.has(row.id) || !val(row.title) || !Object.prototype.hasOwnProperty.call(labels,row.kind) ||
          !["QUEUED","IN_PROGRESS","READY_FOR_QA","VERIFIED","FAILED","REJECTED"].includes(row.state) || !Array.isArray(row.buildings) || new Set(row.buildings.map((x) => x?.id)).size !== row.buildings.length ||
          row.buildings.some((x) => !plain(x) || !safeId(x.id) || !val(x.name))) throw new Error("image schema");
      ids.add(row.id);
    }
    if (data.slots.some((x) => x.imageId && !ids.has(x.imageId))) throw new Error("unlinked image slot");
    if (l.verified > l.intended || [a.images,a.buildings,a.rooms].some((total,i) => total !== null && [v.images,v.buildings,v.rooms][i] > total)) throw new Error("count schema");
    return data;
  }
  function metric(name, verified, total, label) {
    const card = el("article",undefined,"bq-metric");
    card.append(el("p",name),el("strong",localNumber.format(verified)),el("small",label || (total === null ? "Total unknown" : "of " + localNumber.format(total) + " planned")));
    return card;
  }
  function listRows(filter) {
    const subset = images.filter((row) => filter === "all" || row.kind === filter);
    const nodes = [];
    for (const row of subset) {
      const a = el("article",undefined,"bq-queue-card");
      const bar = el("div",undefined,"bq-queue-top");
      bar.append(el("span",row.id + " · " + labels[row.kind],"bq-queue-id"),badge(row.state));
      const buildings = el("ul",undefined,"bq-queue-buildings");
      for (const entry of row.buildings) buildings.append(el("li",entry.id + " · " + val(entry.name,90) + " — " + field(entry.state)[0]));
      a.append(bar,el("h4",val(row.title)),el("p","QA: " + field(row.qaState)[0],"bq-queue-meta"));
      if (row.buildings.length) a.append(buildings);
      else a.append(el("p","No building IDs listed for this image.","bq-queue-meta"));
      const href = row.state === "VERIFIED" && row.qaState === "PASS" ? safeArtifact(row.verificationLink) : null;
      if (href) {
        const link = el("a",undefined,"bq-evidence-link");
        link.href = href;
        if (/\.(?:webp|png|jpg|jpeg)$/.test(href)) {
          const preview = el("img",undefined,"bq-evidence-thumb");
          preview.src = href;
          preview.alt = "Verified render for " + val(row.title,110);
          preview.loading = "lazy";
          preview.decoding = "async";
          link.append(preview);
        }
        link.append(el("span","Open verification evidence"));
        a.append(link);
      }
      nodes.push(a);
    }
    if (nodes.length === 0) {
      const blank = el("div",undefined,"bq-empty");
      blank.append(el("h4",images.length ? "No matching images" : "No images queued"),
        el("p",images.length ? "Choose a different filter." : "Image and building IDs will appear after the Director submits the Building Sheet and releases the queue."));
      nodes.push(blank);
    }
    $("queue-list").replaceChildren(...nodes);
  }
  function lines(id, rows) {
    const target = $(id);
    const children = rows.slice(0,60).flatMap((entry) => {
      const summary = typeof entry === "string" ? val(entry,160) : val(entry?.summary || entry?.title || entry?.code,160);
      return summary ? [el("li",summary)] : [];
    });
    target.replaceChildren(...children);
    target.hidden = !children.length;
  }
  function formatBytes(n) {
    if (!count(n)) return "Not checked";
    if (n < 1024*1024) return localNumber.format(n) + " bytes";
    return new Intl.NumberFormat("en",{maximumFractionDigits:2}).format(n / 1073741824) + " GiB";
  }
  function draw(d) {
    const {production:p,counts:c,queue,storage,qa,failures} = d;
    const phase = p.gates.directorSheet && p.gates.workspace && p.gates.directorRelease ? field(p.state) : fields.HOLD;
    $("phase").textContent = phase[0];
    $("phase").dataset.tone = phase[1];
    $("phase-note").textContent = val(p.note,240) || "See the published readiness checks.";
    $("gates").replaceChildren(...[["Director Asset Sheet",p.gates.directorSheet],["Existing workspace access",p.gates.workspace],["Director release",p.gates.directorRelease]].map(([name,ready]) => {
      const li = el("li",name + ": " + (ready ? "ready" : name === "Existing workspace access" ? "awaiting verification" : "awaiting"));
      li.dataset.ready = String(ready);
      return li;
    }));
    const a = c.assetSheet, v = c.verified, m = c.separateMasterLandmarks;
    $("counts").replaceChildren(metric("Sheet images",v.images,a.images),metric("Buildings",v.buildings,a.buildings),
      metric("Rooms",v.rooms,a.rooms),metric("Renders",v.renders,null,"Verified only"));
    $("landmark-detail").textContent = localNumber.format(m.intended) + " intended · " + localNumber.format(m.verified) +
      " verified. Separate from ordinary building and room totals.";
    $("slots").replaceChildren(...d.slots.map((entry) => {
      const li = el("li");
      li.append(el("strong",entry.id),badge(entry.state),
        el("small",entry.imageId ? entry.imageId + " · " + field(entry.stage)[0] : "No image assigned"));
      return li;
    }));
    images = queue;
    $("filters").hidden = images.length === 0;
    listRows("all");
    $("qa-status").textContent = field(qa.state)[0];
    lines("qa-flags",qa.flags);
    $("storage-status").textContent = field(storage.state)[0];
    $("storage-detail").textContent = !count(storage.freeBytes) && !count(storage.targetFreeBytes) ? "No published storage measurement." :
      "Free: " + formatBytes(storage.freeBytes) + " · Target: " + formatBytes(storage.targetFreeBytes) + ".";
    $("failure-status").textContent = failures.length ? localNumber.format(failures.length) + " recorded" : "None recorded";
    lines("failure-list",failures);
    const timestamp = typeof d.updatedAt === "string" && /^\d{4}-\d{2}-\d{2}T/.test(d.updatedAt) && Number.isFinite(Date.parse(d.updatedAt)) ?
      new Date(d.updatedAt).toISOString().replace("T"," ").slice(0,16) + " UTC" : null;
    $("snapshot").textContent = timestamp ? "Published snapshot · " + timestamp : "Preparation snapshot · No production update published.";
  }
  for (const button of $("filters").querySelectorAll("button")) {
    button.addEventListener("click", () => {
      for (const sibling of $("filters").querySelectorAll("button")) sibling.setAttribute("aria-pressed",String(sibling === button));
      listRows(button.dataset.filter);
    });
  }
  let started = false;
  let refreshing = false;
  function refresh() {
    if (window.location.hash !== "#alise" || refreshing) return;
    refreshing = true;
    fetch("./data/building-queue-status.json",{cache:"no-store",credentials:"same-origin"})
      .then((r) => { if (!r.ok) throw new Error("snapshot HTTP"); return r.json(); })
      .then(requireStatus)
      .then((data) => { $("snapshot").classList.remove("is-error"); draw(data); })
      .catch(() => {
        $("snapshot").classList.add("is-error");
        $("snapshot").textContent = "Status snapshot is unavailable. Production remains unconfirmed; the displayed numbers are not live.";
      })
      .finally(() => { refreshing = false; });
  }
  function route() {
    const active = window.location.hash === "#alise";
    panel.hidden = !active;
    if (!active || started) return;
    started = true;
    refresh();
  }
  document.getElementById("syncTeam")?.addEventListener("click", refresh);
  window.addEventListener("hashchange", route);
  route();
})();

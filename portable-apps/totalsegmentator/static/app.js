"use strict";

const $ = (selector) => document.querySelector(selector);
const elements = {
  scanForm: $("#scanForm"),
  scanButton: $("#scanButton"),
  dicomPath: $("#dicomPath"),
  scanSummary: $("#scanSummary"),
  suggestionList: $("#suggestionList"),
  seriesList: $("#seriesList"),
  seriesCount: $("#seriesCount"),
  systemIndicator: $("#systemIndicator"),
  systemText: $("#systemText"),
  viewerSeriesLabel: $("#viewerSeriesLabel"),
  viewerMeta: $("#viewerMeta"),
  viewerEmpty: $("#viewerEmpty"),
  imageStage: $("#imageStage"),
  sliceImage: $("#sliceImage"),
  viewport: $("#viewport"),
  viewportCaption: $("#viewportCaption"),
  levelRange: $("#levelRange"),
  widthRange: $("#widthRange"),
  levelValue: $("#levelValue"),
  widthValue: $("#widthValue"),
  windowPreset: $("#windowPreset"),
  zoomValue: $("#zoomValue"),
  zoomIn: $("#zoomIn"),
  zoomOut: $("#zoomOut"),
  resetView: $("#resetView"),
  mirrorToggle: $("#mirrorToggle"),
  slicePrev: $("#slicePrev"),
  sliceNext: $("#sliceNext"),
  sliceRange: $("#sliceRange"),
  sliceValue: $("#sliceValue"),
  opacityRange: $("#opacityRange"),
  opacityValue: $("#opacityValue"),
  orientLeft: $("#orientLeft"),
  orientRight: $("#orientRight"),
  orientTop: $("#orientTop"),
  orientBottom: $("#orientBottom"),
  segmentButton: $("#segmentButton"),
  deviceSelect: $("#deviceSelect"),
  fastToggle: $("#fastToggle"),
  jobState: $("#jobState"),
  jobProgress: $("#jobProgress"),
  progressBar: $("#progressBar"),
  jobMessage: $("#jobMessage"),
  errorBox: $("#errorBox"),
  maskCount: $("#maskCount"),
  maskSearch: $("#maskSearch"),
  volumeTableBody: $("#volumeTableBody"),
  scoreControl: $("#scoreControl"),
  scoreDescription: $("#scoreDescription"),
  evaluatorInput: $("#evaluatorInput"),
  commentInput: $("#commentInput"),
  reportButton: $("#reportButton"),
  toast: $("#toast"),
};

const state = {
  config: null,
  scan: null,
  selectedSeries: null,
  job: null,
  systemReady: false,
  visibleMasks: new Set(),
  zoom: 1,
  panX: 0,
  panY: 0,
  imageUrl: null,
  renderTimer: null,
  renderController: null,
  pollTimer: null,
  dragging: false,
  dragStart: null,
};

const AIRADS = {
  1: "Vollständig zuverlässig · ohne relevante Einschränkung nutzbar.",
  2: "Im Wesentlichen zuverlässig · reguläre ärztliche Prüfung ausreichend.",
  3: "Eingeschränkt zuverlässig · gezielte Kontrolle erforderlich.",
  4: "Nicht zuverlässig · wesentliche Korrektur oder Übersteuerung nötig.",
  5: "Nicht verwertbar · Ausgabe nicht weiterverwenden.",
};

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    let payload = null;
    try {
      payload = await response.json();
      const raw = payload.detail ?? payload;
      detail = typeof raw === "string" ? raw : raw.message || JSON.stringify(raw);
    } catch (_) {
      // Keep the HTTP fallback message.
    }
    const error = new Error(detail);
    error.payload = payload;
    throw error;
  }
  return response.json();
}

function showToast(message, error = false) {
  elements.toast.textContent = message;
  elements.toast.classList.toggle("error", error);
  elements.toast.classList.remove("hidden");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => elements.toast.classList.add("hidden"), 5000);
}

async function initialize() {
  try {
    state.config = await requestJson("/api/config");
    elements.dicomPath.value = state.config.default_dicom_path;
    state.systemReady = Boolean(state.config.system.ready);
    elements.systemIndicator.classList.add(state.systemReady ? "ready" : "error");
    elements.systemText.textContent = state.systemReady ? "Segmentierung bereit" : "TotalSegmentator fehlt";
    elements.systemIndicator.title = state.config.system.message;
  } catch (error) {
    elements.systemIndicator.classList.add("error");
    elements.systemText.textContent = "Backend nicht erreichbar";
    showToast(error.message, true);
  }
}

elements.scanForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  resetScanUi();
  elements.scanButton.disabled = true;
  elements.scanButton.textContent = "DICOM-Daten werden geprüft…";
  try {
    state.scan = await requestJson("/api/scan", {
      method: "POST",
      body: JSON.stringify({ path: elements.dicomPath.value.trim() }),
    });
    renderScan();
  } catch (error) {
    renderScanError(error);
    showToast(error.message, true);
  } finally {
    elements.scanButton.disabled = false;
    elements.scanButton.textContent = "Ordner einlesen";
  }
});

function resetScanUi() {
  state.scan = null;
  state.selectedSeries = null;
  elements.scanSummary.classList.add("hidden");
  elements.suggestionList.classList.add("hidden");
  elements.suggestionList.replaceChildren();
  elements.seriesCount.textContent = "0";
  elements.seriesList.innerHTML = '<div class="empty-compact">DICOM-Metadaten werden gelesen.</div>';
}

function renderScanError(error) {
  elements.seriesList.innerHTML = '<div class="empty-compact">Keine Serien verfügbar.</div>';
  const detail = error.payload?.detail;
  const suggestions = detail && typeof detail === "object" ? detail.suggestions || [] : [];
  if (!suggestions.length) return;
  const heading = document.createElement("div");
  heading.className = "scan-summary";
  heading.textContent = "Der Ordner ist zu groß. Wählen Sie einen der Patienten-/Studienordner:";
  elements.suggestionList.append(heading);
  for (const path of suggestions) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = path;
    button.addEventListener("click", () => {
      elements.dicomPath.value = path;
      elements.scanForm.requestSubmit();
    });
    elements.suggestionList.append(button);
  }
  elements.suggestionList.classList.remove("hidden");
}

function renderScan() {
  const data = state.scan;
  elements.scanSummary.textContent = `${data.dicom_files.toLocaleString("de-DE")} DICOM-Dateien · ${data.series.length} CT/MRT-Serie(n) · ${data.skipped_files} übersprungen`;
  elements.scanSummary.classList.remove("hidden");
  elements.seriesCount.textContent = String(data.series.length);
  elements.seriesList.replaceChildren();
  for (const series of data.series) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "series-card";
    button.disabled = !series.can_process;
    button.dataset.seriesId = series.id;

    const header = document.createElement("div");
    header.className = "series-card-head";
    header.append(makeSpan("modality-badge", series.modality));
    const severity = series.can_process ? (series.issues.length ? "warning" : "") : "error";
    const quality = series.can_process ? `${series.suitability} % geeignet` : "Nicht verarbeitbar";
    header.append(makeSpan(`quality-badge ${severity}`.trim(), quality));
    if (series.recommended) header.append(makeSpan("recommended-label", "EMPFOHLEN"));

    const title = makeSpan("series-title", series.series_description);
    const spacing = series.slice_spacing_mm ? `${formatNumber(series.slice_spacing_mm, 2)} mm` : "Abstand unbekannt";
    const meta = makeSpan("series-meta", `${series.instances} Schichten · ${series.matrix} · ${spacing}\n${series.protocol_name || series.body_part || "Protokoll nicht angegeben"}`);
    meta.style.whiteSpace = "pre-line";
    button.append(header, title, meta);
    if (series.issues.length) {
      const issues = document.createElement("div");
      issues.className = "series-issues";
      issues.textContent = series.issues.map((item) => item.message).join(" ");
      button.append(issues);
    }
    button.addEventListener("click", () => selectSeries(series));
    elements.seriesList.append(button);
  }
}

function makeSpan(className, text) {
  const span = document.createElement("span");
  span.className = className;
  span.textContent = text;
  return span;
}

async function selectSeries(series) {
  if (!series.can_process || !state.scan) return;
  state.selectedSeries = series;
  document.querySelectorAll(".series-card").forEach((item) => item.classList.toggle("selected", item.dataset.seriesId === series.id));
  elements.viewerSeriesLabel.textContent = `${series.modality} · ${series.series_description}`;
  updateJobStatus({ state: "preparing", progress: 4, message: "DICOM-Serie wird in radiologische Orientierung gebracht." });
  elements.segmentButton.disabled = true;
  try {
    state.job = await requestJson("/api/prepare", {
      method: "POST",
      body: JSON.stringify({ scan_id: state.scan.scan_id, series_id: series.id }),
    });
    setupViewer(state.job);
    updateJobStatus(state.job);
    elements.segmentButton.disabled = !state.systemReady;
    if (!state.systemReady) elements.jobMessage.textContent = "Serie ist vorbereitet. TotalSegmentator muss noch gemäß README installiert werden.";
  } catch (error) {
    updateJobStatus({ state: "failed", progress: 0, message: "DICOM-Laden fehlgeschlagen.", error: error.message });
    showToast(error.message, true);
  }
}

function setupViewer(job) {
  const volume = job.volume;
  elements.viewerEmpty.classList.add("hidden");
  elements.imageStage.classList.remove("hidden");
  elements.sliceRange.max = String(volume.slice_count - 1);
  elements.sliceRange.value = String(volume.default_slice);
  const low = Math.floor(volume.intensity_range.low);
  const high = Math.ceil(volume.intensity_range.high);
  const span = Math.max(1, high - low);
  elements.levelRange.min = String(Math.min(-1500, low - span));
  elements.levelRange.max = String(Math.max(2000, high + span));
  elements.widthRange.max = String(Math.max(4000, span * 2));
  elements.levelRange.value = String(volume.default_window.level);
  elements.widthRange.value = String(volume.default_window.width);
  elements.windowPreset.value = job.source.modality === "CT" ? "soft" : "auto";
  elements.viewerMeta.textContent = `LPS · ${volume.size_xyz.join(" × ")} · ${volume.spacing_xyz_mm.map((value) => formatNumber(value, 2)).join(" / ")} mm`;
  elements.viewportCaption.textContent = `LPS · ${job.source.modality} · radiologische Darstellung`;
  resetViewTransform();
  updateControlLabels();
  scheduleSliceRender(0);
}

elements.segmentButton.addEventListener("click", async () => {
  if (!state.job) return;
  elements.segmentButton.disabled = true;
  elements.reportButton.disabled = true;
  try {
    state.job = await requestJson(`/api/jobs/${state.job.id}/segment`, {
      method: "POST",
      body: JSON.stringify({ fast: elements.fastToggle.checked, device: elements.deviceSelect.value }),
    });
    updateJobStatus(state.job);
    pollJob();
  } catch (error) {
    showToast(error.message, true);
    elements.segmentButton.disabled = !state.systemReady;
  }
});

async function pollJob() {
  window.clearTimeout(state.pollTimer);
  if (!state.job) return;
  try {
    state.job = await requestJson(`/api/jobs/${state.job.id}`);
    updateJobStatus(state.job);
    if (["queued", "running", "preparing"].includes(state.job.state)) {
      state.pollTimer = window.setTimeout(pollJob, 1500);
    } else if (state.job.state === "completed") {
      state.visibleMasks = new Set(state.job.volumes.map((item) => item.name));
      renderVolumes();
      elements.reportButton.disabled = false;
      scheduleSliceRender(0);
      showToast(`${state.job.volumes.length} Masken und Volumina sind verfügbar.`);
    } else if (state.job.state === "failed") {
      elements.segmentButton.disabled = !state.systemReady;
      showToast("Segmentierung fehlgeschlagen. Details stehen im Statusbereich.", true);
    }
  } catch (error) {
    showToast(error.message, true);
    state.pollTimer = window.setTimeout(pollJob, 3000);
  }
}

function updateJobStatus(job) {
  const names = {
    preparing: "DICOM wird vorbereitet",
    prepared: "Serie bereit",
    queued: "In Warteschlange",
    running: "Segmentierung läuft",
    completed: "Abgeschlossen",
    failed: "Fehler",
  };
  const progress = Math.max(0, Math.min(100, Number(job.progress || 0)));
  elements.jobState.textContent = names[job.state] || "Bereit";
  elements.jobProgress.textContent = `${progress} %`;
  elements.progressBar.style.width = `${progress}%`;
  elements.jobMessage.textContent = job.message || "";
  if (job.error) {
    elements.errorBox.textContent = job.error;
    elements.errorBox.classList.remove("hidden");
  } else {
    elements.errorBox.textContent = "";
    elements.errorBox.classList.add("hidden");
  }
}

function renderVolumes() {
  const volumes = state.job?.volumes || [];
  const term = elements.maskSearch.value.trim().toLocaleLowerCase("de-DE");
  elements.maskCount.textContent = String(volumes.length);
  elements.volumeTableBody.replaceChildren();
  const filtered = volumes.filter((item) => `${item.display_name} ${item.name}`.toLocaleLowerCase("de-DE").includes(term));
  if (!filtered.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 3;
    cell.className = "empty-cell";
    cell.textContent = volumes.length ? "Keine passende Struktur." : "Noch keine Volumina.";
    row.append(cell);
    elements.volumeTableBody.append(row);
    return;
  }
  for (const item of filtered) {
    const row = document.createElement("tr");
    const labelCell = document.createElement("td");
    const label = document.createElement("div");
    label.className = "mask-label";
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.backgroundColor = item.color;
    label.append(swatch, makeSpan("", item.display_name));
    label.title = item.name;
    labelCell.append(label);
    const volumeCell = document.createElement("td");
    volumeCell.textContent = formatNumber(item.volume_ml, 2);
    const toggleCell = document.createElement("td");
    const toggle = document.createElement("input");
    toggle.type = "checkbox";
    toggle.className = "mask-toggle";
    toggle.checked = state.visibleMasks.has(item.name);
    toggle.title = `${item.display_name} ein-/ausblenden`;
    toggle.setAttribute("aria-label", `${item.display_name} ein-/ausblenden`);
    toggle.addEventListener("change", () => {
      if (toggle.checked) state.visibleMasks.add(item.name);
      else state.visibleMasks.delete(item.name);
      scheduleSliceRender();
    });
    toggleCell.append(toggle);
    row.append(labelCell, volumeCell, toggleCell);
    elements.volumeTableBody.append(row);
  }
}

function scheduleSliceRender(delay = 70) {
  window.clearTimeout(state.renderTimer);
  state.renderTimer = window.setTimeout(renderSlice, delay);
}

async function renderSlice() {
  if (!state.job?.volume) return;
  state.renderController?.abort();
  state.renderController = new AbortController();
  const hasMasks = Boolean(state.job.volumes?.length);
  const params = new URLSearchParams({
    index: elements.sliceRange.value,
    level: elements.levelRange.value,
    width: elements.widthRange.value,
    opacity: String(Number(elements.opacityRange.value) / 100),
  });
  if (hasMasks) params.set("visible", [...state.visibleMasks].join(","));
  try {
    const response = await fetch(`/api/jobs/${state.job.id}/slice?${params}`, { signal: state.renderController.signal });
    if (!response.ok) throw new Error(`Schicht konnte nicht geladen werden (${response.status}).`);
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    elements.sliceImage.onload = () => {
      if (state.imageUrl) URL.revokeObjectURL(state.imageUrl);
      state.imageUrl = url;
    };
    elements.sliceImage.src = url;
    updateControlLabels();
  } catch (error) {
    if (error.name !== "AbortError") showToast(error.message, true);
  }
}

function updateControlLabels() {
  elements.levelValue.textContent = formatNumber(Number(elements.levelRange.value), 0);
  elements.widthValue.textContent = formatNumber(Number(elements.widthRange.value), 0);
  const count = state.job?.volume?.slice_count || 0;
  const current = count ? Number(elements.sliceRange.value) + 1 : 0;
  elements.sliceValue.textContent = `${current} / ${count}`;
  elements.opacityValue.textContent = `${elements.opacityRange.value} %`;
  elements.zoomValue.textContent = `${Math.round(state.zoom * 100)} %`;
}

elements.windowPreset.addEventListener("change", () => {
  const presets = {
    soft: [40, 400],
    lung: [-600, 1500],
    bone: [400, 1800],
  };
  const value = elements.windowPreset.value;
  if (value === "auto" && state.job?.volume) {
    elements.levelRange.value = String(state.job.volume.default_window.level);
    elements.widthRange.value = String(state.job.volume.default_window.width);
  } else if (presets[value]) {
    [elements.levelRange.value, elements.widthRange.value] = presets[value];
  }
  scheduleSliceRender(0);
});

for (const input of [elements.levelRange, elements.widthRange, elements.sliceRange, elements.opacityRange]) {
  input.addEventListener("input", () => {
    if (input === elements.levelRange || input === elements.widthRange) elements.windowPreset.value = "auto";
    updateControlLabels();
    scheduleSliceRender();
  });
}

elements.slicePrev.addEventListener("click", () => changeSlice(-1));
elements.sliceNext.addEventListener("click", () => changeSlice(1));
function changeSlice(delta) {
  const next = Math.max(0, Math.min(Number(elements.sliceRange.max), Number(elements.sliceRange.value) + delta));
  elements.sliceRange.value = String(next);
  updateControlLabels();
  scheduleSliceRender(0);
}

elements.zoomIn.addEventListener("click", () => setZoom(state.zoom + 0.15));
elements.zoomOut.addEventListener("click", () => setZoom(state.zoom - 0.15));
elements.resetView.addEventListener("click", resetViewTransform);
elements.mirrorToggle.addEventListener("change", applyViewTransform);

function setZoom(value) {
  state.zoom = Math.max(0.5, Math.min(4, value));
  applyViewTransform();
}

function resetViewTransform() {
  state.zoom = 1;
  state.panX = 0;
  state.panY = 0;
  elements.mirrorToggle.checked = false;
  applyViewTransform();
}

function applyViewTransform() {
  const mirror = elements.mirrorToggle.checked ? -1 : 1;
  elements.imageStage.style.transform = `translate(${state.panX}px, ${state.panY}px) scale(${state.zoom * mirror}, ${state.zoom})`;
  elements.orientLeft.textContent = elements.mirrorToggle.checked ? "L" : "R";
  elements.orientRight.textContent = elements.mirrorToggle.checked ? "R" : "L";
  updateControlLabels();
}

elements.viewport.addEventListener("wheel", (event) => {
  if (!state.job?.volume) return;
  event.preventDefault();
  if (event.ctrlKey) setZoom(state.zoom + (event.deltaY < 0 ? 0.1 : -0.1));
  else changeSlice(event.deltaY > 0 ? 1 : -1);
}, { passive: false });

elements.viewport.addEventListener("pointerdown", (event) => {
  if (!state.job?.volume) return;
  state.dragging = true;
  state.dragStart = { x: event.clientX - state.panX, y: event.clientY - state.panY };
  elements.viewport.setPointerCapture(event.pointerId);
});
elements.viewport.addEventListener("pointermove", (event) => {
  if (!state.dragging) return;
  state.panX = event.clientX - state.dragStart.x;
  state.panY = event.clientY - state.dragStart.y;
  applyViewTransform();
});
elements.viewport.addEventListener("pointerup", () => { state.dragging = false; });
elements.viewport.addEventListener("pointercancel", () => { state.dragging = false; });

elements.maskSearch.addEventListener("input", renderVolumes);
elements.scoreControl.addEventListener("change", () => {
  const score = Number(document.querySelector('input[name="airads"]:checked').value);
  elements.scoreDescription.textContent = AIRADS[score];
});

elements.reportButton.addEventListener("click", async () => {
  if (!state.job || state.job.state !== "completed") return;
  elements.reportButton.disabled = true;
  elements.reportButton.textContent = "PDF wird erstellt…";
  try {
    const score = Number(document.querySelector('input[name="airads"]:checked').value);
    const response = await fetch(`/api/jobs/${state.job.id}/report`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ score, evaluator: elements.evaluatorInput.value, comment: elements.commentInput.value }),
    });
    if (!response.ok) {
      const payload = await response.json();
      throw new Error(payload.detail || "PDF konnte nicht erstellt werden.");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `TotalSegmentator_Bericht_${state.job.id.slice(0, 8)}.pdf`;
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    showToast("PDF-Bericht wurde erstellt.");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    elements.reportButton.disabled = false;
    elements.reportButton.textContent = "PDF-Bericht erstellen";
  }
});

function formatNumber(value, digits = 2) {
  return Number(value).toLocaleString("de-DE", { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

initialize();

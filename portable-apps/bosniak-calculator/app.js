(function () {
  "use strict";

  var form = document.getElementById("bosniak-form");
  var contentSelect = document.getElementById("content-pattern");
  var contentHelp = document.getElementById("content-help");
  var panel = document.getElementById("result-panel");
  var modalityLabel = document.getElementById("result-modality");
  var categoryKicker = document.getElementById("category-kicker");
  var categoryValue = document.getElementById("category-value");
  var categoryName = document.getElementById("category-name");
  var resultReason = document.getElementById("result-reason");
  var resultAlerts = document.getElementById("result-alerts");
  var logicList = document.getElementById("logic-list");
  var copyButton = document.getElementById("copy-result");
  var printButton = document.getElementById("print-result");
  var latestResult = null;

  function modality() {
    return form.elements.modality.value;
  }

  function populatePatterns(keepValue) {
    var mode = modality();
    var current = keepValue ? contentSelect.value : "";
    contentSelect.innerHTML = "";
    window.BosniakRules.contentPatterns[mode].forEach(function (pattern) {
      var option = document.createElement("option");
      option.value = pattern.value;
      option.textContent = pattern.label;
      contentSelect.appendChild(option);
    });
    if (current && Array.prototype.some.call(contentSelect.options, function (item) { return item.value === current; })) {
      contentSelect.value = current;
    }
    contentHelp.textContent = mode === "ct"
      ? "CT-Muster auswählen; höhergradige anreichernde Morphologie hat Vorrang."
      : "MRT-Muster auswählen; Subtraktionsbilder helfen bei der Anreicherungsbeurteilung.";
  }

  function formData() {
    return {
      modality: modality(),
      applicability: form.elements.applicability.value,
      differentials: form.elements.differentials.value,
      contentPattern: contentSelect.value,
      wall: form.elements.wall.value,
      septa: form.elements.septa.value,
      nodule: form.elements.nodule.value,
      calcification: form.elements.calcification.value
    };
  }

  function renderLogic(items) {
    logicList.innerHTML = "";
    items.forEach(function (item) {
      var li = document.createElement("li");
      li.className = "logic-" + item.status;
      var marker = document.createElement("span");
      marker.setAttribute("aria-hidden", "true");
      marker.textContent = item.status === "match" ? "=" : item.status === "pass" ? "+" : item.status === "stop" ? "!" : "·";
      var text = document.createElement("span");
      text.textContent = item.text;
      li.appendChild(marker);
      li.appendChild(text);
      logicList.appendChild(li);
    });
  }

  function renderAlerts(alerts) {
    resultAlerts.innerHTML = "";
    alerts.forEach(function (message) {
      var alert = document.createElement("p");
      alert.className = "result-alert";
      alert.textContent = message;
      resultAlerts.appendChild(alert);
    });
  }

  function updateResult() {
    var data = formData();
    latestResult = window.BosniakRules.classify(data);
    modalityLabel.textContent = (data.modality === "mri" ? "MRT" : "CT") + " · Bosniak v2019";
    categoryKicker.textContent = latestResult.kicker;
    categoryValue.textContent = latestResult.category || "—";
    categoryName.textContent = latestResult.name;
    resultReason.textContent = latestResult.reason;
    panel.className = "result-panel tone-" + latestResult.tone;
    renderLogic(latestResult.logic);
    renderAlerts(latestResult.alerts);

    document.querySelectorAll(".category-scale li").forEach(function (item) {
      var active = item.getAttribute("data-category") === latestResult.category;
      item.classList.toggle("active", active);
      if (active) item.setAttribute("aria-current", "true");
      else item.removeAttribute("aria-current");
    });
  }

  function fallbackCopy(text) {
    var area = document.createElement("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
  }

  function copyResult() {
    var text = window.BosniakRules.resultText(latestResult, modality());
    var done = function () {
      copyButton.textContent = "Kopiert";
      window.setTimeout(function () { copyButton.textContent = "Ergebnis kopieren"; }, 1600);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
    } else {
      fallbackCopy(text);
      done();
    }
  }

  form.addEventListener("change", function (event) {
    if (event.target.name === "modality") populatePatterns(false);
    updateResult();
  });
  form.addEventListener("reset", function () {
    window.setTimeout(function () {
      populatePatterns(false);
      updateResult();
    }, 0);
  });
  copyButton.addEventListener("click", copyResult);
  printButton.addEventListener("click", function () { window.print(); });

  populatePatterns(false);
  updateResult();
})();

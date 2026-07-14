(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.BosniakRules = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var CONTENT_PATTERNS = {
    ct: [
      { value: "ct_morphology", label: "Zystische Masse, kein CT-Sondermuster" },
      { value: "ct_simple_complete", label: "Homogene Flüssigkeit −9 bis 20 HU, adäquat charakterisiert" },
      { value: "ct_simple_unenhanced", label: "Homogen −9 bis 20 HU, nur Nativ-CT" },
      { value: "ct_hyper70", label: "Homogen ≥ 70 HU im Nativ-CT" },
      { value: "ct_nonenhancing20", label: "Homogen > 20 HU, nicht anreichernd im Nierenprotokoll" },
      { value: "ct_portal21", label: "Homogen 21 bis 30 HU in portalvenöser Phase" },
      { value: "ct_too_small", label: "Homogen niedrig attenuierend, zu klein zur Charakterisierung" },
      { value: "ct_heterogeneous", label: "Heterogen und nicht anreichernd im CT" },
      { value: "ct_incomplete", label: "Anders / nicht ausreichend charakterisiert" }
    ],
    mri: [
      { value: "mri_morphology", label: "Zystische Masse, kein MRT-Sondermuster" },
      { value: "mri_simple_complete", label: "Homogener einfacher Flüssigkeitsinhalt, adäquat charakterisiert" },
      { value: "mri_t2_csf", label: "Nativ homogen stark T2-hyperintens (wie Liquor)" },
      { value: "mri_t1_marked", label: "Nativ homogen stark T1-hyperintens (ca. 2,5× Parenchym)" },
      { value: "mri_t1_heterogeneous", label: "Nativ heterogen T1-hyperintens, fettgesättigt" },
      { value: "mri_incomplete", label: "Anders / nicht ausreichend charakterisiert" }
    ]
  };

  var CATEGORY_INFO = {
    I: { name: "Einfache Zyste", kicker: "Gutartig", tone: "low" },
    II: { name: "Gutartige zystische Masse", kicker: "Zuverlässig gutartig", tone: "low" },
    IIF: { name: "Verlaufskontrolle", kicker: "Wahrscheinlich gutartig", tone: "follow" },
    III: { name: "Unbestimmte zystische Masse", kicker: "Indeterminiert", tone: "indeterminate" },
    IV: { name: "Zystische Masse mit Knoten", kicker: "Hohe Malignitätswahrscheinlichkeit", tone: "high" }
  };

  function baseResult() {
    return {
      category: null,
      name: "Noch keine Kategorie",
      kicker: "Eingaben offen",
      tone: "pending",
      reason: "Bitte zuerst Anwendbarkeit und Differenzialdiagnosen beurteilen.",
      logic: [],
      alerts: []
    };
  }

  function finish(category, reason, logic, alerts) {
    var info = CATEGORY_INFO[category];
    return {
      category: category,
      name: info.name,
      kicker: info.kicker,
      tone: info.tone,
      reason: reason,
      logic: logic,
      alerts: alerts || []
    };
  }

  function incomplete(reason, logic, alerts) {
    return {
      category: null,
      name: "Keine sichere Einordnung",
      kicker: "Weitere Charakterisierung nötig",
      tone: "limited",
      reason: reason,
      logic: logic,
      alerts: alerts || []
    };
  }

  function classify(input) {
    var data = Object.assign({
      modality: "ct",
      applicability: "unclear",
      differentials: "unclear",
      contentPattern: "ct_morphology",
      wall: "thin",
      septa: "none",
      nodule: "none",
      calcification: "none"
    }, input || {});
    var logic = [];
    var alerts = [];

    if (data.applicability === "unclear" || data.differentials === "unclear") {
      var pending = baseResult();
      pending.logic = [
        { status: "open", text: "Geltungsbereich noch nicht vollständig bestätigt" },
        { status: "waiting", text: "Morphologische Regeln warten auf den Basischeck" }
      ];
      return pending;
    }

    if (data.applicability === "no") {
      return incomplete(
        "Die Bosniak-Klassifikation ist nicht für solide Massen mit Nekrose bestimmt.",
        [{ status: "stop", text: "Nicht zystisch: Grenze von ca. 25 % anreicherndem Gewebe nicht erfüllt" }],
        ["Alternative Einordnung einer soliden Nierenraumforderung erforderlich."]
      );
    }

    if (data.differentials === "no") {
      return incomplete(
        "Infektiöse, entzündliche oder vaskuläre Ursachen müssen vor Anwendung der Bosniak-Klassifikation ausgeschlossen werden.",
        [{ status: "stop", text: "Ausschluss konkurrierender Ursachen nicht erfüllt" }],
        ["Zunächst klinische und bildgebende Differenzialdiagnostik vervollständigen."]
      );
    }

    logic.push({ status: "pass", text: "Geltungsbereich bestätigt: zystische Nierenraumforderung" });
    logic.push({ status: "pass", text: "Infektiöse, entzündliche und vaskuläre Ursachen ausgeschlossen" });

    if ([data.wall, data.septa, data.nodule].indexOf("unassessable") !== -1) {
      return incomplete(
        "Mindestens ein kategoriebestimmendes Merkmal ist nicht sicher beurteilbar.",
        logic.concat([{ status: "stop", text: "Wand, Septen oder Vorwölbung nicht vollständig beurteilbar" }]),
        ["Adäquates Nierenprotokoll bzw. ergänzende MRT mit Subtraktionsbildern erwägen."]
      );
    }

    var ctNonenhancingConflict = data.modality === "ct" && data.contentPattern === "ct_heterogeneous" && (
      data.wall !== "thin" || data.septa !== "none" || data.nodule !== "none"
    );
    if (ctNonenhancingConflict) {
      return incomplete(
        "Die Angaben ‚heterogen und nicht anreichernd‘ und ‚anreichernde Morphologie‘ widersprechen einander.",
        logic.concat([{ status: "stop", text: "Widersprüchliche Angaben zur Kontrastmittelanreicherung" }]),
        ["Merkmale anhand derselben Prä-/Postkontrast-Serie erneut prüfen."]
      );
    }

    var isClassIV = data.nodule === "acute" || data.nodule === "obtuseLarge";
    if (isClassIV) {
      logic.push({ status: "match", text: data.nodule === "acute"
        ? "Bosniak IV: anreichernde Vorwölbung mit spitzem Winkel, unabhängig von der Größe"
        : "Bosniak IV: anreichernde Vorwölbung mit stumpfem Winkel und ≥ 4 mm" });
      if (data.calcification === "obscuring") alerts.push("Starke Verkalkung kann zusätzliche anreichernde Anteile verdecken; ergänzende MRT kann sinnvoll sein.");
      return finish("IV", "Ein anreichernder Knoten erfüllt die definitionsgemäßen Kriterien der Kategorie IV.", logic, alerts);
    }
    logic.push({ status: "skip", text: "Bosniak IV nicht erfüllt: kein definitionsgemäßer anreichernder Knoten" });

    var classIIIReason = null;
    if (data.nodule === "obtuseSmall") classIIIReason = "Irreguläre anreichernde Vorwölbung mit stumpfem Winkel und < 4 mm";
    else if (data.wall === "thick") classIIIReason = "Anreichernde glatte Wand ≥ 4 mm";
    else if (data.wall === "irregular") classIIIReason = "Irreguläre anreichernde Wand mit Vorwölbung ≤ 3 mm";
    else if (data.septa === "thick") classIIIReason = "Mindestens ein anreicherndes glattes Septum ≥ 4 mm";
    else if (data.septa === "irregular") classIIIReason = "Mindestens ein irreguläres anreicherndes Septum mit Vorwölbung ≤ 3 mm";

    if (classIIIReason) {
      logic.push({ status: "match", text: "Bosniak III: " + classIIIReason });
      if (data.calcification === "obscuring") alerts.push("Starke Verkalkung kann weitere anreichernde Anteile verdecken; ergänzende MRT kann sinnvoll sein.");
      return finish("III", classIIIReason + "; ein Knoten nach Bosniak-IV-Definition liegt nicht vor.", logic, alerts);
    }
    logic.push({ status: "skip", text: "Bosniak III nicht erfüllt: keine ≥ 4 mm dicke oder irreguläre anreichernde Wand/Septa" });

    if (data.calcification === "obscuring") {
      return incomplete(
        "Starke Verkalkung kann darunterliegende anreichernde Strukturen verdecken; eine endgültige Kategorie ist so nicht belastbar.",
        logic.concat([{ status: "stop", text: "Morphologie durch Verkalkung potenziell maskiert" }]),
        ["Bosniak v2019 empfiehlt in dieser Konstellation eine MRT zur Suche nach verdeckter Anreicherung."]
      );
    }

    var classIIFReason = null;
    if (data.wall === "minimal") classIIFReason = "Glatt minimal verdickte (3 mm) anreichernde Wand";
    else if (data.septa === "minimal") classIIFReason = "Mindestens ein glatt minimal verdicktes (3 mm) anreicherndes Septum";
    else if (data.septa === "manyThin") classIIFReason = "Viele (≥ 4) glatte dünne (≤ 2 mm) anreichernde Septen";
    else if (data.modality === "mri" && data.contentPattern === "mri_t1_heterogeneous") classIIFReason = "Heterogene T1-Hyperintensität in der nativen fettgesättigten MRT";

    if (classIIFReason) {
      logic.push({ status: "match", text: "Bosniak IIF: " + classIIFReason });
      return finish("IIF", classIIFReason + "; höhergradige Wand-, Septen- oder Knotenmerkmale fehlen.", logic, alerts);
    }
    logic.push({ status: "skip", text: "Bosniak IIF nicht erfüllt: weder 3-mm-Verdickung noch ≥ 4 anreichernde dünne Septen" });

    if (data.modality === "ct" && data.contentPattern === "ct_heterogeneous") {
      return incomplete(
        "Eine heterogene, nicht anreichernde Masse ist im CT unvollständig charakterisiert.",
        logic.concat([{ status: "stop", text: "CT-Sonderfall: heterogene nicht anreichernde Masse" }]),
        ["MRT zur Unterscheidung einer zystischen von einer soliden Masse empfohlen."]
      );
    }
    if (data.contentPattern === "ct_incomplete" || data.contentPattern === "mri_incomplete") {
      return incomplete(
        "Die Masse passt zu keinem ausreichend charakterisierten Niedrigrisiko-Muster.",
        logic.concat([{ status: "stop", text: "Keine sichere Regel für Kategorie I oder II anwendbar" }]),
        ["Vollständige Charakterisierung mit adäquatem CT- oder MRT-Nierenprotokoll erforderlich."]
      );
    }

    var isSimple = data.contentPattern === "ct_simple_complete" || data.contentPattern === "mri_simple_complete";
    if (isSimple && data.wall === "thin" && data.septa === "none" && data.calcification === "none") {
      logic.push({ status: "match", text: "Bosniak I: homogener einfacher Inhalt, dünne glatte Wand, keine Septen oder Verkalkung" });
      return finish("I", "Einfache Zyste mit homogener Flüssigkeit, glatter dünner Wand und ohne Septen oder Verkalkung.", logic, alerts);
    }

    var classIIPatterns = [
      "ct_simple_unenhanced", "ct_hyper70", "ct_nonenhancing20", "ct_portal21", "ct_too_small",
      "mri_t2_csf", "mri_t1_marked"
    ];
    var benignPattern = classIIPatterns.indexOf(data.contentPattern) !== -1;
    var lowMorphology = data.wall === "thin" && (data.septa === "none" || data.septa === "fewThin") && data.nodule === "none";

    if (lowMorphology && (benignPattern || data.contentPattern === "ct_morphology" || data.contentPattern === "mri_morphology" || isSimple)) {
      var details = [];
      if (data.septa === "fewThin") details.push("1–3 dünne anreichernde Septen");
      if (data.calcification === "present") details.push("Verkalkung beliebigen Typs");
      if (benignPattern) details.push("anerkanntes homogenes Niedrigrisiko-Muster");
      if (!details.length) details.push("nur dünne glatte Wand ohne höhergradige Merkmale");
      logic.push({ status: "match", text: "Bosniak II: " + details.join(", ") });
      return finish("II", "Kategorie II durch " + details.join(", ") + "; keine Kriterien für IIF, III oder IV.", logic, alerts);
    }

    return incomplete(
      "Die Merkmalskombination wird durch die implementierten Bosniak-v2019-Regeln nicht eindeutig abgedeckt.",
      logic.concat([{ status: "stop", text: "Keine eindeutige Niedrigrisiko-Regel erfüllt" }]),
      ["Bilder und Messungen fachradiologisch prüfen."]
    );
  }

  function resultText(result, modality) {
    var heading = result.category ? "Bosniak " + result.category : result.name;
    var lines = [heading + " (" + (modality === "mri" ? "MRT" : "CT") + ", Version 2019)", result.reason];
    if (result.alerts.length) lines.push("Hinweis: " + result.alerts.join(" "));
    lines.push("Regelpfad: " + result.logic.map(function (item) { return item.text; }).join(" → "));
    lines.push("Nur fachliche Orientierung; ersetzt keine radiologische Befundung oder ärztliche Entscheidung.");
    return lines.join("\n");
  }

  return {
    classify: classify,
    contentPatterns: CONTENT_PATTERNS,
    resultText: resultText
  };
});

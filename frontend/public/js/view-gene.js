/* ==========================================================================
   Human Aging AI — view-gene.js
   --------------------------------------------------------------------------
   One gene: age association, protein composition and properties,
   final prioritization score, chemistry panel, pathway enrichment,
   age-model importance, live database records and the mapping trail.
   ========================================================================== */

"use strict";

/* --- Gene detail ---------------------------------------------------------- */

function detailLoadingView(symbol) {
    return '<div class="detailbar"><button type="button" class="backlink" data-view="genes">' +
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>Back to gene ranking</button></div>' +
        '<div class="skel skel--line" style="width:180px;height:34px"></div>' +
        '<div class="skel skel--card mt"></div><div class="skel skel--card mt"></div>';
}

function detailView(symbol, gene, details, compoundPayload) {
    var statics = FINAL_GENE_DATA[symbol] || FINAL_GENE_DATA[String(symbol).toUpperCase()] || null;
    var r = Number(gene.spearman_correlation);
    var up = r >= 0;
    var mapped = (details && details.mapped_proteins) || [];

    /* Back bar */
    var html = '<div class="detailbar">' +
        '<button type="button" class="backlink" data-back="1">' +
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>Back</button>' +
        '<span class="card__note">Rank ' + esc(gene.rank || rankOf(symbol)) + " of " + esc(state.genes.length || 100) + "</span>" +
        "</div>";

    /* Head */
    html += '<header class="detailhead rise">' +
        "<div>" +
            '<div class="detailhead__tags">' +
                '<h1 class="detailhead__name">' + esc(gene.gene_symbol || symbol) + "</h1>" +
                '<span class="chip ' + (up ? "chip--up" : "chip--down") + '">' + esc(gene.age_association || "") + "</span>" +
                (gene.significance ? '<span class="chip chip--neutral">' + esc(gene.significance) + "</span>" : "") +
            "</div>" +
            '<p class="detailhead__sub">' + esc(gene.gene_name || gene.definition || "Name not recorded") +
                (gene.organism ? ' · <span style="color:#5B6B68">' + esc(gene.organism) + "</span>" : "") + "</p>" +
            '<p class="detailhead__ids">' +
                (gene.probe_id ? "Probe " + esc(gene.probe_id) + " · " : "") +
                "RefSeq " + esc(details && details.original_refseq_accession ? details.original_refseq_accession : (gene.protein_accession || "not available")) +
                (statics && statics.proteinAccession ? " · UniProt " + link(statics.uniprotUrl, statics.proteinAccession) : "") +
            "</p>" +
        "</div>" +
    "</header>";

    /* Age association + protein composition */
    html += '<section class="row mt">' +
        '<div class="card col-wide rise" data-delay="1">' +
            '<h2 class="card__title">Age association</h2>' +
            '<p class="card__lead">Spearman correlation across 106 people aged 18.2 to 62.5</p>' +
            '<div class="bigscore mt"><span class="bigscore__value" style="color:' + (up ? "#1D5FA8" : "#B4541A") + '">' + signed(r, 4) + '</span><span class="bigscore__of">ρ</span></div>' +
            '<div class="corrbar"><div class="corrbar__zero"></div>' +
                '<div class="corrbar__fill bar-fill' + (up ? "" : " bar-fill--right") + '" style="' +
                (up ? "left:50%" : "right:50%") + ";width:" + (Math.abs(r) * 50).toFixed(2) + "%;background:" + (up ? "#1D5FA8" : "#B4541A") + '"></div></div>' +
            '<div class="corrbar__scale"><span>−1.0</span><span>0</span><span>+1.0</span></div>' +
            '<div class="minigrid">' +
                '<div class="mini"><div class="mini__value mono">' + sci(gene.p_value) + '</div><div class="mini__label">Raw p-value</div></div>' +
                '<div class="mini"><div class="mini__value mono" style="color:#0F5F5B">' + sci(gene.adjusted_p_value) + '</div><div class="mini__label">Adjusted p (FDR)</div></div>' +
                '<div class="mini"><div class="mini__value mono">' + esc(rankOf(symbol)) + " / " + esc(state.genes.length || 100) + '</div><div class="mini__label">Rank by adjusted p</div></div>' +
            "</div>" +
            '<p class="note mt">This association does not prove that the gene causes aging. One cohort of 106 people, with no adjustment for sex, blood-cell composition, smoking or batch.</p>' +
        "</div>" +
        '<div class="card col-narrow rise" data-delay="2">' + proteinCardHtml(statics, mapped, symbol) + "</div>" +
    "</section>";

    /* Final prioritization score */
    html += '<section class="card mt rise" data-delay="2">' + finalScoreHtml(statics) + "</section>";

    /* Live backend records */
    html += '<section class="card mt rise" data-delay="3">' + backendRecordsHtml(compoundPayload) + "</section>";

    /* Pathway enrichment */
    html += '<section class="card mt rise" data-delay="3">' + enrichmentHtml(symbol) + "</section>";

    /* Age-model importance, only when this gene is in the v3 model */
    var importance = modelImportanceHtml(symbol);
    if (importance) {
        html += '<section class="card mt rise" data-delay="3">' + importance + "</section>";
    }

    /* Mapping trail */
    html += '<section class="row mt">' +
        '<div class="card col-narrow rise" data-delay="3">' +
            '<h2 class="card__title">Mapping trail</h2>' +
            '<ol class="trail mt">' +
                (gene.probe_id ? '<li><div class="trail__name">Probe ' + esc(gene.probe_id) + '</div><div class="trail__meta">' + esc(gene.annotation_type || "GPL10558 annotation") + "</div></li>" : "") +
                '<li><div class="trail__name">RefSeq ' + esc(gene.protein_accession || "not available") + '</div><div class="trail__meta">' + esc(gene.accession_status || "status not recorded") + "</div></li>" +
                (statics && statics.proteinAccession
                    ? '<li><div class="trail__name">UniProt ' + esc(statics.proteinAccession) + '</div><div class="trail__meta">' + esc(statics.mappingStatus) + "</div></li>"
                    : '<li><div class="trail__name">No verified UniProt sequence</div><div class="trail__meta">left blank rather than invented</div></li>') +
            "</ol>" +
        "</div>" +
        '<div class="card col-wide rise" data-delay="4">' +
            '<h2 class="card__title">Gene description</h2>' +
            '<p class="card__lead">As recorded in the platform annotation</p>' +
            '<p class="mt" style="font-size:14px;line-height:1.7;color:#33443F">' + esc(gene.definition || "No description recorded for this gene.") + "</p>" +
            (gene.ensembl_id ? '<p class="mt mono" style="font-size:13px;color:#5B6B68">Ensembl ' + esc(gene.ensembl_id) + "</p>" : "") +
        "</div>" +
    "</section>";

    return html;
}

function rankOf(symbol) {
    for (var i = 0; i < state.genes.length; i++) {
        if (String(state.genes[i].symbol).toUpperCase() === String(symbol).toUpperCase()) {
            return state.genes[i].rank;
        }
    }
    return "—";
}

function proteinCardHtml(statics, mapped, symbol) {
    if (!statics || !statics.proteinAccession) {
        var fallback = '<h2 class="card__title">Protein information</h2>';
        if (mapped && mapped.length) {
            fallback += '<p class="card__lead">From the backend protein mapping</p>' + mapped.map(function (p) {
                return '<div class="mt"><p><strong>UniProt:</strong> ' + link(p.source_url && p.source_url.indexOf("rest.uniprot.org") === -1 ? p.source_url : "https://www.uniprot.org/uniprotkb/" + encodeURIComponent(p.accession) + "/entry", p.accession) + "</p>" +
                    "<p><strong>Name:</strong> " + esc(p.protein_name || "not available") + "</p>" +
                    (p.sequence_length ? "<p><strong>Length:</strong> " + esc(p.sequence_length) + " amino acids</p>" : "") +
                    "</div>";
            }).join("");
        } else {
            fallback += '<p class="empty__body mt" style="margin-left:0;text-align:left">No verified UniProt sequence was found for this gene, so AAC / DPC features are left blank rather than invented. It is one of the 11 genes out of 100 in that position.</p>';
        }
        return fallback;
    }

    var letters = String(statics.topAac || "").split(";").map(function (chunk) {
        var m = chunk.trim().match(/^([A-Z])\s+([\d.]+)%$/);
        return m ? { letter: m[1], pct: parseFloat(m[2]) } : null;
    }).filter(Boolean);

    var maxPct = letters.length ? Math.max.apply(null, letters.map(function (l) { return l.pct; })) : 1;

    var cols = letters.map(function (l, i) {
        return '<div class="aac__col">' +
            '<span class="aac__pct">' + l.pct.toFixed(1) + "%</span>" +
            '<div class="aac__bar" style="height:' + ((l.pct / maxPct) * 92).toFixed(0) + "px;animation-delay:" + (0.2 + i * 0.07).toFixed(2) + 's"></div>' +
            '<span class="aac__letter">' + esc(l.letter) + "</span>" +
            "</div>";
    }).join("");

    var html = '<h2 class="card__title">Protein composition</h2>' +
        '<p class="card__lead">' + link(statics.uniprotUrl, statics.proteinAccession) + " · " +
        esc(statics.sequenceLength) + " amino acids · reviewed</p>" +
        '<div class="aac mt">' + cols + "</div>" +
        '<p class="mt" style="font-size:13px;line-height:1.6;color:#33443F">' + esc(statics.proteinName) + "</p>" +
        '<p style="margin-top:6px;font-size:13px;color:#33443F">Top dipeptides: <span class="mono">' + esc(statics.topDipeptides) + "</span></p>";

    if (statics.classifierProbIncreasing !== null && statics.classifierProbIncreasing !== undefined) {
        var prob = Number(statics.classifierProbIncreasing);
        html += '<div class="mini mt">' +
            '<div style="display:flex;justify-content:space-between;font-size:13px"><span style="color:#5B6B68">Classifier: direction from sequence</span><span class="mono">' + prob.toFixed(3) + "</span></div>" +
            '<div class="meter" style="margin-top:8px"><span class="bar-fill" style="width:' + (prob * 100).toFixed(1) + '%"></span></div>' +
            '<div style="margin-top:8px;font-size:12px;color:#5B6B68">Predicts &ldquo;' + esc(statics.classifierPrediction) + "&rdquo;. Model ROC-AUC is about 0.70 — a research signal, not a mechanism.</div>" +
            "</div>";
    }

    html += proteinExtraHtml(symbol);
    html += '<p style="margin-top:12px;font-size:12px;color:#5B6B68">Mapping: <span class="mono">' + esc(statics.mappingStatus) + "</span></p>";
    return html;
}

/* --- Protein physicochemical properties ------------------------------------ */

/** Molecular weight, hydropathy and isoelectric point, with a plain reading
    of what each number means. Only shown when the protein was verified. */
function proteinExtraHtml(symbol) {
    var x = (typeof PROTEIN_EXTRA !== "undefined" && PROTEIN_EXTRA[symbol]) || null;
    if (!x) return "";

    var gravyWord = x.gravy > 0.2 ? "hydrophobic overall"
        : x.gravy < -0.4 ? "strongly hydrophilic"
        : x.gravy < 0 ? "hydrophilic overall" : "near neutral";
    var piWord = x.pi > 7.5 ? "basic" : x.pi < 6.5 ? "acidic" : "near neutral";

    return '<div class="minigrid">' +
        '<div class="mini"><div class="mini__value mono">' + esc(x.mw) + ' <span style="font-size:13px;color:#5B6B68">kDa</span></div>' +
            '<div class="mini__label">Molecular weight</div></div>' +
        '<div class="mini"><div class="mini__value mono">' + esc(x.gravy) + "</div>" +
            '<div class="mini__label">GRAVY · ' + esc(gravyWord) + "</div></div>" +
        '<div class="mini"><div class="mini__value mono">' + esc(x.pi) + "</div>" +
            '<div class="mini__label">Isoelectric point · ' + esc(piWord) + "</div></div>" +
        "</div>";
}

/* --- Age-model importance for one gene -------------------------------------- */

function modelImportanceHtml(symbol) {
    if (typeof MODEL_IMPORTANCE === "undefined") return "";
    var hit = null, rank = 0;
    for (var i = 0; i < MODEL_IMPORTANCE.length; i++) {
        if (MODEL_IMPORTANCE[i].gene.toUpperCase() === String(symbol).toUpperCase()) {
            hit = MODEL_IMPORTANCE[i];
            rank = i + 1;
            break;
        }
    }
    if (!hit) return "";

    var top = MODEL_IMPORTANCE[0].shap || 1;
    return '<div class="card__head"><h2 class="card__title">Age-model importance</h2>' +
        '<span class="card__note">v3 pooled Elastic Net · 986 people</span></div>' +
        '<p class="card__lead">How much this gene moved the age prediction, averaged over the cohort.</p>' +
        '<div class="mt" style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap">' +
            '<span style="font-size:30px;font-weight:600;letter-spacing:-.02em">' + num(hit.shap, 3) + "</span>" +
            '<span style="color:#5B6B68">mean |SHAP| · rank ' + rank + " of " + MODEL_IMPORTANCE.length + "</span>" +
        "</div>" +
        '<div class="meter mt"><span class="bar-fill" style="width:' + pct(hit.shap, top).toFixed(1) +
            "%;background:" + (hit.dir === "up" ? "#1D5FA8" : "#B4541A") + '"></span></div>' +
        '<dl class="kv mt">' +
            "<dt>Direction in the pooled model</dt><dd>" + (hit.dir === "up" ? "increases" : "decreases") + " with age</dd>" +
            "<dt>Model coefficient</dt><dd>" + num(hit.coef, 3) + "</dd>" +
            "<dt>Pooled Spearman ρ</dt><dd>" + signed(hit.rho) + "</dd>" +
            "<dt>In the top 20 of</dt><dd>" + hit.folds + " / 10 folds</dd>" +
            (hit.panel ? "<dt>Published age panel</dt><dd>yes</dd>" : "") +
        "</dl>" +
        '<p class="card__note" style="margin-top:12px">Importance in the age model is separate from the candidate ranking. ' +
        "A gene can matter to the model and still have weak evidence, or the reverse.</p>";
}

/* --- Pathway enrichment ----------------------------------------------------- */

function enrichmentHtml(symbol) {
    var terms = (typeof ENRICHMENT !== "undefined" && ENRICHMENT[symbol]) || null;
    var head = '<div class="card__head"><h2 class="card__title">Pathway enrichment</h2>' +
        '<span class="card__note">Enrichr · GO Biological Process 2023, KEGG 2021 Human</span></div>';

    if (!terms || !terms.length) {
        return head + '<p class="card__lead mt">This gene is not in any enriched term from the run. ' +
            "Only 15 of the 100 candidates are — a 100-gene list is small for enrichment, so most genes return nothing.</p>";
    }

    var rows = terms.map(function (t) {
        return "<tr>" +
            '<td><span class="chip ' + (t.set === "KEGG" ? "chip--functional" : "chip--neutral") + '">' + esc(t.set) + "</span></td>" +
            "<td>" + esc(t.term) + '<div class="rank__sub" style="margin-top:3px">' + esc(t.genes) + "</div></td>" +
            '<td class="num">' + esc(t.overlap) + "</td>" +
            '<td class="num">' + num(t.adjP, 3) + "</td>" +
            '<td class="num right">' + num(t.odds, 1) + "</td>" +
            "</tr>";
    }).join("");

    return head +
        '<div class="tablewrap mt"><table class="table" style="min-width:520px">' +
        '<thead><tr><th style="width:11%">Set</th><th style="width:49%">Term</th>' +
        '<th style="width:12%">Overlap</th><th style="width:14%">Adjusted p</th>' +
        '<th style="width:14%" class="right">Odds ratio</th></tr></thead>' +
        "<tbody>" + rows + "</tbody></table></div>" +
        '<p class="note mt"><strong>Exploratory only.</strong> No term in the whole run reaches the usual 0.05 threshold — ' +
        "the best adjusted p-value across all 135 terms is 0.072, and most of these overlaps are a single gene. " +
        "Read them as directions worth checking, never as an enriched pathway.</p>";
}

/* --- Chemistry panel ------------------------------------------------------ */

/** Lipinski's rule of five, with the measured value beside each limit. */
function lipinskiRows(chem) {
    var checks = [
        { label: "Molecular weight", value: chem.mw, limit: "≤ 500", ok: chem.mw !== null && chem.mw <= 500, unit: "" },
        { label: "LogP", value: chem.logp, limit: "≤ 5", ok: chem.logp !== null && chem.logp <= 5, unit: "" },
        { label: "H-bond donors", value: chem.hbd, limit: "≤ 5", ok: chem.hbd !== null && chem.hbd <= 5, unit: "" },
        { label: "H-bond acceptors", value: chem.hba, limit: "≤ 10", ok: chem.hba !== null && chem.hba <= 10, unit: "" }
    ];
    return checks.map(function (c) {
        return '<div class="lip">' +
            '<span class="lip__dot ' + (c.ok ? "lip__dot--ok" : "lip__dot--no") + '" aria-hidden="true"></span>' +
            '<span class="lip__label">' + esc(c.label) + "</span>" +
            '<span class="lip__value mono">' + (c.value === null ? "—" : esc(c.value)) + "</span>" +
            '<span class="lip__limit mono">' + esc(c.limit) + "</span>" +
            "</div>";
    }).join("");
}

/** Everything the chemistry files hold about one compound. */
function chemistryHtml(compoundRaw, aiScore) {
    var name = String(compoundRaw || "");
    var chem = (typeof CHEMISTRY !== "undefined" && CHEMISTRY[name]) || null;
    var svg = (typeof STRUCTURES !== "undefined" && STRUCTURES[name]) || null;

    if (!chem) {
        var why = (typeof NO_STRUCTURE !== "undefined" && NO_STRUCTURE[name]) || null;
        if (!why) return "";
        return '<div class="chem chem--none">' +
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#A7B1AD" stroke-width="1.6" aria-hidden="true">' +
            '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/></svg>' +
            "<div><strong>No structure drawn.</strong> " + esc(why) +
            ". The field is left blank rather than filled with a guess, so this compound has no AI chemical score.</div>" +
            "</div>";
    }

    /* Left: the drawing. Right: identity, properties, and where the score came from. */
    var drawing = svg
        ? '<figure class="chem__fig">' + svg +
          '<figcaption>2D structure, drawn from the verified SMILES' +
          (chem.cid ? " · PubChem CID " + link("https://pubchem.ncbi.nlm.nih.gov/compound/" + encodeURIComponent(chem.cid), chem.cid) : "") +
          "</figcaption></figure>"
        : "";

    var props =
        '<div class="chem__props">' +
            propCell("Formula", chem.formula, true) +
            propCell("Mol. weight", chem.mw === null ? null : chem.mw + " Da") +
            propCell("LogP", chem.logp) +
            propCell("TPSA", chem.tpsa === null ? null : chem.tpsa + " Å²") +
            propCell("Rotatable bonds", chem.rot) +
            propCell("Rings (aromatic)", chem.rings === null ? null : chem.rings + " (" + chem.arom + ")") +
            propCell("Fraction sp³", chem.csp3) +
            propCell("QED drug-likeness", chem.qed) +
        "</div>";

    var lipinski =
        '<div class="chem__block">' +
            '<div class="chem__h">Lipinski rule of five' +
            (chem.lip === 0
                ? ' <span class="chip chip--approved">0 violations</span>'
                : ' <span class="chip chip--pending">' + esc(chem.lip) + " violation" + (chem.lip === 1 ? "" : "s") + "</span>") +
            "</div>" +
            '<div class="lipgrid">' + lipinskiRows(chem) + "</div>" +
        "</div>";

    /* The honest part: where the AI number actually comes from. */
    var t = chem.nearT;
    var strength = t === null ? "unknown" : t >= 0.85 ? "near-identical" : t >= 0.6 ? "close" : t >= 0.4 ? "loose" : "weak";
    var strengthClass = t === null ? "chip--neutral" : t >= 0.6 ? "chip--approved" : t >= 0.4 ? "chip--pending" : "chip--unverified";

    var why =
        '<div class="chem__block">' +
            '<div class="chem__h">Where the AI chemical score comes from</div>' +
            (aiScore !== null && aiScore !== undefined
                ? '<p class="chem__p">The model gives this compound <span class="mono">' + num(aiScore, 3) +
                  "</span>, meaning how chemically similar it looks to compounds that extended lifespan in model organisms. " +
                  "It is not a measurement on this compound.</p>"
                : "") +
            '<div class="chem__near">' +
                "<div><span class=\"chem__near-k\">Closest DrugAge compound</span>" +
                '<span class="chem__near-v">' + esc(chem.near || "none found") + "</span></div>" +
                "<div><span class=\"chem__near-k\">Tanimoto similarity</span>" +
                '<span class="chem__near-v mono">' + (t === null ? "—" : num(t, 2)) +
                ' <span class="chip ' + strengthClass + '">' + esc(strength) + "</span></span></div>" +
            "</div>" +
            (chem.posName && chem.posName !== chem.near
                ? '<p class="chem__p">Closest one that actually extended lifespan: <strong>' + esc(chem.posName) +
                  '</strong> at <span class="mono">' + num(chem.posT, 2) + "</span>.</p>"
                : "") +
            (chem.inTrain
                ? '<p class="note note--alert" style="margin-top:12px"><strong>This compound is in the DrugAge training set.</strong> ' +
                  "Its score is recall, not prediction, so it cannot be read as independent evidence. " +
                  "Six of the 57 scored compounds are in this position.</p>"
                : t !== null && t < 0.4
                    ? '<p class="note" style="margin-top:12px">At a Tanimoto of ' + num(t, 2) +
                      " this is a weak analogy — the model is extrapolating well beyond anything it was shown. " +
                      "41 of the 57 scored compounds sit below 0.4.</p>"
                    : "") +
        "</div>";

    return '<div class="chem">' + drawing + '<div class="chem__side">' + props + lipinski + why + "</div></div>";
}

function propCell(label, value, mono) {
    return '<div class="prop"><div class="prop__k">' + esc(label) + "</div>" +
        '<div class="prop__v' + (mono ? " mono" : "") + '">' +
        (value === null || value === undefined || value === "" ? "—" : esc(value)) + "</div></div>";
}

function finalScoreHtml(statics) {
    var head = '<div class="card__head"><h2 class="card__title">Final prioritization score</h2>' +
        '<span class="card__note">Gene 20 + evidence 35 + lifespan 20 + AI chemical 10 + proof 10 + protein 5</span></div>';

    if (!statics || !statics.compounds || !statics.compounds.length) {
        var reason = statics ? statics.compoundStatus : "no compound evidence found in checked sources";
        return head +
            '<div class="empty mt">' +
            '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#A7B1AD" stroke-width="1.5" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>' +
            '<p class="empty__title">No scored compound for this gene</p>' +
            '<p class="empty__body">' + esc(reason) + ". An empty result is recorded as empty — no compound name or identifier is invented to fill the gap.</p>" +
            "</div>";
    }

    var items = statics.compounds.map(function (c) {
        var parts = SCORE_PARTS.map(function (p) {
            return esc(p.label) + " " + num(c[p.key], 1) + "/" + p.max;
        }).join(" · ");

        return '<article class="compound">' +
            '<div class="compound__head"><h3 class="compound__name">#' + esc(c.rank) + " " + esc(compoundName(c.compound)) + "</h3>" +
            '<span class="compound__score">' + num(c.total, 1) + " / 100</span></div>" +
            '<div class="compound__tags">' + evidenceChip(c.evidence) + statusChip(c.reviewStatus, c.proofLevel) +
                (c.aiChemicalScore === null ? '<span class="chip chip--neutral">No verified SMILES</span>' : '<span class="chip chip--neutral">AI chemical ' + num(c.aiChemicalScore, 3) + "</span>") +
            "</div>" +
            '<div class="meter meter--thick" style="margin-top:12px">' +
                '<span class="bar-fill" style="width:' + num(c.total, 1) + '%"></span></div>' +
            '<p class="compound__why"><strong>Why this rank?</strong> ' + esc(c.reason) + "</p>" +
            '<div class="compound__meta"><span class="mono">' + parts + "</span></div>" +
            '<div class="compound__meta">Proof: ' + link(c.proofUrl, c.proofLabel || "Source") + "</div>" +
            chemistryHtml(c.compound, c.aiChemicalScore) +
            "</article>";
    }).join("");

    return head + '<div class="mt">' + items + "</div>" +
        '<p class="note mt">Research prioritization only. A score reflects recorded evidence and model signals, not clinical effectiveness, safety or proof that aging can be reversed.</p>';
}

function backendRecordsHtml(payload) {
    var head = '<div class="card__head"><h2 class="card__title">Evidence records in the database</h2>' +
        '<span class="card__note">Live from the backend</span></div>';

    if (!payload) {
        return head + '<p class="note mt">Compound records could not be loaded ' +
            "from the backend just now.</p>";
    }

    var records = (payload.relationships || []).filter(function (r) {
        return r.review_status === "approved" || r.review_status === "pending";
    });

    if (!records.length) {
        return head + '<p class="card__lead mt">No gene–compound links are registered for this gene yet.</p>';
    }

    var rows = records.map(function (r) {
        var source = r.source_url
            ? link(r.source_url, "Source record")
            : r.pubmed_id
                ? link("https://pubmed.ncbi.nlm.nih.gov/" + encodeURIComponent(r.pubmed_id) + "/", "PubMed " + r.pubmed_id)
                : r.doi
                    ? link("https://doi.org/" + encodeURIComponent(r.doi), "DOI " + r.doi)
                    : "Not available";

        return '<article class="compound">' +
            '<div class="compound__head"><h3 class="compound__name">' + esc(compoundName(r.compound_name)) + "</h3></div>" +
            '<div class="compound__tags">' +
                evidenceChip(r.evidence_type || r.relationship_type) +
                statusChip(r.review_status, r.proof_level) +
            "</div>" +
            (r.evidence_notes ? '<p class="compound__why">' + esc(r.evidence_notes) + "</p>" : "") +
            '<div class="compound__meta">' +
                "<span>Relationship: " + esc(r.relationship_type || "not recorded") + "</span>" +
                "<span>Source: " + source + "</span>" +
                (r.activity_value ? "<span>Activity: " + esc(r.activity_value) + "</span>" : "") +
                (r.chembl_assay_id ? '<span class="mono">' + esc(r.chembl_assay_id) + "</span>" : "") +
            "</div>" +
            (r.limitations_text ? '<p class="note mt">' + esc(r.limitations_text) + "</p>" : "") +
            "</article>";
    }).join("");

    return head +
        '<p class="card__lead mt">' + records.length + " record" + (records.length === 1 ? "" : "s") +
        ". Records under review are preliminary: they do not establish a validated target, clinical effectiveness or an anti-aging benefit.</p>" +
        '<div class="mt">' + rows + "</div>";
}

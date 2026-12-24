/* ==========================================================================
   Human Aging AI — view-tools.js
   --------------------------------------------------------------------------
   The two interactive screens: score explorer and submit evidence.
   ========================================================================== */

"use strict";

/* --- Score explorer -------------------------------------------------------- */

function explorerView() {
    return pageHead(
        "Interactive",
        "Score explorer",
        "The published score weights evidence at 35 and AI chemistry at 10 — a deliberate choice, not a fact. " +
        "Move the sliders to your own priorities and watch all 85 records rearrange. A record that stays near the top " +
        "under every reasonable setting is a robust candidate; one that only wins under your weights is not."
    ) +
    '<div class="row">' +
        '<section class="card col-narrow rise sticky" data-delay="1">' +
            '<div class="card__head"><h2 class="card__title">Your weights</h2>' +
            '<button type="button" class="btn btn--sm" id="weights-reset">Reset to published</button></div>' +
            '<div class="mt" id="weight-sum"></div>' +
            '<div class="mt" id="weight-sliders" style="display:flex;flex-direction:column;gap:20px"></div>' +
        "</section>" +
        '<section class="card col-wide rise" data-delay="2">' +
            '<div class="card__head"><h2 class="card__title">Ranking under your weights</h2>' +
            '<span class="card__note">Arrows show the move from the published rank</span></div>' +
            '<div class="mt" id="rank-list"></div>' +
            '<p class="note mt">Changing weights changes ranks. That is the point of showing them — a score you cannot interrogate is not evidence.</p>' +
        "</section>" +
    "</div>";
}

function renderWeights() {
    var sumHost = document.getElementById("weight-sum");
    var sliderHost = document.getElementById("weight-sliders");
    if (!sumHost || !sliderHost) return;

    var sum = state.weights.reduce(function (a, b) { return a + b; }, 0);
    sumHost.innerHTML = '<div class="weightsum' + (sum === 100 ? "" : " weightsum--off") + '">' +
        "<span>Total weight</span><b>" + sum + " / 100</b></div>";

    sliderHost.innerHTML = SCORE_PARTS.map(function (part, i) {
        var changed = state.weights[i] !== PUBLISHED_WEIGHTS[i];
        return '<div class="slider">' +
            '<div class="slider__head"><label class="slider__label" for="w' + i + '">' + esc(part.label) + "</label>" +
            '<span class="slider__value' + (changed ? " slider__value--changed" : "") + '">' + state.weights[i] + "</span></div>" +
            '<input type="range" id="w' + i + '" data-weight="' + i + '" min="0" max="50" step="1" value="' + state.weights[i] + '">' +
            '<p class="slider__hint">' + esc(part.hint) + "</p>" +
            "</div>";
    }).join("");
}

function renderRanking() {
    var host = document.getElementById("rank-list");
    if (!host) return;

    var scored = ALL_RECORDS.map(function (record) {
        var total = SCORE_PARTS.reduce(function (sum, part, i) {
            return sum + (record[part.key] / part.max) * state.weights[i];
        }, 0);
        return { record: record, total: total };
    }).sort(function (a, b) { return b.total - a.total; });

    var top = scored.length ? Math.max(scored[0].total, 1) : 1;

    host.innerHTML = scored.slice(0, 20).map(function (row, index) {
        var delta = row.record.rank - (index + 1);
        var moveClass = delta > 0 ? "rank__move--up" : delta < 0 ? "rank__move--down" : "";
        var moveText = delta === 0 ? "no change" : (delta > 0 ? "▲ " : "▼ ") + Math.abs(delta);
        var colour = delta > 0 ? "#0F5F5B" : delta < 0 ? "#B4541A" : "#79B8AE";

        return '<div class="rank">' +
            '<span class="rank__n">' + (index + 1) + "</span>" +
            "<div style=\"min-width:0\">" +
                '<div class="rank__name">' + esc(compoundName(row.record.compound)) + "</div>" +
                '<div class="rank__sub">' + esc(row.record.gene) + " · " + esc(row.record.evidence) + "</div>" +
            "</div>" +
            '<div class="meter"><span style="width:' + ((row.total / top) * 100).toFixed(1) + "%;background:" + colour + '"></span></div>' +
            "<div>" +
                '<div class="rank__total">' + row.total.toFixed(1) + "</div>" +
                '<div class="rank__move ' + moveClass + '">' + moveText + "</div>" +
            "</div>" +
            "</div>";
    }).join("") +
    '<p class="card__note" style="margin-top:12px">Showing the top 20 of ' + ALL_RECORDS.length + " scored records.</p>";
}

/* --- Submit evidence ------------------------------------------------------- */

var EVIDENCE_OPTIONS = [
    { value: "Direct binding", points: 35, note: "A measured interaction between the compound and this protein — the strongest tier." },
    { value: "Functional inhibition/activation", points: 28, note: "The compound measurably inhibits or activates the target, without a direct binding measurement." },
    { value: "Screening/chemical proteomics", points: 20, note: "The pair appeared in a screen. Useful as a lead, weak as proof of a target." },
    { value: "Computational prediction", points: 10, note: "Docking or a predicted interaction. Capped low on purpose." },
    { value: "Indirect association", points: 4, note: "Pathway-level context only, with no compound-specific measurement." }
];

function submitView() {
    /* A submission writes a record to the database under a reviewer's name,
       so the form is only drawn for someone who may actually write one. The
       backend checks this again on the request; hiding the form here just
       saves the person filling it in for nothing. */
    if (!canReview()) {
        var reason = !isSignedIn()
            ? "<strong>Signing in is needed to submit evidence.</strong> Every record is " +
              "stored with the reviewer who submitted it, so the platform has to know who " +
              "you are. Accounts are created by the project administrator; there is no " +
              "public sign-up."
            : "<strong>Your account cannot submit evidence.</strong> This needs the " +
              "reviewer role; yours is <span class=\"mono\">" + esc(session.user.role) +
              "</span>. The administrator can change it.";

        return pageHead("Contribute", "Submit gene–compound evidence") +
            '<section class="card">' +
            '<div class="signin-note">' +
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
            'stroke-width="1.9" aria-hidden="true" style="flex:0 0 auto;margin-top:1px">' +
            '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/></svg>' +
            "<div>" + reason + "</div></div>" +
            (!isSignedIn()
                ? '<div class="mt"><button class="btn btn--primary" id="signin-open" type="button">Sign in</button></div>'
                : "") +
            '<p class="note mt">Everything else on this site — the ranking, the scores, the ' +
            "protein and compound pages — stays open without an account.</p>" +
            "</section>";
    }

    var geneOptions = state.genes.map(function (g) {
        return '<option value="' + esc(g.symbol) + '"></option>';
    }).join("");

    return pageHead(
        "Contribute",
        "Submit gene–compound evidence",
        "Found a paper linking one of the candidate genes to a compound? Add it here. Every submission enters the " +
        "queue as <strong>pending</strong> and is scored only after a reviewer verifies the source. Nothing is auto-approved."
    ) +
    '<div class="row">' +
        '<form class="card col-wide rise" data-delay="1" id="submit-form" novalidate>' +
            '<div class="step__n">Step 1</div>' +
            '<h2 class="card__title" style="margin-top:4px">What is being linked</h2>' +
            '<div class="grid grid--two mt">' +
                '<label class="field"><span class="field__label">Gene symbol</span>' +
                    '<span class="field__box"><input type="text" id="f-gene" list="gene-options" class="mono" placeholder="P2RX7" required></span>' +
                    '<span class="field__hint">Must be one of the candidate genes</span></label>' +
                '<label class="field"><span class="field__label">Compound name</span>' +
                    '<span class="field__box"><input type="text" id="f-compound" placeholder="e.g. JNJ-55308942" required></span>' +
                    '<span class="field__hint">Registered automatically if it is new</span></label>' +
            "</div>" +
            '<datalist id="gene-options">' + geneOptions + "</datalist>" +

            '<div style="height:1px;background:#EEF0EC;margin:22px 0"></div>' +

            '<div class="step__n">Step 2</div>' +
            '<h2 class="card__title" style="margin-top:4px">How strong is the evidence</h2>' +
            '<p class="card__lead">This choice carries the most weight in the final score — 35 points of 100.</p>' +
            '<div class="mt" id="evidence-chips" style="display:flex;flex-wrap:wrap;gap:8px" role="radiogroup" aria-label="Evidence type"></div>' +
            '<div class="mini mt" id="evidence-preview"></div>' +

            '<div style="height:1px;background:#EEF0EC;margin:22px 0"></div>' +

            '<div class="step__n">Step 3</div>' +
            '<h2 class="card__title" style="margin-top:4px">Where is the proof</h2>' +
            '<p class="card__lead">At least one identifier is required. A record without a verifiable source is never accepted.</p>' +
            '<div class="grid grid--two mt">' +
                '<label class="field"><span class="field__label">PubMed ID</span>' +
                    '<span class="field__box"><input type="text" id="f-pmid" class="mono" placeholder="16982702"></span></label>' +
                '<label class="field"><span class="field__label">DOI</span>' +
                    '<span class="field__box"><input type="text" id="f-doi" class="mono" placeholder="10.1124/jpet.106.111559"></span></label>' +
            "</div>" +
            '<label class="field mt"><span class="field__label">Evidence source</span>' +
                '<span class="field__box"><input type="text" id="f-source" placeholder="e.g. PubMed, ChEMBL, PDB" required></span></label>' +
            '<label class="field mt"><span class="field__label">Evidence notes</span>' +
                '<span class="field__box field__box--area"><textarea id="f-notes" rows="3" placeholder="What did the paper measure? Assay type, organism, activity value, and anything a reviewer should check."></textarea></span></label>' +

            '<div class="toolbar" style="margin:22px 0 0">' +
                '<button type="submit" class="btn btn--primary" id="f-submit">Submit for review</button>' +
                '<span class="card__note" id="f-status">The record is stored as pending</span>' +
            "</div>" +
        "</form>" +

        '<aside class="col-narrow stack rise" data-delay="2">' +
            '<div class="card">' +
                '<h2 class="card__title">Rules for a record</h2>' +
                '<div class="prose mt"><ul>' +
                    "<li>A verifiable identifier, or the field stays blank</li>" +
                    "<li>Identifiers are never invented or guessed</li>" +
                    "<li>The gene must already exist in the database</li>" +
                    "<li>A duplicate of the same gene, compound and relationship is rejected automatically</li>" +
                    "<li>Everything enters as pending, never approved</li>" +
                "</ul></div>" +
            "</div>" +
            '<div class="card">' +
                '<h2 class="card__title">What happens next</h2>' +
                '<ol class="trail mt">' +
                    '<li><div class="trail__name">Saved as pending</div><div class="trail__meta">visible in the database, excluded from the published score</div></li>' +
                    '<li><div class="trail__name">A reviewer checks the source</div><div class="trail__meta">the evidence tier may be downgraded</div></li>' +
                    '<li><div class="trail__name">Approved or rejected</div><div class="trail__meta">the decision is appended to the review history</div></li>' +
                "</ol>" +
            "</div>" +
            '<div class="card">' +
                '<h2 class="card__title">Queue right now</h2>' +
                '<dl class="kv mt"><dt>Pending records</dt><dd>91</dd><dt>Approved</dt><dd>2</dd><dt>Source claim unverified</dt><dd>19</dd></dl>' +
                '<p class="note mt">This form writes to the live database. Put it behind a login before the site is shared publicly.</p>' +
            "</div>" +
        "</aside>" +
    "</div>";
}

function renderEvidenceChips(selectedIndex) {
    var host = document.getElementById("evidence-chips");
    var preview = document.getElementById("evidence-preview");
    if (!host || !preview) return;

    host.innerHTML = EVIDENCE_OPTIONS.map(function (option, i) {
        var on = i === selectedIndex;
        return '<button type="button" role="radio" aria-checked="' + (on ? "true" : "false") + '" data-evidence="' + i + '" ' +
            'class="btn btn--sm" style="' +
            (on ? "border-color:#0F5F5B;background:#E4EFEC;color:#0A3F3C;font-weight:600" : "") + '">' +
            esc(option.value) + ' <span class="mono" style="opacity:.7">' + option.points + "</span></button>";
    }).join("");

    var chosen = EVIDENCE_OPTIONS[selectedIndex];
    preview.innerHTML =
        '<div style="display:flex;justify-content:space-between;font-size:13px"><span style="color:#33443F">Evidence component</span>' +
        '<span class="mono" style="font-weight:500">' + chosen.points + " / 35</span></div>" +
        '<div class="meter" style="margin-top:8px"><span style="width:' + ((chosen.points / 35) * 100).toFixed(0) + '%"></span></div>' +
        '<p style="margin-top:10px;font-size:12px;line-height:1.55;color:#5B6B68">' + esc(chosen.note) + "</p>";
}

function handleSubmitForm(event) {
    event.preventDefault();
    if (state.submitting) return;

    var gene = (document.getElementById("f-gene").value || "").trim();
    var compound = (document.getElementById("f-compound").value || "").trim();
    var source = (document.getElementById("f-source").value || "").trim();
    var pmid = (document.getElementById("f-pmid").value || "").trim();
    var doi = (document.getElementById("f-doi").value || "").trim();
    var notes = (document.getElementById("f-notes").value || "").trim();
    var evidence = EVIDENCE_OPTIONS[state.evidenceIndex || 0].value;

    if (!gene || !compound) { toast("Gene symbol and compound name are both required.", "error"); return; }
    if (!source) { toast("An evidence source is required.", "error"); return; }
    if (!pmid && !doi) { toast("Give a PubMed ID or a DOI — a record needs a verifiable source.", "error"); return; }

    var button = document.getElementById("f-submit");
    var status = document.getElementById("f-status");
    state.submitting = true;
    button.disabled = true;
    button.textContent = "Submitting…";
    status.textContent = "Registering the compound…";

    /* The backend needs the compound to exist before it can be linked. */
    postJson("/api/compounds", { compound_name: compound, compound_type: "User submitted" })
        .catch(function (error) {
            if (error.status === 409) return null;   /* already registered — fine */
            throw error;
        })
        .then(function () {
            status.textContent = "Saving the link…";
            return postJson("/api/gene-compound-links/by-name", {
                gene_symbol: gene,
                compound_name: compound,
                relationship_type: evidence,
                evidence_source: source,
                evidence_type: evidence,
                evidence_notes: notes || null,
                pubmed_id: pmid || null,
                doi: doi || null
            });
        })
        .then(function (result) {
            toast("Saved as pending" + (result && result.link_id ? " — record #" + result.link_id : "") + ". A reviewer will check the source.");
            status.textContent = "Submitted. The record is in the review queue.";
            document.getElementById("submit-form").reset();
            renderEvidenceChips(state.evidenceIndex || 0);
        })
        .catch(function (error) {
            toast(error.message || "The submission could not be saved.", "error");
            status.textContent = "Not saved.";
        })
        .then(function () {
            state.submitting = false;
            button.disabled = false;
            button.textContent = "Submit for review";
        });
}

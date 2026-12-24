/* ==========================================================================
   Human Aging AI — view-dashboard.js
   --------------------------------------------------------------------------
   The overview dashboard and the gene ranking table.
   ========================================================================== */

"use strict";

/* --- Dashboard ------------------------------------------------------------ */

function dashboardView() {
    var stats = state.stats || {};
    var genes = state.genes;

    var top10 = genes
        .filter(function (g) { return isFinite(Number(g.spearman_correlation)); })
        .slice()
        .sort(function (a, b) {
            return Math.abs(Number(b.spearman_correlation)) - Math.abs(Number(a.spearman_correlation));
        })
        .slice(0, 10);

    var bars = top10.map(function (g) {
        var r = Number(g.spearman_correlation);
        var width = (Math.abs(r) / 0.5) * 50;
        var up = r >= 0;
        return '<div class="dbar">' +
            '<button type="button" class="gene-btn" data-gene="' + esc(g.symbol) + '">' + esc(g.symbol) + "</button>" +
            '<div class="dbar__track"><div class="dbar__fill bar-fill ' +
            (up ? "dbar__fill--up" : "dbar__fill--down bar-fill--right") +
            '" style="width:' + width.toFixed(1) + '%"></div></div>' +
            '<span class="dbar__value">' + signed(r) + "</span>" +
            "</div>";
    }).join("");

    var top = ALL_RECORDS[0];

    var breakdown = SCORE_PARTS.map(function (part, i) {
        var shades = ["#0F5F5B", "#3E8E86", "#79B8AE", "#A8D1C9", "#C9A24A", "#E2C98A"];
        var share = (top[part.key] / 100) * 100;
        return '<span class="bar-fill" style="width:' + share.toFixed(2) + "%;background:" + shades[i] + '"></span>';
    }).join("");

    var breakdownRows = SCORE_PARTS.map(function (part) {
        return "<dt>" + esc(part.label) + "</dt><dd>" + num(top[part.key], 1) + " / " + part.max + "</dd>";
    }).join("");

    var tableRows = ALL_RECORDS.slice(0, 5).map(function (r) {
        return "<tr>" +
            '<td class="num muted">' + r.rank + "</td>" +
            '<td><button type="button" class="gene-btn" data-gene="' + esc(r.gene) + '">' + esc(r.gene) + "</button></td>" +
            "<td><strong>" + esc(compoundName(r.compound)) + "</strong></td>" +
            "<td>" + evidenceChip(r.evidence) + "</td>" +
            '<td class="num right"><strong>' + num(r.total, 1) + "</strong></td>" +
            "</tr>";
    }).join("");

    return pageHead(
        "Research dashboard",
        "Overview",
        null,
        '<label class="field__box search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#5B6B68" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>' +
        '<span class="visually-hidden">Search genes</span>' +
        '<input type="search" id="quick-search" placeholder="Search a gene, e.g. COL9A2" autocomplete="off">' +
        "</label>" +
        '<button type="button" class="btn btn--primary" data-view="prioritization">See the ranking</button>'
    ) +

    /* Pipeline */
    '<section class="card rise" data-delay="1">' +
        '<div class="card__head"><h2 class="card__title">Research pipeline</h2>' +
        '<span class="card__note">Research prioritization only — not clinical evidence</span></div>' +
        '<div class="grid grid--steps mt">' +
            '<div class="pipe"><div class="pipe__step">01 · Genes</div><div class="pipe__value">' + esc(stats.total_genes || 100) + '</div><div class="pipe__label">candidates from 21,394 probes</div></div>' +
            '<div class="pipe"><div class="pipe__step">02 · Proteins</div><div class="pipe__value">89</div><div class="pipe__label">verified UniProt sequences</div></div>' +
            '<div class="pipe"><div class="pipe__step">03 · Compounds</div><div class="pipe__value">85</div><div class="pipe__label">sourced gene–compound records</div></div>' +
            '<div class="pipe pipe--end"><div class="pipe__step">04 · Prioritized</div><div class="pipe__value">Top 20</div><div class="pipe__label">scored out of 100, with proof</div></div>' +
        "</div>" +
    "</section>" +

    /* Stats */
    '<section class="grid grid--stats mt">' +
        '<div class="stat rise" data-delay="1"><div class="stat__label">Candidate genes</div><div class="stat__value">' + esc(stats.total_genes) + '</div><div class="stat__foot">ages 18–62, n = 106</div></div>' +
        '<div class="stat rise" data-delay="2"><div class="stat__label">Significant (adj. p &lt; 0.05)</div><div class="stat__value">' + esc(stats.significant_genes) + '</div><div class="stat__foot">COL9A2, CD8B</div></div>' +
        '<div class="stat rise" data-delay="2"><div class="stat__label">Exploratory</div><div class="stat__value">' + esc(stats.exploratory_genes) + '</div><div class="stat__foot">need further validation</div></div>' +
        '<div class="stat rise" data-delay="3"><div class="stat__label">Increase with age</div><div class="stat__value stat__value--up">' + esc(stats.increasing_with_age) + '</div>' +
            '<div class="meter" style="margin-top:8px"><span class="bar-fill" style="width:' + pct(stats.increasing_with_age, stats.total_genes) + '%;background:#1D5FA8"></span></div></div>' +
        '<div class="stat rise" data-delay="4"><div class="stat__label">Decrease with age</div><div class="stat__value stat__value--down">' + esc(stats.decreasing_with_age) + '</div>' +
            '<div class="meter" style="margin-top:8px"><span class="bar-fill" style="width:' + pct(stats.decreasing_with_age, stats.total_genes) + '%;background:#B4541A"></span></div></div>' +
    "</section>" +

    /* Charts row */
    '<section class="row mt row--stretch">' +
        '<div class="card card--hover col-wide rise" data-delay="2">' +
            '<div class="card__head"><h2 class="card__title">Genes most correlated with age</h2>' +
            '<div class="legend"><span><i style="background:#B4541A"></i>Decreases</span><span><i style="background:#1D5FA8"></i>Increases</span></div></div>' +
            '<p class="card__lead">Spearman ρ, top 10 by absolute value · click a gene to open its page</p>' +
            '<div class="mt">' + bars + "</div>" +
            '<div class="dbar__scale"><span></span><div><span>−0.5</span><span>0</span><span>+0.5</span></div><span></span></div>' +
        "</div>" +

        '<div class="card card--hover col-narrow rise" data-delay="3">' +
            '<div class="card__head"><h2 class="card__title">Top prioritized record</h2>' +
            '<span class="chip chip--pending">Under review</span></div>' +
            '<div class="mt" style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap">' +
                '<button type="button" class="gene-btn" data-gene="' + esc(top.gene) + '" style="font-size:15px;color:#0F5F5B">' + esc(top.gene) + "</button>" +
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#7A8986" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>' +
                '<span style="font-size:21px;font-weight:600">' + esc(compoundName(top.compound)) + "</span>" +
            "</div>" +
            '<div class="bigscore mt"><span class="bigscore__value">' + num(top.total, 1) + '</span><span class="bigscore__of">/ 100</span></div>' +
            '<div class="meter meter--thick mt meter--split">' + breakdown + "</div>" +
            '<dl class="kv mt">' + breakdownRows + "</dl>" +
            topStructureHtml(top) +
            '<button type="button" class="btn mt" data-view="prioritization" style="width:100%">See all 85 records</button>' +
        "</div>" +
    "</section>" +

    /* Scatter + MAE */
    '<section class="row mt">' +
        '<div class="card card--hover col-wide rise" data-delay="3">' +
            '<div class="card__head"><h2 class="card__title">The whole screen at a glance</h2>' +
            '<span class="card__note">100 candidates · only 2 clear the 0.05 line</span></div>' +
            '<p class="card__lead">Correlation strength across, statistical strength up. Hover a point for its gene.</p>' +
            '<div class="mt">' + scatterSvg(genes) + "</div>" +
        "</div>" +

        '<div class="card card--hover col-narrow rise" data-delay="4">' +
            '<h2 class="card__title">Age model — honest performance</h2>' +
            '<p class="card__lead">Mean absolute error in years (lower is better)</p>' +
            '<div class="mt" style="display:flex;flex-direction:column;gap:14px;font-size:13px">' +
                maeRow("Inside GSE58137 (leak-free CV)", "9.76", 58, "#0F5F5B") +
                maeRow("Leave-one-cohort-out (Lasso)", "12.63", 75, "#79B8AE") +
                maeRow("External: 880 new people", "16.78", 100, "#B4541A") +
            "</div>" +
            '<p class="note mt">Absolute age does not yet generalise to a new cohort. Top SHAP genes: CD248, LRRN3, VAMP5.</p>' +
        "</div>" +
    "</section>" +

    /* Top 5 table */
    '<section class="card mt rise" data-delay="4">' +
        '<div class="card__head"><h2 class="card__title">Top 5 prioritized gene–compound records</h2>' +
        '<span class="card__note">All pending review</span></div>' +
        '<div class="tablewrap mt"><table class="table">' +
        "<thead><tr><th style=\"width:8%\">#</th><th style=\"width:18%\">Gene</th><th style=\"width:32%\">Compound</th><th style=\"width:26%\">Evidence</th><th style=\"width:16%\" class=\"right\">Score</th></tr></thead>" +
        "<tbody>" + tableRows + "</tbody></table></div>" +
    "</section>";
}

/** Small structure + provenance line for the dashboard's top record. */
function topStructureHtml(record) {
    var svg = (typeof STRUCTURES !== "undefined" && STRUCTURES[record.compound]) || null;
    var chem = (typeof CHEMISTRY !== "undefined" && CHEMISTRY[record.compound]) || null;
    if (!svg) return "";
    return '<figure class="chem__fig chem__fig--inline mt">' + svg +
        "<figcaption>" + esc(compoundName(record.compound)) +
        (chem && chem.formula ? " · " + esc(chem.formula) : "") +
        (chem && chem.inTrain ? ' · <span style="color:#8A3618">in the DrugAge training set</span>' : "") +
        "</figcaption></figure>";
}

function maeRow(label, value, width, colour) {
    return "<div><div style=\"display:flex;justify-content:space-between\"><span>" + esc(label) +
        '</span><span class="mono">' + esc(value) + "</span></div>" +
        '<div class="meter" style="margin-top:6px"><span class="bar-fill" style="width:' + width + "%;background:" + colour + '"></span></div></div>';
}

/** Scatter of correlation against −log10(adjusted p), drawn from live data. */
function scatterSvg(genes) {
    var W = 760, H = 220, padL = 44, padB = 32, padT = 18, padR = 14;
    var points = genes
        .map(function (g) {
            var r = Number(g.spearman_correlation);
            var p = Number(g.adjusted_p_value);
            if (!isFinite(r) || !isFinite(p) || p <= 0) return null;
            return { symbol: g.symbol, r: r, s: -Math.log10(p) };
        })
        .filter(Boolean);

    if (!points.length) return "";

    var maxS = Math.max(3, Math.ceil(Math.max.apply(null, points.map(function (p) { return p.s; }))));
    var x = function (r) { return padL + ((r + 0.5) / 1.0) * (W - padL - padR); };
    var y = function (s) { return H - padB - (s / maxS) * (H - padB - padT); };
    var cut = y(-Math.log10(0.05));

    var dots = points.map(function (p, i) {
        var colour = p.r >= 0 ? "#1D5FA8" : "#B4541A";
        var big = p.s > -Math.log10(0.05);
        return '<circle class="scatter__dot" cx="' + x(p.r).toFixed(1) + '" cy="' + y(p.s).toFixed(1) +
            '" r="' + (big ? 5.5 : 3.6) + '" fill="' + colour + '" opacity="' + (big ? 0.95 : 0.5) +
            '" style="animation-delay:' + (0.2 + i * 0.008).toFixed(2) + 's"><title>' +
            esc(p.symbol) + " · ρ " + signed(p.r) + " · adj. p " + sci(Math.pow(10, -p.s)) + "</title></circle>";
    }).join("");

    return '<svg class="scatter" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Scatter plot: Spearman correlation against minus log10 adjusted p-value for the candidate genes. Two genes sit above the 0.05 significance line.">' +
        '<line x1="' + padL + '" y1="' + (H - padB) + '" x2="' + (W - padR) + '" y2="' + (H - padB) + '" stroke="#DCE0D9"/>' +
        '<line x1="' + padL + '" y1="' + padT + '" x2="' + padL + '" y2="' + (H - padB) + '" stroke="#DCE0D9"/>' +
        '<line x1="' + x(0) + '" y1="' + padT + '" x2="' + x(0) + '" y2="' + (H - padB) + '" stroke="#EEF0EC" stroke-dasharray="3 4"/>' +
        '<line x1="' + padL + '" y1="' + cut.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + cut.toFixed(1) + '" stroke="#B4541A" stroke-dasharray="4 4" opacity="0.55"/>' +
        '<text x="' + (W - padR) + '" y="' + (cut - 6).toFixed(1) + '" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="10" fill="#8A3618">adjusted p = 0.05</text>' +
        dots +
        '<text x="' + ((W + padL) / 2) + '" y="' + (H - 6) + '" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="11" fill="#5B6B68">Spearman correlation with age</text>' +
        '<text x="' + (padL - 8) + '" y="' + (padT + 8) + '" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="10" fill="#7A8986">' + maxS + "</text>" +
        '<text x="' + (padL - 8) + '" y="' + (H - padB) + '" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="10" fill="#7A8986">0</text>' +
        '<text x="' + (padL + 4) + '" y="' + (H - padB + 16) + '" font-family="IBM Plex Mono, monospace" font-size="10" fill="#7A8986">−0.5</text>' +
        '<text x="' + (W - padR) + '" y="' + (H - padB + 16) + '" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="10" fill="#7A8986">+0.5</text>' +
        "</svg>";
}

/* --- Gene ranking --------------------------------------------------------- */

function filteredGenes() {
    var term = state.search.trim().toLowerCase();
    var list = state.genes.filter(function (g) {
        var matchesSearch = !term || String(g.symbol || "").toLowerCase().indexOf(term) !== -1;
        var association = String(g.age_association || "").toLowerCase();
        var matchesDirection =
            state.direction === "all" ||
            (state.direction === "increasing" && association.indexOf("increas") !== -1) ||
            (state.direction === "decreasing" && association.indexOf("decreas") !== -1);
        return matchesSearch && matchesDirection;
    });

    if (state.sort === "highest") {
        list.sort(function (a, b) { return Number(b.spearman_correlation) - Number(a.spearman_correlation); });
    } else if (state.sort === "lowest") {
        list.sort(function (a, b) { return Number(a.spearman_correlation) - Number(b.spearman_correlation); });
    } else if (state.sort === "pvalue") {
        list.sort(function (a, b) { return Number(a.adjusted_p_value) - Number(b.adjusted_p_value); });
    } else {
        list.sort(function (a, b) { return Number(a.rank) - Number(b.rank); });
    }
    return list;
}

function geneRowsHtml(list) {
    if (!list.length) {
        return '<tr><td colspan="7" style="padding:28px;text-align:center;color:#5B6B68">' +
            "No matching genes in the candidate list. Check the spelling, or clear the search." +
            "</td></tr>";
    }
    return list.map(function (g) {
        var hasProtein = !!g.protein_accession;
        var up = String(g.age_association || "").toLowerCase().indexOf("increas") !== -1;
        return "<tr>" +
            '<td class="num muted">' + esc(g.rank) + "</td>" +
            '<td><button type="button" class="gene-btn" data-gene="' + esc(g.symbol) + '">' + esc(g.symbol) + "</button></td>" +
            '<td class="num">' + signed(g.spearman_correlation, 4) + "</td>" +
            '<td class="num">' + sci(g.adjusted_p_value) + "</td>" +
            '<td><span class="chip ' + (up ? "chip--up" : "chip--down") + '">' + esc(g.age_association) + "</span></td>" +
            "<td>" + esc(g.evidence_status) + "</td>" +
            '<td class="num ' + (hasProtein ? "" : "muted") + '">' + (hasProtein ? esc(g.protein_accession) : "not available") + "</td>" +
            "</tr>";
    }).join("");
}

function genesView() {
    var list = filteredGenes();

    return pageHead(
        "Candidate set",
        "Gene ranking",
        "All " + esc(state.genes.length) + " candidate genes, ordered by adjusted p-value. " +
        "Two are statistically significant after FDR correction; the other 98 are exploratory and need validation. " +
        "Click any gene for its protein mapping, compound records and final score."
    ) +

    '<section class="card">' +
        '<div class="toolbar">' +
            '<label class="field__box search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#5B6B68" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>' +
                '<span class="visually-hidden">Search genes</span>' +
                '<input type="search" id="gene-search" placeholder="Search gene, e.g. COL9A2" value="' + esc(state.search) + '" autocomplete="off">' +
            "</label>" +
            '<label class="field__box"><span class="visually-hidden">Filter by direction</span>' +
                '<select id="gene-direction">' +
                    '<option value="all"' + (state.direction === "all" ? " selected" : "") + ">All directions</option>" +
                    '<option value="increasing"' + (state.direction === "increasing" ? " selected" : "") + ">Increases with age</option>" +
                    '<option value="decreasing"' + (state.direction === "decreasing" ? " selected" : "") + ">Decreases with age</option>" +
                "</select></label>" +
            '<label class="field__box"><span class="visually-hidden">Sort</span>' +
                '<select id="gene-sort">' +
                    '<option value="default"' + (state.sort === "default" ? " selected" : "") + ">Default ranking</option>" +
                    '<option value="highest"' + (state.sort === "highest" ? " selected" : "") + ">Highest correlation</option>" +
                    '<option value="lowest"' + (state.sort === "lowest" ? " selected" : "") + ">Lowest correlation</option>" +
                    '<option value="pvalue"' + (state.sort === "pvalue" ? " selected" : "") + ">Strongest statistical evidence</option>" +
                "</select></label>" +
            '<button type="button" class="btn btn--sm" id="gene-clear">Clear</button>' +
            '<span class="toolbar__spacer card__note" id="gene-count">' + list.length + " of " + state.genes.length + " genes</span>" +
        "</div>" +

        '<div class="tablewrap"><table class="table" id="gene-table">' +
            "<thead><tr>" +
                '<th style="width:7%">Rank</th><th style="width:15%">Gene</th><th style="width:14%">Correlation</th>' +
                '<th style="width:16%">Adjusted p</th><th style="width:18%">Age association</th>' +
                '<th style="width:16%">Status</th><th style="width:14%">Protein</th>' +
            "</tr></thead>" +
            "<tbody id=\"gene-tbody\">" + geneRowsHtml(list) + "</tbody>" +
        "</table></div>" +
    "</section>";
}

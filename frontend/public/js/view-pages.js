/* ==========================================================================
   Human Aging AI — view-pages.js
   --------------------------------------------------------------------------
   Written sections: age prediction, protein features, related work,
   limitations, and the error screen.
   ========================================================================== */

"use strict";

/* --- Static content sections ---------------------------------------------- */

function agePredictionView() {
    return pageHead(
        "Model",
        "Age prediction from gene expression",
        "Explainable models were trained to predict a person's age from whole-blood gene expression, then tested " +
        "inside the data and on a completely different cohort. This is research prioritization only — not a clinical " +
        "age test, not proof of biological age."
    ) +
    '<section class="card rise">' +
        '<p class="note note--plain">How to read MAE: the average number of years the model\'s guess is wrong by — lower is better. ' +
        "R² = 0 means no better than guessing the average age; negative is worse. r shows whether older people are ranked older.</p>" +
        '<h2 class="card__title mt">Datasets</h2>' +
        '<div class="tablewrap mt"><table class="table">' +
            "<thead><tr><th>Cohort</th><th>People</th><th>Mean age</th><th>Age range</th><th>Platform</th></tr></thead><tbody>" +
            "<tr><td>GEO GSE58137</td><td class=\"num\">106</td><td class=\"num\">42.98</td><td class=\"num\">18.2 – 62.5</td><td>Whole blood, GPL10558</td></tr>" +
            "<tr><td>GEO GSE33828 (Rotterdam III)</td><td class=\"num\">880</td><td class=\"num\">59.80</td><td class=\"num\">46.5 – 89.4</td><td>Whole blood, GPL10558</td></tr>" +
            "<tr><td><strong>Combined (v3)</strong></td><td class=\"num\"><strong>986</strong></td><td>—</td><td>—</td><td><strong>12,265 common genes</strong></td></tr>" +
            "</tbody></table></div>" +
    "</section>" +

    '<section class="card mt rise" data-delay="1">' +
        '<h2 class="card__title">Headline results — read the validation type beside every number</h2>' +
        '<div class="tablewrap mt"><table class="table" style="min-width:720px">' +
            "<thead><tr><th style=\"width:30%\">Test</th><th style=\"width:18%\">Model</th><th>MAE</th><th>R²</th><th>r</th><th style=\"width:26%\">What it means</th></tr></thead><tbody>" +
            "<tr><td>Inside GSE58137 (v2, leak-free CV)</td><td>Elastic Net</td><td class=\"num\">9.76 ± 1.55</td><td class=\"num\">0.119</td><td class=\"num\">0.434</td><td>Better than guessing the average age (baseline 10.98).</td></tr>" +
            "<tr><td>External: train 106 → test 880</td><td>Elastic Net</td><td class=\"num\">16.78</td><td class=\"num\">−4.33</td><td class=\"num\">0.259</td><td><strong>Did not generalise.</strong> Worse than guessing the Rotterdam mean (6.21).</td></tr>" +
            "<tr><td>Leave-one-cohort-out: 106 → 880</td><td>Lasso</td><td class=\"num\">12.63</td><td class=\"num\">−2.50</td><td class=\"num\">0.242</td><td>Better than 16.78, still worse than the cohort mean.</td></tr>" +
            "<tr><td>Leave-one-cohort-out: 880 → 106</td><td>Elastic Net / Lasso</td><td class=\"num\">15.78 / 15.64</td><td class=\"num\">−1.36 / −1.32</td><td class=\"num\">0.482 / 0.490</td><td>Ranking transfers partly; absolute ages shift about +16 years.</td></tr>" +
            "<tr><td>Pooled CV (both cohorts in train and test)</td><td>SVR / Elastic Net</td><td class=\"num\">6.21 / 6.66</td><td class=\"num\">0.30 / 0.13</td><td class=\"num\">0.583 / 0.372</td><td><strong>Pooled is easier — this is NOT external performance.</strong></td></tr>" +
            "</tbody></table></div>" +
    "</section>" +

    '<section class="row mt">' +
        '<div class="card col-wide rise" data-delay="2">' +
            '<h2 class="card__title">Models compared in v3</h2>' +
            '<div class="tablewrap mt"><table class="table">' +
                "<thead><tr><th>Model</th><th>Pooled CV MAE</th><th>Pooled R² / r</th><th>LOCO MAE</th><th>LOCO r</th></tr></thead><tbody>" +
                "<tr><td>Elastic Net (all common genes)</td><td class=\"num\">6.66</td><td class=\"num\">0.13 / 0.372</td><td class=\"num\">14.83</td><td class=\"num\">0.262</td></tr>" +
                "<tr><td>Lasso (all common genes)</td><td class=\"num\">6.65</td><td class=\"num\">0.14 / 0.390</td><td class=\"num\">12.63</td><td class=\"num\">0.242</td></tr>" +
                "<tr><td>Random Forest (top-500)</td><td class=\"num\">6.58</td><td class=\"num\">0.15 / 0.402</td><td class=\"num\">16.61</td><td class=\"num\">0.263</td></tr>" +
                "<tr><td>XGBoost (top-500)</td><td class=\"num\">6.47</td><td class=\"num\">0.19 / 0.448</td><td class=\"num\">14.73</td><td class=\"num\">0.313</td></tr>" +
                "<tr><td>KNN (PCA-50)</td><td class=\"num\">6.66</td><td class=\"num\">0.20 / 0.475</td><td class=\"num\">14.67</td><td class=\"num\">−0.008</td></tr>" +
                "<tr><td>SVR (PCA-50)</td><td class=\"num\">6.21</td><td class=\"num\">0.30 / 0.583</td><td class=\"num\">12.67</td><td class=\"num\">0.151</td></tr>" +
                "<tr><td>Ensemble (Elastic Net + XGBoost)</td><td class=\"num\">6.46</td><td class=\"num\">0.18 / 0.438</td><td class=\"num\">14.76</td><td class=\"num\">0.320</td></tr>" +
                "<tr><td>Baseline (training mean age)</td><td class=\"num\">7.21</td><td class=\"num\">−0.01 / 0.000</td><td class=\"num\">16.82</td><td class=\"num\">0.000</td></tr>" +
                "</tbody></table></div>" +
        "</div>" +
        '<div class="card col-narrow rise" data-delay="3">' + shapChartHtml(20) + "</div>" +
    "</section>";
}

/** Horizontal SHAP bars for the genes that drive the v3 age model.
    Colour carries the direction; a dot marks a published-panel gene. */
function shapChartHtml(count) {
    if (typeof MODEL_IMPORTANCE === "undefined" || !MODEL_IMPORTANCE.length) return "";

    var list = MODEL_IMPORTANCE.slice(0, count);
    var top = list[0].shap || 1;
    var inPanel = MODEL_IMPORTANCE.filter(function (g) { return g.panel; }).length;

    var bars = list.map(function (g, i) {
        return '<div class="shap">' +
            '<span class="shap__gene mono">' + esc(g.gene) + (g.panel ? ' <span class="shap__panel" title="In a published age panel">●</span>' : "") + "</span>" +
            '<div class="shap__track"><div class="shap__bar bar-fill" style="width:' +
                pct(g.shap, top).toFixed(1) + "%;background:" + (g.dir === "up" ? "#1D5FA8" : "#B4541A") +
                ";animation-delay:" + (0.15 + i * 0.025).toFixed(2) + 's"></div></div>' +
            '<span class="shap__value mono">' + num(g.shap, 3) + "</span>" +
            '<span class="shap__folds mono">' + g.folds + "/10</span>" +
            "</div>";
    }).join("");

    return '<div class="card__head"><h2 class="card__title">Which genes drive the model</h2>' +
        '<div class="legend"><span><i style="background:#B4541A"></i>Decreases</span>' +
        '<span><i style="background:#1D5FA8"></i>Increases</span></div></div>' +
        '<p class="card__lead">Mean |SHAP| in the pooled harmonised Elastic Net: 986 people, ' +
        "147 non-zero coefficients out of 12,265 genes. The last column is how many of the 10 " +
        "cross-validation folds put the gene in their own top 20 — a gene that scores well in " +
        "all ten is a stable signal, not a one-fold accident.</p>" +
        '<div class="mt">' + bars + "</div>" +
        '<div class="shap__key mt"><span class="shap__panel">●</span> in a published age panel · ' +
        esc(inPanel) + " of the top " + MODEL_IMPORTANCE.length + "</div>" +
        '<p class="card__note" style="margin-top:10px">These are model-importance genes, not candidates. ' +
        "They are not added to the gene ranking, which is built from correlation in GSE58137 alone.</p>";
}

function proteinFeaturesView() {
    return pageHead(
        "Features",
        "Protein features — AAC / DPC / k-mer",
        "Each candidate protein sequence was turned into numbers, then asked a question: can composition alone predict " +
        "whether a gene rises or falls with age? Partly — better than guessing, far from perfect."
    ) +
    '<section class="grid grid--stats rise">' +
        '<div class="stat"><div class="stat__label">Verified sequences</div><div class="stat__value">89<span style="font-size:20px;color:#7A8986">/100</span></div></div>' +
        '<div class="stat"><div class="stat__label">Features per protein</div><div class="stat__value">555</div><div class="stat__foot">AAC 20 + DPC 400 + k-mer 125 + phys 10</div></div>' +
        '<div class="stat"><div class="stat__label">Best classifier ROC-AUC</div><div class="stat__value">~0.70</div><div class="stat__foot">vs 0.50 guessing</div></div>' +
        '<div class="stat"><div class="stat__label">Missing, left blank</div><div class="stat__value">11</div><div class="stat__foot">never invented</div></div>' +
    "</section>" +

    '<section class="card mt rise" data-delay="1 prose">' +
        '<div class="prose">' +
        '<h2 class="card__title">What AAC, DPC and k-mer mean</h2>' +
        "<p><strong>AAC — Amino Acid Composition (20 numbers):</strong> the frequency of each amino acid. " +
        "COL9A2 (UniProt Q14055, 689 amino acids) is 29.5% glycine and 20.0% proline — typical for a collagen.</p>" +
        "<p><strong>DPC — Dipeptide Composition (400 numbers):</strong> the frequency of each adjacent pair, keeping a " +
        "little local order. COL9A2's top dipeptides are PG 11.6%, GP 8.1%, PP 3.5%.</p>" +
        "<p><strong>k-mer (125 numbers):</strong> reduced-alphabet 3-mers, grouping amino acids by chemistry so short " +
        "motifs survive substitutions.</p>" +
        '<p class="note">PSSM was not computed or faked. It needs an evolutionary profile from searching a large sequence ' +
        "database, so it stays future work for a few top proteins.</p>" +
        "</div>" +
    "</section>" +

    '<section class="card mt rise" data-delay="2">' +
        '<h2 class="card__title">Classifier: predicting age direction from sequence</h2>' +
        '<p class="card__lead">Repeated stratified 5-fold cross-validation × 10, scaling inside each training fold. ' +
        "Majority baseline: accuracy 0.528, ROC-AUC 0.50.</p>" +
        '<div class="tablewrap mt"><table class="table">' +
            "<thead><tr><th>Feature set</th><th>Model</th><th>Accuracy</th><th>Balanced acc.</th><th>ROC-AUC</th><th>F1</th></tr></thead><tbody>" +
            "<tr><td>AAC+phys (30)</td><td>Logistic Regression</td><td class=\"num\">0.598</td><td class=\"num\">0.597</td><td class=\"num\">0.613</td><td class=\"num\">0.622</td></tr>" +
            "<tr><td>AAC+phys (30)</td><td>Random Forest</td><td class=\"num\"><strong>0.640</strong></td><td class=\"num\"><strong>0.638</strong></td><td class=\"num\">0.695</td><td class=\"num\">0.667</td></tr>" +
            "<tr><td>AAC+phys (30)</td><td>SVM RBF</td><td class=\"num\">0.616</td><td class=\"num\">0.610</td><td class=\"num\">0.687</td><td class=\"num\">0.665</td></tr>" +
            "<tr><td>AAC+phys (30)</td><td>KNN k=5</td><td class=\"num\">0.604</td><td class=\"num\">0.601</td><td class=\"num\">0.650</td><td class=\"num\">0.637</td></tr>" +
            "<tr><td>Full (555)</td><td>Logistic Regression</td><td class=\"num\">0.615</td><td class=\"num\">0.613</td><td class=\"num\">0.654</td><td class=\"num\">0.635</td></tr>" +
            "<tr><td>Full (555)</td><td>Random Forest</td><td class=\"num\">0.624</td><td class=\"num\">0.618</td><td class=\"num\">0.690</td><td class=\"num\">0.663</td></tr>" +
            "<tr><td>Full (555)</td><td>SVM RBF</td><td class=\"num\">0.634</td><td class=\"num\">0.625</td><td class=\"num\"><strong>0.698</strong></td><td class=\"num\">0.687</td></tr>" +
            "<tr><td>Full (555)</td><td>KNN k=5</td><td class=\"num\">0.612</td><td class=\"num\">0.597</td><td class=\"num\">0.674</td><td class=\"num\">0.704</td></tr>" +
            "</tbody></table></div>" +
        '<p class="note mt"><strong>Honest reading:</strong> composition carries a modest real signal (best ROC-AUC about 0.70, ' +
        "accuracy 0.62–0.64 against a 0.528 baseline). Adding DPC and k-mer did not clearly beat simple AAC at n=89. " +
        "Excluding the 9 synonym-mapped proteins, ROC-AUC drops to about 0.60–0.63 — quote both numbers, not only the higher one.</p>" +
    "</section>" +

    '<section class="card mt rise" data-delay="3">' +
        '<h2 class="card__title">Asparagine finding (exploratory)</h2>' +
        '<p class="card__lead mt">Only 3 of 420 AAC and DPC features survived FDR correction. All three are asparagine-related ' +
        "and higher in genes that decrease with age. With n=89 this is a lead to follow up, not a result to build on.</p>" +
    "</section>";
}

function prioritizationView() {
    var records = ALL_RECORDS.filter(function (r) {
        if (state.recordFilter === "all") return true;
        if (state.recordFilter === "direct") return r.evidence.toLowerCase().indexOf("direct") === 0;
        if (state.recordFilter === "lifespan") return r.lifespanScore >= 10;
        if (state.recordFilter === "verified") return r.proofLevel === "verified_from_source";
        return true;
    });

    var rows = records.map(function (r) {
        return "<tr>" +
            '<td class="num muted">' + r.rank + "</td>" +
            '<td><button type="button" class="gene-btn" data-gene="' + esc(r.gene) + '">' + esc(r.gene) + "</button></td>" +
            "<td><strong>" + esc(compoundName(r.compound)) + "</strong></td>" +
            "<td>" + evidenceChip(r.evidence) + "</td>" +
            "<td>" + (r.proofLevel === "verified_from_source"
                ? '<span class="chip chip--approved">Verified</span>'
                : '<span class="chip chip--unverified">Unverified</span>') + "</td>" +
            '<td class="num">' + (r.aiChemicalScore === null ? '<span class="muted">none</span>' : num(r.aiChemicalScore, 3)) + "</td>" +
            '<td class="right"><div style="display:flex;align-items:center;gap:10px;justify-content:flex-end">' +
                '<div class="meter" style="width:70px"><span class="bar-fill" style="width:' + num(r.total, 0) + '%"></span></div>' +
                '<span class="num" style="font-weight:500">' + num(r.total, 1) + "</span></div></td>" +
            "<td>" + link(r.proofUrl, "Source") + "</td>" +
            "</tr>";
    }).join("");

    return pageHead(
        "Compounds",
        "Final prioritization",
        "One transparent score out of 100: gene importance 20 + evidence strength 35 + lifespan evidence 20 + " +
        "AI chemical 10 + proof completeness 10 + protein features 5. Direct binding (35) beats a computational " +
        "prediction (10) by more than the whole AI component, so chemistry alone cannot outrank measured proof.",
        '<button type="button" class="btn" data-view="explorer">Try your own weights</button>'
    ) +
    '<section class="card">' +
        '<div class="toolbar">' +
            ["all:All 85 records", "direct:Direct binding only", "lifespan:With lifespan evidence", "verified:Verified source"]
                .map(function (pair) {
                    var parts = pair.split(":");
                    var on = state.recordFilter === parts[0];
                    return '<button type="button" class="btn btn--sm" data-record-filter="' + parts[0] + '"' +
                        (on ? ' style="border-color:#0F5F5B;background:#E4EFEC;color:#0A3F3C;font-weight:600"' : "") +
                        ">" + esc(parts[1]) + "</button>";
                }).join("") +
            '<span class="toolbar__spacer card__note">' + records.length + " shown · all pending review</span>" +
        "</div>" +
        '<div class="tablewrap"><table class="table" style="min-width:880px">' +
            "<thead><tr><th style=\"width:6%\">#</th><th style=\"width:11%\">Gene</th><th style=\"width:23%\">Compound</th>" +
            "<th style=\"width:18%\">Evidence</th><th style=\"width:11%\">Proof</th><th style=\"width:9%\">AI</th>" +
            "<th style=\"width:15%\" class=\"right\">Score / 100</th><th style=\"width:7%\">Link</th></tr></thead>" +
            "<tbody>" + rows + "</tbody></table></div>" +
        '<p class="note mt">Every record on this page is pending / under review. A score measures recorded evidence and model ' +
        "signals — never clinical effectiveness, safety, dose or selectivity, none of which are scored at all.</p>" +
    "</section>";
}

function relatedWorkView() {
    var papers = [
        ["Horvath (2013)", "DNA methylation age of human tissues and cell types", "10.1186/gb-2013-14-10-r115", "The original multi-tissue clock; set the accuracy bar the field still quotes."],
        ["Hannum et al. (2013)", "Genome-wide methylation profiles reveal quantitative views of human aging rates", "10.1016/j.molcel.2012.10.016", "Blood-specific clock; showed a small marker panel can carry most of the signal."],
        ["Peters et al. (2015)", "The transcriptional landscape of age in human peripheral blood", "10.1038/ncomms9570", "The large blood transcriptome study; adjusted for sex, cell counts and batch — we did not."],
        ["Fleischer et al. (2018)", "Predicting age from the transcriptome of human dermal fibroblasts", "10.1186/s13059-018-1599-6", "Expression-based age prediction done carefully, with an ensemble."],
        ["Holzscheck et al. (2021)", "Multi-omics network analysis reveals distinct stages in the human aging progression", "10.1038/s41514-021-00068-5", "Aging is staged, not linear — a caution against one global clock."],
        ["Dørum et al. (2024)", "Age prediction from blood using transcriptomics", "10.1016/j.fsigen.2023.102976", "Where our leak-free design comes from: select markers inside the fold, never before."],
        ["Duran & Tsurumi (2025)", "Machine learning approaches in aging research", "10.1007/s10522-025-10216-z", "Recent review of what works and what overfits at small n."],
        ["Urban et al. (2023)", "Transcriptomic clocks and their generalisability", "10.18632/aging.204788", "Clocks that shine inside one study often fail on the next cohort."]
    ];

    return pageHead(
        "Context",
        "Related work",
        "Eight published papers shaped this project. The shared lesson: age clocks often work inside their own study and " +
        "then fail on new people, so honest external testing matters more than a flattering internal score."
    ) +
    '<section class="card rise"><div class="tablewrap"><table class="table" style="min-width:700px">' +
        "<thead><tr><th style=\"width:18%\">Paper</th><th style=\"width:32%\">Title</th><th style=\"width:20%\">DOI</th><th style=\"width:30%\">What it teaches us</th></tr></thead><tbody>" +
        papers.map(function (p) {
            return "<tr><td><strong>" + esc(p[0]) + "</strong></td><td>" + esc(p[1]) + "</td>" +
                '<td class="num">' + link("https://doi.org/" + encodeURIComponent(p[2]), p[2]) + "</td>" +
                "<td>" + esc(p[3]) + "</td></tr>";
        }).join("") +
        "</tbody></table></div></section>";
}

function limitationsView() {
    return pageHead(
        "Honesty",
        "Limitations — what this does not prove",
        "The list below is not a disclaimer at the bottom of a page. It is the part of the project a reviewer should read first."
    ) +
    '<section class="card rise"><div class="prose"><ul>' +
        "<li><strong>Small, unbalanced data.</strong> Two cohorts (106 and 880 people) with different age ranges (18–62 against 46–89) and ancestries. Training on 106 extrapolates to ages the model never saw.</li>" +
        "<li><strong>Absolute age does not generalise yet.</strong> The best leave-one-cohort-out MAE, 12.63 years, is still worse than simply guessing the other cohort's average age. More cohorts and a separate calibration cohort are needed.</li>" +
        "<li><strong>Pooled results are easier.</strong> Pooled cross-validation (SVR 6.21, Elastic Net 6.66) mixes both cohorts in training and must never be quoted as external performance.</li>" +
        "<li><strong>No covariate adjustment.</strong> Sex, blood-cell composition, smoking and batch were not adjusted for, unlike Peters et al. (2015), so part of the signal may be cell-mix differences.</li>" +
        "<li><strong>Modest AI signals.</strong> Protein AAC/DPC reaches about 0.70 ROC-AUC (0.60–0.63 excluding synonym-mapped proteins); compound QSAR reaches 0.624 random-split and 0.561 scaffold-split, against 0.50 guessing.</li>" +
        "<li><strong>Missing data stays missing.</strong> 11 of 100 proteins have no verified sequence and 28 of 85 compounds have no verified SMILES. Those fields are blank, not filled with a guess.</li>" +
        "<li><strong>The final score is a ranking aid.</strong> Weights are transparent but chosen by us; changing them changes ranks. Safety, toxicity, dose and selectivity are not scored at all.</li>" +
        "<li><strong>Compounds are pending.</strong> Every compound record is research prioritization with a source attached — not an approved treatment, not clinical proof, and not evidence that aging can be reversed.</li>" +
    "</ul></div></section>" +

    '<section class="card mt rise" data-delay="1">' +
        '<h2 class="card__title">Future work</h2>' +
        '<div class="grid grid--steps mt">' +
            '<div class="step"><div class="step__n">01</div><div class="step__title">PSSM profiles</div><div class="step__body">Evolutionary profiles for the top proteins, computed properly rather than approximated.</div></div>' +
            '<div class="step"><div class="step__n">02</div><div class="step__title">More cohorts</div><div class="step__body">Covariate adjustment and an independent calibration cohort before any age claim.</div></div>' +
            '<div class="step"><div class="step__n">03</div><div class="step__title">Manual review</div><div class="step__body">Work through the 91 pending records, the renamed protein mappings and the unnamed ChEMBL rows.</div></div>' +
            '<div class="step"><div class="step__n">04</div><div class="step__title">Safety filtering</div><div class="step__body">Toxicity and selectivity screening before any laboratory follow-up is suggested.</div></div>' +
        "</div>" +
    "</section>";
}

function errorView(message) {
    /* A 404 on /api almost always means the page is being served by something
       with no proxy — VS Code Live Server, python -m http.server, or opening
       index.html straight off the disk. Say so, instead of blaming uvicorn. */
    var port = window.location.port;
    var noProxy = /status 404/.test(message) || window.location.protocol === "file:";
    var onLiveServer = port === "5500" || port === "5501" || port === "8080" || port === "3000";

    var diagnosis;
    if (noProxy || onLiveServer) {
        diagnosis =
            '<p class="card__lead mt">This page is being served from <span class="mono">' +
            esc(window.location.origin === "null" ? "a local file" : window.location.origin) +
            "</span>, which has no <span class=\"mono\">/api</span> proxy, so the request never reached a backend. " +
            (onLiveServer ? "Port " + esc(port) + " is Live Server — it serves files only." : "") +
            "</p>" +
            '<p class="card__lead mt">Start the front end with its own server instead:</p>' +
            '<pre class="codeblock mt">cd Human_Aging_AI\\frontend\nnode server.js</pre>' +
            '<p class="card__lead mt">Then open <span class="mono">http://localhost:5000</span>. To use the deployed ' +
            "backend rather than a local one, set <span class=\"mono\">API_URL</span> before starting it.</p>";
    } else {
        diagnosis =
            '<p class="card__lead mt">The proxy is in place but the backend behind it did not answer. ' +
            "Check that uvicorn is running:</p>" +
            '<pre class="codeblock mt">cd Human_Aging_AI\\backend\npy -m uvicorn backend.main:app --host 127.0.0.1 --port 8000</pre>' +
            '<p class="card__lead mt">If uvicorn reports <span class="mono">Database not found</span>, copy ' +
            "<span class=\"mono\">backend/database/aging_platform.db</span> into place first.</p>";
    }

    return pageHead("Problem", "Unable to load research data") +
        '<section class="card">' +
        '<p class="note note--alert">' + esc(message) + "</p>" +
        diagnosis +
        '<button type="button" class="btn btn--primary mt" id="retry">Try again</button>' +
        "</section>";
}

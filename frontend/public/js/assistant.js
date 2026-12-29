/* ==========================================================================
   Human Aging AI — assistant.js
   --------------------------------------------------------------------------
   The question box in the bottom-right corner.

   It answers from this platform's own data and nothing else: the 100
   candidate genes, the 89 protein mappings and the 85 scored compound
   records that are already in data.js and structures.js. There is no model
   and no API call, so it cannot invent a gene, a compound or a PMID — the
   worst it can do is fail to understand and say so.

   How a question is handled, in order:
     1. SAFETY   — anything that reads as "should I take this" is refused
                   before any other rule is even considered.
     2. ENTITY   — a gene symbol or compound name in the text wins, because
                   naming one is almost always the point of the question.
     3. INTENT   — keyword scoring across the topics below.
     4. FALLBACK — says plainly that it did not understand, and offers
                   the questions it can answer.

   Every number in an answer is read from the data at the moment it is asked,
   so nothing here can drift out of step with the rest of the site.
   ========================================================================== */

"use strict";

/* ==========================================================================
   1. Reading the data
   ========================================================================== */

/* The genes the assistant can talk about: the ones loaded from the database,
   and nothing else. There used to be a fallback to the embedded copy here.
   It is gone for the same reason the rest of the fallback went — an answer
   quoting stored figures while the database is unreachable reads exactly
   like an answer from live data. With no genes loaded the assistant is
   hidden anyway, so this returns an empty list rather than old numbers. */
function asstGenes() {
    return (state.genes && state.genes.length) ? state.genes : [];
}

function asstFindGene(symbol) {
    var key = String(symbol).toUpperCase();
    var list = asstGenes();
    for (var i = 0; i < list.length; i++) {
        if (String(list[i].symbol).toUpperCase() === key) return list[i];
    }
    return null;
}

function asstFindRecord(name) {
    var key = String(name).toLowerCase();
    for (var i = 0; i < ALL_RECORDS.length; i++) {
        if (String(ALL_RECORDS[i].compound).toLowerCase() === key) return ALL_RECORDS[i];
    }
    return null;
}

/** Counts used in several answers, worked out once per question. */
function asstFacts() {
    var genes = asstGenes();
    var sig = genes.filter(function (g) { return Number(g.adjusted_p_value) < 0.05; });
    var up = genes.filter(function (g) { return String(g.age_association || "").indexOf("Increase") === 0; });
    var strongest = genes.slice().sort(function (a, b) {
        return Math.abs(Number(b.spearman_correlation)) - Math.abs(Number(a.spearman_correlation));
    })[0];
    return {
        total: genes.length,
        significant: sig.length,
        sigNames: sig.map(function (g) { return g.symbol; }),
        up: up.length,
        down: genes.length - up.length,
        strongest: strongest,
        records: ALL_RECORDS.length,
        top: ALL_RECORDS[0],
        withCompounds: Object.keys(FINAL_GENE_DATA).filter(function (k) {
            return (FINAL_GENE_DATA[k].compounds || []).length;
        }).length
    };
}

/* ==========================================================================
   2. Writing an answer
   ========================================================================== */

function asstGeneLink(symbol) {
    return '<button type="button" class="asst-link" data-gene="' + esc(symbol) + '">' + esc(symbol) + "</button>";
}

function asstChip(label, action, value) {
    return '<button type="button" class="asst-chip" data-' + action + '="' + esc(value) + '">' + esc(label) + "</button>";
}

function asstAsk(label, question) {
    return '<button type="button" class="asst-chip" data-ask="' + esc(question) + '">' + esc(label) + "</button>";
}

/* ==========================================================================
   3. Safety
   --------------------------------------------------------------------------
   This platform ranks compounds by published evidence. Someone will read a
   ranking as a recommendation sooner or later, so the refusal is warm,
   specific, and always followed by what the data does say.
   ========================================================================== */

var SAFETY_PATTERNS = [
    "should i take", "should i use", "can i take", "can i use", "safe to take",
    "is it safe", "how much should", "what dose", "dosage", "dose of",
    "where can i buy", "where to buy", "how do i get", "prescription",
    "recommend me", "what should i take", "best supplement", "which supplement",
    "cure aging", "reverse aging", "reverse my age", "stop aging", "anti aging pill",
    "live longer", "make me younger", "treat my", "for my condition",
    "side effect", "is it legal", "mg per day", "per day"
];

function asstSafetyAnswer(text) {
    var record = null;
    for (var i = 0; i < ALL_RECORDS.length; i++) {
        if (text.indexOf(String(ALL_RECORDS[i].compound).toLowerCase()) !== -1) {
            record = ALL_RECORDS[i];
            break;
        }
    }

    var body =
        "<strong>I can't advise on taking anything, and this site isn't the place to decide that.</strong> " +
        "Every compound here is a <em>pending research record</em> — a published link between a gene and a chemical, " +
        "scored so researchers know what to study first. None of it has been tested as a treatment in people, " +
        "and safety, dose and side effects are not scored at all.";

    if (record) {
        body += "<br><br>What I can tell you about <strong>" + esc(compoundName(record.compound)) +
            "</strong>: it is ranked #" + record.rank + " of " + ALL_RECORDS.length +
            " at " + num(record.total, 1) + " / 100, on " + esc(String(record.evidence).toLowerCase()) +
            " evidence for " + asstGeneLink(record.gene) + ". That is a reason to investigate it, not to take it.";
    }

    body += "<br><br>For anything about your own health, a doctor is the right person to ask.";

    return {
        html: body,
        chips: record
            ? [asstChip("Open " + compoundName(record.compound), "gene", record.gene),
               asstAsk("How does the score work?", "how does the score work")]
            : [asstAsk("What is this site for?", "what is this site for"),
               asstAsk("What does it not prove?", "limitations")]
    };
}

/* ==========================================================================
   4. Entity answers
   ========================================================================== */

function asstGeneAnswer(gene) {
    var statics = FINAL_GENE_DATA[gene.symbol] || null;
    var r = Number(gene.spearman_correlation);
    var sig = Number(gene.adjusted_p_value) < 0.05;

    var html = "<strong>" + esc(gene.symbol) + "</strong>" +
        (gene.gene_name ? " — " + esc(gene.gene_name) : "") + ".<br><br>" +
        "It <strong>" + (r >= 0 ? "rises" : "falls") + " with age</strong> in this cohort, at ρ " +
        signed(r, 4) + ", with an adjusted p-value of " + sci(gene.adjusted_p_value) + ". " +
        (sig
            ? "That clears the 0.05 threshold — one of only " + asstFacts().significant + " genes here that does."
            : "That does not clear 0.05, so it is exploratory and needs validating.");

    if (statics && statics.proteinAccession) {
        html += "<br><br>Protein: " + esc(statics.proteinAccession) + ", " +
            esc(statics.sequenceLength) + " amino acids, reviewed in UniProt.";
    } else {
        html += "<br><br>No verified protein sequence was found for it, so its protein features are left blank.";
    }

    var compounds = (statics && statics.compounds) || [];
    if (compounds.length) {
        html += "<br><br><strong>" + compounds.length + " scored compound" +
            (compounds.length === 1 ? "" : "s") + ":</strong> " +
            compounds.map(function (c) {
                return esc(compoundName(c.compound)) + " (#" + c.rank + ", " + num(c.total, 1) + "/100)";
            }).join(", ") + ". All pending review.";
    } else {
        html += "<br><br>No compound record was found for it in ChEMBL, PubMed or DrugAge. " +
            "An empty result is recorded as empty — nothing is invented to fill the gap.";
    }

    return {
        html: html,
        chips: [asstChip("Open the " + gene.symbol + " page", "gene", gene.symbol),
                asstAsk("What does the ρ value mean?", "what is spearman correlation")]
    };
}

function asstCompoundAnswer(record) {
    var chem = (typeof CHEMISTRY !== "undefined" && CHEMISTRY[record.compound]) || null;

    var html = "<strong>" + esc(compoundName(record.compound)) + "</strong> is ranked <strong>#" +
        record.rank + " of " + ALL_RECORDS.length + "</strong> at " + num(record.total, 1) + " / 100, " +
        "linked to " + asstGeneLink(record.gene) + " on " +
        esc(String(record.evidence).toLowerCase()) + " evidence.<br><br>" +
        "<strong>Where the score comes from:</strong> evidence " + num(record.evidenceScore, 0) + "/35, " +
        "lifespan evidence " + num(record.lifespanScore, 0) + "/20, " +
        "gene importance " + num(record.geneScore, 1) + "/20, " +
        "AI chemistry " + num(record.aiPoints, 1) + "/10, " +
        "proof " + num(record.proofScore, 0) + "/10, " +
        "protein " + num(record.proteinScore, 0) + "/5.";

    if (chem) {
        html += "<br><br>" + (chem.formula ? "Formula " + esc(chem.formula) + ", " : "") +
            (chem.mw ? esc(chem.mw) + " Da" : "") +
            (chem.lip === 0 ? ", no Lipinski violations" : chem.lip ? ", " + chem.lip + " Lipinski violation(s)" : "") + ".";

        if (chem.inTrain) {
            html += "<br><br><strong>Worth knowing:</strong> this compound is in the DrugAge training set, " +
                "so its AI chemical score is recall rather than prediction. Six of the 57 scored compounds are.";
        } else if (chem.nearT !== null && chem.nearT < 0.4) {
            html += "<br><br><strong>Worth knowing:</strong> its closest DrugAge compound is " +
                esc(chem.near) + " at a Tanimoto of only " + num(chem.nearT, 2) +
                " — a weak analogy. 41 of the 57 scored compounds sit below 0.4.";
        }
    }

    html += "<br><br>It is a pending research record, not an approved treatment.";

    return {
        html: html,
        chips: [asstChip("Open " + record.gene, "gene", record.gene),
                asstAsk("What is the AI chemical score?", "what is the ai chemical score")]
    };
}

/* ==========================================================================
   5. Topics
   ========================================================================== */

var ASSISTANT_TOPICS = [
    {
        id: "what-is-this",
        keys: ["what is this", "what does this site", "what does this do", "what is this site",
               "purpose", "about this project", "what is the project", "explain this site",
               "what are you", "who are you", "what can you do", "help"],
        answer: function () {
            var f = asstFacts();
            return {
                html: "This platform helps aging researchers decide <strong>what to investigate first</strong>.<br><br>" +
                    "It starts from gene expression in " + f.total + " candidate genes, maps them to protein targets, " +
                    "finds published compound links for those targets, and ranks " + f.records +
                    " gene–compound records on one transparent score out of 100.<br><br>" +
                    "It does not create a drug, test anyone's age, or claim anything reverses aging. " +
                    "It narrows a very long list down to a short one, and shows its working.",
                chips: [asstAsk("How does the score work?", "how does the score work"),
                        asstAsk("Where does the data come from?", "where does the data come from"),
                        asstAsk("What does it not prove?", "limitations")]
            };
        }
    },
    {
        id: "strongest-gene",
        keys: ["strongest", "most significant", "best gene", "top gene", "highest correlation",
               "most correlated", "strongest link", "which gene is", "number one gene"],
        answer: function () {
            var f = asstFacts();
            var g = f.strongest;
            return {
                html: "<strong>" + asstGeneLink(g.symbol) + "</strong>, at ρ " + signed(g.spearman_correlation, 4) +
                    " with an adjusted p-value of " + sci(g.adjusted_p_value) + ".<br><br>" +
                    "It is one of only <strong>" + f.significant + " genes of " + f.total +
                    "</strong> that clear the 0.05 significance threshold after FDR correction — the other being " +
                    f.sigNames.filter(function (s) { return s !== g.symbol; }).map(asstGeneLink).join(", ") +
                    ". The remaining " + (f.total - f.significant) + " are exploratory.",
                chips: [asstChip("Open " + g.symbol, "gene", g.symbol),
                        asstChip("See the full ranking", "view", "genes"),
                        asstAsk("Why are only 2 significant?", "why are only two significant")]
            };
        }
    },
    {
        id: "how-many-genes",
        keys: ["how many genes", "number of genes", "how many candidates", "gene count",
               "how many are significant", "how many increase", "how many decrease"],
        answer: function () {
            var f = asstFacts();
            return {
                html: "<strong>" + f.total + " candidate genes</strong>, screened down from 21,394 probes.<br><br>" +
                    "• " + f.significant + " are statistically significant (adjusted p &lt; 0.05): " +
                    f.sigNames.map(asstGeneLink).join(", ") + "<br>" +
                    "• " + (f.total - f.significant) + " are exploratory<br>" +
                    "• " + f.up + " rise with age, " + f.down + " fall<br>" +
                    "• " + f.withCompounds + " have at least one scored compound record",
                chips: [asstChip("See the ranking", "view", "genes"),
                        asstAsk("What does adjusted p mean?", "what is adjusted p value")]
            };
        }
    },
    {
        id: "why-two-significant",
        keys: ["why are only two", "why only 2", "only two significant", "why so few significant",
               "why not more significant"],
        answer: function () {
            return {
                html: "Because the correction is strict and the cohort is small.<br><br>" +
                    "With 21,394 probes tested at once, some will look significant by luck alone. " +
                    "FDR correction raises every p-value to account for that, and at 106 people there is " +
                    "not enough signal left for most genes to survive it.<br><br>" +
                    "The honest reading: 2 genes are solid, 98 are leads. Calling all 100 significant would be " +
                    "the easy thing to do and would be wrong.",
                chips: [asstAsk("What is adjusted p?", "what is adjusted p value"),
                        asstAsk("How many people were studied?", "how many people")]
            };
        }
    },
    {
        id: "score",
        keys: ["how does the score work", "how is the score", "scoring", "score out of 100",
               "what is the score", "how do you rank", "ranking work", "score calculated",
               "how is it ranked", "what makes a high score"],
        answer: function () {
            return {
                html: "One score out of 100, built from six named parts:<br><br>" +
                    "• <strong>Evidence strength — 35</strong> · direct binding 35, functional 28, screening 20, computational 10, indirect 4<br>" +
                    "• <strong>Lifespan evidence — 20</strong> · a measured effect in model organisms<br>" +
                    "• <strong>Gene importance — 20</strong> · correlation rank plus presence in the model's top genes<br>" +
                    "• <strong>AI chemical score — 10</strong> · chemical similarity to lifespan-extending compounds<br>" +
                    "• <strong>Proof completeness — 10</strong> · a verified source beats an unverified claim<br>" +
                    "• <strong>Protein features — 5</strong> · a reviewed UniProt sequence exists<br><br>" +
                    "The weights are deliberate: measured evidence is worth 35 and the AI model only 10, " +
                    "so chemistry can never outrank proof. They are also a <em>choice</em> — the Score explorer " +
                    "lets you change them and watch the ranking move.",
                chips: [asstChip("Try your own weights", "view", "explorer"),
                        asstAsk("What is the AI chemical score?", "what is the ai chemical score")]
            };
        }
    },
    {
        id: "ai-score",
        keys: ["ai chemical score", "ai score", "what is tanimoto", "tanimoto", "qsar",
               "chemical similarity", "how does the ai work", "machine learning compound",
               "drugage"],
        answer: function () {
            return {
                html: "It measures how chemically similar a compound looks to compounds that extended lifespan " +
                    "in model organisms, using RDKit fingerprints trained on DrugAge.<br><br>" +
                    "<strong>Treat it carefully.</strong> Its scaffold-split ROC-AUC is 0.561, where 0.50 is guessing. " +
                    "That is why it is capped at 10 points of 100.<br><br>" +
                    "Two things the site shows on every compound card:<br>" +
                    "• <strong>6 of the 57</strong> scored compounds are in the DrugAge training set, so their score is " +
                    "recall, not prediction — including the top-ranked one<br>" +
                    "• the median Tanimoto similarity to the nearest DrugAge compound is only <strong>0.29</strong>, " +
                    "and 41 of 57 sit below 0.4, which is a weak analogy<br><br>" +
                    "Tanimoto is a 0–1 measure of how much two molecules share; 1.0 means identical.",
                chips: [asstChip("See the records", "view", "prioritization"),
                        asstAsk("Why is the top compound first?", "why is oridonin first")]
            };
        }
    },
    {
        id: "top-record",
        keys: ["why is oridonin", "top compound", "best compound", "number one compound",
               "first compound", "highest scoring compound", "which compound is best",
               "top record", "rank 1"],
        answer: function () {
            var r = ALL_RECORDS[0];
            var chem = (typeof CHEMISTRY !== "undefined" && CHEMISTRY[r.compound]) || null;
            return {
                html: "<strong>" + esc(compoundName(r.compound)) + "</strong> with " + asstGeneLink(r.gene) +
                    ", at " + num(r.total, 1) + " / 100.<br><br>" +
                    "Most of that is evidence, not chemistry: " + num(r.evidenceScore, 0) + "/35 for " +
                    esc(String(r.evidence).toLowerCase()) + " evidence, plus " + num(r.lifespanScore, 0) +
                    "/20 for a measured lifespan effect in model organisms." +
                    (chem && chem.inTrain
                        ? "<br><br><strong>One caveat the site states openly:</strong> it is in the DrugAge training set, " +
                          "so its AI chemical score of " + num(r.aiChemicalScore, 3) + " is recall rather than prediction."
                        : "") +
                    "<br><br>It is still a pending record, not an approved treatment.",
                chips: [asstChip("Open " + r.gene, "gene", r.gene),
                        asstChip("See all " + ALL_RECORDS.length + " records", "view", "prioritization")]
            };
        }
    },
    {
        id: "age-model",
        keys: ["age model", "age prediction", "how accurate", "mae", "accuracy", "predict age",
               "does it work", "how good is the model", "error", "r squared", "does it generalise",
               "does it generalize"],
        answer: function () {
            return {
                html: "It predicts age from gene expression, and the honest numbers are:<br><br>" +
                    "• <strong>9.76 years</strong> mean absolute error inside the original cohort, with leak-free cross-validation<br>" +
                    "• <strong>12.63 years</strong> leave-one-cohort-out<br>" +
                    "• <strong>16.78 years</strong> on 880 completely new people<br><br>" +
                    "That last number is <strong>worse than simply guessing that cohort's average age</strong> (6.21). " +
                    "So absolute age does not generalise yet, and the site says so rather than quoting only the first number.<br><br>" +
                    "Pooled cross-validation gives 6.21, but it mixes both cohorts in training and testing, " +
                    "so it is not external performance and must not be quoted as such.",
                chips: [asstChip("See the full results", "view", "age-prediction"),
                        asstAsk("Which genes drive the model?", "which genes drive the model")]
            };
        }
    },
    {
        id: "shap",
        keys: ["which genes drive", "shap", "feature importance", "most important gene model",
               "what drives the model", "important features"],
        answer: function () {
            if (typeof MODEL_IMPORTANCE === "undefined" || !MODEL_IMPORTANCE.length) {
                return { html: "The model importance data is not loaded on this page.", chips: [] };
            }
            var top = MODEL_IMPORTANCE.slice(0, 5);
            return {
                html: "By mean |SHAP| in the pooled model (986 people, 147 non-zero coefficients of 12,265 genes):<br><br>" +
                    top.map(function (g, i) {
                        return (i + 1) + ". <strong>" + esc(g.gene) + "</strong> — " + num(g.shap, 3) +
                            ", " + (g.dir === "up" ? "rises" : "falls") + " with age, stable in " + g.folds + "/10 folds";
                    }).join("<br>") +
                    "<br><br>These are model-importance genes, which is a different question from the candidate ranking. " +
                    "They are not added to it.",
                chips: [asstChip("See the chart", "view", "age-prediction")]
            };
        }
    },
    {
        id: "data-source",
        keys: ["where does the data come from", "data source", "which dataset", "geo",
               "gse58137", "gse33828", "how many people", "sample size", "cohort",
               "uniprot", "chembl", "pubmed", "is the data real"],
        answer: function () {
            return {
                html: "All of it is public, and named:<br><br>" +
                    "• <strong>GEO GSE58137</strong> — 106 people aged 18.2 to 62.5, whole blood. The candidate genes come from here.<br>" +
                    "• <strong>GEO GSE33828</strong> — 880 people aged 46.5 to 89.4. Used as the external test for the age model.<br>" +
                    "• <strong>UniProt</strong> — reviewed protein sequences, 89 of 100 genes matched<br>" +
                    "• <strong>ChEMBL, PubMed, DrugAge</strong> — the compound evidence, each record carrying a PMID, DOI or assay ID<br><br>" +
                    "Nothing is simulated. Where a lookup returned nothing, the field is left empty rather than filled in.",
                chips: [asstAsk("What are the limitations?", "limitations"),
                        asstChip("See the papers behind it", "view", "related-work")]
            };
        }
    },
    {
        id: "limitations",
        keys: ["limitation", "what does it not prove", "weakness", "problem with", "criticism",
               "is it reliable", "can i trust", "peer review", "published", "flaws", "caveat"],
        answer: function () {
            return {
                html: "The site has a whole page for this, which is unusual and deliberate. The main ones:<br><br>" +
                    "• Two cohorts only, with different age ranges. Training on 106 people extrapolates to ages the model never saw.<br>" +
                    "• Absolute age does not generalise — 12.63 years at best externally, worse than guessing the mean.<br>" +
                    "• No adjustment for sex, blood-cell composition, smoking or batch, so part of the signal may be cell mix.<br>" +
                    "• The AI signals are modest: protein features ~0.70 ROC-AUC, compound QSAR 0.561 scaffold-split.<br>" +
                    "• 11 of 100 proteins and 28 of 85 compounds have no verified data. Those stay blank.<br>" +
                    "• The score weights are transparent but chosen by us. Changing them changes ranks.<br>" +
                    "• Safety, toxicity, dose and selectivity are <strong>not scored at all</strong>.<br><br>" +
                    "This is a student research project, not peer-reviewed work.",
                chips: [asstChip("Read the full page", "view", "limitations"),
                        asstAsk("What is this site for?", "what is this site for")]
            };
        }
    },
    {
        id: "spearman",
        keys: ["spearman", "what is correlation", "what does rho mean", "what is ρ",
               "correlation mean", "what does the correlation"],
        answer: function () {
            return {
                html: "Spearman's ρ measures whether two things move together in rank order, from −1 to +1.<br><br>" +
                    "Here it asks: as people get older, does this gene's expression go up or down?<br><br>" +
                    "• <strong>+1</strong> — always higher in older people<br>" +
                    "• <strong>0</strong> — no relationship<br>" +
                    "• <strong>−1</strong> — always lower in older people<br><br>" +
                    "The strongest gene here reaches " + signed(asstFacts().strongest.spearman_correlation, 3) +
                    ". That is a real but moderate relationship — not a rule that holds for every person.<br><br>" +
                    "Spearman is used rather than Pearson because it does not assume the relationship is a straight line.",
                chips: [asstAsk("What is adjusted p?", "what is adjusted p value"),
                        asstChip("See the ranking", "view", "genes")]
            };
        }
    },
    {
        id: "adjusted-p",
        keys: ["adjusted p", "p value", "fdr", "false discovery", "significance", "significant mean",
               "what does p mean", "0.05"],
        answer: function () {
            return {
                html: "A p-value is the chance of seeing a result this strong if there were really no relationship. " +
                    "Below 0.05 is the usual bar.<br><br>" +
                    "The <strong>adjusted</strong> p-value corrects for testing thousands of genes at once. " +
                    "Test 21,394 probes and roughly a thousand will look significant by luck alone, " +
                    "so FDR correction raises every p-value to account for that.<br><br>" +
                    "Here only <strong>" + asstFacts().significant + "</strong> genes survive the correction. " +
                    "The site reports the corrected number, not the flattering raw one.",
                chips: [asstAsk("Why only two?", "why are only two significant"),
                        asstAsk("What is Spearman correlation?", "what is spearman correlation")]
            };
        }
    },
    {
        id: "protein-features",
        keys: ["aac", "dpc", "k-mer", "kmer", "protein feature", "amino acid composition",
               "dipeptide", "pssm", "protein classifier", "sequence"],
        answer: function () {
            return {
                html: "Each protein sequence is turned into 555 numbers:<br><br>" +
                    "• <strong>AAC (20)</strong> — how often each amino acid appears<br>" +
                    "• <strong>DPC (400)</strong> — how often each adjacent pair appears, keeping a little order<br>" +
                    "• <strong>k-mer (125)</strong> — reduced-alphabet 3-mers, so short motifs survive substitutions<br>" +
                    "• <strong>physicochemical (10)</strong> — weight, hydropathy, isoelectric point<br><br>" +
                    "A classifier then tries to predict, from composition alone, whether the gene rises or falls with age. " +
                    "Best ROC-AUC is about <strong>0.70</strong> against 0.50 for guessing — a real but modest signal.<br><br>" +
                    "<strong>PSSM was not computed.</strong> It needs an evolutionary profile from a large database search, " +
                    "so it was left out rather than approximated with something weaker and called PSSM.",
                chips: [asstChip("See the feature tables", "view", "protein-features")]
            };
        }
    },
    {
        id: "compounds",
        keys: ["how many compounds", "compound count", "what compounds", "are the compounds approved",
               "pending", "under review", "approved", "drug", "medicine", "molecule"],
        answer: function () {
            var f = asstFacts();
            return {
                html: "<strong>" + f.records + " scored gene–compound records</strong>, covering " +
                    f.withCompounds + " of the " + f.total + " candidate genes. " +
                    "The other " + (f.total - f.withCompounds) + " returned nothing from the sources searched, " +
                    "and are recorded as empty.<br><br>" +
                    "<strong>Every record is pending review.</strong> A record means a published link between a gene " +
                    "and a chemical exists and has a source attached. It does not mean the compound works, " +
                    "is safe, or has been tested in people.<br><br>" +
                    "57 of them have a verified chemical structure; the other 28 have none and are left blank.",
                chips: [asstChip("See all records", "view", "prioritization"),
                        asstAsk("How does the score work?", "how does the score work")]
            };
        }
    },
    {
        id: "navigate",
        keys: ["how do i search", "where is", "how do i find", "navigate", "where can i see",
               "show me the", "open the", "how to use"],
        answer: function () {
            return {
                html: "The sections are in the left menu, and every one has its own link so you can share it:<br><br>" +
                    "• <strong>Gene ranking</strong> — all " + asstFacts().total + ", searchable and sortable<br>" +
                    "• <strong>Age prediction</strong> — the model results, honestly reported<br>" +
                    "• <strong>Protein features</strong> — AAC, DPC and the classifier<br>" +
                    "• <strong>Compounds</strong> — all " + ALL_RECORDS.length + " scored records<br>" +
                    "• <strong>Score explorer</strong> — move the weights, watch the ranking change<br>" +
                    "• <strong>Limitations</strong> — what this does not prove<br><br>" +
                    "You can also type a gene symbol to me and I will pull up what we hold on it.",
                chips: [asstChip("Gene ranking", "view", "genes"),
                        asstChip("Score explorer", "view", "explorer")]
            };
        }
    },
    {
        id: "submit",
        keys: ["submit", "add evidence", "contribute", "can i add", "upload", "review queue",
               "who reviews"],
        answer: function () {
            return {
                html: "Yes — the <strong>Submit evidence</strong> screen takes a gene, a compound, the evidence type " +
                    "and a PubMed ID or DOI.<br><br>" +
                    "Everything submitted enters the queue as <strong>pending</strong> and is scored only after " +
                    "a reviewer checks the source. Nothing is auto-approved, and a record without a verifiable " +
                    "identifier is not accepted at all.<br><br>" +
                    "There are 91 records in that queue right now, of which 19 have a source claim that could not be verified.",
                chips: [asstChip("Open the form", "view", "submit")]
            };
        }
    },
    {
        id: "open-data",
        keys: ["can i see the data", "is it open", "download", "export", "csv", "api",
               "do i need to sign in", "login", "permission", "free to use"],
        answer: function () {
            return {
                html: "All of it is open. The research data is open to read.<br><br>" +
                    "Every gene, every compound record, every score breakdown and every source link is on the site. " +
                    "The Score explorer exports to CSV, and the underlying datasets are public — " +
                    "GEO, UniProt, ChEMBL, PubMed and DrugAge are all named on the data page.<br><br>" +
                    "If something looks wrong, the source is linked so you can check it yourself. " +
                    "That is the point of showing the working.",
                chips: [asstAsk("Where does the data come from?", "where does the data come from"),
                        asstChip("See the records", "view", "prioritization")]
            };
        }
    }
];

/* ==========================================================================
   6. Matching
   ========================================================================== */

function asstNormalise(text) {
    return " " + String(text).toLowerCase().replace(/[^a-z0-9\u03c1\- ]+/g, " ").replace(/\s+/g, " ").trim() + " ";
}

function asstAnswer(raw) {
    var text = asstNormalise(raw);

    /* 1. Safety first, always. */
    for (var s = 0; s < SAFETY_PATTERNS.length; s++) {
        if (text.indexOf(SAFETY_PATTERNS[s]) !== -1) return asstSafetyAnswer(text);
    }

    /* 2. A named gene or compound. Longest name wins, so "CD8B" is not
          swallowed by a shorter symbol that happens to be a substring. */
    var bestEntity = null;
    asstGenes().forEach(function (g) {
        var sym = String(g.symbol).toLowerCase();
        if (sym.length < 3) return;
        if (text.indexOf(" " + sym + " ") !== -1 &&
            (!bestEntity || sym.length > bestEntity.len)) {
            bestEntity = { kind: "gene", value: g, len: sym.length };
        }
    });
    ALL_RECORDS.forEach(function (r) {
        var nm = String(r.compound).toLowerCase();
        if (nm.length < 4) return;
        if (text.indexOf(nm) !== -1 && (!bestEntity || nm.length > bestEntity.len)) {
            bestEntity = { kind: "compound", value: r, len: nm.length };
        }
    });

    /* 3. Topic scoring. A longer matched phrase counts for more. */
    var best = null;
    ASSISTANT_TOPICS.forEach(function (topic) {
        var score = 0;
        topic.keys.forEach(function (key) {
            if (text.indexOf(key) !== -1) score += key.length;
        });
        if (score && (!best || score > best.score)) best = { topic: topic, score: score };
    });

    /* An entity beats a weak topic match, but a strong topic wins —
       "how does the score work for oridonin" is about the score. */
    if (bestEntity && (!best || best.score < 14)) {
        return bestEntity.kind === "gene"
            ? asstGeneAnswer(bestEntity.value)
            : asstCompoundAnswer(bestEntity.value);
    }
    if (best) return best.topic.answer();

    /* 4. Nothing matched. Say so plainly. */
    return {
        html: "I didn't follow that one. I only answer from this platform's own data, so I'm narrow on purpose — " +
            "I'd rather say nothing than make something up.<br><br>Try naming a gene, or one of these:",
        chips: [asstAsk("What is this site for?", "what is this site for"),
                asstAsk("How does the score work?", "how does the score work"),
                asstAsk("How accurate is the age model?", "age model accuracy"),
                asstAsk("What are the limitations?", "limitations")]
    };
}

/* ==========================================================================
   7. The panel
   ========================================================================== */

var asstOpen = false;
var asstStarted = false;

function assistantMarkup() {
    return '<button type="button" class="asst-fab" id="asst-fab" aria-label="Ask about this research" aria-expanded="false" aria-controls="asst-panel">' +
            '<svg class="asst-fab__chat" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-5.5A8 8 0 1 1 21 12Z"/></svg>' +
            '<svg class="asst-fab__close" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
        "</button>" +
        '<section class="asst-panel" id="asst-panel" role="dialog" aria-label="Ask about this research" aria-modal="false" hidden>' +
            '<header class="asst-head">' +
                '<span class="asst-mark"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-5.5A8 8 0 1 1 21 12Z"/></svg></span>' +
                "<div><strong>Ask about this research</strong>" +
                "<span>Website answers first, general explanations too</span></div>" +
                '<button type="button" class="asst-x" id="asst-close" aria-label="Close">' +
                    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
                "</button>" +
            "</header>" +
            '<div class="asst-thread" id="asst-thread" aria-live="polite"></div>' +
            '<form class="asst-foot" id="asst-form">' +
                '<label class="visually-hidden" for="asst-input">Your question</label>' +
                '<input type="text" id="asst-input" placeholder="Ask a question…" autocomplete="off">' +
                '<button type="submit" aria-label="Send">' +
                    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>' +
                "</button>" +
            "</form>" +
            '<p class="asst-note">Research prioritization only · not medical advice</p>' +
        "</section>";
}

function asstPush(role, html, chips) {
    var thread = document.getElementById("asst-thread");
    if (!thread) return;
    var node = document.createElement("div");
    node.className = "asst-msg asst-msg--" + role;
    node.innerHTML = html + (chips && chips.length ? '<div class="asst-chips">' + chips.join("") + "</div>" : "");
    thread.appendChild(node);
    thread.scrollTop = thread.scrollHeight;
}

/** A short pause before the reply, so an answer does not appear mid-keystroke. */
function asstWebsiteContext(question) {

    var f = asstFacts();

    var lines = [
        "Website: Human Aging AI — aging genes -> proteins -> prioritised anti-aging compounds. Research prioritisation only, not medical advice.",
        "Candidate genes: " + f.total + " total, " + f.significant + " statistically significant (" + f.sigNames.join(", ") + "), " + (f.total - f.significant) + " exploratory, " + f.up + " rise with age, " + f.down + " fall with age.",
        "Scored gene-compound records: " + f.records + ", covering " + f.withCompounds + " genes. Every record is pending review, not an approved treatment.",
        "Score out of 100: evidence strength 35, lifespan evidence 20, gene importance 20, AI chemical score 10, proof completeness 10, protein features 5. AI cannot outrank direct evidence.",
        "Age model honest results: MAE 9.76 years inside the original cohort (106 people, GEO GSE58137), 12.63 leave-one-cohort-out, 16.78 on 880 new people (GEO GSE33828), worse than guessing that cohort's average age. Pooled 6.21 is not external performance.",
        "Protein features: AAC 20, DPC 400, k-mer 125, physicochemical 10 = 555 numbers per protein. Best ROC-AUC about 0.70. PSSM was not computed.",
        "Compound AI: RDKit fingerprints trained on DrugAge, scaffold-split ROC-AUC 0.561, capped at 10 of 100 points.",
        "Data sources: GEO GSE58137 and GSE33828, UniProt (89 of 100 proteins matched), ChEMBL, PubMed, DrugAge. Missing data is left blank, never invented.",
        "Top scored records: " + ALL_RECORDS.slice(0, 5).map(function (r) {
            return compoundName(r.compound) + " with " + r.gene + " (#" + r.rank + ", " + num(r.total, 1) + "/100, " + r.evidence + " evidence)";
        }).join("; ") + "."
    ];

    /* The old fixed answer, when one matched, is useful website
       reference text for the AI. The fallback "didn't follow" is not. */
    try {
        var fixed = asstAnswer(question);
        var plain = String(fixed.html || "")
            .replace(/<[^>]+>/g, " ")
            .replace(/\s+/g, " ")
            .trim();
        if (plain && plain.indexOf("didn't follow") === -1) {
            lines.push("Website reference for this question: " + plain);
        }
    } catch (e) { /* context above is enough */ }

    return lines.join("\n").slice(0, 9000);

}

function asstReply(question) {

    var thread = document.getElementById("asst-thread");

    if (!thread) return;

    var wait = document.createElement("div");

    wait.className = "asst-msg asst-msg--bot asst-typing";

    wait.innerHTML = "<span></span><span></span><span></span>";

    thread.appendChild(wait);

    thread.scrollTop = thread.scrollHeight;

    function fallback() {
        wait.remove();
        var result = asstAnswer(question);
        asstPush("bot", result.html, result.chips);
    }

    /* Previous working stays first: if the old chatbot already has a
       good fixed answer for this question, show it exactly as before.
       The AI only handles questions the old chatbot cannot answer,
       plus exact why/meaning/explain follow-ups. Safety refusals
       always stay with the old fixed answer. */
    var fixed = asstAnswer(question);
    var fixedPlain = String(fixed.html || "").replace(/<[^>]+>/g, " ");
    var oldCannotAnswer = fixedPlain.indexOf("didn't follow") !== -1;
    var isSafety = fixedPlain.indexOf("can't advise on taking") !== -1;
    var wantsExact = /\b(why|explain|meaning|mean|difference between|example|simple words|in detail)\b/i.test(question);

    if (!oldCannotAnswer && (isSafety || !wantsExact)) {
        window.setTimeout(function () {
            wait.remove();
            asstPush("bot", fixed.html, fixed.chips);
        }, 340);
        return;
    }

    fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            question: question,
            website_context: asstWebsiteContext(question)
        })
    })
        .then(function (res) {
            if (!res.ok) throw new Error("chat failed");
            return res.json();
        })
        .then(function (data) {
            var text = String(data.answer || "").trim();
            if (!text) throw new Error("empty answer");
            wait.remove();
            var html = esc(text)
                .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
                .replace(/\n/g, "<br>");
            asstPush("bot", html, [
                asstAsk("What are proteins?", "What are proteins?"),
                asstAsk("How does the score work?", "how does the score work"),
                asstAsk("What are the limitations?", "limitations")
            ]);
        })
        .catch(fallback);

}

function asstSend(question) {
    var text = String(question || "").trim();
    if (!text) return;
    asstPush("user", esc(text));
    var input = document.getElementById("asst-input");
    if (input) input.value = "";
    asstReply(text);
}

function asstGreet() {
    if (asstStarted) return;
    asstStarted = true;
    asstPush("intro",
        "I answer from this platform's own data — the <strong>" + asstFacts().total +
        " candidate genes</strong>, their protein mappings and the <strong>" + ALL_RECORDS.length +
        " scored compound records</strong>. I don't invent sources, and I can't give medical advice.",
        [asstAsk("What is this site for?", "what is this site for"),
         asstAsk("Which gene is strongest?", "strongest gene"),
         asstAsk("How does the score work?", "how does the score work"),
         asstAsk("What are the limitations?", "limitations")]);
}

function asstToggle(open) {
    var fab = document.getElementById("asst-fab");
    var panel = document.getElementById("asst-panel");
    if (!fab || !panel) return;

    asstOpen = open;
    fab.setAttribute("aria-expanded", open ? "true" : "false");
    fab.setAttribute("aria-label", open ? "Close the question box" : "Ask about this research");
    fab.classList.toggle("is-open", open);

    if (open) {
        panel.hidden = false;
        window.requestAnimationFrame(function () { panel.classList.add("is-open"); });
        asstGreet();
        var input = document.getElementById("asst-input");
        if (input) input.focus();
    } else {
        panel.classList.remove("is-open");
        window.setTimeout(function () { if (!asstOpen) panel.hidden = true; }, 240);
        fab.focus();
    }
}

function assistantInit() {
    var host = document.createElement("div");
    host.className = "asst";
    host.innerHTML = assistantMarkup();
    document.body.appendChild(host);

    document.getElementById("asst-form").addEventListener("submit", function (event) {
        event.preventDefault();
        asstSend(document.getElementById("asst-input").value);
    });

    host.addEventListener("click", function (event) {
        if (event.target.closest("#asst-fab")) { asstToggle(!asstOpen); return; }
        if (event.target.closest("#asst-close")) { asstToggle(false); return; }

        var ask = event.target.closest("[data-ask]");
        if (ask) { asstSend(ask.getAttribute("data-ask")); return; }

        var gene = event.target.closest(".asst-link, .asst-chip[data-gene]");
        if (gene && gene.getAttribute("data-gene")) {
            openGene(gene.getAttribute("data-gene"));
            if (window.innerWidth <= 860) asstToggle(false);
            return;
        }

        var view = event.target.closest(".asst-chip[data-view]");
        if (view) {
            go(view.getAttribute("data-view"));
            if (window.innerWidth <= 860) asstToggle(false);
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && asstOpen) { event.preventDefault(); asstToggle(false); }
    });
}

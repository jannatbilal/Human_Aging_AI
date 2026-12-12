
document.addEventListener("DOMContentLoaded", async () => {
    const app = document.getElementById("app");

    app.innerHTML = "<h1>Human Aging AI Platform</h1><p>Loading research data...</p>";

    try {
        // Fetch statistics and gene rankings together
        const [statsResponse, rankingResponse] = await Promise.all([
            fetch("/api/gene-candidates/statistics"),
            fetch("/api/gene-candidates/ranking")
        ]);

        if (!statsResponse.ok || !rankingResponse.ok) {
            throw new Error("Unable to load research data.");
        }

        const stats = await statsResponse.json();
        const rankingData = await rankingResponse.json();

        const genes = rankingData.ranked_genes;

        if (!Array.isArray(genes)) {
            throw new Error("Gene ranking data has an unexpected format.");
        }

        // Display statistics and gene ranking table
        app.innerHTML = `
            <header class="dashboard-header">
                <h1>Human Aging AI Platform</h1>
                <p class="dashboard-subtitle">Aging genes &rarr; proteins &rarr; prioritized anti-aging compounds, with proof. Research prioritization only — not a claim that a compound reverses aging or is clinically effective.</p>
                <p class="dashboard-framework">An explainable machine learning framework for predicting age from gene expression and prioritizing aging-related compounds.</p>
                <nav class="dashboard-nav" aria-label="Dashboard sections">
                    <a href="#gene-ranking">Gene Ranking</a>
                    <a href="#age-prediction">Age Prediction</a>
                    <a href="#related-work">Related Work</a>
                    <a href="#limitations">Limitations</a>
                </nav>
                <span class="dashboard-note">New compounds are shown as under review, not approved.</span>
            </header>

            <div class="statistics">
                <div class="stat-card stat-card--navy">
                    <div class="stat-value">${stats.total_genes}</div>
                    <p class="stat-label">Total Candidate Genes</p>
                </div>

                <div class="stat-card stat-card--teal">
                    <div class="stat-value">${stats.significant_genes}</div>
                    <p class="stat-label">Statistically Significant</p>
                </div>

                <div class="stat-card stat-card--teal">
                    <div class="stat-value">${stats.exploratory_genes}</div>
                    <p class="stat-label">Exploratory Genes</p>
                </div>

                <div class="stat-card stat-card--green">
                    <div class="stat-value">${stats.increasing_with_age}</div>
                    <p class="stat-label">Increasing With Age</p>
                </div>

                <div class="stat-card stat-card--rose">
                    <div class="stat-value">${stats.decreasing_with_age}</div>
                    <p class="stat-label">Decreasing With Age</p>
                </div>
            </div>

            <div class="charts-grid">
<div class="chart-container">
    <h2>Gene Correlation Distribution</h2>
    <p>Distribution of correlation values across 100 candidate genes</p>
    <canvas id="correlationHistogram"></canvas>
</div>
<div class="chart-container">
    <h2>Top 10 Genes by Correlation</h2>
    <p>Strongest age associations, by absolute Spearman correlation</p>
    <canvas id="topGenesChart"></canvas>
</div>
            </div>
            <h2 class="section-title" id="gene-ranking">Gene Ranking</h2>
            <p class="section-lead">
                ${rankingData.total_ranked_genes} candidate genes
                ranked by adjusted p-value.
            </p>
            <div class="table-toolbar">
            <select id="age-filter" style="padding: 10px; margin: 5px;">
    <option value="all">All Genes</option>
    <option value="increasing">Increasing With Age</option>
    <option value="decreasing">Decreasing With Age</option>
</select>
<select id="gene-sort" style="padding: 10px; margin: 5px;">
    <option value="default">Default Ranking</option>
    <option value="highest">Highest Correlation</option>
    <option value="lowest">Lowest Correlation</option>
    <option value="pvalue">Strongest Statistical Evidence</option>
</select>
    <input
        type="text"
        id="gene-search"
        placeholder="Search gene (e.g. COL9A2)"
        style="padding: 10px; width: 250px;"
    >

    <button id="search-button">Search</button>
    <button id="clear-search">Clear</button>
</div>

<p id="search-message"></p>
            <div style="overflow-x:auto;">
                <table border="1" cellpadding="8" cellspacing="0"
                    style="width:100%; border-collapse:collapse;">
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Gene</th>
                            <th>Correlation</th>
                            <th>Adjusted P-value</th>
                            <th>Age Association</th>
                            <th>Status</th>
                            <th>Protein Accession</th>
                        </tr>
                    </thead>

                    <tbody>
                        ${genes.map(gene => `
                            <tr>
                                <td>${gene.rank}</td>
                               <td>
    <button class="gene-button" data-symbol="${gene.symbol}">
        ${gene.symbol}
    </button>
</td>
                                <td>${Number(gene.spearman_correlation).toFixed(4)}</td>
                                <td>${Number(gene.adjusted_p_value).toExponential(3)}</td>
                                <td>${gene.age_association}</td>
                                <td>${gene.evidence_status}</td>
                                <td>${gene.protein_accession || "Not available"}</td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>

            <section class="info-section" id="age-prediction">
                <h2 class="section-title">Age Prediction from Gene Expression</h2>
                <p class="section-lead">Explainable machine learning models were trained to predict a person's age from whole-blood gene expression, then tested honestly inside the data and on a completely different cohort. This is research prioritization only &mdash; not a clinical age test, not proof of biological age, and not a claim that any compound reverses aging.</p>
                <div class="info-callout">
                    <strong>How to read MAE:</strong> MAE (mean absolute error) is the average number of years the model's age guess is wrong by &mdash; lower is better. R&sup2; = 0 means no better than guessing the average age; negative means worse. r shows whether older people are ranked older.
                </div>

                <h3>Datasets</h3>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Cohort</th><th>People (n)</th><th>Mean age</th><th>Age range</th><th>Data</th></tr></thead>
                    <tbody>
                        <tr><td>GEO GSE58137</td><td>106</td><td>42.98 years</td><td>18.2&ndash;62.5 years</td><td>Whole blood, GPL10558</td></tr>
                        <tr><td>GEO GSE33828 (Rotterdam Study III)</td><td>880</td><td>59.80 years</td><td>46.5&ndash;89.4 years</td><td>Whole blood, GPL10558 (same platform)</td></tr>
                        <tr><td><strong>Combined (v3)</strong></td><td><strong>986</strong></td><td>&mdash;</td><td>&mdash;</td><td><strong>12,265 common genes</strong> present in both cohorts</td></tr>
                    </tbody>
                </table></div>

                <h3>Honest headline results &mdash; read the validation type beside every number</h3>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Test</th><th>Model</th><th>MAE (years)</th><th>R&sup2;</th><th>r</th><th>What it means</th></tr></thead>
                    <tbody>
                        <tr><td>Inside GSE58137 (v2, leak-free cross-validation, n=106)</td><td>Elastic Net, all genes</td><td>9.76 &plusmn; 1.55</td><td>0.119</td><td>0.434</td><td>Better than guessing the average age (baseline MAE 10.98).</td></tr>
                        <tr><td>External: trained on 106, tested unchanged on 880 new Rotterdam people</td><td>Elastic Net, all genes (harmonised)</td><td>16.78</td><td>-4.33</td><td>0.259</td><td><strong>Did not generalise.</strong> Worse than guessing the Rotterdam average age (MAE 6.21); guesses were about 17 years too young (bias -16.69).</td></tr>
                        <tr><td>Leave-one-cohort-out (v3): train 106 &rarr; test 880, raw</td><td>Lasso, all common genes (best LOCO MAE this direction)</td><td>12.63</td><td>-2.50</td><td>0.242</td><td>Improved on 16.78, but still far worse than guessing the Rotterdam mean (6.21).</td></tr>
                        <tr><td>Leave-one-cohort-out (v3): train 880 &rarr; test 106, raw</td><td>Elastic Net / Lasso, all common genes</td><td>15.78 / 15.64</td><td>-1.36 / -1.32</td><td>0.482 / 0.490</td><td>Age <em>ranking</em> transfers partly when training on 880 people, but absolute ages are shifted about +16 years.</td></tr>
                        <tr><td>Pooled cross-validation (v3, both cohorts in train and test, harmonised)</td><td>SVR (PCA-50) / Elastic Net</td><td>6.21 / 6.66</td><td>0.30 / 0.13</td><td>0.583 / 0.372</td><td><strong>Pooled is easier &mdash; this is NOT external performance.</strong> Baseline MAE 7.21.</td></tr>
                    </tbody>
                </table></div>
                <div class="info-warning">
                    <strong>Warning about the 5.84 number:</strong> pooled <em>raw</em> Elastic Net MAE was 5.84 years (R&sup2; 0.44, r 0.688), but that is a cohort shortcut &mdash; from raw expression levels the model can tell which cohort a sample came from, and cohort identity carries the cohort mean age (about 43 vs 60). It will not work on a genuinely new cohort, as leave-one-cohort-out proves, so 5.84 is not the headline result.
                </div>
                <p class="info-note">Candidate-gene models (for example Elastic Net MAE 8.02 in v2) are <strong>leakage-flagged</strong> because the 100 candidate genes were chosen using all 106 samples, so they are not quoted as the real result. The published 9-gene panel (LRRN3, CD248, LEF1, CCR7, CD27, VAMP5, NELL2, GZMH, MYC) gave leak-free Elastic Net MAE 10.24 (R&sup2; 0.034, r 0.388) inside GSE58137.</p>

                <h3>Models compared in v3</h3>
                <p>Elastic Net and Lasso (all 12,265 common genes) are the main models. Random Forest and XGBoost used the top 500 genes selected inside the training data only; KNN and SVR used the first 50 principal components (PCA-50); the ensemble is the mean of Elastic Net and XGBoost. No deep learning was used: even 986 pooled people is far below the thousands used by deep-learning papers, and the original training cohort had only 106 people.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Model</th><th>Pooled harmonised CV MAE</th><th>Pooled R&sup2; / r</th><th>LOCO raw train 106 &rarr; test 880 MAE</th><th>LOCO r</th></tr></thead>
                    <tbody>
                        <tr><td>Elastic Net (all common genes)</td><td>6.66</td><td>0.13 / 0.372</td><td>14.83</td><td>0.262</td></tr>
                        <tr><td>Lasso (all common genes)</td><td>6.65</td><td>0.14 / 0.390</td><td>12.63</td><td>0.242</td></tr>
                        <tr><td>Random Forest (top-500 genes)</td><td>6.58</td><td>0.15 / 0.402</td><td>16.61</td><td>0.263</td></tr>
                        <tr><td>XGBoost (top-500 genes)</td><td>6.47</td><td>0.19 / 0.448</td><td>14.73</td><td>0.313</td></tr>
                        <tr><td>KNN (PCA-50)</td><td>6.66</td><td>0.20 / 0.475</td><td>14.67</td><td>-0.008</td></tr>
                        <tr><td>SVR (PCA-50)</td><td>6.21</td><td>0.30 / 0.583</td><td>12.67</td><td>0.151</td></tr>
                        <tr><td>Ensemble (Elastic Net + XGBoost)</td><td>6.46</td><td>0.18 / 0.438</td><td>14.76</td><td>0.320</td></tr>
                        <tr><td>Baseline (predict training mean age)</td><td>7.21</td><td>-0.01 / 0.000</td><td>16.82</td><td>0.000</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">Harmonisation (per-cohort gene z-scoring) removes lab/study ruler differences, but it also removes the cohort-mean age signal, so harmonised leave-one-cohort-out predictions stay centred near the training mean age. That is why raw and harmonised results must be read together: MAE for absolute age, r for ranking. Harmonisation also needs a whole reference cohort, so it is not a single-patient website predictor.</p>

                <h3>Which genes drive the model? (explainability)</h3>
                <p>In the final pooled harmonised Elastic Net (986 people, 147 non-zero coefficients out of 12,265 genes), the top genes by mean |SHAP| were CD248, LRRN3 and VAMP5 &mdash; all three are published-panel genes and each was in the top 20 in 10/10 pooled cross-validation folds. These are model-importance genes; they are not added to the candidate gene ranking above.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Gene</th><th>Direction with age</th><th>Mean |SHAP|</th><th>Top-20 in folds</th></tr></thead>
                    <tbody>
                        <tr><td>CD248</td><td>Decreases</td><td>0.547</td><td>10/10</td></tr>
                        <tr><td>LRRN3</td><td>Decreases</td><td>0.397</td><td>10/10</td></tr>
                        <tr><td>VAMP5</td><td>Increases</td><td>0.382</td><td>10/10</td></tr>
                        <tr><td>AGPAT4</td><td>Increases</td><td>0.312</td><td>10/10</td></tr>
                        <tr><td>FBLN2</td><td>Decreases</td><td>0.282</td><td>10/10</td></tr>
                        <tr><td>FCGBP</td><td>Decreases</td><td>0.258</td><td>7/10</td></tr>
                        <tr><td>CD8B</td><td>Decreases</td><td>0.223</td><td>10/10</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">In the earlier v2 candidate-gene model, SHAP top genes were BAG1, FCGBP, CD248, MKRN2 and PHGDH, and BAG1, FCGBP, MKRN2, PHGDH and CC2D1B were in the top 20 in 25/25 folds. Use the Gene Ranking search above to look up a candidate gene's protein and compounds.</p>
            </section>

            <section class="info-section" id="related-work">
                <h2 class="section-title">Related Work</h2>
                <p class="section-lead">Eight published papers shaped this project. The main lesson: age clocks often work inside their own study and then fail on new people, so honest external testing matters more than a flattering internal score. MAE, median error and MAD are different measures and are labelled as each paper reported them.</p>
                <div class="table-scroll"><table class="info-table">
                    <thead><tr><th>Paper</th><th>Data / n</th><th>Method</th><th>Reported result</th><th>What it teaches us</th></tr></thead>
                    <tbody>
                        <tr><td>Horvath (2013) &mdash; DNA methylation clock, for comparison<br><a href="https://doi.org/10.1186/gb-2013-14-10-r115" target="_blank" rel="noopener noreferrer">DOI: 10.1186/gb-2013-14-10-r115</a></td><td>51 tissues, methylation; n=7,844, ages 0&ndash;100</td><td>Elastic Net, 353 CpGs</td><td>Test r 0.96, median error 3.6 years</td><td>Methylation clocks are far more accurate, but they use a different data type and thousands of samples &mdash; not a fair target here.</td></tr>
                        <tr><td>Hannum et al. (2013) &mdash; blood methylation clock<br><a href="https://doi.org/10.1016/j.molcel.2012.10.016" target="_blank" rel="noopener noreferrer">DOI: 10.1016/j.molcel.2012.10.016</a></td><td>Whole blood methylation; n=656, ages 19&ndash;101</td><td>Elastic Net, 71 CpGs + sex, BMI</td><td>Test r 0.91, MAD 4.9 years</td><td>Even classic clocks use Elastic Net &mdash; the difference is data type and sample size, not a fancier algorithm.</td></tr>
                        <tr><td>Peters et al. (2015) &mdash; first large blood transcriptomic clock<br><a href="https://doi.org/10.1038/ncomms9570" target="_blank" rel="noopener noreferrer">DOI: 10.1038/ncomms9570</a></td><td>Whole blood microarray; total n=14,983</td><td>Multiple linear regression, leave-one-cohort-out</td><td>Mean absolute difference 7.8 years; 1,497 age genes; top CD248, LRRN3</td><td>Leave-one-cohort-out is the gold-standard test we copied in v3, and CD248/LRRN3 reappear in our model.</td></tr>
                        <tr><td>Fleischer et al. (2018) &mdash; fibroblast transcriptome<br><a href="https://doi.org/10.1186/s13059-018-1599-6" target="_blank" rel="noopener noreferrer">DOI: 10.1186/s13059-018-1599-6</a></td><td>Dermal fibroblasts, RNA-seq; n=133, ages 1&ndash;94</td><td>LDA ensemble, staggered age bins</td><td>MAE 7.7 years, median error 4.0, R&sup2; 0.81; external MAE rose to 18.1</td><td>Small-n clocks collapse externally &mdash; exactly what our 9.76 &rarr; 16.78 result reproduced. Median error flatters; report MAE too.</td></tr>
                        <tr><td>Holzscheck et al. (2021) &mdash; interpretable deep learning<br><a href="https://doi.org/10.1038/s41514-021-00068-5" target="_blank" rel="noopener noreferrer">DOI: 10.1038/s41514-021-00068-5</a></td><td>Epidermal skin RNA-seq; n=887, ages 30&ndash;89</td><td>Knowledge-primed neural network (pathways)</td><td>Median absolute error 4.7 years on test set</td><td>Deep learning needs hundreds of training samples (640 here) &mdash; too much for n=106 &mdash; and interpretability can be built in.</td></tr>
                        <tr><td>D&oslash;rum et al. (2024) &mdash; blood RNA markers<br><a href="https://doi.org/10.1016/j.fsigen.2023.102976" target="_blank" rel="noopener noreferrer">DOI: 10.1016/j.fsigen.2023.102976</a></td><td>Dried blood stains (own n=117) + public whole-blood RNA-seq</td><td>Lasso marker selection</td><td>MAE 4.35 years reported, but 9.29 years on an independent test</td><td>Selecting genes on the whole dataset first leaks and flatters the score &mdash; why our candidate-gene 8.02 is leakage-flagged and selection is done inside folds.</td></tr>
                        <tr><td>Duran &amp; Tsurumi (2025) &mdash; blood model comparison<br><a href="https://doi.org/10.1007/s10522-025-10216-z" target="_blank" rel="noopener noreferrer">DOI: 10.1007/s10522-025-10216-z</a></td><td>Blood transcriptome, ages 21&ndash;90 (total n not stated in abstract)</td><td>Lasso, Elastic Net, XGBoost, LightGBM</td><td>Test r up to 0.931 (XGBoost); external r fell to 0.59 (XGBoost) / 0.65 (LightGBM)</td><td>The exact model comparison we ran, and the same external collapse &mdash; tree models overfit hardest (training r 1.000).</td></tr>
                        <tr><td>Urban et al. (2023) &mdash; Precious1GPT transformer + SHAP<br><a href="https://doi.org/10.18632/aging.204788" target="_blank" rel="noopener noreferrer">DOI: 10.18632/aging.204788</a></td><td>Methylation n=8,374 + expression n=12,453</td><td>TabTransformer + SHAP importance</td><td>Hold-out MAE: methylation 4.23, expression 6.29, combined 5.62</td><td>SHAP gene ranking for target discovery is valuable even when accuracy is modest &mdash; the framing used for our gene importance.</td></tr>
                    </tbody>
                </table></div>
                <p class="info-note">Why Elastic Net / Lasso are our main models: Horvath, Hannum and Peters all used penalised linear models, they stay interpretable through coefficients and SHAP, and they behave best at small n. Random Forest and XGBoost are comparisons. Deep learning was skipped because n=106 (and even pooled n=986) is far below the thousands those papers used. A supporting paper, Harries et al. (2011, <a href="https://doi.org/10.1111/j.1474-9726.2011.00726.x" target="_blank" rel="noopener noreferrer">DOI: 10.1111/j.1474-9726.2011.00726.x</a>), supplied part of the published 9-gene panel.</p>
            </section>

            <section class="info-section info-limitations" id="limitations">
                <h2 class="section-title">Limitations &mdash; what this does not prove</h2>
                <ul class="info-list">
                    <li><strong>Small, unbalanced data:</strong> only two cohorts (106 vs 880 people) with different age ranges (18&ndash;62 vs 46&ndash;89) and ancestries; training on 106 extrapolates to ages the model never saw.</li>
                    <li><strong>Absolute age does not generalise yet:</strong> leave-one-cohort-out MAE (best 12.63 years) is still worse than guessing the other cohort's average age. More cohorts and a separate calibration cohort are needed; calibration fitted on the test data itself is not leak-free performance.</li>
                    <li><strong>Pooled results are easier:</strong> pooled cross-validation (SVR MAE 6.21, Elastic Net 6.66) mixes both cohorts in training and must never be quoted as external performance.</li>
                    <li><strong>No covariate adjustment:</strong> sex, blood-cell composition, smoking and batch were not adjusted for, unlike Peters et al. (2015), so part of the signal may be cell-mix differences.</li>
                    <li><strong>Compounds are pending / under review:</strong> compound records are research prioritization with sources, not approved treatments, not clinical proof, and not evidence that aging can be reversed.</li>
                </ul>
            </section>
        `;
        // Create histogram using gene correlation values
const correlationValues = genes
    .map(gene => Number(gene.spearman_correlation))
    .filter(value => Number.isFinite(value));

const binLabels = [
    "-0.5 to -0.4",
    "-0.4 to -0.3",
    "-0.3 to -0.2",
    "-0.2 to -0.1",
    "-0.1 to 0.0",
    "0.0 to 0.1",
    "0.1 to 0.2",
    "0.2 to 0.3",
    "0.3 to 0.4",
    "0.4 to 0.5"
];

const binCounts = new Array(10).fill(0);

correlationValues.forEach(value => {
    let binIndex = Math.floor((value + 0.5) / 0.1);

    if (value === 0.5) {
        binIndex = 9;
    }

    if (binIndex >= 0 && binIndex < 10) {
        binCounts[binIndex]++;
    }
});

console.log("Total genes in histogram:", binCounts.reduce((a, b) => a + b, 0));
const histogramCanvas = document.getElementById("correlationHistogram");

if (histogramCanvas && typeof Chart !== "undefined") {
    new Chart(histogramCanvas, {
        type: "bar",
        data: {
            labels: binLabels,
            datasets: [{
                label: "Number of genes",
                data: binCounts,
                backgroundColor: "#176b87",
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Spearman correlation range"
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    },
                    title: {
                        display: true,
                        text: "Number of genes"
                    }
                }
            }
        }
    });
}

// Top 10 genes by absolute Spearman correlation (horizontal bar chart)
const topGenes = genes
    .filter(gene => Number.isFinite(Number(gene.spearman_correlation)))
    .slice()
    .sort((a, b) => Math.abs(Number(b.spearman_correlation)) - Math.abs(Number(a.spearman_correlation)))
    .slice(0, 10);

const topGenesCanvas = document.getElementById("topGenesChart");

if (topGenesCanvas && typeof Chart !== "undefined") {
    new Chart(topGenesCanvas, {
        type: "bar",
        data: {
            labels: topGenes.map(gene => gene.symbol),
            datasets: [{
                label: "Spearman correlation",
                data: topGenes.map(gene => Number(gene.spearman_correlation)),
                backgroundColor: topGenes.map(gene =>
                    Number(gene.spearman_correlation) >= 0 ? "#16a34a" : "#e11d48"
                ),
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: "y",
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: context => `Spearman correlation: ${Number(context.raw).toFixed(4)}`
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Spearman correlation"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Gene"
                    }
                }
            }
        }
    });
}
                // Search genes
        const searchInput = document.getElementById("gene-search");
        const ageFilter = document.getElementById("age-filter");
        const geneSort = document.getElementById("gene-sort");
        const searchButton = document.getElementById("search-button");
        const clearButton = document.getElementById("clear-search");
        const searchMessage = document.getElementById("search-message");

        const tableBody = app.querySelector("tbody");

        function displayGenes(searchTerm = "") {
           const filteredGenes = genes.filter(gene => {
    const matchesSearch = String(gene.symbol || "")
        .toLowerCase()
        .includes(searchTerm.toLowerCase());

    const association = String(gene.age_association || "").toLowerCase();

    const matchesAge =
        ageFilter.value === "all" ||
        (ageFilter.value === "increasing" && association.includes("increas")) ||
        (ageFilter.value === "decreasing" && association.includes("decreas"));

    return matchesSearch && matchesAge;
});
const sortMode = geneSort.value;

if (sortMode === "highest") {
    filteredGenes.sort((a, b) =>
        Number(b.spearman_correlation) - Number(a.spearman_correlation)
    );
} 
else if (sortMode === "lowest") {
    filteredGenes.sort((a, b) =>
        Number(a.spearman_correlation) - Number(b.spearman_correlation)
    );
}
else if (sortMode === "pvalue") {
    filteredGenes.sort((a, b) =>
        Number(a.adjusted_p_value) - Number(b.adjusted_p_value)
    );
}
else {
    filteredGenes.sort((a, b) => Number(a.rank) - Number(b.rank));
}

            tableBody.innerHTML = filteredGenes.map(gene => `
                <tr>
                    <td>${gene.rank}</td>
                    <td>
                        <button class="gene-button" data-symbol="${gene.symbol}">
                            ${gene.symbol}
                        </button>
                    </td>
                    <td>${Number(gene.spearman_correlation).toFixed(4)}</td>
                    <td>${Number(gene.adjusted_p_value).toExponential(3)}</td>
                    <td>${gene.age_association}</td>
                    <td>${gene.evidence_status}</td>
                    <td>${gene.protein_accession || "Not available"}</td>
                </tr>
            `).join("");

            searchMessage.textContent = filteredGenes.length
                ? `${filteredGenes.length} gene(s) found. Click a gene name to see its protein and compounds.`
                : "No matching genes found in the candidate gene list. Check the spelling, or clear the search.";
        }

        searchButton.addEventListener("click", () => {
            displayGenes(searchInput.value.trim());
        });

        clearButton.addEventListener("click", () => {
            searchInput.value = "";
            displayGenes();
            searchMessage.textContent = "";
        });

        searchInput.addEventListener("input", () => {
            displayGenes(searchInput.value.trim());
        });
ageFilter.addEventListener("change", () => {
    displayGenes(searchInput.value.trim());
});
geneSort.addEventListener("change", () => {
    displayGenes(searchInput.value.trim());
});
    } catch (error) {
        console.error("Dashboard error:", error);

        app.innerHTML = `
            <h1>Human Aging AI Platform</h1>
            <p>Unable to load research data.</p>
            <p>${error.message}</p>
        `;
    }// Handle gene button clicks
app.addEventListener("click", async (event) => {
    const button = event.target.closest(".gene-button");

    if (!button) return;

    const symbol = button.dataset.symbol;

    app.innerHTML = `<p>Loading details for ${symbol}...</p>`;
try {
    const [response, proteinResponse] = await Promise.all([
        fetch(`/api/genes/${symbol}/aging-analysis`),
        fetch(`/api/gene-candidates/${encodeURIComponent(symbol)}/details`)
    ]);

    if (!response.ok) {
        throw new Error("Could not load gene details.");
    }

    if (!proteinResponse.ok) {
        throw new Error("Could not load protein details.");
    }

    const gene = await response.json();
    const proteinDetails = await proteinResponse.json();

    gene.original_refseq_accession = proteinDetails.original_refseq_accession;
    gene.mapped_proteins = proteinDetails.mapped_proteins;

let compoundsSection = "";

try {
    const compoundsResponse = await fetch(
        `/api/compounds/gene/${encodeURIComponent(symbol)}`
    );

    if (!compoundsResponse.ok) {
        throw new Error("Compound information is currently unavailable.");
    }

    const compoundsData = await compoundsResponse.json();
    console.log("Selected gene:", symbol);
console.log("Compounds received in gene details:", compoundsData.compounds);
   const compounds = (compoundsData.relationships || []).filter(
    compound =>
        compound.review_status === "approved" ||
        compound.review_status === "pending"
);

    compoundsSection = `
        <div class="details-card">
            <h2>Prioritized Compounds</h2>

            ${
                compounds.length
                    ? compounds.map(compound => `
                        <div class="compound-item">
                            <h3>${compound.compound_name}</h3>

                            <p><strong>Relationship:</strong>
                                ${compound.relationship_type || "Not available"}
                            </p>

                            <p><strong>Evidence type:</strong>
                                ${compound.evidence_type || "Not available"}
                            </p>

                            <p><strong>Review status:</strong>
    ${
        compound.review_status === "approved"
            ? "Approved"
                : (compound.review_status === "pending"
                    && compound.proof_level === "source_claim_unverified")
                ? "Uncertain — needs manual review"
                : compound.review_status === "pending"
                ? "Scientific evidence — under review"
                : "Not available"
    }
</p>

                            <p><strong>Evidence notes:</strong>
                                ${compound.evidence_notes || "Not available"}
                            </p>

                            <p><strong>PubMed:</strong>
    ${
        compound.pubmed_id
            ? `<a href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(compound.pubmed_id)}/" target="_blank" rel="noopener noreferrer">${compound.pubmed_id}</a>`
            : "Not available"
    }
</p>

<p><strong>DOI:</strong>
    ${
        compound.doi
            ? `<a href="https://doi.org/${encodeURIComponent(compound.doi)}" target="_blank" rel="noopener noreferrer">${compound.doi}</a>`
            : "Not available"
    }
</p>

                            <p><strong>Source:</strong>
    ${
        compound.source_url
            ? `<a href="${compound.source_url}" target="_blank" rel="noopener noreferrer">Source record</a>`
            : compound.pubmed_id
            ? `<a href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(compound.pubmed_id)}/" target="_blank" rel="noopener noreferrer">PubMed</a>`
            : compound.doi
            ? `<a href="https://doi.org/${encodeURIComponent(compound.doi)}" target="_blank" rel="noopener noreferrer">DOI</a>`
            : "Not available"
    }
</p>

                            <p><strong>Proof level:</strong>
                                ${compound.proof_level === "verified_from_source"
                                    ? "Verified from source"
                                    : compound.proof_level === "source_claim_unverified"
                                    ? "Source claim unverified — needs manual review"
                                    : "Not available"}
                            </p>

                            <p><strong>Aging evidence:</strong>
                                ${compound.aging_evidence || "Not available"}
                            </p>

                            <p><strong>Activity:</strong>
                                ${compound.activity_value || "Not available"}
                            </p>

                            <p><strong>Limitations:</strong>
                                ${compound.limitations_text || "Not available"}
                            </p>

                            <hr>
                        </div>
                    `).join("")
                    :"<p>No compound research is currently available for this gene.</p>"
            }

            <p><small>
    Relationships under review are preliminary research records. They do not
    establish validated protein targets, clinical effectiveness, or anti-aging benefits.
</small></p>
        </div>
    `;

} catch (compoundError) {
    console.error("Compound loading error:", compoundError);

    compoundsSection = `
        <div class="details-card">
            <h2>Prioritized Compounds</h2>
            <p>Compound information could not be loaded.</p>
        </div>
    `;
}

app.innerHTML = `
    <div class="gene-details">

        <h1>${gene.gene_symbol} - Gene Details</h1>
        <p class="details-subtitle">
            Research findings and protein information
        </p>

        <div class="details-card">
            <h2>Gene Information</h2>
            <p><strong>Gene name:</strong> ${gene.gene_name || "Not available"}</p>
            <p><strong>Gene description:</strong> ${gene.definition || "Not available"}</p>
            <p><strong>Organism:</strong> ${gene.organism || "Not available"}</p>
        </div>

        <div class="details-card">
            <h2>Age-Related Analysis</h2>
            <p><strong>Correlation:</strong> ${Number(gene.spearman_correlation).toFixed(4)}</p>

<div class="correlation-bar">
    <div class="correlation-center"></div>
    <div class="correlation-value"
     style="
        width: ${Math.abs(Number(gene.spearman_correlation)) * 50}%;
        left: ${Number(gene.spearman_correlation) >= 0 ? '50%' : (50 - Math.abs(Number(gene.spearman_correlation)) * 50) + '%'};
        background: ${Number(gene.spearman_correlation) >= 0 ? '#176b87' : '#d97757'};
     ">
</div>
</div>

<p>
    ${Number(gene.spearman_correlation) >= 0
        ? "Positive correlation"
        : "Negative correlation"}
</p>
            <p><strong>Adjusted p-value:</strong> ${Number(gene.adjusted_p_value).toExponential(3)}</p>
            <p><strong>Age association:</strong> ${gene.age_association || "Not available"}</p>
            <p><strong>Significance:</strong> ${gene.significance || "Not available"}</p>
        </div>
<div class="details-card">
    <h2>Research Interpretation</h2>

    <p>
        This gene shows a
        <strong>
            ${Number(gene.spearman_correlation) >= 0
                ? "positive"
                : "negative"}
            association
        </strong>
        with age.
    </p>

    <p>
        The correlation value is
        ${Number(gene.spearman_correlation).toFixed(4)}.
        This describes the direction and strength of the observed relationship.
    </p>

    <p>
        The adjusted p-value is
        ${Number(gene.adjusted_p_value).toExponential(3)}.
        It provides statistical evidence for the observed association.
    </p>

    <p>
        <strong>Note:</strong> This association does not prove that the gene causes aging.
    </p>
</div>
   <div class="details-card">
    <h2>Protein Information</h2>

    <p>
        <strong>Original RefSeq accession:</strong>
        ${gene.original_refseq_accession || gene.protein_accession || "Not available"}
    </p>

    ${
        gene.mapped_proteins && gene.mapped_proteins.length > 0
        ? gene.mapped_proteins.map(protein => `
            <div>
                <p>
                    <strong>UniProt accession:</strong>
                    <a href="${protein.source_url && !protein.source_url.includes('rest.uniprot.org') ? protein.source_url : `https://www.uniprot.org/uniprotkb/${protein.accession}/entry`}" target="_blank" rel="noopener noreferrer">
                        ${protein.accession}
                    </a>
                </p>

                <p><strong>Protein name:</strong>
                    ${protein.protein_name || "Not available"}
                </p>

                ${protein.sequence_length
                    ? `<p><strong>Sequence length:</strong>
                    ${protein.sequence_length} amino acids
                </p>`
                    : ""}

                ${protein.relationship_type
                    ? `<p><strong>Relationship:</strong>
                    ${protein.relationship_type}
                </p>`
                    : ""}
            </div>
        `).join("")
        : "<p>No mapped protein available.</p>"
    }
</div>

        ${compoundsSection}

        <button id="back-button">Back to Gene Ranking</button>

    </div>
`;

document.getElementById("back-button").addEventListener("click", () => {
    location.reload();
});
 } catch (error) {
        app.innerHTML = `<p>Error: ${error.message}</p>`;
    }
});
});

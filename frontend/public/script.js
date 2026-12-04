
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
            <h2 class="section-title">Gene Ranking</h2>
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
                ? `${filteredGenes.length} gene(s) found.`
                : "No matching genes found.";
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

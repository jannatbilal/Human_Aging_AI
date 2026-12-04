
const express = require("express");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 5000;
const API_URL = process.env.API_URL || "http://127.0.0.1:8000";

// Serve frontend files
app.use(express.static(path.join(__dirname, "public")));

// Connect to Person 2's FastAPI backend
app.get("/api/gene-candidates/statistics", async (req, res) => {
    try {
        const response = await fetch(
            `${API_URL}/gene-candidates/statistics`
        );

        if (!response.ok) {
            return res.status(response.status).json({
                error: "Backend request failed"
            });
        }

        const data = await response.json();
        res.json(data);

    } catch (error) {
        console.error("API connection error:", error.message);
        res.status(500).json({
            error: "Could not connect to Person 2's backend"
        });
    }
});

app.get("/api/gene-candidates/ranking", async (req, res) => {
    try {
        const response = await fetch(
            `${API_URL}/gene-candidates/ranking`
        );

        if (!response.ok) {
            return res.status(response.status).json({
                error: "Unable to fetch gene rankings"
            });
        }

        const data = await response.json();
        res.json(data);

    } catch (error) {
        console.error("Ranking API error:", error.message);

        res.status(500).json({
            error: "Could not connect to ranking API"
        });
    }
});
app.get("/api/genes/:symbol/aging-analysis", async (req, res) => {
    try {
        const symbol = encodeURIComponent(req.params.symbol);

        const response = await fetch(
            `${API_URL}/genes/${symbol}/aging-analysis`
        );

        if (!response.ok) {
            return res.status(response.status).json({
                error: "Gene details not found"
            });
        }

        const data = await response.json();
        res.json(data);

    } catch (error) {
        console.error("Gene details API error:", error.message);

        res.status(500).json({
            error: "Could not connect to gene details API"
        });
    }
});
app.get("/api/gene-candidates/:symbol/details", async (req, res) => {
    try {
        const symbol = encodeURIComponent(req.params.symbol);

        const response = await fetch(
            `${API_URL}/gene-candidates/${symbol}/details`
        );

        const data = await response.json();

        if (!response.ok) {
            return res.status(response.status).json(data);
        }

        res.json(data);

    } catch (error) {
        console.error("Protein details error:", error.message);

        res.status(500).json({
            error: "Could not load protein details"
        });
    }
});
app.get("/api/genes/:symbol/prioritized-compounds", async (req, res) => {
    try {
        const symbol = encodeURIComponent(req.params.symbol);

        const response = await fetch(
            `${API_URL}/genes/${symbol}/prioritized-compounds`
        );

        const data = await response.json();

        if (!response.ok) {
            return res.status(response.status).json(data);
        }

        res.json(data);

    } catch (error) {
        console.error("Prioritized compounds API error:", error.message);

        res.status(500).json({
            error: "Could not connect to prioritized compounds API"
        });
    }
});

app.get("/api/compounds/gene/:symbol", async (req, res) => {
    try {
        const symbol = encodeURIComponent(req.params.symbol);

        const response = await fetch(
            `${API_URL}/compounds/gene/${symbol}`
        );

        const data = await response.json();

        if (!response.ok) {
            return res.status(response.status).json(data);
        }

        res.json(data);

    } catch (error) {
        console.error("Gene compounds API error:", error.message);

        res.status(500).json({
            error: "Could not connect to gene compounds API"
        });
    }
});

app.listen(PORT, "0.0.0.0", () => {
    console.log(`Frontend running at http://localhost:${PORT}`);
});

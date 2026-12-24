/* ==========================================================================
   Human Aging AI — local development front end
   --------------------------------------------------------------------------
   Serves public/ and forwards every /api/* call to the FastAPI backend,
   with the same path rewrite Netlify uses in production:

       /api/<anything>  ->  <API_URL>/<anything>

   One generic proxy replaces the six hand-written routes of the old file,
   so a new backend endpoint needs no change here.

       node server.js
       API_URL=http://127.0.0.1:8000 PORT=5000 node server.js
   ========================================================================== */

const express = require("express");
const path = require("path");

const app = express();
const PORT = Number(process.env.PORT) || 5000;
const API_URL = (process.env.API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
const TIMEOUT_MS = Number(process.env.API_TIMEOUT) || 30000;

/* Static front end ---------------------------------------------------------- */
app.use(express.static(path.join(__dirname, "public"), { extensions: ["html"] }));

/* Pass the body through untouched; the backend parses it, not us. */
app.use("/api", express.raw({ type: "*/*", limit: "2mb" }));

/* Generic API proxy --------------------------------------------------------- */
app.all(/^\/api\/(.*)$/, async (req, res) => {
    const suffix = req.params[0] || "";
    const query = req.originalUrl.includes("?")
        ? req.originalUrl.slice(req.originalUrl.indexOf("?"))
        : "";
    const target = `${API_URL}/${suffix}${query}`;

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

    try {
        const headers = { Accept: req.get("accept") || "application/json" };
        if (req.get("content-type")) headers["Content-Type"] = req.get("content-type");

        /* The sign-in token. Without this the backend sees every request as
           coming from nobody, and every protected route answers 401 even
           though the browser sent a perfectly good token. Only this header
           is forwarded: cookies and the rest stay on this side. */
        if (req.get("authorization")) headers.Authorization = req.get("authorization");

        const hasBody = !["GET", "HEAD"].includes(req.method);

        const upstream = await fetch(target, {
            method: req.method,
            headers,
            body: hasBody && req.body && req.body.length ? req.body : undefined,
            signal: controller.signal
        });

        const text = await upstream.text();
        res.status(upstream.status);
        res.set("Content-Type", upstream.headers.get("content-type") || "application/json");
        res.send(text);
    } catch (error) {
        const aborted = error.name === "AbortError";
        console.error(`[proxy] ${req.method} ${target} — ${error.message}`);
        res.status(aborted ? 504 : 502).json({
            detail: aborted
                ? `The backend at ${API_URL} did not answer within ${TIMEOUT_MS / 1000} seconds.`
                : `Could not reach the backend at ${API_URL}. Is uvicorn running?`
        });
    } finally {
        clearTimeout(timer);
    }
});

/* Single-page fallback ------------------------------------------------------ */
app.use((req, res) => {
    res.sendFile(path.join(__dirname, "public", "index.html"));
});

app.listen(PORT, "0.0.0.0", () => {
    console.log(`Frontend  http://localhost:${PORT}`);
    console.log(`API proxy /api/*  ->  ${API_URL}`);
});

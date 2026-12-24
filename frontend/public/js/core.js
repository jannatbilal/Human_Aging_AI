/* ==========================================================================
   Human Aging AI — core.js
   --------------------------------------------------------------------------
   Helpers, the API layer and shared state.
   Escaping, formatting, fetch with a timeout, the 85 scored records
   recovered from FINAL_GENE_DATA, and the one state object the views read.
   ========================================================================== */

"use strict";

/* ==========================================================================
   1. Helpers
   ========================================================================== */

/** Escape text before it goes into innerHTML. Used on EVERY value. */
function esc(value) {
    if (value === null || value === undefined) return "";
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

/** Only allow http(s) links through to an href. Anything else is dropped. */
function safeUrl(value) {
    if (!value) return "";
    var raw = String(value).trim();
    if (!/^https?:\/\//i.test(raw)) return "";
    return esc(raw);
}

/** A link element, or plain text when the URL is not usable. */
function link(url, label) {
    var href = safeUrl(url);
    if (!href) return esc(label || "Not available");
    return '<a href="' + href + '" target="_blank" rel="noopener noreferrer">' + esc(label || "Source") + "</a>";
}

function num(value, digits) {
    var n = Number(value);
    if (!isFinite(n)) return "—";
    return n.toFixed(digits === undefined ? 2 : digits);
}

function sci(value) {
    var n = Number(value);
    if (!isFinite(n)) return "—";
    return n.toExponential(3);
}

function signed(value, digits) {
    var n = Number(value);
    if (!isFinite(n)) return "—";
    return (n >= 0 ? "+" : "\u2212") + Math.abs(n).toFixed(digits === undefined ? 3 : digits);
}

function pct(part, whole) {
    if (!whole) return 0;
    return Math.max(0, Math.min(100, (part / whole) * 100));
}

/** Class for an evidence-type chip. */
function evidenceClass(evidence) {
    var key = String(evidence || "").toLowerCase();
    if (key.indexOf("direct") === 0) return "chip--direct";
    if (key.indexOf("functional") === 0) return "chip--functional";
    if (key.indexOf("screening") === 0) return "chip--screening";
    if (key.indexOf("computational") === 0) return "chip--computational";
    if (key.indexOf("indirect") === 0) return "chip--indirect";
    return "chip--neutral";
}

function evidenceChip(evidence) {
    if (!evidence) return "";
    return '<span class="chip ' + evidenceClass(evidence) + '">' + esc(evidence) + "</span>";
}

/** Source files store some compound names with underscores (OLEANOLIC_ACID).
    Only the separator is changed for display; the name itself is untouched. */
function compoundName(value) {
    return String(value || "").replace(/_/g, " ");
}

/** Short, honest label for a review status + proof level pair. */
function statusChip(reviewStatus, proofLevel) {
    if (reviewStatus === "approved") {
        return '<span class="chip chip--approved">Approved</span>';
    }
    if (proofLevel === "source_claim_unverified") {
        return '<span class="chip chip--unverified">Source claim unverified</span>';
    }
    if (reviewStatus === "rejected") {
        return '<span class="chip chip--neutral">Rejected</span>';
    }
    return '<span class="chip chip--pending">Pending / under review</span>';
}

function toast(message, kind) {
    var host = document.getElementById("toasts");
    if (!host) return;
    var node = document.createElement("div");
    node.className = "toast" + (kind === "error" ? " toast--error" : "");
    node.innerHTML =
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">' +
        (kind === "error" ? '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>' : '<path d="M5 12l5 5 9-10"/>') +
        "</svg><span>" + esc(message) + "</span>";
    host.appendChild(node);
    window.setTimeout(function () {
        node.style.transition = "opacity .3s ease";
        node.style.opacity = "0";
        window.setTimeout(function () { node.remove(); }, 320);
    }, 4200);
}

/* ==========================================================================
   2. API
   ========================================================================== */

var API_TIMEOUT = 20000;

function request(path, options) {
    var controller = typeof AbortController !== "undefined" ? new AbortController() : null;
    var timer = window.setTimeout(function () { if (controller) controller.abort(); }, API_TIMEOUT);

    var config = Object.assign({ signal: controller ? controller.signal : undefined }, options || {});

    return fetch(path, config)
        .then(function (response) {
            return response.text().then(function (text) {
                var payload = null;
                try { payload = text ? JSON.parse(text) : null; } catch (e) { payload = null; }

                if (!response.ok) {
                    var detail = payload && payload.detail
                        ? (typeof payload.detail === "string" ? payload.detail : JSON.stringify(payload.detail))
                        : "Request failed with status " + response.status;
                    var error = new Error(detail);
                    error.status = response.status;

                    /* A 401 while a token was sent means the token is no
                       longer good — expired, or the account was disabled.
                       Drop it, so the interface stops offering actions that
                       will keep failing. */
                    if (response.status === 401 && session.token) {
                        clearSession();
                        if (typeof renderAccount === "function") renderAccount();
                    }
                    throw error;
                }
                if (payload === null && text) {
                    throw new Error("The server replied with something that is not JSON.");
                }
                return payload;
            });
        })
        .catch(function (error) {
            if (error.name === "AbortError") {
                throw new Error("The backend did not answer within 20 seconds.");
            }
            throw error;
        })
        .then(function (value) {
            window.clearTimeout(timer);
            return value;
        }, function (error) {
            window.clearTimeout(timer);
            throw error;
        });
}

/* Sign-in ------------------------------------------------------------------

   The token is kept in sessionStorage, not localStorage: it is cleared when
   the tab closes, so a token left behind on a shared or lab machine stops
   working as soon as the browser window goes. */

var TOKEN_KEY = "hai.token";
var USER_KEY = "hai.user";

var session = {
    token: null,
    user: null,          /* {user_id, email, full_name, role} */
    available: null      /* null until /auth/status answers */
};

function loadSession() {
    try {
        session.token = window.sessionStorage.getItem(TOKEN_KEY) || null;
        var raw = window.sessionStorage.getItem(USER_KEY);
        session.user = raw ? JSON.parse(raw) : null;
    } catch (e) {
        /* Private browsing can refuse storage. Sign-in then lasts for the
           page view only, which still works. */
        session.token = null;
        session.user = null;
    }
}

function saveSession(token, user) {
    session.token = token;
    session.user = user;
    try {
        window.sessionStorage.setItem(TOKEN_KEY, token);
        window.sessionStorage.setItem(USER_KEY, JSON.stringify(user));
    } catch (e) { /* kept in memory only */ }
}

function clearSession() {
    session.token = null;
    session.user = null;
    try {
        window.sessionStorage.removeItem(TOKEN_KEY);
        window.sessionStorage.removeItem(USER_KEY);
    } catch (e) { /* nothing to clear */ }
}

function isSignedIn() { return !!session.token && !!session.user; }

/** True when the signed-in person may submit and review. */
function canReview() {
    return isSignedIn() && (session.user.role === "reviewer" || session.user.role === "admin");
}

function authHeaders(base) {
    var headers = Object.assign({}, base || {});
    if (session.token) headers.Authorization = "Bearer " + session.token;
    return headers;
}

function getJson(path) {
    return request(path, { headers: authHeaders({ Accept: "application/json" }) });
}

function postJson(path, body) {
    return request(path, {
        method: "POST",
        headers: authHeaders({ "Content-Type": "application/json", Accept: "application/json" }),
        body: body === undefined ? undefined : JSON.stringify(body)
    });
}

/* ==========================================================================
   3. Derived data
   ========================================================================== */

/** Every scored gene-compound record (85), recovered from FINAL_GENE_DATA. */
var ALL_RECORDS = (function () {
    var byRank = {};
    Object.keys(FINAL_GENE_DATA).forEach(function (symbol) {
        (FINAL_GENE_DATA[symbol].compounds || []).forEach(function (record) {
            byRank[record.rank] = record;
        });
    });
    return Object.keys(byRank)
        .map(function (key) { return byRank[key]; })
        .sort(function (a, b) { return a.rank - b.rank; });
})();

/** The six parts of the published score, with their maximums. */
var SCORE_PARTS = [
    { key: "geneScore",     max: 20, label: "Gene importance",          hint: "Correlation rank plus presence in the v3 SHAP top-100" },
    { key: "evidenceScore", max: 35, label: "Evidence strength",        hint: "Direct binding 35, functional 28, down to indirect 4" },
    { key: "lifespanScore", max: 20, label: "Lifespan / aging evidence", hint: "Measured lifespan or healthspan effect in model organisms" },
    { key: "aiPoints",      max: 10, label: "AI chemical score",        hint: "RDKit QSAR similarity. Scaffold-split ROC-AUC 0.561 — treat with care" },
    { key: "proofScore",    max: 10, label: "Proof completeness",       hint: "A verified source beats an unverified claim" },
    { key: "proteinScore",  max:  5, label: "Protein features",         hint: "A verified reviewed UniProt sequence exists" }
];

var PUBLISHED_WEIGHTS = SCORE_PARTS.map(function (part) { return part.max; });

/* Application state ------------------------------------------------------- */

var state = {
    stats: null,
    genes: [],
    loaded: false,
    loadError: null,
    offline: false,          /* true when the embedded snapshot is in use */
    /* gene ranking controls */
    search: "",
    direction: "all",
    sort: "default",
    /* score explorer */
    weights: PUBLISHED_WEIGHTS.slice(),
    /* prioritization table */
    recordFilter: "all",
    /* submit form */
    submitting: false
};

/* ==========================================================================
   4. Views
   ========================================================================== */

var app = document.getElementById("app");

/* Database status ---------------------------------------------------------
   What the indicator knows. Filled in by boot() from the outcome of the
   requests it makes anyway, so every field is something that actually
   happened rather than a label. Read back by the details panel. */
var dbInfo = {
    mode: "wait",        /* wait | live | down                    */
    message: "",         /* the error, when there is one          */
    checkedAt: null,     /* Date of the last attempt              */
    genes: null,         /* rows returned by the ranking endpoint */
    stats: null,         /* the statistics payload                */
    endpoint: ""         /* where the request went                */
};

/** Sets the sidebar's database indicator.

    Called by boot() with the outcome of the request that loads the gene
    ranking. There is no separate ping: what the badge says is what actually
    happened on that request.

    @param {string} mode  "live" or "down"
    @param {string} note  the error message, or a short summary */
function setDbStatus(mode, note) {
    dbInfo.mode = mode;
    dbInfo.message = note || "";
    dbInfo.checkedAt = new Date();
    dbInfo.endpoint = window.location.origin + "/api/gene-candidates/ranking";

    var box = document.getElementById("dbstat");
    var text = document.getElementById("dbstat-text");
    if (!box || !text) return;

    box.classList.remove("dbstat--wait", "dbstat--live", "dbstat--down");

    if (mode === "live") {
        box.classList.add("dbstat--live");
        text.textContent = "Database connected";
    } else {
        box.classList.add("dbstat--down");
        text.textContent = "Database not connected";
    }
    box.setAttribute("aria-expanded", "false");

    /* Announced to screen readers, which do not see colour or a dot. */
    var live = document.getElementById("dbstat-live");
    if (live) live.textContent = text.textContent;

    /* If the panel is open while the status changes, refresh what it shows. */
    if (document.getElementById("dbpop")) { closeDbDetails(); openDbDetails(); }
}

/** Opens the details panel under the indicator. */
function openDbDetails() {
    var host = document.getElementById("dbpop-host");
    var box = document.getElementById("dbstat");
    if (!host || !box) return;

    host.innerHTML = dbDetailsHtml();
    box.setAttribute("aria-expanded", "true");

    var close = document.getElementById("dbpop-close");
    if (close) close.addEventListener("click", closeDbDetails);
}

function closeDbDetails() {
    var host = document.getElementById("dbpop-host");
    var box = document.getElementById("dbstat");
    if (host) host.innerHTML = "";
    if (box) box.setAttribute("aria-expanded", "false");
}

function toggleDbDetails() {
    if (document.getElementById("dbpop")) closeDbDetails();
    else openDbDetails();
}

/** Builds the details panel that opens when the indicator is clicked. */
function dbDetailsHtml() {
    var live = dbInfo.mode === "live";

    function row(label, value) {
        return '<div class="dbpop__row"><dt>' + esc(label) + "</dt>" +
               '<dd class="mono">' + esc(value) + "</dd></div>";
    }

    var time = dbInfo.checkedAt
        ? dbInfo.checkedAt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })
        : "—";

    var rows =
        row("Status", live ? "Connected" : "Not connected") +
        row("Engine", "PostgreSQL") +
        row("Checked at", time) +
        row("Endpoint", dbInfo.endpoint || "—");

    if (live) {
        var s = dbInfo.stats || {};
        rows +=
            row("Genes loaded", dbInfo.genes === null ? "—" : String(dbInfo.genes)) +
            row("Significant", s.significant_genes === undefined ? "—" : String(s.significant_genes)) +
            row("Exploratory", s.exploratory_genes === undefined ? "—" : String(s.exploratory_genes));
    }

    var body = live
        ? '<p class="dbpop__note">These rows came back from the database on the ' +
          "request above. Nothing on the site is served from a stored copy.</p>"
        : '<p class="dbpop__note"><strong>Nothing is being shown.</strong> ' +
          "The site does not fall back to a stored copy, so no figure on screen " +
          "can be mistaken for live data.</p>" +
          '<p class="dbpop__err mono">' + esc(dbInfo.message || "No response from the API.") + "</p>";

    return '<div class="dbpop" id="dbpop" role="dialog" aria-label="Database connection">' +
        '<div class="dbpop__head">' +
        '<span class="dbstat__dot" aria-hidden="true"></span>' +
        "<strong>" + (live ? "Database connected" : "Database not connected") + "</strong>" +
        '<button class="dbpop__x" id="dbpop-close" type="button" aria-label="Close">&times;</button>' +
        "</div>" +
        "<dl class=\"dbpop__rows\">" + rows + "</dl>" +
        body +
        "</div>";
}

function pageHead(eyebrow, title, lead, actions) {
    return '<div class="pagehead"><div>' +
        '<div class="pagehead__eyebrow">' + esc(eyebrow) + "</div>" +
        '<h1 class="pagehead__title">' + esc(title) + "</h1>" +
        (lead ? '<p class="pagehead__lead">' + lead + "</p>" : "") +
        "</div>" +
        (actions ? '<div class="pagehead__actions">' + actions + "</div>" : "") +
        "</div>";
}

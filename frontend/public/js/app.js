/* ==========================================================================
   Human Aging AI — app.js
   --------------------------------------------------------------------------
   Routing, delegated events and boot.
   Loaded last, because it calls the view functions in the other files.
   ========================================================================== */

"use strict";

/* ==========================================================================
   5. Router
   ========================================================================== */

var VIEWS = {
    "dashboard": dashboardView,
    "genes": genesView,
    "age-prediction": agePredictionView,
    "protein-features": proteinFeaturesView,
    "prioritization": prioritizationView,
    "explorer": explorerView,
    "submit": submitView,
    "related-work": relatedWorkView,
    "limitations": limitationsView
};

function currentRoute() {
    var hash = String(window.location.hash || "").replace(/^#/, "");
    if (hash.indexOf("gene/") === 0) {
        return { view: "gene", symbol: decodeURIComponent(hash.slice(5)) };
    }
    if (hash === "gene-ranking") return { view: "genes" };
    return { view: VIEWS[hash] ? hash : "dashboard" };
}

function setNav(view) {
    var buttons = document.querySelectorAll("#nav .navlink");
    for (var i = 0; i < buttons.length; i++) {
        var target = buttons[i].getAttribute("data-view");
        var active = target === view || (view === "gene" && target === "genes");
        if (active) {
            buttons[i].setAttribute("aria-current", "page");
        } else {
            buttons[i].removeAttribute("aria-current");
        }
    }
}

function render() {
    var route = currentRoute();
    setNav(route.view);

    if (state.loadError) {
        app.innerHTML = errorView(state.loadError);
        return;
    }
    if (!state.loaded) return;   /* boot() renders once data arrives */

    if (route.view === "gene") {
        renderGeneDetail(route.symbol);
        window.scrollTo({ top: 0, behavior: "auto" });
        return;
    }

    app.innerHTML = VIEWS[route.view]();
    window.scrollTo({ top: 0, behavior: "auto" });

    if (route.view === "explorer") {
        renderWeights();
        renderRanking();
    }
    if (route.view === "submit") {
        if (state.evidenceIndex === undefined) state.evidenceIndex = 0;
        renderEvidenceChips(state.evidenceIndex);
        var form = document.getElementById("submit-form");
        if (form) form.addEventListener("submit", handleSubmitForm);
    }
}

function renderGeneDetail(symbol) {
    app.innerHTML = detailLoadingView(symbol);
    var encoded = encodeURIComponent(symbol);

    Promise.all([
        getJson("/api/genes/" + encoded + "/aging-analysis"),
        getJson("/api/gene-candidates/" + encoded + "/details").catch(function () { return null; }),
        getJson("/api/compounds/gene/" + encoded).catch(function () { return null; })
    ]).then(function (results) {
        /* The hash may have changed while we were waiting. */
        var route = currentRoute();
        if (route.view !== "gene" || route.symbol !== symbol) return;
        app.innerHTML = detailView(symbol, results[0], results[1], results[2]);
    }).catch(function (error) {
        app.innerHTML = '<div class="detailbar"><button type="button" class="backlink" data-back="1">' +
            '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>Back</button></div>' +
            '<section class="card"><h1 class="pagehead__title">' + esc(symbol) + "</h1>" +
            '<p class="note note--alert mt">' + esc(error.message || "This gene could not be loaded.") + "</p></section>";
    });
}

function go(view) {
    window.location.hash = "#" + view;
}

function openGene(symbol) {
    window.location.hash = "#gene/" + encodeURIComponent(symbol);
}

/* ==========================================================================
   6. Events and boot
   ========================================================================== */

/* One delegated click handler for the whole page: nothing can lose its
   listener when a view re-renders (the old build had that bug). */
document.addEventListener("click", function (event) {
    if (event.target.closest("#menu-toggle")) { setDrawer(!drawerOpen); return; }
    if (event.target.closest("#scrim")) { closeDrawer(); return; }

    /* Database status: the button toggles its details, a click anywhere
       outside the button or the panel closes them. */
    if (event.target.closest("#dbstat")) { toggleDbDetails(); return; }

    /* Account */
    if (event.target.closest("#signin-open")) { closeDrawer(); openSignIn(); return; }
    if (event.target.closest("#signout")) { signOut(); return; }
    if (event.target.closest("[data-signin-close]")) { closeSignIn(); return; }
    if (!event.target.closest("#dbpop")) { closeDbDetails(); }

    var geneBtn = event.target.closest("[data-gene]");
    if (geneBtn) { closeDrawer(); openGene(geneBtn.getAttribute("data-gene")); return; }

    var viewBtn = event.target.closest("[data-view]");
    if (viewBtn) { closeDrawer(); go(viewBtn.getAttribute("data-view")); return; }

    var back = event.target.closest("[data-back]");
    if (back) {
        if (window.history.length > 1) { window.history.back(); } else { go("genes"); }
        return;
    }

    var reset = event.target.closest("#weights-reset");
    if (reset) {
        state.weights = PUBLISHED_WEIGHTS.slice();
        renderWeights();
        renderRanking();
        return;
    }

    var evidenceBtn = event.target.closest("[data-evidence]");
    if (evidenceBtn) {
        state.evidenceIndex = Number(evidenceBtn.getAttribute("data-evidence"));
        renderEvidenceChips(state.evidenceIndex);
        return;
    }

    var filterBtn = event.target.closest("[data-record-filter]");
    if (filterBtn) {
        state.recordFilter = filterBtn.getAttribute("data-record-filter");
        render();
        return;
    }

    if (event.target.closest("#gene-clear")) {
        state.search = "";
        state.direction = "all";
        state.sort = "default";
        render();
        return;
    }

    if (event.target.closest("#retry")) {
        state.loadError = null;
        boot();
    }
});

document.addEventListener("input", function (event) {
    var target = event.target;

    if (target.id === "gene-search") {
        state.search = target.value;
        refreshGeneTable();
        return;
    }
    if (target.id === "quick-search") {
        state.search = target.value;
        if (target.value.trim()) go("genes");
        return;
    }
    if (target.hasAttribute && target.hasAttribute("data-weight")) {
        state.weights[Number(target.getAttribute("data-weight"))] = Number(target.value);
        renderWeights();
        renderRanking();
        var again = document.getElementById("w" + target.getAttribute("data-weight"));
        if (again) again.focus();
    }
});

document.addEventListener("change", function (event) {
    if (event.target.id === "gene-direction") { state.direction = event.target.value; refreshGeneTable(); }
    if (event.target.id === "gene-sort") { state.sort = event.target.value; refreshGeneTable(); }
});

/* Re-render only the table body, so typing does not steal focus. */
function refreshGeneTable() {
    var tbody = document.getElementById("gene-tbody");
    var count = document.getElementById("gene-count");
    if (!tbody) return;
    var list = filteredGenes();
    tbody.innerHTML = geneRowsHtml(list);
    if (count) count.textContent = list.length + " of " + state.genes.length + " genes";
}

/* Keyboard shortcut: "/" focuses the search box. */
document.addEventListener("keydown", function (event) {
    if (event.key !== "/" || event.metaKey || event.ctrlKey) return;
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    var box = document.getElementById("gene-search") || document.getElementById("quick-search");
    if (box) { event.preventDefault(); box.focus(); }
});

/* --- Mobile drawer ---------------------------------------------------------
   Below 860px the rail is off-canvas. It opens from the burger, and closes on
   a backdrop tap, Escape, any navigation, or a resize back to desktop.
   Focus moves into the drawer while it is open and returns to the burger
   afterwards, so the keyboard never lands on something it cannot see.      */

var drawerOpen = false;

function drawerParts() {
    return {
        rail: document.getElementById("rail"),
        scrim: document.getElementById("scrim"),
        burger: document.getElementById("menu-toggle")
    };
}

function setDrawer(open) {
    var p = drawerParts();
    if (!p.rail || !p.scrim || !p.burger) return;

    drawerOpen = open;
    p.rail.classList.toggle("is-open", open);
    p.burger.setAttribute("aria-expanded", open ? "true" : "false");
    p.burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    document.body.classList.toggle("is-locked", open);

    if (open) {
        p.scrim.hidden = false;
        /* One frame later, so the fade has a starting value to animate from. */
        window.requestAnimationFrame(function () { p.scrim.classList.add("is-open"); });
        var first = p.rail.querySelector(".navlink");
        if (first) first.focus();
    } else {
        p.scrim.classList.remove("is-open");
        window.setTimeout(function () { if (!drawerOpen) p.scrim.hidden = true; }, 280);
        if (document.activeElement && p.rail.contains(document.activeElement)) {
            p.burger.focus();
        }
    }
}

function closeDrawer() {
    if (drawerOpen) setDrawer(false);
}

/* Keep Tab inside the drawer while it is open. */
document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && document.getElementById("signin")) {
        closeSignIn();
        return;
    }

    /* Escape closes the database panel, whether or not the drawer is open. */
    if (event.key === "Escape" && document.getElementById("dbpop")) {
        closeDbDetails();
        var trigger = document.getElementById("dbstat");
        if (trigger) trigger.focus();
        return;
    }

    if (!drawerOpen) return;

    if (event.key === "Escape") {
        event.preventDefault();
        closeDrawer();
        return;
    }
    if (event.key !== "Tab") return;

    var rail = document.getElementById("rail");
    var burger = document.getElementById("menu-toggle");
    if (!rail) return;

    var focusable = [burger].concat(
        Array.prototype.slice.call(rail.querySelectorAll("button, a[href], input, select, textarea"))
    ).filter(function (el) { return el && !el.disabled && el.offsetParent !== null; });
    if (!focusable.length) return;

    var first = focusable[0];
    var last = focusable[focusable.length - 1];

    if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
    }
});

/* Back on a wide screen the rail is a normal column again, so reset. */
window.addEventListener("resize", function () {
    if (drawerOpen && window.innerWidth > 860) setDrawer(false);
}, { passive: true });

window.addEventListener("hashchange", render);

function boot() {
    app.innerHTML =
        '<div class="pagehead"><div><div class="pagehead__eyebrow">Research dashboard</div>' +
        '<h1 class="pagehead__title">Loading research data…</h1></div></div>' +
        '<div class="grid grid--stats">' +
        '<div class="skel skel--card"></div><div class="skel skel--card"></div><div class="skel skel--card"></div>' +
        '<div class="skel skel--card"></div><div class="skel skel--card"></div></div>';

    Promise.all([
        getJson("/api/gene-candidates/statistics"),
        getJson("/api/gene-candidates/ranking")
    ]).then(function (results) {
        state.stats = results[0] || {};
        state.genes = Array.isArray(results[1] && results[1].ranked_genes) ? results[1].ranked_genes : [];
        if (!state.genes.length) throw new Error("The gene ranking came back empty.");
        state.loaded = true;
        state.loadError = null;
        dbInfo.genes = state.genes.length;
        dbInfo.stats = state.stats;
        setDbStatus("live", state.genes.length + " genes loaded from the API");
        var counter = document.getElementById("nav-gene-count");
        if (counter) counter.textContent = state.genes.length;
        render();
    }).catch(function (error) {
        /* No backend, so nothing is shown.

           There used to be a fallback here: an embedded copy of the gene
           ranking stood in so the interface could still be reviewed. That is
           gone on purpose. A page that fills itself with a stored copy while
           the database is unreachable looks exactly like a working site, and
           the numbers on it can be read, quoted or screenshotted as if they
           came from the database. The only safe thing to show is that the
           database is not connected. */
        state.loadError = error.message || "The backend could not be reached.";
        state.loaded = false;
        state.stats = null;
        state.genes = [];
        setDbStatus("down", state.loadError);

        /* Blank the sidebar counts too. They are hard-coded in the markup,
           so left alone they would keep showing figures while the page says
           the database is unreachable. */
        ["nav-gene-count", "nav-compound-count"].forEach(function (id) {
            var el = document.getElementById(id);
            if (el) el.textContent = "—";
        });

        /* The assistant answers from the same stored copy, so it goes too. */
        var fab = document.querySelector(".asst-fab");
        if (fab) fab.hidden = true;
        var panel = document.querySelector(".asst-panel");
        if (panel) { panel.hidden = true; panel.classList.remove("is-open"); }

        app.innerHTML = errorView(state.loadError);
    });
}

assistantInit();
accountInit();
boot();

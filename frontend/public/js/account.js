/* ==========================================================================
   Account — sign in, sign out, and what the signed-in person may do
   ==========================================================================

   The website is readable without an account: the dashboard, the ranking,
   the scores and the assistant all work for a visitor. Signing in is what
   adds the ability to submit evidence and to approve or reject records.

   Nothing here decides what is allowed. The browser only shows or hides
   controls; every protected route is checked again by the backend, so a
   hidden button is a courtesy, not the security.
   ========================================================================== */

/** Draws the account box in the sidebar, for whichever state we are in. */
function renderAccount() {
    var host = document.getElementById("account");
    if (!host) return;

    if (session.available === false) {
        host.innerHTML =
            '<div class="acct acct--off" title="AUTH_SECRET is not set on the backend">' +
            '<span class="acct__icon" aria-hidden="true">&#9679;</span>' +
            "<span>Sign-in unavailable</span></div>";
        return;
    }

    if (!isSignedIn()) {
        host.innerHTML =
            '<button class="acct acct--in" id="signin-open" type="button">' +
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
            'stroke-width="2" aria-hidden="true">' +
            '<path d="M15 3h4a2 2 0 012 2v14a2 2 0 01-2 2h-4M10 17l5-5-5-5M15 12H3"/></svg>' +
            "<span>Sign in</span></button>";
        return;
    }

    var user = session.user;
    var initial = (user.full_name || user.email || "?").trim().charAt(0).toUpperCase();

    host.innerHTML =
        '<div class="acct acct--on">' +
        '<span class="acct__avatar" aria-hidden="true">' + esc(initial) + "</span>" +
        '<span class="acct__who">' +
        '<span class="acct__name">' + esc(user.full_name || user.email) + "</span>" +
        '<span class="acct__role">' + esc(user.role) + "</span>" +
        "</span>" +
        '<button class="acct__out" id="signout" type="button" title="Sign out" aria-label="Sign out">' +
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
        'stroke-width="2" aria-hidden="true">' +
        '<path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9"/></svg>' +
        "</button></div>";
}

/** The sign-in dialog. */
function openSignIn() {
    if (document.getElementById("signin")) return;

    var wrap = document.createElement("div");
    wrap.className = "modal";
    wrap.id = "signin";
    wrap.innerHTML =
        '<div class="modal__scrim" data-signin-close></div>' +
        '<div class="modal__card" role="dialog" aria-modal="true" aria-labelledby="signin-title">' +
        '<div class="modal__head">' +
        '<h2 class="modal__title" id="signin-title">Sign in</h2>' +
        '<button class="modal__x" type="button" data-signin-close aria-label="Close">&times;</button>' +
        "</div>" +
        '<p class="modal__lead">Reviewing and submitting evidence needs an account. ' +
        "Accounts are created by the project administrator; there is no public sign-up.</p>" +
        '<form id="signin-form" autocomplete="on">' +
        '<label class="field"><span class="field__label">Email</span>' +
        '<input class="input" type="email" id="signin-email" name="email" ' +
        'autocomplete="username" required></label>' +
        '<label class="field"><span class="field__label">Password</span>' +
        '<input class="input" type="password" id="signin-password" name="password" ' +
        'autocomplete="current-password" required></label>' +
        '<p class="modal__error" id="signin-error" hidden></p>' +
        '<div class="modal__foot">' +
        '<button class="btn btn--ghost" type="button" data-signin-close>Cancel</button>' +
        '<button class="btn btn--primary" type="submit" id="signin-submit">Sign in</button>' +
        "</div></form></div>";

    document.body.appendChild(wrap);
    document.body.classList.add("no-scroll");

    var email = document.getElementById("signin-email");
    if (email) email.focus();

    document.getElementById("signin-form").addEventListener("submit", submitSignIn);
}

function closeSignIn() {
    var node = document.getElementById("signin");
    if (node) node.remove();
    document.body.classList.remove("no-scroll");
}

function signInError(message) {
    var box = document.getElementById("signin-error");
    if (!box) return;
    box.textContent = message;
    box.hidden = false;
}

function submitSignIn(event) {
    event.preventDefault();

    var button = document.getElementById("signin-submit");
    var box = document.getElementById("signin-error");
    if (box) box.hidden = true;

    var email = (document.getElementById("signin-email") || {}).value || "";
    var password = (document.getElementById("signin-password") || {}).value || "";

    button.disabled = true;
    button.textContent = "Signing in…";

    postJson("/api/auth/login", { email: email.trim(), password: password })
        .then(function (payload) {
            saveSession(payload.access_token, payload.user);
            closeSignIn();
            renderAccount();
            toast("Signed in as " + (payload.user.full_name || payload.user.email));
            render();                       /* screens that depend on the role */
        })
        .catch(function (error) {
            signInError(error.message || "Sign-in failed.");
            button.disabled = false;
            button.textContent = "Sign in";
            var field = document.getElementById("signin-password");
            if (field) { field.value = ""; field.focus(); }
        });
}

function signOut() {
    /* Told to the backend so the action is logged on its side, but the token
       is signed and self-contained: discarding it here is what ends the
       session, so this works even if the request fails. */
    postJson("/api/auth/logout").catch(function () { /* nothing to recover */ });
    clearSession();
    renderAccount();
    toast("Signed out");
    render();
}

/** Asks the backend whether signing in is possible, and restores a session
    from this tab's storage if one is there. */
function accountInit() {
    loadSession();
    renderAccount();

    getJson("/api/auth/status")
        .then(function (status) {
            session.available = !!status.sign_in_available;
            if (!session.available) clearSession();
            renderAccount();
        })
        .catch(function () {
            /* The backend is unreachable; the database banner already says
               so, and the account box stays as it is. */
        });

    /* A token kept in this tab may have expired while the tab was closed.
       Ask who it belongs to; a 401 clears it through request(). */
    if (session.token) {
        getJson("/api/auth/me")
            .then(function (payload) {
                if (payload && payload.user) {
                    saveSession(session.token, payload.user);
                } else {
                    clearSession();
                }
                renderAccount();
                render();
            })
            .catch(function () { renderAccount(); });
    }
}

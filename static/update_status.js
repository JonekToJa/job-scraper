// Job Application Tracker — front-end interactions (vanilla JS, no dependencies).

function postJSON(url, body) {
    return fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });
}

document.addEventListener("DOMContentLoaded", function () {
    const currentStatus = document.body.dataset.currentStatus || "all";
    const pendingApply = []; // jobs whose link was clicked, awaiting "did you apply?"

    function rowFor(id) {
        return document.querySelector('tr[data-id="' + id + '"]');
    }
    function selectFor(id) {
        return document.querySelector('.status-select[data-id="' + id + '"]');
    }

    // Recolour the dropdown to match its value (uses the status-<value> classes).
    function paintSelect(sel) {
        sel.className = "status-select status-" + sel.value;
    }

    // Remove a row if its new status no longer belongs in the current view.
    function reconcileRow(id, status) {
        const row = rowFor(id);
        if (!row) return;
        if (currentStatus === "all") {
            if (status === "blacklisted") row.remove(); // active board hides blacklisted
        } else if (currentStatus !== "expired" && status !== currentStatus) {
            row.remove(); // moved out of the stage you're viewing
        }
    }

    function setStatus(id, status, sel) {
        return postJSON("/offer_status", { offer_id: Number(id), status: status }).then(function (r) {
            if (!r.ok) { alert("Could not update status."); return; }
            if (sel) { sel.value = status; paintSelect(sel); }
            reconcileRow(id, status);
        });
    }

    // --- status dropdown ---
    document.querySelectorAll(".status-select").forEach(function (sel) {
        paintSelect(sel);
        sel.addEventListener("change", function () {
            setStatus(this.dataset.id, this.value, this);
        });
    });

    // --- blacklist button ---
    document.querySelectorAll(".blacklist-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
            setStatus(this.dataset.id, "blacklisted", selectFor(this.dataset.id));
        });
    });

    // --- notes (save on change/blur) ---
    document.querySelectorAll(".notes-input").forEach(function (inp) {
        inp.addEventListener("change", function () {
            postJSON("/offer_notes", { offer_id: Number(this.dataset.id), notes: this.value });
        });
    });

    // --- title link: mark visited now, ask "did you apply?" when you return ---
    document.querySelectorAll(".offer-link").forEach(function (a) {
        a.addEventListener("click", function () {
            const id = this.dataset.id;
            const title = this.dataset.title;
            postJSON("/offer_visit", { offer_id: Number(id) }).then(function () {
                const sel = selectFor(id);
                if (sel && (sel.value === "new" || sel.value === "interested")) {
                    sel.value = "visited";
                    paintSelect(sel);
                }
            });
            pendingApply.push({ id: id, title: title });
        });
    });

    window.addEventListener("focus", function () {
        while (pendingApply.length) {
            const job = pendingApply.shift();
            if (confirm('Did you apply to "' + job.title + '"?')) {
                setStatus(job.id, "applied", selectFor(job.id));
            }
        }
    });
});

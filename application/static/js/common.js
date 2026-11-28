async function api(path, options = {}) {
    const config = {
        headers: { "Content-Type": "application/json" },
        ...options
    };
    if (config.body && typeof config.body !== "string") {
        config.body = JSON.stringify(config.body);
    }
    const response = await fetch(path, config);
    let data = {};
    try {
        data = await response.json();
    } catch (error) {
        data = { error: "Unexpected response from server" };
    }
    return { ok: response.ok, status: response.status, data };
}

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, function (character) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[character];
    });
}

function badge(status) {
    return '<span class="badge ' + escapeHtml(status) + '">' + escapeHtml(status) + "</span>";
}

function showToast(message, isError = false) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.className = "toast visible" + (isError ? " error" : "");
    window.clearTimeout(showToast.timer);
    showToast.timer = window.setTimeout(function () {
        toast.className = "toast";
    }, 3500);
}

function renderStats(stats, prefix = "stat") {
    document.getElementById(prefix + "-total").textContent = stats.total_slots;
    ["Available", "Reserved", "Occupied", "Maintenance"].forEach(function (status) {
        const key = prefix + "-" + status.toLowerCase();
        const element = document.getElementById(key);
        if (element) element.textContent = stats[status];
    });
}

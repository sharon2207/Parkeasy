let selectedRate = 0;

document.addEventListener("DOMContentLoaded", function () {
    loadStats();
    loadSlots();

    document.getElementById("apply-filters").addEventListener("click", loadSlots);
    document.getElementById("clear-filters").addEventListener("click", function () {
        document.getElementById("filter-vehicle-type").value = "";
        document.getElementById("filter-status").value = "";
        document.getElementById("filter-slot-id").value = "";
        loadSlots();
    });

    document.getElementById("close-booking-modal").addEventListener("click", closeModal);
    document.getElementById("booking-modal").addEventListener("click", function (event) {
        if (event.target === this) closeModal();
    });
    document.getElementById("modal-vehicle-type").addEventListener("change", updateEstimate);
    document.getElementById("modal-duration").addEventListener("input", updateEstimate);
    document.getElementById("booking-form").addEventListener("submit", submitBooking);
});

async function loadStats() {
    const result = await api("/api/stats");
    if (result.ok) renderStats(result.data);
}

async function loadSlots() {
    const params = new URLSearchParams();
    const vehicleType = document.getElementById("filter-vehicle-type").value;
    const status = document.getElementById("filter-status").value;
    const slotId = document.getElementById("filter-slot-id").value.trim();
    if (vehicleType) params.set("vehicle_type", vehicleType);
    if (status) params.set("status", status);
    if (slotId) params.set("slot_id", slotId);

    const query = params.toString();
    const result = await api("/api/slots" + (query ? "?" + query : ""));
    const grid = document.getElementById("slot-grid");
    if (!result.ok) {
        grid.innerHTML = '<div class="empty-state">Could not load parking slots.</div>';
        return;
    }

    const slots = result.data.slots;
    document.getElementById("slot-count").textContent = slots.length + " slot(s) found";
    if (slots.length === 0) {
        grid.innerHTML = '<div class="empty-state" id="no-slots-message">No slots match the selected filters.</div>';
        return;
    }

    grid.innerHTML = slots.map(function (slot) {
        const canBook = slot.status === "Available";
        const button = canBook
            ? '<button class="btn-primary" id="book-' + slot.slot_id + '" data-slot="' + slot.slot_id + '" data-rate="' + slot.hourly_rate + '" data-type="' + slot.slot_type + '">Book now</button>'
            : '<button class="btn-ghost" disabled id="book-' + slot.slot_id + '">Not available</button>';
        const extra = slot.active_booking_id ? "<div class=\"slot-meta\">Booking: " + escapeHtml(slot.active_booking_id) + "</div>" : "";
        return '<article class="slot-card status-' + escapeHtml(slot.status) + '" id="slot-' + escapeHtml(slot.slot_id) + '">' +
            '<div class="slot-top"><span class="slot-id">' + escapeHtml(slot.slot_id) + "</span>" + badge(slot.status) + "</div>" +
            '<div class="slot-meta"><strong>' + escapeHtml(slot.slot_type) + "</strong> · " + escapeHtml(slot.floor) + "</div>" +
            '<div class="slot-meta">₹' + slot.hourly_rate + " / hour</div>" + extra + button + "</article>";
    }).join("");

    grid.querySelectorAll("button[data-slot]").forEach(function (button) {
        button.addEventListener("click", function () {
            openModal(button.dataset.slot, Number(button.dataset.rate), button.dataset.type);
        });
    });
}

function openModal(slotId, rate, vehicleType) {
    selectedRate = rate;
    document.getElementById("modal-slot-id").value = slotId;
    document.getElementById("modal-slot-label").textContent = slotId;
    document.getElementById("modal-rate-label").textContent = "₹" + rate;
    document.getElementById("modal-vehicle-type").value = vehicleType;
    document.getElementById("modal-vehicle-no").value = "";
    document.getElementById("modal-duration").value = "2";
    document.getElementById("booking-error").textContent = "";
    document.getElementById("booking-error").classList.remove("visible");
    updateEstimate();
    document.getElementById("booking-modal").classList.remove("hidden");
    document.getElementById("modal-vehicle-no").focus();
}

function closeModal() {
    document.getElementById("booking-modal").classList.add("hidden");
}

function updateEstimate() {
    const duration = Number(document.getElementById("modal-duration").value);
    const valid = Number.isInteger(duration) && duration >= 1 && duration <= 12;
    document.getElementById("modal-estimate").value = "₹" + (valid ? selectedRate * duration : 0);
}

async function submitBooking(event) {
    event.preventDefault();
    const errorBox = document.getElementById("booking-error");
    const vehicleNo = document.getElementById("modal-vehicle-no").value.trim().toUpperCase().replace(/\s/g, "");
    const duration = Number(document.getElementById("modal-duration").value);

    if (!/^[A-Z]{2}\d{2}[A-Z]{2}\d{4}$/.test(vehicleNo)) {
        showError(errorBox, "Enter a valid registration number, e.g. KA03AB1234.");
        return;
    }
    if (!Number.isInteger(duration) || duration < 1 || duration > 12) {
        showError(errorBox, "Duration must be a whole number between 1 and 12 hours.");
        return;
    }

    const payload = {
        slot_id: document.getElementById("modal-slot-id").value,
        vehicle_type: document.getElementById("modal-vehicle-type").value,
        vehicle_no: vehicleNo,
        duration_hours: duration
    };
    const submitButton = document.getElementById("submit-booking");
    submitButton.disabled = true;
    const result = await api("/api/bookings", { method: "POST", body: payload });
    submitButton.disabled = false;

    if (!result.ok) {
        showError(errorBox, result.data.error || "Booking could not be created.");
        return;
    }

    closeModal();
    document.getElementById("booking-id").textContent = result.data.booking.booking_id;
    document.getElementById("booking-confirmation").classList.add("visible");
    showToast("Booking confirmed: " + result.data.booking.booking_id);
    await Promise.all([loadStats(), loadSlots()]);
}

function showError(element, message) {
    element.textContent = message;
    element.classList.add("visible");
}

document.addEventListener("DOMContentLoaded", function () {
    loadAdminData();
});

async function loadAdminData() {
    const statsResult = await api("/api/stats");
    if (statsResult.ok) {
        renderStats(statsResult.data, "admin-stat");
        document.getElementById("admin-updated").textContent = "Updated " + new Date().toLocaleTimeString();
    }

    const slotsResult = await api("/api/slots");
    const slotsBody = document.getElementById("admin-slots-body");
    if (slotsResult.ok) {
        slotsBody.innerHTML = slotsResult.data.slots.map(function (slot) {
            const options = ["Available", "Reserved", "Occupied", "Maintenance"].map(function (status) {
                const selected = status === slot.status ? " selected" : "";
                return '<option value="' + status + '"' + selected + ">" + status + "</option>";
            }).join("");
            return '<tr id="admin-row-' + escapeHtml(slot.slot_id) + '">' +
                "<td><strong>" + escapeHtml(slot.slot_id) + "</strong></td>" +
                "<td>" + escapeHtml(slot.slot_type) + "</td>" +
                "<td>" + badge(slot.status) + "</td>" +
                '<td><select id="status-' + escapeHtml(slot.slot_id) + '">' + options + "</select></td>" +
                '<td><input type="number" min="1" max="500" id="rate-' + escapeHtml(slot.slot_id) + '" value="' + slot.hourly_rate + '"></td>' +
                '<td><button class="btn-primary" id="save-' + escapeHtml(slot.slot_id) + '" data-slot="' + escapeHtml(slot.slot_id) + '">Save</button></td></tr>';
        }).join("");

        slotsBody.querySelectorAll("button[data-slot]").forEach(function (button) {
            button.addEventListener("click", function () {
                saveSlot(button.dataset.slot);
            });
        });
    }

    const bookingsResult = await api("/api/bookings");
    const bookingsBody = document.getElementById("admin-bookings-body");
    if (bookingsResult.ok) {
        bookingsBody.innerHTML = bookingsResult.data.bookings.map(function (booking) {
            return "<tr>" +
                "<td>" + escapeHtml(booking.booking_id) + "</td>" +
                "<td>" + escapeHtml(booking.slot_id) + "</td>" +
                "<td>" + escapeHtml(booking.vehicle_no) + "</td>" +
                "<td>" + booking.duration_hours + " h</td>" +
                "<td>₹" + booking.amount + "</td>" +
                "<td>" + badge(booking.status) + "</td></tr>";
        }).join("");
    }
}

async function saveSlot(slotId) {
    const message = document.getElementById("admin-slot-message");
    message.classList.remove("visible");
    const status = document.getElementById("status-" + slotId).value;
    const rate = Number(document.getElementById("rate-" + slotId).value);

    const statusResult = await api("/api/slots/" + slotId + "/status", {
        method: "PATCH",
        body: { status: status }
    });
    if (!statusResult.ok) {
        message.textContent = statusResult.data.error || "Status update failed.";
        message.classList.add("visible");
        showToast(message.textContent, true);
        return;
    }

    const rateResult = await api("/api/slots/" + slotId + "/rate", {
        method: "PUT",
        body: { hourly_rate: rate }
    });
    if (!rateResult.ok) {
        message.textContent = rateResult.data.error || "Rate update failed.";
        message.classList.add("visible");
        showToast(message.textContent, true);
        await loadAdminData();
        return;
    }

    showToast(slotId + " updated successfully.");
    await loadAdminData();
}

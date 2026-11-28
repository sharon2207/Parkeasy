document.addEventListener("DOMContentLoaded", function () {
    loadBookings();
    document.getElementById("booking-apply-filters").addEventListener("click", loadBookings);
});

async function loadBookings() {
    const params = new URLSearchParams();
    const vehicle = document.getElementById("booking-filter-vehicle").value.trim();
    const status = document.getElementById("booking-filter-status").value;
    if (vehicle) params.set("vehicle_no", vehicle);
    if (status) params.set("status", status);

    const query = params.toString();
    const result = await api("/api/bookings" + (query ? "?" + query : ""));
    const body = document.getElementById("bookings-body");
    const message = document.getElementById("cancel-message");
    message.classList.remove("visible");

    if (!result.ok) {
        body.innerHTML = '<tr><td colspan="8">Could not load booking records.</td></tr>';
        return;
    }

    const bookings = result.data.bookings;
    document.getElementById("booking-count").textContent = bookings.length + " record(s)";
    if (bookings.length === 0) {
        body.innerHTML = '<tr><td colspan="8" style="text-align:center;padding:26px;color:var(--muted);">No bookings match the selected filters.</td></tr>';
        return;
    }

    body.innerHTML = bookings.map(function (booking) {
        const action = booking.status === "Confirmed"
            ? '<button class="btn-danger" id="cancel-' + escapeHtml(booking.booking_id) + '" data-booking="' + escapeHtml(booking.booking_id) + '">Cancel</button>'
            : '<span style="color:var(--muted);">–</span>';
        return "<tr id=\"row-" + escapeHtml(booking.booking_id) + "\">" +
            "<td><strong>" + escapeHtml(booking.booking_id) + "</strong></td>" +
            "<td>" + escapeHtml(booking.slot_id) + "</td>" +
            "<td>" + escapeHtml(booking.vehicle_no) + "</td>" +
            "<td>" + escapeHtml(booking.vehicle_type) + "</td>" +
            "<td>" + booking.duration_hours + " h</td>" +
            "<td>₹" + booking.amount + "</td>" +
            "<td>" + badge(booking.status) + "</td>" +
            "<td>" + action + "</td></tr>";
    }).join("");

    body.querySelectorAll("button[data-booking]").forEach(function (button) {
        button.addEventListener("click", function () {
            cancelBooking(button.dataset.booking);
        });
    });
}

async function cancelBooking(bookingId) {
    const result = await api("/api/bookings/" + encodeURIComponent(bookingId), { method: "DELETE" });
    const message = document.getElementById("cancel-message");
    if (result.ok) {
        showToast("Booking " + bookingId + " cancelled. Slot released.");
    } else {
        message.textContent = result.data.error || "Cancellation failed.";
        message.classList.add("visible");
        showToast(message.textContent, true);
    }
    await loadBookings();
}

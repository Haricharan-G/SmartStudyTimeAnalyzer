window.addEventListener("load", () => {
    document.body.classList.add("page-loaded");
});

document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("tbody tr").forEach((row, i) => {
        row.style.animationDelay = `${i * 0.08}s`;
    });

    const duration = document.querySelector('input[name="duration"]');
    if (duration) {
        duration.addEventListener("input", () => {
            if (duration.value < 1) duration.value = "";
        });
    }
});

function confirmDelete(url) {
    if (confirm("Delete this study session?")) {
        document.body.classList.remove("page-loaded");
        setTimeout(() => window.location.href = url, 300);
    }
}

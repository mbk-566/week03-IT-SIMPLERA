// Telemetry formatting helpers
const formatUptime = (seconds) => {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    return `${h}h ${m}m ${s}s`;
};

const showToast = (message, type = "success") => {
    let container = document.querySelector(".toast-container");
    if (!container) {
        container = document.createElement("div");
        container.className = "toast-container";
        document.body.appendChild(container);
    }
    
    const toast = document.createElement("div");
    toast.className = `toast border-l-4 ${type === 'success' ? 'border-success' : 'border-danger'}`;
    
    const icon = type === "success" ? "💡" : "⚠️";
    toast.innerHTML = `
        <span>${icon}</span>
        <div style="flex-grow: 1;">${message}</div>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateY(-10px)";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
};

// Export globals
window.formatUptime = formatUptime;
window.showToast = showToast;

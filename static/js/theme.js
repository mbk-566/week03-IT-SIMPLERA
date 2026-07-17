// Theme Switcher & Toggle Operations
function initTheme() {
    const themeBtn = document.getElementById("theme-toggle");
    const themeIcon = document.getElementById("theme-icon");
    if (!themeBtn) return;
    
    // Check local storage or match system
    let savedTheme = localStorage.getItem("theme");
    if (!savedTheme) {
        const matchesDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
        savedTheme = matchesDark ? "dark" : "light";
    }
    
    document.documentElement.setAttribute("data-theme", savedTheme);
    updateIcon(savedTheme);
    
    themeBtn.addEventListener("click", () => {
        const currentTheme = document.documentElement.getAttribute("data-theme");
        const nextTheme = currentTheme === "dark" ? "light" : "dark";
        
        document.documentElement.setAttribute("data-theme", nextTheme);
        localStorage.setItem("theme", nextTheme);
        updateIcon(nextTheme);
        
        // Dispatch theme changed event for interactive charts redrawing
        window.dispatchEvent(new CustomEvent("themechanged", { detail: { theme: nextTheme } }));
    });
    
    function updateIcon(theme) {
        if (!themeIcon) return;
        themeIcon.textContent = theme === "dark" ? "☀️" : "🌙";
    }
}

// Auto-run on script parse
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initTheme);
} else {
    initTheme();
}

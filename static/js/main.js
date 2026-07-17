// Global Main Application Shell Script

document.addEventListener("DOMContentLoaded", () => {
    // 1. Highlight current nav item in sidebar
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll(".nav-item");
    
    navItems.forEach(item => {
        const link = item.querySelector("a");
        if (link) {
            const href = link.getAttribute("href");
            if (currentPath === href) {
                item.classList.add("active");
            } else {
                item.classList.remove("active");
            }
        }
    });

    // 2. Mobile Drawer Navigation toggle
    const sidebar = document.getElementById("app-sidebar");
    const toggleBtn = document.getElementById("btn-menu-toggle");
    
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            sidebar.classList.toggle("open");
        });
        
        // Close sidebar clicking outside
        document.addEventListener("click", (e) => {
            if (sidebar.classList.contains("open") && !sidebar.contains(e.target) && e.target !== toggleBtn) {
                sidebar.classList.remove("open");
            }
        });
    }
});

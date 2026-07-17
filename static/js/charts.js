// Chart.js Wrapper Utilities - Energy Intelligence Platform

const getThemeColors = () => {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
        gridColor: isDark ? "rgba(255, 255, 255, 0.05)" : "rgba(0, 0, 0, 0.05)",
        textColor: isDark ? "#9ca3af" : "#4b5563",
        primary: "#2563eb",
        secondary: "#7c3aed",
        accent: "#06b6d4",
        success: "#10b981",
        warning: "#f59e0b",
        danger: "#ef4444"
    };
};

const chartInstances = {};

const destroyChart = (canvasId) => {
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
        delete chartInstances[canvasId];
    }
};

const createLineChart = (canvasId, labels, dataPoints, titleLabel) => {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const colors = getThemeColors();
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: titleLabel,
                data: dataPoints,
                borderColor: colors.primary,
                backgroundColor: 'rgba(37, 99, 235, 0.08)',
                borderWidth: 2.5,
                fill: true,
                tension: 0.35,
                pointBackgroundColor: colors.accent,
                pointRadius: 3,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { backgroundColor: 'rgba(9, 13, 22, 0.95)', titleFont: { family: 'Inter' } }
            },
            scales: {
                x: {
                    grid: { color: colors.gridColor },
                    ticks: { color: colors.textColor, font: { family: 'Inter', size: 10 } }
                },
                y: {
                    grid: { color: colors.gridColor },
                    ticks: { color: colors.textColor, font: { family: 'Inter', size: 10 } }
                }
            }
        }
    });
};

const createBarChart = (canvasId, labels, dataPoints, colorsArray) => {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const colors = getThemeColors();
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                data: dataPoints,
                backgroundColor: colorsArray || [colors.primary, colors.secondary, colors.accent],
                borderRadius: 6,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { backgroundColor: 'rgba(9, 13, 22, 0.95)' }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: colors.textColor, font: { family: 'Inter', size: 10 } }
                },
                y: {
                    grid: { color: colors.gridColor },
                    ticks: { color: colors.textColor, font: { family: 'Inter', size: 10 } }
                }
            }
        }
    });
};

const createDoughnutChart = (canvasId, labels, dataPoints) => {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const colors = getThemeColors();
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: dataPoints,
                backgroundColor: [colors.success, colors.warning, colors.danger],
                borderWidth: 2,
                borderColor: 'transparent'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: colors.textColor, font: { family: 'Inter', size: 11 } }
                }
            },
            cutout: '75%'
        }
    });
};

const createRadarChart = (canvasId, labels, dataPoints, titleLabel) => {
    destroyChart(canvasId);
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const colors = getThemeColors();
    
    chartInstances[canvasId] = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: titleLabel,
                data: dataPoints,
                backgroundColor: 'rgba(124, 58, 237, 0.15)',
                borderColor: colors.secondary,
                pointBackgroundColor: colors.accent,
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                r: {
                    angleLines: { color: colors.gridColor },
                    grid: { color: colors.gridColor },
                    pointLabels: { color: colors.textColor, font: { family: 'Inter', size: 9 } },
                    ticks: { display: false }
                }
            }
        }
    });
};

// Re-draw all charts on theme toggle events
window.addEventListener("themechanged", () => {
    Object.keys(chartInstances).forEach(canvasId => {
        const chart = chartInstances[canvasId];
        const colors = getThemeColors();
        
        // Update scales ticks & grids
        if (chart.options.scales) {
            Object.keys(chart.options.scales).forEach(scaleId => {
                const scale = chart.options.scales[scaleId];
                if (scale.ticks) scale.ticks.color = colors.textColor;
                if (scale.grid) scale.grid.color = colors.gridColor;
                if (scale.angleLines) scale.angleLines.color = colors.gridColor;
                if (scale.pointLabels) scale.pointLabels.color = colors.textColor;
            });
        }
        
        // Update legends
        if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
            chart.options.plugins.legend.labels.color = colors.textColor;
        }
        
        chart.update();
    });
});

// Export globals
window.createLineChart = createLineChart;
window.createBarChart = createBarChart;
window.createDoughnutChart = createDoughnutChart;
window.createRadarChart = createRadarChart;

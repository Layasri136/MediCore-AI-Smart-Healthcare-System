// =====================================
// MEDICORE AI - GLOBAL THEME CONTROLLER
// =====================================

function changeTheme(theme) {

    // Apply theme to HTML
    document.documentElement.setAttribute("data-theme", theme);

    // Apply theme to BODY
    document.body.classList.toggle(
        "dark-theme",
        theme === "dark"
    );

    // Save selected theme
    localStorage.setItem("medicore-theme", theme);

    // Update settings dropdown
    const selector = document.getElementById("themeSelect");

    if (selector) {
        selector.value = theme;
    }
}


// Load saved theme on every page
document.addEventListener("DOMContentLoaded", function () {

    const savedTheme =
        localStorage.getItem("medicore-theme") || "light";

    changeTheme(savedTheme);

    // Listen for theme changes
    const selector = document.getElementById("themeSelect");

    if (selector) {
        selector.addEventListener("change", function () {
            changeTheme(this.value);
        });
    }

});

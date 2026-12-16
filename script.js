let selectedLocation = "";

const API_URL = "http://127.0.0.1:8000";

function selectLocation(location) {
    selectedLocation = location;

    document.getElementById("selected-location").textContent =
        "Selected location: " + location;

    document.getElementById("message").textContent = "";
}

async function submitReport() {
    const crowdLevel =
        document.getElementById("crowd-level").value;

    const message =
        document.getElementById("message");

    if (selectedLocation === "") {
        message.textContent = "Please select a location first.";
        return;
    }

    if (crowdLevel === "") {
        message.textContent = "Please choose a crowd level.";
        return;
    }

    try {
        const response = await fetch(`${API_URL}/reports`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                location: selectedLocation,
                crowd_level: crowdLevel
            })
        });

        if (!response.ok) {
            throw new Error("Report submission failed");
        }

        const result = await response.json();
        await loadDashboard();

        message.textContent =
            "Report saved successfully! Report ID: " +
            result.report_id;

        document.getElementById("crowd-level").value = "";
        selectedLocation = "";

        document.getElementById("selected-location").textContent =
            "Select a location above.";

    } catch (error) {
        message.textContent =
            "Could not connect to CrowdFlow backend. Please try again.";
        console.error(error);
    }
}
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/reports`);

        if (!response.ok) {
            throw new Error("Could not load reports");
        }

        const data = await response.json();

        const locations = {
            "Canteen": {
                status: "canteen-status",
                count: "canteen-count"
            },
            "Library": {
                status: "library-status",
                count: "library-count"
            },
            "Admin Office": {
                status: "admin-status",
                count: "admin-count"
            }
        };

        for (const location in locations) {
            const locationReports = data.reports.filter(
                report => report.location === location
            );

            const statusElement = document.getElementById(
                locations[location].status
            );

            const countElement = document.getElementById(
                locations[location].count
            );

            countElement.textContent =
                "Reports received: " + locationReports.length;

            if (locationReports.length > 0) {
                statusElement.textContent =
                    "Status: " + locationReports[0].crowd_level;
            } else {
                statusElement.textContent = "Status: No reports yet";
            }
        }

    } catch (error) {
        console.error("Dashboard error:", error);
    }
}
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/reports`);

        if (!response.ok) {
            throw new Error("Could not load reports");
        }

        const data = await response.json();

        const locations = {
            "Canteen": {
                status: "canteen-status",
                count: "canteen-count"
            },
            "Library": {
                status: "library-status",
                count: "library-count"
            },
            "Admin Office": {
                status: "admin-status",
                count: "admin-count"
            }
        };

        for (const location in locations) {
            const locationReports = data.reports.filter(
                report => report.location === location
            );

            const statusElement = document.getElementById(
                locations[location].status
            );

            const countElement = document.getElementById(
                locations[location].count
            );

            countElement.textContent =
                "Reports received: " + locationReports.length;

            if (locationReports.length > 0) {
                statusElement.textContent =
                    "Status: " + locationReports[0].crowd_level;
            } else {
                statusElement.textContent = "Status: No reports yet";
            }
        }

    } catch (error) {
        console.error("Dashboard error:", error);
    }
}

// Load saved reports when the website opens
loadDashboard();
// Automatically select location from QR URL
window.addEventListener("DOMContentLoaded", () => {
    const params = new URLSearchParams(window.location.search);
    const location = params.get("location");

    const validLocations = [
        "Canteen",
        "Library",
        "Admin Office"
    ];

    if (validLocations.includes(location)) {
        selectLocation(location);
    }
});
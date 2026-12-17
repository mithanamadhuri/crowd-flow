
let selectedLocation = "";

const API_URL = "https://crowd-flow.onrender.com";

const locations = {
    "Canteen": {
        status: "canteen-status",
        count: "canteen-count",
        latest: "canteen-latest",
        confidence: "canteen-confidence"
    },
    "Library": {
        status: "library-status",
        count: "library-count",
        latest: "library-latest",
        confidence: "library-confidence"
    },
    "Admin Office": {
        status: "admin-status",
        count: "admin-count",
        latest: "admin-latest",
        confidence: "admin-confidence"
    }
};

// Select a location
function selectLocation(location) {
    selectedLocation = location;

    document.getElementById("selected-location").textContent =
        "Selected location: " + location;

    document.getElementById("message").textContent = "";

    document.getElementById("report-section").scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}

// Submit a crowd report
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
        message.textContent = "Submitting report...";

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

// Format report timestamp
function formatReportTime(timestamp) {
    if (!timestamp) {
        return "Time unavailable";
    }

    const date = new Date(timestamp);

    if (isNaN(date.getTime())) {
        return "Time unavailable";
    }

    return date.toLocaleString("en-IN", {
        day: "numeric",
        month: "short",
        hour: "2-digit",
        minute: "2-digit"
    });
}

// Update dashboard

// Calculate CrowdFlow analytics
function updateAnalytics(data) {

    const reports = data.reports || [];

    // Total reports
    document.getElementById("total-reports").textContent =
        data.total_reports ?? reports.length;

    // Count reports by location and crowd level
    const locationCounts = {
        "Canteen": 0,
        "Library": 0,
        "Admin Office": 0
    };

    let low = 0;
    let moderate = 0;
    let high = 0;

    const hourCounts = {};

    reports.forEach(report => {

        // Location counts
        if (locationCounts[report.location] !== undefined) {
            locationCounts[report.location]++;
        }

        // Crowd level counts
        if (report.crowd_level === "Low") low++;
        if (report.crowd_level === "Moderate") moderate++;
        if (report.crowd_level === "High") high++;

        // Convert timestamps to local time
        let timestamp = report.created_at;

        if (timestamp && !/(Z|[+-]\d{2}:\d{2})$/i.test(timestamp)) {
            timestamp += "Z";
        }

        const date = new Date(timestamp);

        if (!isNaN(date.getTime())) {
            const hour = date.getHours();

            hourCounts[hour] = (hourCounts[hour] || 0) + 1;
        }
    });

    // Most reported location
    const maxReports = Math.max(...Object.values(locationCounts));

    if (reports.length === 0) {
        document.getElementById("most-reported").textContent =
            "No reports yet";
    } else {
        const mostReported = Object.keys(locationCounts).filter(
            location => locationCounts[location] === maxReports
        );

        document.getElementById("most-reported").textContent =
            mostReported.join(", ");
    }

    // Crowd level distribution
    document.getElementById("low-reports").textContent = low;
    document.getElementById("moderate-reports").textContent = moderate;
    document.getElementById("high-reports").textContent = high;

    // Busiest reporting hour
    if (Object.keys(hourCounts).length === 0) {

        document.getElementById("peak-hour").textContent =
            "Not available";

    } else {

        const maxCount = Math.max(...Object.values(hourCounts));

        const peakHours = Object.keys(hourCounts).filter(
            hour => hourCounts[hour] === maxCount
        );

        const formattedHours = peakHours.map(hour =>
            new Date(2000, 0, 1, Number(hour)).toLocaleTimeString(
                "en-IN",
                {
                    hour: "numeric",
                    hour12: true
                }
            )
        );

        document.getElementById("peak-hour").textContent =
            formattedHours.join(", ");
    }
}
async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/reports`);

        if (!response.ok) {
            throw new Error("Could not load reports");
        }

        const data = await response.json();
        updateAnalytics(data);

        const summaries = data.crowd_summary || [];
        const reports = data.reports || [];

        for (const location in locations) {

            const ids = locations[location];

            const summary = summaries.find(
                item => item.location === location
            );

            const locationReports = reports.filter(
                report => report.location === location
            );

            const statusElement =
                document.getElementById(ids.status);

            const countElement =
                document.getElementById(ids.count);

            const latestElement =
                document.getElementById(ids.latest);

            const confidenceElement =
                document.getElementById(ids.confidence);

            // Get recent report count and crowd status
            const recentCount = summary
                ? summary.total_recent_reports
                : 0;

            const crowdStatus = summary
                ? summary.crowd_level
                : "No recent reports";

            countElement.textContent =
                "Recent reports: " + recentCount;

            statusElement.textContent = crowdStatus;

            // Apply status colors
            statusElement.classList.remove(
                "low",
                "moderate",
                "high",
                "no-reports"
            );

            if (crowdStatus === "Low") {
                statusElement.classList.add("low");
            } else if (crowdStatus === "Moderate") {
                statusElement.classList.add("moderate");
            } else if (crowdStatus === "High") {
                statusElement.classList.add("high");
            } else {
                statusElement.classList.add("no-reports");
            }

            // Display latest submitted report time
            if (locationReports.length > 0) {
                latestElement.textContent =
                    "Latest report: " +
                    formatReportTime(locationReports[0].created_at);
            } else {
                latestElement.textContent =
                    "Latest report: No reports yet";
            }

            // Explain how much recent input supports the status
            if (recentCount === 0) {
                confidenceElement.textContent =
                    "Awaiting recent reports";
            } else if (recentCount === 1) {
                confidenceElement.textContent =
                    "Limited signal: 1 recent report";
            } else if (recentCount < 5) {
                confidenceElement.textContent =
                    "Some input: " + recentCount + " recent reports";
            } else {
                confidenceElement.textContent =
                    "Multiple inputs: " + recentCount + " recent reports";
            }
        }

        // Display dashboard refresh time
        document.getElementById("last-updated").textContent =
            "Dashboard checked: " +
            new Date().toLocaleTimeString("en-IN", {
                hour: "2-digit",
                minute: "2-digit"
            });

    } catch (error) {
        console.error("Dashboard error:", error);

        document.getElementById("last-updated").textContent =
            "Unable to refresh dashboard";
    }
}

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

    loadDashboard();
});
// Automatically refresh dashboard every 60 seconds
setInterval(loadDashboard, 60000);
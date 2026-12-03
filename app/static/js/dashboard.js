document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();
    loadNetworkStatistics();
    loadNetworkInterfaces();
    loadDevices();
    loadAlertStatistics();
    loadSeverityDistribution();

    setInterval(loadDashboard, 10000);
    setInterval(loadNetworkStatistics, 3000);
    setInterval(loadAlertStatistics, 10000);
    setInterval(loadSeverityDistribution, 10000);


    // Load dashboard information
    async function loadDashboard() {
        try {
            const response = await fetch("/api/dashboard");

            if (!response.ok) {
                throw new Error("Dashboard API failed");
            }

            const data = await response.json();

            document.getElementById("total-devices").textContent =
                data.total_devices;

            document.getElementById("total-events").textContent =
                data.total_events;

            const eventsContainer =
                document.getElementById("recent-events");

            eventsContainer.replaceChildren();

            if (!data.recent_events || data.recent_events.length === 0) {
                const empty = document.createElement("div");
                empty.className = "empty-state";
                empty.textContent = "No security events recorded.";

                eventsContainer.appendChild(empty);
                return;
            }

            data.recent_events.forEach(event => {
                const item = document.createElement("div");
                item.className = "event-item";

                const title = document.createElement("strong");
                title.textContent =
                    event.title || event.event_type || "Security Event";

                const details = document.createElement("p");
                details.textContent =
                    `${event.severity || "Unknown"} | ${event.created_at || ""}`;

                item.appendChild(title);
                item.appendChild(details);

                eventsContainer.appendChild(item);
            });

        } catch (error) {
            console.error("Dashboard loading error:", error);
        }
    }


    // Load alert status statistics
    async function loadAlertStatistics() {
        try {
            const response = await fetch("/api/alerts/statistics");

            if (!response.ok) {
                throw new Error("Alert statistics API failed");
            }

            const data = await response.json();

            if (data.status !== "success") {
                throw new Error("Could not load alert statistics");
            }

            const stats = data.statistics;

            document.getElementById("open-alerts").textContent =
                stats.open_alerts;

            document.getElementById("reviewed-alerts").textContent =
                stats.reviewed_alerts;

            document.getElementById("resolved-alerts").textContent =
                stats.resolved_alerts;

        } catch (error) {
            console.error("Alert statistics error:", error);
        }
    }


    // Load alert severity distribution
    async function loadSeverityDistribution() {
        try {
            const response = await fetch("/api/alerts");

            if (!response.ok) {
                throw new Error("Alerts API failed");
            }

            const data = await response.json();

            if (data.status !== "success") {
                throw new Error("Could not retrieve alerts");
            }

            const alerts = data.alerts || [];

            const severityLevels = [
                { name: "Critical", color: "#ef4444" },
                { name: "High", color: "#f97316" },
                { name: "Medium", color: "#eab308" },
                { name: "Low", color: "#22c55e" }
            ];

            const counts = {};

            severityLevels.forEach(level => {
                counts[level.name] = 0;
            });

            alerts.forEach(alert => {
                const severity = String(alert.severity || "")
                    .trim()
                    .toLowerCase();

                const matchingLevel = severityLevels.find(
                    level => level.name.toLowerCase() === severity
                );

                if (matchingLevel) {
                    counts[matchingLevel.name]++;
                }
            });

            document.getElementById("severity-total").textContent =
                "Total Alerts: " + alerts.length;

            const chart = document.getElementById("severity-chart");
            chart.replaceChildren();

            if (alerts.length === 0) {
                const empty = document.createElement("p");
                empty.className = "empty-state";
                empty.textContent = "No alerts available for analysis.";

                chart.appendChild(empty);
            } else {
                const maximumCount = Math.max(
                    ...severityLevels.map(level => counts[level.name]),
                    1
                );

                severityLevels.forEach(level => {

                    const row = document.createElement("div");

                    row.style.display = "grid";
                    row.style.gridTemplateColumns = "85px 1fr 35px";
                    row.style.alignItems = "center";
                    row.style.gap = "12px";
                    row.style.marginBottom = "18px";

                    const label = document.createElement("span");
                    label.textContent = level.name;
                    label.style.fontWeight = "600";

                    const track = document.createElement("div");

                    track.style.height = "12px";
                    track.style.background = "#263247";
                    track.style.borderRadius = "10px";
                    track.style.overflow = "hidden";

                    const bar = document.createElement("div");

                    bar.style.height = "100%";
                    bar.style.width =
                        (counts[level.name] / maximumCount * 100) + "%";
                    bar.style.background = level.color;
                    bar.style.borderRadius = "10px";
                    bar.style.transition = "width 0.4s ease";

                    const count = document.createElement("strong");
                    count.textContent = counts[level.name];
                    count.style.textAlign = "right";

                    track.appendChild(bar);

                    row.appendChild(label);
                    row.appendChild(track);
                    row.appendChild(count);

                    chart.appendChild(row);
                });
            }

            document.getElementById("severity-updated").textContent =
                "Last updated: " + new Date().toLocaleTimeString();

        } catch (error) {
            console.error("Severity distribution error:", error);

            document.getElementById("severity-chart").textContent =
                "Could not load alert severity data.";
        }
    }


    // Load network statistics
    async function loadNetworkStatistics() {
        try {
            const response = await fetch("/api/network/statistics");

            if (!response.ok) {
                throw new Error("Network statistics API failed");
            }

            const data = await response.json();

            document.getElementById("bytes-received").textContent =
                formatBytes(data.bytes_received);

            document.getElementById("bytes-sent").textContent =
                formatBytes(data.bytes_sent);

            document.getElementById("packets-received").textContent =
                data.packets_received;

            document.getElementById("packets-sent").textContent =
                data.packets_sent;

            document.getElementById("download-rate").textContent =
                "Download: " + formatBytes(data.download_rate) + "/s";

            document.getElementById("upload-rate").textContent =
                "Upload: " + formatBytes(data.upload_rate) + "/s";

            document.getElementById("network-updated").textContent =
                "Last updated: " + new Date().toLocaleTimeString();

        } catch (error) {
            console.error("Network statistics error:", error);
        }
    }


    // Convert bytes into readable units
    function formatBytes(bytes) {
        if (bytes === undefined || bytes === null) {
            return "0 B";
        }

        if (bytes < 1024) {
            return bytes + " B";
        }

        const units = ["KB", "MB", "GB", "TB"];
        let value = bytes / 1024;
        let unitIndex = 0;

        while (value >= 1024 && unitIndex < units.length - 1) {
            value /= 1024;
            unitIndex++;
        }

        return value.toFixed(2) + " " + units[unitIndex];
    }


    // Load network interfaces
    async function loadNetworkInterfaces() {
        try {
            const response = await fetch("/api/network/interfaces");

            if (!response.ok) {
                throw new Error("Network interfaces API failed");
            }

            const data = await response.json();

            const table = document.getElementById("interface-table");
            table.replaceChildren();

            if (!data.interfaces || data.interfaces.length === 0) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 3;
                cell.className = "empty-table";
                cell.textContent = "No network interfaces found.";

                row.appendChild(cell);
                table.appendChild(row);
                return;
            }

            data.interfaces.forEach(interfaceData => {
                const row = document.createElement("tr");

                const values = [
                    interfaceData.interface,
                    (interfaceData.ip_addresses || []).join(", ") || "N/A",
                    (interfaceData.mac_addresses || []).join(", ") || "N/A"
                ];

                values.forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);
                });

                table.appendChild(row);
            });

        } catch (error) {
            console.error("Network interfaces error:", error);
        }
    }


    // Load monitored devices
    async function loadDevices() {
        try {
            const response = await fetch("/api/devices");

            if (!response.ok) {
                throw new Error("Devices API failed");
            }

            const devices = await response.json();

            const table = document.getElementById("device-table");
            table.replaceChildren();

            if (!devices || devices.length === 0) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 5;
                cell.className = "empty-table";
                cell.textContent = "No devices recorded yet.";

                row.appendChild(cell);
                table.appendChild(row);
                return;
            }

            devices.forEach(device => {
                const row = document.createElement("tr");

                const values = [
                    device.ip_address,
                    device.mac_address,
                    device.hostname,
                    device.status,
                    device.last_seen
                ];

                values.forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value || "N/A";
                    row.appendChild(cell);
                });

                table.appendChild(row);
            });

        } catch (error) {
            console.error("Devices loading error:", error);
        }
    }

});

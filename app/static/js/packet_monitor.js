const captureButton = document.getElementById("capture-button");
const historyButton = document.getElementById("history-button");
const exportButton = document.getElementById("export-button");
const analyzeButton = document.getElementById("analyze-button");

const packetTable = document.getElementById("packet-table");
const captureStatus = document.getElementById("capture-status");
const protocolFilter = document.getElementById("protocol-filter");
const tableHeading = document.getElementById("table-heading");

const analysisStatus = document.getElementById("analysis-status");
const analysisResults = document.getElementById("analysis-results");

const totalPackets = document.getElementById("total-packets");
const tcpCount = document.getElementById("tcp-count");
const udpCount = document.getElementById("udp-count");
const icmpCount = document.getElementById("icmp-count");

let capturedPackets = [];

function displayPackets(packets) {
    packetTable.innerHTML = "";

    if (packets.length === 0) {
        packetTable.innerHTML = `
            <tr>
                <td colspan="7" class="empty">
                    No packets match this filter.
                </td>
            </tr>
        `;
        return;
    }

    packets.forEach(packet => {
        const row = document.createElement("tr");

        const values = [
            packet.timestamp,
            packet.source_ip,
            packet.destination_ip,
            packet.protocol,
            packet.source_port ?? "-",
            packet.destination_port ?? "-",
            `${packet.packet_size} bytes`
        ];

        values.forEach((value, index) => {
            const cell = document.createElement("td");

            if (index === 3) {
                const badge = document.createElement("span");
                badge.className = "protocol";
                badge.textContent = value;
                cell.appendChild(badge);
            } else {
                cell.textContent = value;
            }

            row.appendChild(cell);
        });

        packetTable.appendChild(row);
    });
}

function updateProtocolCounts(packets) {
    totalPackets.textContent = packets.length;

    tcpCount.textContent =
        packets.filter(packet => packet.protocol === "TCP").length;

    udpCount.textContent =
        packets.filter(packet => packet.protocol === "UDP").length;

    icmpCount.textContent =
        packets.filter(packet => packet.protocol === "ICMP").length;
}

function applyProtocolFilter() {
    const selectedProtocol = protocolFilter.value;

    const filteredPackets = selectedProtocol === "ALL"
        ? capturedPackets
        : capturedPackets.filter(
            packet => packet.protocol === selectedProtocol
        );

    displayPackets(filteredPackets);
}

function updatePacketView(packets) {
    capturedPackets = packets;

    updateProtocolCounts(capturedPackets);
    applyProtocolFilter();

    exportButton.disabled = capturedPackets.length === 0;
}

async function capturePackets() {
    captureButton.disabled = true;
    historyButton.disabled = true;
    captureButton.textContent = "Capturing...";

    captureStatus.textContent =
        "Capturing up to 10 packets. Please wait...";

    try {
        const response = await fetch("/api/packets");
        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Packet capture failed.");
        }

        updatePacketView(data.packets);
        tableHeading.textContent = "Latest Captured Packets";

        captureStatus.textContent =
            `Capture completed. ${data.total_packets} packets captured and saved.`;

    } catch (error) {
        captureStatus.textContent = `Error: ${error.message}`;
        console.error("Packet capture error:", error);

    } finally {
        captureButton.disabled = false;
        historyButton.disabled = false;
        captureButton.textContent = "Capture Packets";
    }
}

async function loadPacketHistory() {
    historyButton.disabled = true;
    captureButton.disabled = true;
    historyButton.textContent = "Loading...";

    captureStatus.textContent = "Loading saved packet history...";

    try {
        const response = await fetch("/api/packets/history");
        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Could not load packet history.");
        }

        updatePacketView(data.packets);
        tableHeading.textContent = "Packet History";

        captureStatus.textContent =
            `Loaded ${data.total_packets} saved packet records.`;

    } catch (error) {
        captureStatus.textContent = `Error: ${error.message}`;
        console.error("Packet history error:", error);

    } finally {
        historyButton.disabled = false;
        captureButton.disabled = false;
        historyButton.textContent = "Load History";
    }
}

async function analyzeTraffic() {
    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analyzing...";

    analysisStatus.textContent = "Analyzing saved packet records...";
    analysisResults.innerHTML = "";

    try {
        const response = await fetch("/api/packets/analyze");
        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Traffic analysis failed.");
        }

        analysisStatus.textContent =
            `Analysis completed. ${data.packets_analyzed} packets examined; ${data.total_findings} finding(s) reported.`;

        if (data.findings.length === 0) {
            analysisResults.innerHTML = `
                <p class="empty">
                    No findings detected by the current analysis rules.
                    This does not guarantee that all network traffic is safe.
                </p>
            `;
            return;
        }

        data.findings.forEach(finding => {
            const card = document.createElement("div");
            card.className = `finding ${finding.severity.toLowerCase()}`;

            const heading = document.createElement("h3");
            heading.textContent = finding.title;

            const severity = document.createElement("span");
            severity.className = "severity";
            severity.textContent = `${finding.severity} severity`;

            const description = document.createElement("p");
            description.textContent = finding.description;

            const count = document.createElement("p");
            count.textContent = `Related packets: ${finding.packet_count}`;

            const recommendation = document.createElement("p");
            recommendation.textContent =
                `Recommendation: ${finding.recommendation}`;

            card.append(
                severity,
                heading,
                description,
                count,
                recommendation
            );

            analysisResults.appendChild(card);
        });

    } catch (error) {
        analysisStatus.textContent = `Error: ${error.message}`;

        analysisResults.innerHTML = `
            <p class="empty">
                Traffic analysis could not be completed.
                Check the Flask terminal for details.
            </p>
        `;

        console.error("Traffic analysis error:", error);

    } finally {
        analyzeButton.disabled = false;
        analyzeButton.textContent = "Analyze Traffic";
    }
}

function exportCSV() {
    if (capturedPackets.length === 0) {
        captureStatus.textContent = "There are no packets to export.";
        return;
    }

    const headers = [
        "Timestamp",
        "Source IP",
        "Destination IP",
        "Protocol",
        "Source Port",
        "Destination Port",
        "Packet Size"
    ];

    const rows = capturedPackets.map(packet => [
        packet.timestamp,
        packet.source_ip,
        packet.destination_ip,
        packet.protocol,
        packet.source_port ?? "",
        packet.destination_port ?? "",
        packet.packet_size
    ]);

    function escapeCSV(value) {
        return `"${String(value ?? "").replace(/"/g, '""')}"`;
    }

    const csvContent = [
        headers,
        ...rows
    ].map(row => row.map(escapeCSV).join(",")).join("\r\n");

    const blob = new Blob(
        ["\uFEFF" + csvContent],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "netguard_packet_report.csv";

    document.body.appendChild(link);
    link.click();
    link.remove();

    URL.revokeObjectURL(url);

    captureStatus.textContent =
        `Exported ${capturedPackets.length} packet records to CSV.`;
}

captureButton.addEventListener("click", capturePackets);
historyButton.addEventListener("click", loadPacketHistory);
exportButton.addEventListener("click", exportCSV);
analyzeButton.addEventListener("click", analyzeTraffic);
protocolFilter.addEventListener("change", applyProtocolFilter);

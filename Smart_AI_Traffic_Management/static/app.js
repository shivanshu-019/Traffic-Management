
let countChart = null;
let densityChart = null;

const $ = (id) => document.getElementById(id);

// ===============================
// INITIALIZE DASHBOARD CHARTS
// ===============================

function makeCharts() {

    if (typeof Chart === "undefined") {
        console.warn("Chart.js could not be loaded.");
        return;
    }

    countChart = new Chart($("countChart"), {
        type: "bar",

        data: {
            labels: [
                "Cars",
                "Motorcycles",
                "Buses",
                "Trucks"
            ],

            datasets: [{
                label: "Vehicles",
                data: [0, 0, 0, 0],
                backgroundColor: [
                    "#4bd5d0",
                    "#65a9ef",
                    "#ffbf5e",
                    "#b49aff"
                ],
                borderRadius: 6
            }]
        },

        options: {
            responsive: true,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: "#91a2bb",
                        precision: 0
                    },
                    grid: {
                        color: "#25344c"
                    }
                },

                x: {
                    ticks: {
                        color: "#91a2bb"
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });


    densityChart = new Chart($("densityChart"), {
        type: "bar",

        data: {
            labels: [
                "North",
                "East",
                "South",
                "West"
            ],

            datasets: [{
                label: "Density",
                data: [0, 0, 0, 0],
                backgroundColor: "#4bd5d0",
                borderRadius: 6
            }]
        },

        options: {
            responsive: true,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: "#91a2bb"
                    },
                    grid: {
                        color: "#25344c"
                    }
                },

                x: {
                    ticks: {
                        color: "#91a2bb"
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}


// ===============================
// API REQUEST FUNCTION
// ===============================

async function post(url, data = {}) {

    try {

        const response = await fetch(url, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Request failed"
            );
        }

        return result;

    } catch (error) {

        console.error("API Error:", error);

        alert(error.message);

        return null;
    }
}


// ===============================
// CHANGE TRAFFIC SIGNAL MODE
// ===============================

async function setMode(mode) {

    const result = await post("/api/mode", {
        mode: mode
    });

    if (!result) return;

    $("adaptiveBtn").classList.toggle(
        "active",
        mode === "adaptive"
    );

    $("fixedBtn").classList.toggle(
        "active",
        mode === "fixed"
    );

    refresh();
}


// ===============================
// START WEBCAM OR SAMPLE VIDEO
// ===============================

async function startVideo(source) {

    const result = await post(
        "/api/video/start",
        {
            source: source
        }
    );

    if (!result) return;

    if (result.message) {
        alert(result.message);
    }

    refresh();
}


// ===============================
// STOP VIDEO
// ===============================

async function stopVideo() {

    const result = await post(
        "/api/video/stop"
    );

    if (!result) return;

    if (result.message) {
        alert(result.message);
    }

}


// ===============================
// EMERGENCY PRIORITY
// ===============================

async function emergency() {

    const result = await post(
        "/api/emergency",
        {
            approach: $("approach").value
        }
    );

    if (!result) return;

    refresh();
}


// ===============================
// SIMULATED TRAFFIC VIOLATION
// ===============================

async function violationDemo() {

    const result = await post(
        "/api/violation-demo",
        {
            approach: $("approach").value
        }
    );

    if (!result) return;

    if (result.message) {
        alert(result.message);
    }

    refresh();
}


// ===============================
// RESET TRAFFIC CONTROLLER
// ===============================

async function resetController() {

    const result = await post("/api/reset");

    if (!result) return;

    refresh();
}


// ===============================
// UPDATE TRAFFIC SIGNAL LIGHTS
// ===============================

function updateLamp(id, state) {

    const lamp = $(id);

    if (!lamp) return;

    lamp.className =
        "lamp " +
        (state === "GREEN" ? "green" : "red");
}


// ===============================
// UPDATE DASHBOARD
// ===============================

async function refresh() {

    try {

        const response = await fetch(
            "/api/status"
        );

        if (!response.ok) {
            throw new Error(
                "Backend API error: " + response.status
            );
        }

        const data = await response.json();

        const s = data.controller;
        const c = data.counts;
        const z = data.summary;

        // AI STATUS

        $("aiStatus").textContent =
            data.ai_available
                ? "YOLO READY"
                : "YOLO NOT READY";

        $("aiStatus").title =
            data.ai_message || "";

        // CONTROL MODE

        $("modeTag").textContent =
            s.mode.toUpperCase();

        // SIGNAL LIGHTS

        const directions = [
            "north",
            "east",
            "south",
            "west"
        ];

        directions.forEach(function (direction) {

            updateLamp(
                direction,
                s.signals[direction]
            );

        });

        // ACTIVE SIGNAL

        $("active").textContent =
            s.active.toUpperCase();

        $("remaining").textContent =
            s.phase_remaining;

        // STATISTICS

        $("observations").textContent =
            z.vehicle_observations;

        $("samples").textContent =
            z.samples;

        $("density").textContent =
            z.average_density;

        $("eventsCount").textContent =
            z.events;

        // VEHICLE COUNTS

        const cars = c.car || 0;
        const motorcycles = c.motorcycle || 0;
        const buses = c.bus || 0;
        const trucks = c.truck || 0;

        $("cars").textContent = cars;

        $("motorcycles").textContent =
            motorcycles;

        $("buses").textContent = buses;

        $("trucks").textContent = trucks;

        // VEHICLE CHART

        if (countChart) {

            countChart.data.datasets[0].data = [
                cars,
                motorcycles,
                buses,
                trucks
            ];

            countChart.update("none");
        }

        // DENSITY CHART

        if (densityChart) {

            densityChart.data.datasets[0].data =
                directions.map(function (direction) {
                    return s.densities[direction];
                });

            densityChart.update("none");
        }

        // GREEN SIGNAL TIMINGS

        $("timings").innerHTML =
            directions.map(function (direction) {

                return `
                    <div>
                        ${direction.toUpperCase()}
                        <b>${s.green_times[direction]}s</b>
                    </div>
                `;

            }).join("");

        // EVENT MONITOR

        const eventResponse = await fetch(
            "/api/events"
        );

        if (!eventResponse.ok) {
            throw new Error("Could not load events.");
        }

        const eventData =
            await eventResponse.json();

        if (eventData.length > 0) {

            $("eventList").innerHTML =
                eventData.map(function (event) {

                    return `
                        <div class="event">
                            <strong>${event.type}</strong>
                            · ${event.details}

                            <br>

                            <small>${event.time}</small>
                        </div>
                    `;

                }).join("");

        } else {

            $("eventList").textContent =
                "No events recorded yet.";
        }

    } catch (error) {

        console.error(
            "Dashboard refresh error:",
            error
        );

        const status = $("aiStatus");

        if (status) {
            status.textContent = "CONNECTION ERROR";
            status.title = error.message;
        }
    }
}


// ===============================
// START DASHBOARD
// ===============================

document.addEventListener(
    "DOMContentLoaded",
    function () {

        makeCharts();

        refresh();

        // Refresh dashboard every 1.5 seconds

        setInterval(function () {
            refresh();
        }, 1500);

    }
);

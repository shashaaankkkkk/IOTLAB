document.addEventListener('DOMContentLoaded', function() {
    const ctx = document.getElementById('ecgChart');
    if (!ctx) return;

    const patientIdInput = document.getElementById('current-patient-id');
    const targetPatientId = patientIdInput ? parseInt(patientIdInput.value) : null;

    const MAX_DATA_POINTS = 50;

    const ecgChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(MAX_DATA_POINTS).fill(''),
            datasets: [{
                label: 'ECG Signal',
                data: Array(MAX_DATA_POINTS).fill(0),
                borderColor: '#1a73e8',
                backgroundColor: 'rgba(26, 115, 232, 0.1)',
                borderWidth: 2,
                pointRadius: 0,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            scales: {
                y: {
                    min: 0,
                    max: 1023, /* Arduino analog read resolution typical */
                    grid: { color: '#f1f3f4' }
                },
                x: {
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });

    const bpmCtx = document.getElementById('bpmChart');
    let bpmChart = null;
    if (bpmCtx) {
        bpmChart = new Chart(bpmCtx, {
            type: 'line',
            data: {
                labels: Array(MAX_DATA_POINTS).fill(''),
                datasets: [{
                    label: 'Heart Rate (BPM)',
                    data: Array(MAX_DATA_POINTS).fill(0),
                    borderColor: '#ff3d00', /* Accent red color */
                    backgroundColor: 'rgba(255, 61, 0, 0.1)',
                    borderWidth: 2,
                    pointRadius: 0,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: false,
                scales: {
                    y: {
                        min: 40,
                        max: 180,
                        grid: { color: '#f1f3f4' }
                    },
                    x: {
                        grid: { display: false }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }

    // WebSocket Component
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/ecg/`;
    const socket = new WebSocket(wsUrl);

    socket.onopen = function(e) {
        console.log("WebSocket connection established");
    };

    socket.onmessage = function(e) {
        const data = JSON.parse(e.data);

        // Filter messages for the current page's patient
        if (targetPatientId && data.patient_id !== targetPatientId) {
            return; // Ignore data from other patients
        }

        // Update DOM Elements
        const bpmEl = document.getElementById('bpm-val');
        if (bpmEl) {
            bpmEl.innerHTML = `${data.bpm} <span>bpm</span>`;
        }
        
        const statusEl = document.getElementById('status-val');
        if (statusEl) {
            if (data.bpm < 60 || data.bpm > 110) {
                statusEl.textContent = 'Critical';
                statusEl.className = 'card-value status-critical';
            } else {
                statusEl.textContent = 'Normal';
                statusEl.className = 'card-value status-normal';
            }
        }

        // Update Chart
        ecgChart.data.datasets[0].data.push(data.ecg_value);
        ecgChart.data.datasets[0].data.shift(); // remove oldest
        ecgChart.update();

        // Update BPM Chart if it exists
        if (bpmChart) {
            bpmChart.data.datasets[0].data.push(data.bpm);
            bpmChart.data.datasets[0].data.shift();
            bpmChart.update();
        }
    };

    socket.onclose = function(e) {
        console.error("WebSocket closed unexpectedly. Please check server.");
    };

    // Toggle Button Logic
    const toggleBtn = document.getElementById('toggleDataBtn');
    let isMock = false;
    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            isMock = !isMock;
            toggleBtn.textContent = isMock ? 'Switch to Real Data' : 'Switch to Mock Data';
            if (socket.readyState === WebSocket.OPEN) {
                socket.send(JSON.stringify({ action: 'set_mock', value: isMock }));
            }
        });
    }
});

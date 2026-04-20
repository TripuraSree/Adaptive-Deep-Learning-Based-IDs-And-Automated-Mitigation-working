let intervalId = null;

// SOUND
let alertAudio = null;
let soundReady = false;
let isAlarmPlaying = false;

function enableSound() {
    if(soundReady) return;

    alertAudio = new Audio("/static/beep.wav");
    alertAudio.loop = true;

    alertAudio.play()
    .then(() => {
        alertAudio.pause();
        alertAudio.currentTime = 0;
        soundReady = true;
    })
    .catch(() => {});
}

function startAlarm() {
    if(!soundReady || isAlarmPlaying) return;
    alertAudio.currentTime = 0;
    alertAudio.play();
    isAlarmPlaying = true;
}

function stopAlarm() {
    if(alertAudio) {
        alertAudio.pause();
        alertAudio.currentTime = 0;
    }
    isAlarmPlaying = false;
}

// CHART
const ctx = document.getElementById('chart');

const chart = new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['Normal Traffic','Intrusion'],
        datasets: [{
            data: [0,0],
            backgroundColor: ['#22d3ee','#ef4444']
        }]
    }
});

// STATUS
function updateStatus(data) {

    const status = document.getElementById("status");
    const alertBox = document.getElementById("alert-box");

    if(data.result === "Intrusion Detected") {

        status.style.display = "none";

        alertBox.style.display = "block";
        alertBox.innerHTML = `
            🚨 <b>INTRUSION DETECTED</b><br><br>
            Attack Type: ${data.attack_type}<br>
            Source IP: ${data.ip}<br><br>
            🔴 Mitigation: IP Blocked Successfully
        `;

        startAlarm();

    } else {

        status.style.display = "block";
        status.innerText = "✅ Normal Traffic";
        status.style.color = "#22d3ee";

        alertBox.style.display = "none";
        stopAlarm();
    }
}

// FETCH
function detectOnce() {
    fetch("/api/detect").then(res => res.json()).then(updateStatus);
}

function loadStats() {
    fetch("/api/stats").then(res => res.json()).then(data => {
        document.getElementById("total").innerText = data.total;
        document.getElementById("attacks").innerText = data.attacks;
        document.getElementById("normal").innerText = data.normal;

        chart.data.datasets[0].data = [data.normal, data.attacks];
        chart.update();
    });
}

function loadLogs() {
    fetch("/api/logs").then(res => res.json()).then(data => {
        document.getElementById("logs").innerHTML =
            data.logs.map(l => `<p>${l}</p>`).join("");
    });
}

// START
function startDetection() {
    if(intervalId !== null) return;

    enableSound();

    intervalId = setInterval(() => {
        detectOnce();
        loadStats();
        loadLogs();
    }, 2000);
}

// STOP
function stopDetection() {
    clearInterval(intervalId);
    intervalId = null;

    stopAlarm();

    document.getElementById("status").style.display = "block";
    document.getElementById("status").innerText = "System Monitoring Stopped";
    document.getElementById("alert-box").style.display = "none";
}
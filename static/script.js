document.addEventListener('DOMContentLoaded', () => {
    const fields = ['email', 'password', 'cc_email', 'excel_path', 'resume_path', 'start_row', 'subject', 'body_template'];

    // Load saved values from local storage
    fields.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            const savedValue = localStorage.getItem('email_automator_' + id);
            // For start_row, we'll try to get it from local storage first, 
            // but we'll also update it from the server's state later.
            if (savedValue !== null) {
                el.value = savedValue;
            }

            // Listen for changes and save them
            el.addEventListener('input', () => {
                localStorage.setItem('email_automator_' + id, el.value);
            });
        }
    });

    // Check server state to initialize start_row if not set or for persistence
    fetch('/status').then(res => res.json()).then(data => {
        if (data.last_row_index) {
            const startRowEl = document.getElementById('start_row');
            // If the value in input is 454 (default) or empty, use server value
            if (startRowEl.value === "454" || startRowEl.value === "") {
                startRowEl.value = data.last_row_index;
            }
        }
    });
});

document.getElementById('startBtn').addEventListener('click', async function () {
    // Gather data
    const data = {
        email: document.getElementById('email').value,
        password: document.getElementById('password').value,
        cc_email: document.getElementById('cc_email').value,
        excel_path: document.getElementById('excel_path').value,
        resume_path: document.getElementById('resume_path').value,
        start_row: document.getElementById('start_row').value,
        subject: document.getElementById('subject').value,
        body_template: document.getElementById('body_template').value
    };

    // Basic Validation
    if (!data.email || !data.password || !data.excel_path || !data.resume_path) {
        alert("Please fill in all the required fields (Email, Password, Excel, Resume).");
        return;
    }

    // UI Updates
    const startBtn = document.getElementById('startBtn');
    const progressContainer = document.getElementById('progressContainer');
    const statusText = document.getElementById('statusText');
    const progressBar = document.getElementById('progressBar');

    startBtn.disabled = true;
    startBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Initializing...';
    progressContainer.classList.remove('hidden');
    progressBar.classList.add('loading');
    statusText.innerText = "Connecting to backend...";

    try {
        // Start Request
        const response = await fetch('/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            // Start Polling for Status
            pollStatus();
        } else {
            showError(result.message);
            if (result.message.includes("Wait!")) {
                const cooldownBox = document.getElementById('cooldownBox');
                const cooldownText = document.getElementById('cooldownText');
                cooldownBox.classList.remove('hidden');
                cooldownText.innerText = result.message;
            }
        }
    } catch (err) {
        showError("Failed to connect to the server.");
    }
});

function pollStatus() {
    const statusText = document.getElementById('statusText');
    const progressCount = document.getElementById('progressCount');
    const progressBar = document.getElementById('progressBar');
    const startBtn = document.getElementById('startBtn');
    const startRowInput = document.getElementById('start_row');

    const interval = setInterval(async () => {
        try {
            const res = await fetch('/status');
            const data = await res.json();

            statusText.innerText = data.status;
            if (progressCount && data.total > 0) {
                progressCount.innerText = `${data.sent} / ${data.total}`;
                const percent = (data.sent / data.total) * 100;
                progressBar.style.width = percent + '%';
            }

            if (data.last_row_index !== undefined && data.is_running) {
                startRowInput.value = data.last_row_index;
            }

            if (data.error) {
                clearInterval(interval);
                showError(data.error);
                return;
            }

            if (!data.is_running && data.status !== "Idle" && data.status !== "Initializing...") {
                // Finished
                clearInterval(interval);
                startBtn.disabled = false;
                startBtn.innerHTML = '<i class="fa-solid fa-check"></i> Completed';
                startBtn.style.background = 'linear-gradient(135deg, #10b981, #059669)'; // Green
                progressBar.classList.remove('loading');
                progressBar.style.width = '100%';

                // Auto-fill Start Row
                if (data.last_row_index !== undefined) {
                    startRowInput.value = data.last_row_index;
                    // Trigger input event to save to local storage
                    startRowInput.dispatchEvent(new Event('input'));
                }
            }
        } catch (err) {
            console.error(err);
        }
    }, 2000);
}

function showError(msg) {
    const statusText = document.getElementById('statusText');
    const progressBar = document.getElementById('progressBar');
    const startBtn = document.getElementById('startBtn');

    statusText.innerText = "Error: " + msg;
    statusText.style.color = "#ef4444";
    progressBar.classList.remove('loading');
    progressBar.style.background = "#ef4444";

    startBtn.disabled = false;
    startBtn.innerHTML = '<i class="fa-solid fa-rocket"></i> Try Again';
}

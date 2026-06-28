document.addEventListener("DOMContentLoaded", () => {
    const authOverlay = document.getElementById("auth-overlay");
    const chatInterface = document.getElementById("chat-interface");
    const apiKeyInput = document.getElementById("api-key-input");
    const authBtn = document.getElementById("auth-btn");
    const authError = document.getElementById("auth-error");
    
    const chatForm = document.getElementById("chat-form");
    const chatInput = document.getElementById("chat-input");
    const chatHistory = document.getElementById("chat-history");
    const sendBtn = document.getElementById("send-btn");
    const micBtn = document.getElementById("mic-btn");

    let apiKey = localStorage.getItem("mj_api_key");

    // Initialization check
    if (apiKey) {
        checkAuth(apiKey);
    } else {
        showAuth();
    }

    // --- Authentication ---
    authBtn.addEventListener("click", () => {
        const key = apiKeyInput.value.trim();
        if (key) {
            authBtn.textContent = "Connecting...";
            checkAuth(key);
        }
    });

    async function checkAuth(key) {
        try {
            const res = await fetch("/api/health", {
                headers: { "Authorization": `Bearer ${key}` }
            });
            if (res.ok) {
                apiKey = key;
                localStorage.setItem("mj_api_key", key);
                showChat();
            } else {
                showAuth("Invalid API Key. Please check the server console.");
            }
        } catch (e) {
            showAuth("Cannot connect to local MJ Server.");
        } finally {
            authBtn.textContent = "Connect to MJ";
        }
    }

    function showAuth(errorMsg = "") {
        authOverlay.classList.add("active");
        chatInterface.classList.add("hidden");
        authError.textContent = errorMsg;
    }

    function showChat() {
        authOverlay.classList.remove("active");
        chatInterface.classList.remove("hidden");
        chatInput.focus();
    }

    // --- Chat Logic ---
    chatForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const text = chatInput.value.trim();
        if (!text) return;

        // Add user message
        appendMessage(text, "user");
        chatInput.value = "";
        
        // Disable input while waiting
        chatInput.disabled = true;
        sendBtn.disabled = true;

        // Show typing indicator
        const typingId = appendTypingIndicator();

        try {
            const res = await fetch("/api/query", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${apiKey}`
                },
                body: JSON.stringify({ text })
            });

            removeMessage(typingId);

            if (res.ok) {
                const data = await res.json();
                appendMessage(data.response, "mj");
            } else if (res.status === 401 || res.status === 403) {
                appendMessage("Session expired. Please reconnect.", "system");
                localStorage.removeItem("mj_api_key");
                setTimeout(() => showAuth(), 2000);
            } else {
                appendMessage("Error communicating with MJ.", "system");
            }
        } catch (e) {
            removeMessage(typingId);
            appendMessage("Network error. Is the MJ server running?", "system");
        } finally {
            chatInput.disabled = false;
            sendBtn.disabled = false;
            chatInput.focus();
        }
    });

    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message msg-${sender}`;
        msgDiv.textContent = text;
        chatHistory.appendChild(msgDiv);
        scrollToBottom();
    }

    function appendTypingIndicator() {
        const id = "typing-" + Date.now();
        const msgDiv = document.createElement("div");
        msgDiv.id = id;
        msgDiv.className = `message msg-mj typing-indicator`;
        msgDiv.innerHTML = `<span class="dot"></span><span class="dot"></span><span class="dot"></span>`;
        chatHistory.appendChild(msgDiv);
        scrollToBottom();
        return id;
    }

    function removeMessage(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    function scrollToBottom() {
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // --- Voice Logic ---
    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        micBtn.addEventListener("mousedown", startRecording);
        micBtn.addEventListener("touchstart", (e) => { e.preventDefault(); startRecording(); });
        
        micBtn.addEventListener("mouseup", stopRecording);
        micBtn.addEventListener("mouseleave", stopRecording);
        micBtn.addEventListener("touchend", stopRecording);
    } else {
        micBtn.style.display = "none";
    }

    async function startRecording() {
        if (isRecording) return;
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];
            
            mediaRecorder.ondataavailable = e => {
                audioChunks.push(e.data);
            };
            
            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                await sendVoiceCommand(audioBlob);
                stream.getTracks().forEach(track => track.stop());
            };
            
            mediaRecorder.start();
            isRecording = true;
            micBtn.classList.add("recording");
        } catch (err) {
            console.error("Mic access denied or error:", err);
            appendMessage("Microphone access denied.", "system");
        }
    }

    function stopRecording() {
        if (!isRecording) return;
        mediaRecorder.stop();
        isRecording = false;
        micBtn.classList.remove("recording");
    }

    async function sendVoiceCommand(audioBlob) {
        appendMessage("🎤 (Voice Command)", "user");
        
        chatInput.disabled = true;
        sendBtn.disabled = true;
        micBtn.disabled = true;
        const typingId = appendTypingIndicator();

        const formData = new FormData();
        formData.append("file", audioBlob, "voice_cmd.webm");

        try {
            const res = await fetch("/api/voice", {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${apiKey}`
                },
                body: formData
            });

            removeMessage(typingId);

            if (res.ok) {
                const data = await res.json();
                appendMessage(data.response, "mj");
            } else if (res.status === 401 || res.status === 403) {
                appendMessage("Session expired. Please reconnect.", "system");
                localStorage.removeItem("mj_api_key");
                setTimeout(() => showAuth(), 2000);
            } else {
                appendMessage("Error communicating with MJ Voice API.", "system");
            }
        } catch (e) {
            removeMessage(typingId);
            appendMessage("Network error.", "system");
        } finally {
            chatInput.disabled = false;
            sendBtn.disabled = false;
            micBtn.disabled = false;
            chatInput.focus();
        }
    }

    // --- Service Worker Registration ---
    if ("serviceWorker" in navigator) {
        navigator.serviceWorker.register("/sw.js").then(reg => {
            console.log("Service Worker registered successfully.", reg);
        }).catch(err => {
            console.error("Service Worker registration failed: ", err);
        });
    }
});

async function sendMessage() {
    const input = document.getElementById("user-input");
    const chatBox = document.getElementById("chat-box");
    const sendButton = document.getElementById("send-button");

    const message = input.value.trim();

    if (!message) return;

    const userMessage = document.createElement("div");
    userMessage.className = "message user";
    userMessage.textContent = message;
    chatBox.appendChild(userMessage);

    input.value = "";
    sendButton.disabled = true;

    const loading = document.createElement("div");
    loading.className = "message assistant";
    loading.innerHTML = `
    🤖 TaskPilot is thinking
    <div class="loading-dots">
        <span></span>
        <span></span>
        <span></span>
    </div>
`;
    chatBox.appendChild(loading);

    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        const response = await fetch("/run", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                request: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed.");
        }

        loading.replaceChildren();

        if (data.status === "success") {
            const agent = document.createElement("div");
            agent.className = `agent-badge ${data.selected_agent}`;
            agent.textContent = `🤖 ${data.selected_agent.replace("_", " ").toUpperCase()}`;

            const result = document.createElement("div");
            result.className = "agent-result";
            result.textContent = formatResult(data.result);

            loading.appendChild(agent);
            loading.appendChild(result);
        } else {
            loading.textContent = `Error: ${data.error || "Something went wrong."}`;
        }

    } catch (error) {
        loading.textContent = `Error: ${error.message}`;
    }

    sendButton.disabled = false;
    chatBox.scrollTop = chatBox.scrollHeight;
}


function formatResult(result) {
    if (!result) return "No result returned.";

    if (result.agent === "math_agent") {
        return `Operation: ${result.operation}\nResult: ${result.result}`;
    }

    if (result.agent === "time_agent") {
        return `Date: ${result.result.date}\nTime: ${result.result.time}\nDay: ${result.result.day}`;
    }

    if (result.agent === "planning_agent") {
        return result.result;
    }

    return JSON.stringify(result, null, 2);
}


document.getElementById("user-input").addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
function clearChat() {
    const chatBox = document.getElementById("chat-box");

    chatBox.innerHTML = `
        <div class="message assistant">
            Hello! I'm TaskPilot AI. How can I help you today?
        </div>
    `;
}

async function loadHistory() {
    const chatBox = document.getElementById("chat-box");

    try {
        const response = await fetch("/history");
        const data = await response.json();

        if (!response.ok) {
            throw new Error("Could not load conversation history.");
        }

        chatBox.innerHTML = "";

        data.history.forEach(conversation => {
            const userMessage = document.createElement("div");
            userMessage.className = "message user";
            userMessage.textContent = conversation[0];

            const aiMessage = document.createElement("div");
            aiMessage.className = "message assistant";

            const agent = document.createElement("div");
            agent.className = `agent-badge ${conversation[2]}`;
            agent.textContent = `🤖 ${conversation[2].replace("_", " ").toUpperCase()}`;

            const result = document.createElement("div");
            result.className = "agent-result";
            try {
    const savedResponse = JSON.parse(conversation[1]);

    if (savedResponse.status === "success") {
        result.textContent = formatResult(savedResponse.result);
    } else {
        result.textContent = savedResponse.error || "Task failed.";
    }

} catch (error) {
    result.textContent = conversation[1];
}

            aiMessage.appendChild(agent);
            aiMessage.appendChild(result);

            chatBox.appendChild(userMessage);
            chatBox.appendChild(aiMessage);
        });

        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {
        alert(error.message);
    }
}

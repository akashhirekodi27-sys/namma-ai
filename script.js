const messages = document.getElementById("messages");
const chatArea = document.getElementById("chatArea");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const welcome = document.getElementById("welcome");

let history = [];
let loading = false;

function addMessage(text, sender) {
    const message = document.createElement("div");

    message.className = "message " +
        (sender === "user" ? "user-message" : "bot-message");

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = sender === "user" ? "Y" : "N";

    const content = document.createElement("div");
    content.className = "message-content";
    content.textContent = text;

    message.appendChild(avatar);
    message.appendChild(content);

    messages.appendChild(message);

    chatArea.scrollTop = chatArea.scrollHeight;

    return message;
}

async function sendMessage(text) {
    text = text.trim();

    if (!text || loading) return;

    loading = true;
    sendBtn.disabled = true;

    welcome.style.display = "none";

    addMessage(text, "user");

    userInput.value = "";

    const previousHistory = [...history];

    const typing = addMessage("Namma AI is thinking...", "bot");

    try {
        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: text,
                history: previousHistory
            })
        });

        const data = await response.json();

        typing.remove();

        if (!response.ok) {
            throw new Error(data.error || data.reply || "Server error");
        }

        addMessage(data.reply, "bot");

        history.push({
            role: "user",
            text: text
        });

        history.push({
            role: "model",
            text: data.reply
        });

    } catch (error) {
        typing.remove();

        addMessage(
            "Connection problem. Please check the server and try again.\n" +
            error.message,
            "bot"
        );

    } finally {
        loading = false;
        sendBtn.disabled = false;
        userInput.focus();
    }
}

sendBtn.addEventListener("click", () => {
    sendMessage(userInput.value);
});

userInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage(userInput.value);
    }
});

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => {
        sendMessage(button.textContent);
    });
});

document.getElementById("newChat").addEventListener("click", () => {
    history = [];
    messages.innerHTML = "";
    welcome.style.display = "block";
});

document.getElementById("clearChat").addEventListener("click", () => {
    history = [];
    messages.innerHTML = "";
    welcome.style.display = "block";
});
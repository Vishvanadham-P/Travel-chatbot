const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatBox = document.getElementById("chat-box");


/* =========================
   DESTINATION BACKGROUNDS
========================= */

const destinationImages = {

    kerala:
        "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=2000&q=85",

    goa:
        "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=2000&q=85",

    ooty:
        "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=2000&q=85",

    chennai:
        "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=2000&q=85",

    mumbai:
        "https://images.unsplash.com/photo-1570168007204-dfb528c6958f?auto=format&fit=crop&w=2000&q=85",

    delhi:
        "https://images.unsplash.com/photo-1587474260584-136574528ed5?auto=format&fit=crop&w=2000&q=85",

    bangalore:
        "https://images.unsplash.com/photo-1596176530529-78163a4f7af2?auto=format&fit=crop&w=2000&q=85",

    manali:
        "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=2000&q=85",

    default:
        "https://images.unsplash.com/photo-1500534623283-312aade485b7?auto=format&fit=crop&w=2000&q=85"
};


/* =========================
   CHANGE BACKGROUND
========================= */

function changeBackground(message) {

    const text = message.toLowerCase();

    let destination = "default";

    if (text.includes("kerala")) {
        destination = "kerala";
    }

    else if (text.includes("goa")) {
        destination = "goa";
    }

    else if (text.includes("ooty")) {
        destination = "ooty";
    }

    else if (text.includes("chennai")) {
        destination = "chennai";
    }

    else if (text.includes("mumbai")) {
        destination = "mumbai";
    }

    else if (text.includes("delhi")) {
        destination = "delhi";
    }

    else if (
        text.includes("bangalore") ||
        text.includes("bengaluru")
    ) {
        destination = "bangalore";
    }

    else if (text.includes("manali")) {
        destination = "manali";
    }

    document.body.style.backgroundImage =
        `linear-gradient(
            rgba(5, 12, 16, 0.55),
            rgba(5, 10, 14, 0.78)
        ),
        url("${destinationImages[destination]}")`;
}


/* =========================
   ADD MESSAGE
========================= */

function addMessage(message, type) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add(
        "message",
        type === "user" ? "user-message" : "ai-message"
    );

    if (type === "ai") {

        messageDiv.innerHTML = `
            <strong>Voyara AI</strong>
            <p>${message.replace(/\n/g, "<br>")}</p>
        `;

    } else {

        messageDiv.innerHTML = `
            <p>${message}</p>
        `;
    }

    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;
}


/* =========================
   SEND MESSAGE
========================= */

async function sendMessage() {

    const message = input.value.trim();

    if (!message) {
        return;
    }


    /* Change background according to destination */

    changeBackground(message);


    /* Show user message */

    addMessage(message, "user");

    input.value = "";

    sendBtn.disabled = true;
    sendBtn.textContent = "...";


    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });


        const data = await response.json();


        if (response.status === 429) {

    addMessage(
        "⏳ Voyara AI is temporarily busy. Please try again later.",
        "ai"
    );

} else if (data.reply) {

    addMessage(data.reply, "ai");

} else {

    addMessage(
        "Sorry, I couldn't generate a response.",
        "ai"
    );
}


    } catch (error) {

        console.error(error);

        addMessage(
            "Something went wrong. Please try again.",
            "ai"
        );

    }


    sendBtn.disabled = false;
    sendBtn.textContent = "Send";
}


/* =========================
   BUTTON CLICK
========================= */

sendBtn.addEventListener("click", sendMessage);


/* =========================
   ENTER KEY
========================= */

input.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {

        sendMessage();

    }

});
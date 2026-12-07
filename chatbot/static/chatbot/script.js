async function sendQuestion() {

    const input =
        document.getElementById("question");

    const question =
        input.value.trim();

    if (!question) {
        return;
    }


    addMessage(question, "user");

    input.value = "";


    try {

        const response = await fetch(
            "/api/chat/chat/",
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    question: question
                })
            }
        );


        const data =
            await response.json();


        if (data.answer) {

            addMessage(
                data.answer,
                "bot"
            );

        } else {

            addMessage(
                "Something went wrong.",
                "bot"
            );

        }

    } catch (error) {

        addMessage(
            "Unable to connect to the server.",
            "bot"
        );
    }
}


function addMessage(message, type) {

    const chatBox =
        document.getElementById("chat-box");


    const messageElement =
        document.createElement("div");


    messageElement.classList.add(
        type + "-message"
    );


    messageElement.textContent =
        message;


    chatBox.appendChild(
        messageElement
    );


    chatBox.scrollTop =
        chatBox.scrollHeight;
}


document
    .getElementById("question")
    .addEventListener(
        "keypress",
        function(event) {

            if (event.key === "Enter") {

                sendQuestion();

            }

        }
    );
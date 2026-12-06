
const questionItems = document.querySelectorAll(".question-item");
const questionContent = document.getElementById("question-content");
const expectedAnswer = document.getElementById("expected-answer");
const chatbotAnswer = document.getElementById("chatbot-answer");

questionItems.forEach(item => {
    item.addEventListener("click", () => {
        questionItems.forEach(question => { question.classList.remove("active"); });

        item.classList.add("active");

        questionContent.textContent = item.querySelector(".question-text").textContent;
        expectedAnswer.textContent = item.dataset.expected;
        chatbotAnswer.textContent = item.dataset.actual;
    });
});
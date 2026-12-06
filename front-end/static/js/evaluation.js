
const questionItems = document.querySelectorAll(".question-item");
const questionContent = document.getElementById("question-content");
const expectedAnswer = document.getElementById("expected-answer");
const chatbotAnswer = document.getElementById("chatbot-answer");
const evaluationResults = document.getElementById("evaluation-results");

evaluationResults.style.display = "none";

questionItems.forEach(item => {
    item.addEventListener("click", () => {
        evaluationResults.style.display = "revert";

        questionItems.forEach(question => { question.classList.remove("active"); });

        item.classList.add("active");

        questionContent.textContent = item.querySelector(".question-text").textContent;
        expectedAnswer.textContent = item.dataset.expected;
        chatbotAnswer.textContent = item.dataset.actual;
    });
});
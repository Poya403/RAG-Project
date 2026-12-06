
const questionItems = document.querySelectorAll(".question-item");

questionItems.forEach(item => {
    item.addEventListener("click", () => {
        questionItems.forEach(question => { question.classList.remove("active"); });
        item.classList.add("active");
        const questionId = item.dataset.id;
        console.log("Selected Question ID:", questionId);
    });
});
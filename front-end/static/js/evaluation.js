const questionItems = document.querySelectorAll(".question-item");

const evaluationLayout = document.querySelector(".evaluation-layout");
const questionContent = document.getElementById("question-content");
const expectedAnswer = document.getElementById("expected-answer");
const chatbotAnswer = document.getElementById("chatbot-answer");

const metricsGrid = document.getElementById("metrics-grid");
const totalScore = document.getElementById("total-score");

const progress = document.getElementById("evaluation-progress");
const evaluateButton = document.getElementById("evaluate-question-btn");
const refreshAnswerBtn = document.getElementById("refresh-answer-btn");

// GLOBAL VARIABLES
let selectedQuestionId = null;
let isEvaluating = false;
let evaluationResults = {};
// refresh answer chatbot action
let processing = false;

function selectQuestion(event) {
    const item = event.currentTarget;

    evaluationLayout.classList.add("has-selection");

    questionItems.forEach(question => {question.classList.remove("active");});
    item.classList.add("active");

    selectedQuestionId = item.dataset.id;

    questionContent.textContent = item.querySelector(".question-text").textContent.trim();

    expectedAnswer.textContent = item.dataset.expected;
    chatbotAnswer.textContent = item.dataset.actual;

    resetMetricCards();

    if (progress) progress.textContent = "";

    const previousResult = evaluationResults[selectedQuestionId];
    if (previousResult) displayQuestionResult(previousResult);

    updateEvaluateButton();
}

function renderMetricCards() {
    if (!metricsGrid) return;

    metricsGrid.innerHTML = "";

    METRICS.forEach(metric => {
        const article = document.createElement("article");
        article.className = "metric-item";
        article.id = `metric-${metric.key}`;

        const iconContainer = document.createElement("div");
        iconContainer.className = "metric-icon";

        const icon = document.createElement("i");
        icon.className = `fa-solid ${metric.icon}`;

        iconContainer.appendChild(icon);

        const infoContainer = document.createElement("div");
        infoContainer.className = "metric-info";

        const title = document.createElement("h3");
        title.textContent = metric.title;

        const description = document.createElement("p");
        description.textContent = metric.description;

        const note = document.createElement("p");
        note.className = "metric-note";
        note.id = `note-${metric.key}`;

        infoContainer.append(title, description, note);

        const score = document.createElement("span");
        score.className = "metric-score";
        score.id = `score-${metric.key}`;
        score.textContent = "—";

        article.append(iconContainer, infoContainer, score);

        metricsGrid.appendChild(article);
    });
}

function updateMetricCards(criteria) {
    METRICS.forEach(metric => {
        const scoreElement = document.getElementById(`score-${metric.key}`);
        const noteElement = document.getElementById(`note-${metric.key}`);

        if (!scoreElement) return;

        const criterion = criteria?.[metric.key];

        if (noteElement) 
            noteElement.textContent = criterion?.note || "";

        if (!criterion || !criterion.applicable) {
            scoreElement.textContent = "غیرقابل ارزیابی";
            return;
        }

        scoreElement.textContent = `${criterion.score}/5`;
    });
}

function resetMetricCards() {
    METRICS.forEach(metric => {
        const scoreElement = document.getElementById(`score-${metric.key}`);
        const noteElement = document.getElementById(`note-${metric.key}`);

        if (scoreElement) scoreElement.textContent = "—";
        if (noteElement) noteElement.textContent = "";
    });
}

function showQuestionStatus(questionId, message) {
    let container = document.getElementById(`question-status-${questionId}`);

    if (!container) {
        const button = document.querySelector(`.question-item[data-id="${questionId}"]`);

        if (!button) return;

        container = document.createElement("span");
        container.className = "question-status";
        container.id = `question-status-${questionId}`;

        button.appendChild(container);
    }

    container.textContent = message;
}


function displayQuestionResult(data) {
    if (!data) return;

    if (String(data.id) === String(selectedQuestionId)) 
        updateMetricCards(data.criteria || {});

    showQuestionStatus(
        data.id,
        data.review_status === "evaluated"
            ? "ارزیابی شد"
            : data.review_status === "skipped"
                ? "رد شد"
                : "خطا"
    );
}

function updateEvaluateButton() {
    if (!evaluateButton) return;

    if (!selectedQuestionId || processing) {
        evaluateButton.disabled = true;
        evaluateButton.textContent = "ارزیابی این سؤال";
        return;
    }

    const previousResult = evaluationResults[selectedQuestionId];

    evaluateButton.disabled = isEvaluating;
    if (previousResult?.review_status === "evaluated") {
        evaluateButton.textContent = "ارزیابی مجدد سوال";
    } else {
        evaluateButton.textContent = "ارزیابی این سؤال";
    }
}

async function loadEvaluationResults() {
    const response = await fetch("/api/evaluation/results");

    const result = await response.json();

    if (!response.ok || !result.success) {
        throw new Error(result.error || "خطا در دریافت نتایج ارزیابی");
    }

    evaluationResults = {};

    result.data.forEach(item => {
        evaluationResults[String(item.id)] = item;

        displayQuestionResult(item);
    });
}

async function evaluateQuestion(questionId) {
    if (isEvaluating || processing) return;

    isEvaluating = true;
    updateRefreshButton();
    const button = document.querySelector(`.question-item[data-id="${questionId}"]`);

    if (button)  button.disabled = true;

    if (evaluateButton) {
        evaluateButton.disabled = true;
        evaluateButton.textContent = "در حال ارزیابی...";
    }

    showQuestionStatus(questionId, "در حال ارزیابی...");

    if (progress)
        progress.textContent = "در حال ارسال پاسخ به مدل ارزیاب...";

    try {
        const response = await fetch(`/api/evaluation/run/${questionId}`, {method: "POST"});

        const result = await response.json();
        if (!response.ok || !result.success)
            throw new Error(result.error || "خطا در ارتباط با سرور");

        const data = result.data;
        evaluationResults[String(questionId)] = data;

        displayQuestionResult(result.data);

        if (result.data.review_status !== "evaluated") 
            throw new Error( result.data.error || "ارزیابی این سؤال ناموفق بود.");
        
        await loadMetrics();

        if (progress)
            progress.textContent = "ارزیابی سؤال با موفقیت انجام شد.";

        return true;

    } catch (error) {
        showQuestionStatus(questionId, "خطا");

        if (progress)
            progress.textContent = error.message;
        
        throw error;

    } finally {
        isEvaluating = false;
        if (button) button.disabled = false;
        updateEvaluateButton();
        updateRefreshButton();
    }
}

async function loadMetrics() {
    const response = await fetch("/api/evaluation/metrics");

    const result = await response.json();

    if (!response.ok || !result.success) {
        throw new Error(result.error || "خطا در دریافت گزارش");
    }

    const report = result.data;

    if (totalScore) {
        if (report.overall_valid) {
            totalScore.textContent =`${report.overall_score.toFixed(1)}%`;
        } else if (report.partial_average != null) {
            totalScore.textContent =`${report.partial_average.toFixed(1)}% (موقت)`;
        } else {
            totalScore.textContent = "—";
        }
    }

    return report;
}

document.addEventListener("DOMContentLoaded", async () => {
    renderMetricCards();

    questionItems.forEach(item => item.addEventListener("click", selectQuestion));

    if (refreshAnswerBtn) {
        refreshAnswerBtn.addEventListener("click", async () => {
            if (!selectedQuestionId) {
                alert("ابتدا یک سؤال را انتخاب کنید.");
                return;
            }

            if (processing) return;
            try {
                await refreshAnswer(selectedQuestionId);
            } catch (error) {
                alert(error.message);
            }
        });
    }
    updateRefreshButton();
    updateEvaluateButton();

    if (evaluateButton) {
        evaluateButton.addEventListener("click", async () => {
            if (!selectedQuestionId) {
                alert("ابتدا یک سؤال را انتخاب کنید.");
                return;
            }

            if (isEvaluating) return;

            try {
                await evaluateQuestion(selectedQuestionId);
            } catch (error) {
                alert(error.message);
            }
        });
    }

    try {
        await loadEvaluationResults();
        await loadMetrics();
    } catch (error) {
        console.error("خطا در بارگذاری اطلاعات ارزیابی:", error);

        if (progress) {
            progress.textContent = error.message;
        }
    }
});


function updateRefreshButton() {
    refreshAnswerBtn.disabled = questionContent.textContent.trim() === "" || processing || isEvaluating;
}

async function refreshAnswer(questionId){
    const question = questionContent.textContent.trim();

    // Check empty question
    if (!question || processing || isEvaluating) return;
    processing = true;
    updateRefreshButton();
    updateEvaluateButton();

    const isSameSelected = () => String(selectedQuestionId) === String(questionId);
    if (isSameSelected()) chatbotAnswer.textContent = "";

    try {
        const response = await fetch("/refresh_answer", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                question: question,
                id: questionId,
            })
        });

        // Check response status
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || "خطا در دریافت پاسخ");
        }

        // Read streaming response
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");

        let buffer = "";
        let fullAnswer = "";

        function processLine(line) {
            if (!line.trim()) return;
        
            const event = JSON.parse(line);

            if (event.type === "token") {
                fullAnswer += event.content;
                // Display tokens only if the same question is selected
                if (isSameSelected) {
                    chatbotAnswer.textContent += event.content;
                }
            }
        }

        while (true) {
            const {value, done} = await reader.read();

            if (done) break;

            buffer += decoder.decode(value, {stream: true});

            const lines = buffer.split("\n");
            buffer = lines.pop();

            for (const line of lines) processLine(line);
        }

        buffer += decoder.decode();
        if (buffer.trim()) processLine(buffer);

        const item = document.querySelector(`.question-item[data-id="${questionId}"]`);
        if (item) item.dataset.actual = fullAnswer;

        if (evaluationResults[String(questionId)]) {
            delete evaluationResults[String(questionId)];
            if (isSameSelected()) {
                resetMetricCards();
                const statusEl = document.getElementById(`question-status-${questionId}`);
                if (statusEl) statusEl.textContent = "";
            }
        }
    } catch (error) {
        // Show error only if the same question is still selected
        if (isSameSelected) {
            chatbotAnswer.textContent = "خطا: " + error.message;
        }
        console.error(error);

    } finally {
        processing = false;
        updateRefreshButton();
        updateEvaluateButton();
    }
}
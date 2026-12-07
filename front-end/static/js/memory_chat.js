function updateMemoryButton(memorySaved) {
    const button = document.getElementById("toggle-memory-button");

    const icon = button.querySelector("i");
    const text = button.querySelector("span");

    if (memorySaved) {
        button.classList.add("cancel-memory");
        button.classList.remove("active");

        icon.className = "fa-solid fa-bookmark";
        text.textContent = "لغو ذخیره";
    } else {
        button.classList.remove("cancel-memory");
        button.classList.remove("active");

        icon.className = "fa-regular fa-bookmark";
        text.textContent = "ذخیره حافظه";
    }
}

// request to API
async function toggleConversationMemory(conversationId) {
    try {
        const response = await fetch(
            `/conversations/${conversationId}/memory`,
            { method: "POST"}
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Failed to update memory state.");
        }

        updateMemoryButton(data.memory_saved);

        return data.memory_saved;

    } catch (error) {
        console.error("Error updating memory state:", error);
        return null;
    }
}
// events
memoryToggleButton.addEventListener("click", async () => {
    memoryToggleButton.disabled = true;

    try {
        newState = await toggleConversationMemory(currentConversationId);
        if (newState === null) return;

        updateMemoryButton(newState);

    } finally {
        memoryToggleButton.disabled = false;
    }
});
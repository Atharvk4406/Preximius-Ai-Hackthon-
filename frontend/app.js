// OmniAgent AI Frontend Application Script
// Conversational AI Copilot Interface

let toolsData = [];
let currentApiKey = localStorage.getItem("omni_gemini_key") || "";

document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    checkApiKeyStatus();
    loadToolsDirectory();
});

// --- Theme Management ---
function initTheme() {
    const savedTheme = localStorage.getItem("omni_theme") || "neon";
    const selector = document.getElementById("themeSelector");
    if (selector) selector.value = savedTheme;
    changeTheme(savedTheme);
}

function changeTheme(themeName) {
    document.body.className = `theme-${themeName}`;
    localStorage.setItem("omni_theme", themeName);
}

// --- API Key Credentials Management ---
function checkApiKeyStatus() {
    fetch("/api/config")
        .then(res => res.json())
        .then(data => {
            const badge = document.getElementById("keyStatusBadge");
            const input = document.getElementById("apiKeyInput");

            if (data.api_key_configured || currentApiKey) {
                badge.innerText = `API Key: ${data.masked_key || 'Configured'}`;
                badge.style.color = "#10b981";
                if (currentApiKey && input) input.value = currentApiKey;
            } else {
                badge.innerText = "API Key: Offline Mode";
                badge.style.color = "#f59e0b";
            }
        })
        .catch(err => console.log("Config status check:", err));
}

function openKeyModal() {
    document.getElementById("keyModal").classList.add("active");
}

function closeKeyModal() {
    document.getElementById("keyModal").classList.remove("active");
}

function toggleKeyVisibility() {
    const input = document.getElementById("apiKeyInput");
    const icon = document.getElementById("eyeIcon");
    if (input.type === "password") {
        input.type = "text";
        icon.className = "fa-solid fa-eye-slash";
    } else {
        input.type = "password";
        icon.className = "fa-solid fa-eye";
    }
}

function saveApiKey() {
    const input = document.getElementById("apiKeyInput");
    const val = input.value.trim();

    if (!val) {
        alert("Please enter a valid Gemini API key.");
        return;
    }

    fetch("/api/config/key", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: val })
    })
    .then(res => res.json())
    .then(data => {
        currentApiKey = val;
        localStorage.setItem("omni_gemini_key", val);
        alert(data.message || "API Key saved!");
        closeKeyModal();
        checkApiKeyStatus();
    })
    .catch(err => alert("Error saving API Key: " + err));
}

// --- Tools Directory Loader ---
function loadToolsDirectory() {
    fetch("/api/tools")
        .then(res => res.json())
        .then(data => {
            toolsData = data.tools || [];
            populateToolsInventory();
            populateSandboxDropdown();
        })
        .catch(err => console.error("Error loading tools:", err));
}

function populateToolsInventory() {
    const container = document.getElementById("toolsInventoryList");
    if (!container) return;

    const count = toolsData.length;
    const statusText = document.getElementById("agentStatusText");
    if (statusText) statusText.innerText = `Copilot Ready (${count} Tools Active)`;
    const titleText = document.getElementById("inventoryTitle");
    if (titleText) titleText.innerHTML = `<i class="fa-solid fa-cubes"></i> Integrated Tools (${count})`;

    const nameMap = {
        "calculate": "Math Calculator",
        "get_weather": "Weather Lookup",
        "convert_currency": "Currency Converter",
        "get_wikipedia_summary": "Wikipedia Lookup",
        "analyze_text": "Text Utilities",
        "convert_units": "Unit Converter",
        "get_datetime_info": "Timezone Clock",
        "get_github_repo": "GitHub Repository Info",
        "manage_todo": "To-Do Manager",
        "check_prime_fibonacci": "Prime & Fibonacci",
        "get_random_joke_or_trivia": "Joke / Trivia",
        "rag_query": "RAG Knowledge Search",
        "ml_ensemble_predict": "ML Ensemble Classifier",
        "evaluate_logic": "Symbolic Logic Engine"
    };

    container.innerHTML = toolsData.map(t => 
        `<span class="tool-chip" title="${t.description}">⚡ ${nameMap[t.name] || t.name}</span>`
    ).join("");
}

// --- Chat & Agent Execution ---
function sendPresetPrompt(promptText) {
    const input = document.getElementById("userInput");
    if (input) {
        input.value = promptText;
        handleChatSubmit(new Event("submit"));
    }
}

function clearChatFeed() {
    const feed = document.getElementById("chatFeed");
    if (!feed) return;

    feed.innerHTML = `
        <div class="chat-message agent-message">
            <div class="avatar"><i class="fa-solid fa-robot"></i></div>
            <div class="message-content">
                <div class="sender-name">OmniAgent AI <span class="badge-role">Autonomous Assistant</span></div>
                <p>Chat cleared. Ask me anything or trigger tools (Math, Weather, Currency, Lookup)!</p>
                <div class="tools-grid-mini">
                    <span class="tool-tag"><i class="fa-solid fa-calculator"></i> Calculator</span>
                    <span class="tool-tag"><i class="fa-solid fa-cloud-sun"></i> Weather</span>
                    <span class="tool-tag"><i class="fa-solid fa-money-bill-transfer"></i> Currency</span>
                    <span class="tool-tag"><i class="fa-solid fa-book-open"></i> Lookup</span>
                    <span class="tool-tag"><i class="fa-brands fa-github"></i> GitHub</span>
                </div>
            </div>
        </div>
    `;

    const inspector = document.getElementById("inspectorContent");
    if (inspector) {
        inspector.innerHTML = `
            <div class="empty-inspector">
                <i class="fa-solid fa-lightbulb empty-icon"></i>
                <h3>Agent Reasoning Visualizer</h3>
                <p>Send a message in the chat feed to view how OmniAgent analyzes your request, plans tool execution, and synthesizes answers step-by-step.</p>
            </div>
        `;
    }
    setInspectorStatus("Status: Ready", "ready");
}

function handleChatSubmit(event) {
    if (event) event.preventDefault();
    
    const input = document.getElementById("userInput");
    const prompt = input.value.trim();
    if (!prompt) return;

    // Append User Message
    appendMessage("user", prompt);
    input.value = "";

    // Show Loading Agent Message
    const loadingId = appendLoadingMessage();
    setInspectorStatus("Thinking & Analyzing...", "running");

    // Execute Chat Request
    fetch("/api/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-API-KEY": currentApiKey
        },
        body: JSON.stringify({ prompt: prompt, api_key: currentApiKey })
    })
    .then(res => res.json())
    .then(data => {
        removeLoadingMessage(loadingId);
        appendMessage("agent", data.answer, data.tools_called, data.trace, data.duration_seconds);
        renderInspectorTrace(data);
        setInspectorStatus(`Completed in ${data.duration_seconds}s`, "success");
    })
    .catch(err => {
        removeLoadingMessage(loadingId);
        appendMessage("agent", "⚠️ Error communicating with server: " + err.message);
        setInspectorStatus("Error occurred", "error");
    });
}

function toggleThoughtAccordion(headerEl) {
    const contentEl = headerEl.nextElementSibling;
    const icon = headerEl.querySelector(".arrow-icon");
    if (contentEl.style.display === "none" || !contentEl.style.display) {
        contentEl.style.display = "block";
        if (icon) icon.className = "fa-solid fa-chevron-up arrow-icon";
    } else {
        contentEl.style.display = "none";
        if (icon) icon.className = "fa-solid fa-chevron-down arrow-icon";
    }
}

function toggleTechnicalDetails(btnEl) {
    const target = btnEl.nextElementSibling;
    if (target.style.display === "none" || !target.style.display) {
        target.style.display = "block";
        btnEl.innerText = "Hide Technical Parameters";
    } else {
        target.style.display = "none";
        btnEl.innerText = "Show Technical Parameters";
    }
}

function appendMessage(sender, text, toolsCalled = [], trace = [], duration = 0) {
    const feed = document.getElementById("chatFeed");
    const msgDiv = document.createElement("div");
    msgDiv.className = `chat-message ${sender}-message`;

    const avatarIcon = sender === "agent" ? "fa-robot" : "fa-user";
    const senderTitle = sender === "agent" ? "OmniAgent AI" : "You";

    let thoughtAccordionHtml = "";
    if (sender === "agent" && trace && trace.length > 0) {
        const toolNames = toolsCalled.map(t => getFriendlyToolName(t)).join(", ") || "Copilot Knowledge Engine";
        
        let stepsSummary = trace.map(s => {
            if (s.step === "intent_analysis") return `<li>🧠 <strong>Analysis:</strong> ${s.info}</li>`;
            if (s.step === "tool_call") return `<li>⚡ <strong>Used Tool:</strong> <code>${getFriendlyToolName(s.tool)}</code></li>`;
            if (s.step === "tool_result") return `<li>✅ <strong>Result Received:</strong> (${s.duration_seconds || 0}s)</li>`;
            return "";
        }).filter(Boolean).join("");

        if (stepsSummary) {
            thoughtAccordionHtml = `
                <div class="thought-accordion-wrapper">
                    <div class="thought-accordion-header" onclick="toggleThoughtAccordion(this)">
                        <span class="thought-title"><i class="fa-solid fa-brain"></i> Thought process (${duration ? duration + 's' : 'Reasoned'}) — ${toolNames}</span>
                        <i class="fa-solid fa-chevron-down arrow-icon"></i>
                    </div>
                    <div class="thought-accordion-body" style="display:none;">
                        <ul class="thought-steps-list">
                            ${stepsSummary}
                        </ul>
                    </div>
                </div>
            `;
        }
    }

    let toolsTagHtml = "";
    if (toolsCalled && toolsCalled.length > 0) {
        toolsTagHtml = `<div class="tools-grid-mini">` + 
            toolsCalled.map(t => `<span class="tool-tag"><i class="fa-solid fa-check"></i> ${getFriendlyToolName(t)}</span>`).join("") + 
            `</div>`;
    }

    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid ${avatarIcon}"></i></div>
        <div class="message-content">
            <div class="sender-name">${senderTitle}</div>
            ${thoughtAccordionHtml}
            <div class="message-body">${formatMessageText(text)}</div>
            ${toolsTagHtml}
        </div>
    `;

    feed.appendChild(msgDiv);
    feed.scrollTop = feed.scrollHeight;
}

function getFriendlyToolName(toolKey) {
    const map = {
        "convert_currency": "Currency Converter",
        "get_wikipedia_summary": "Wikipedia Lookup",
        "calculate": "Math Calculator",
        "get_weather": "Weather Lookup",
        "analyze_text": "Text Utilities",
        "get_github_repo": "GitHub Repository Info",
        "convert_units": "Unit Converter",
        "get_datetime_info": "Timezone Clock",
        "manage_todo": "To-Do Manager",
        "check_prime_fibonacci": "Prime / Fibonacci",
        "get_random_joke_or_trivia": "Joke / Trivia",
        "rag_query": "Knowledge Search (RAG)",
        "ml_ensemble_predict": "Sentiment Classifier",
        "evaluate_logic": "Logic Engine"
    };
    return map[toolKey] || toolKey;
}

function appendLoadingMessage() {
    const feed = document.getElementById("chatFeed");
    const id = "loading_" + Date.now();
    const msgDiv = document.createElement("div");
    msgDiv.id = id;
    msgDiv.className = "chat-message agent-message";
    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot spin"></i></div>
        <div class="message-content">
            <div class="sender-name">OmniAgent AI <span class="badge-role">Copilot Thinking...</span></div>
            <div class="loading-dots">
                <span class="dot-bounce"></span>
                <span class="dot-bounce"></span>
                <span class="dot-bounce"></span>
            </div>
        </div>
    `;
    feed.appendChild(msgDiv);
    feed.scrollTop = feed.scrollHeight;
    return id;
}

function removeLoadingMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function formatMessageText(text) {
    if (!text) return "";
    
    let html = text;
    
    // 1. Code blocks (```lang ... ```)
    html = html.replace(/```([a-zA-Z0-9_\-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
        const safeCode = escapeHtml(code.trim());
        return `<div class="code-block-wrapper">
            <div class="code-block-header">
                <span><i class="fa-solid fa-code"></i> ${lang || 'code'}</span>
                <button type="button" onclick="copyCodeBlock(this)" class="btn-copy-code"><i class="fa-regular fa-copy"></i> Copy</button>
            </div>
            <pre class="code-block-chat"><code>${safeCode}</code></pre>
        </div>`;
    });

    // 2. Markdown Tables
    html = html.replace(/((?:\|[^\n]+\|\r?\n)+)/g, (match) => {
        const lines = match.trim().split('\n').map(l => l.trim()).filter(Boolean);
        if (lines.length < 2) return match;
        
        let tableHtml = '<div class="table-wrapper"><table class="chat-table">';
        lines.forEach((line, idx) => {
            if (line.includes('---')) return; // Skip separator line
            const cols = line.split('|').slice(1, -1).map(c => c.trim());
            if (idx === 0) {
                tableHtml += '<thead><tr>' + cols.map(c => `<th>${c}</th>`).join('') + '</tr></thead><tbody>';
            } else {
                tableHtml += '<tr>' + cols.map(c => `<td>${c}</td>`).join('') + '</tr>';
            }
        });
        tableHtml += '</tbody></table></div>';
        return tableHtml;
    });

    // 3. Blockquotes
    html = html.replace(/^>\s?(.*$)/gim, '<blockquote class="chat-quote">$1</blockquote>');

    // 4. Headings
    html = html.replace(/^#### (.*$)/gim, '<h4 class="chat-h4">$1</h4>');
    html = html.replace(/^### (.*$)/gim, '<h3 class="chat-h3">$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2 class="chat-h2">$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1 class="chat-h1">$1</h1>');

    // 5. Lists
    html = html.replace(/^\- (.*$)/gim, '<li class="chat-li">$1</li>');
    html = html.replace(/^\* (.*$)/gim, '<li class="chat-li">$1</li>');

    // 6. Bold & Italic
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

    // 7. Inline code
    html = html.replace(/`([^`]+)`/g, '<code class="chat-inline-code">$1</code>');

    // 8. Line breaks
    html = html.replace(/\n/g, '<br>');

    return html;
}

function copyCodeBlock(btn) {
    const pre = btn.closest('.code-block-wrapper').querySelector('pre code');
    if (pre) {
        navigator.clipboard.writeText(pre.innerText).then(() => {
            const originalHtml = btn.innerHTML;
            btn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
            setTimeout(() => { btn.innerHTML = originalHtml; }, 2000);
        });
    }
}

function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// --- ReAct Step & Thought Visualizer ---
function setInspectorStatus(text, type) {
    const badge = document.getElementById("execModeBadge");
    if (badge) {
        badge.innerText = text;
        badge.className = `badge-info badge-${type}`;
    }
}

function renderInspectorTrace(data) {
    const container = document.getElementById("inspectorContent");
    if (!container) return;

    if (!data.trace || data.trace.length === 0) {
        container.innerHTML = `<div class="empty-inspector"><p>No thought process recorded for this response.</p></div>`;
        return;
    }

    const engineName = data.mode || (data.tools_called && data.tools_called.length > 0 ? "Tool Execution Engine" : "Copilot Knowledge Engine");

    let html = `
        <div class="reasoning-summary-card">
            <div class="reasoning-meta">
                <span><i class="fa-solid fa-clock"></i> Response Time: <strong>${data.duration_seconds}s</strong></span>
                <span><i class="fa-solid fa-microchip"></i> Engine: <strong>${engineName}</strong></span>
            </div>
        </div>
    `;

    // Filter out duplicate or purely internal fallback notices in the clean step view
    const filteredSteps = data.trace.filter(s => s.step !== "llm_error");

    filteredSteps.forEach((step, idx) => {
        if (step.step === "intent_analysis") {
            html += `
                <div class="reasoning-step-item">
                    <div class="reasoning-icon intent-icon"><i class="fa-solid fa-brain"></i></div>
                    <div class="reasoning-content">
                        <h4>1. Intent & Context Analysis</h4>
                        <p>${step.info}</p>
                    </div>
                </div>
            `;
        } else if (step.step === "tool_call") {
            const toolTitle = getFriendlyToolName(step.tool);
            html += `
                <div class="reasoning-step-item">
                    <div class="reasoning-icon action-icon"><i class="fa-solid fa-bolt"></i></div>
                    <div class="reasoning-content">
                        <h4>2. Executed Action: ${toolTitle}</h4>
                        <p>Invoked <code>${step.tool}</code> tool to fulfill request.</p>
                        <button class="btn-tech-toggle" onclick="toggleTechnicalDetails(this)">Show Technical Parameters</button>
                        <div class="tech-details-box" style="display:none;">
                            <pre class="json-code-box">${JSON.stringify(step.arguments, null, 2)}</pre>
                        </div>
                    </div>
                </div>
            `;
        } else if (step.step === "tool_result") {
            html += `
                <div class="reasoning-step-item">
                    <div class="reasoning-icon success-icon"><i class="fa-solid fa-circle-check"></i></div>
                    <div class="reasoning-content">
                        <h4>3. Received Action Output</h4>
                        <p>Output processed successfully in ${step.duration_seconds || 0}s.</p>
                        <button class="btn-tech-toggle" onclick="toggleTechnicalDetails(this)">Show Output Payload</button>
                        <div class="tech-details-box" style="display:none;">
                            <pre class="json-code-box">${JSON.stringify(step.result, null, 2)}</pre>
                        </div>
                    </div>
                </div>
            `;
        }
    });

    html += `
        <div class="reasoning-step-item">
            <div class="reasoning-icon final-icon"><i class="fa-solid fa-sparkles"></i></div>
            <div class="reasoning-content">
                <h4>4. Synthesized Copilot Response</h4>
                <p>Generated structured response with code/data formatting.</p>
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// --- Direct Tool Sandbox ---
function openSandboxModal() {
    document.getElementById("sandboxModal").classList.add("active");
}

function closeSandboxModal() {
    document.getElementById("sandboxModal").classList.remove("active");
}

function populateSandboxDropdown() {
    const select = document.getElementById("sandboxToolSelect");
    if (!select) return;

    select.innerHTML = toolsData.map(t => 
        `<option value="${t.name}">${getFriendlyToolName(t.name)} (${t.name})</option>`
    ).join("");

    if (toolsData.length > 0) {
        onSandboxToolChange(toolsData[0].name);
    }
}

function onSandboxToolChange(toolName) {
    const tool = toolsData.find(t => t.name === toolName);
    const descBox = document.getElementById("sandboxToolDesc");
    const argsInput = document.getElementById("sandboxArgsInput");

    if (tool) {
        descBox.innerHTML = `<strong>Description:</strong> ${tool.description}<br><strong>Expected Params:</strong> ${JSON.stringify(tool.params)}`;
        
        let sampleJson = {};
        if (tool.name === "convert_currency") sampleJson = { amount: 100, from_currency: "USD", to_currency: "INR" };
        else if (tool.name === "get_wikipedia_summary") sampleJson = { topic: "Alan Turing" };
        else if (tool.name === "calculate") sampleJson = { expression: "sqrt(256) * 12 + 5" };
        else if (tool.name === "get_weather") sampleJson = { city_name: "London" };
        else if (tool.name === "analyze_text") sampleJson = { text: "AI Agent Tool Calling System", operation: "full" };
        else if (tool.name === "convert_units") sampleJson = { value: 100, from_unit: "km", to_unit: "miles" };
        else if (tool.name === "get_datetime_info") sampleJson = { location_or_tz: "Tokyo" };
        else if (tool.name === "get_github_repo") sampleJson = { repo_full_name: "torvalds/linux" };
        else if (tool.name === "manage_todo") sampleJson = { action: "list" };
        else if (tool.name === "check_prime_fibonacci") sampleJson = { operation: "check_prime", number: 97 };
        else if (tool.name === "get_random_joke_or_trivia") sampleJson = { category: "joke" };
        else if (tool.name === "rag_query") sampleJson = { query: "Pleximus AI Hackathon Brief requirements" };
        else if (tool.name === "ml_ensemble_predict") sampleJson = { text_or_features: "OmniAgent AI is an outstanding application" };
        else if (tool.name === "evaluate_logic") sampleJson = { facts: { core_tools_built: 3, extension_tools_built: 1, total_tools: 7, has_react_inspector: true } };

        argsInput.value = JSON.stringify(sampleJson, null, 2);
    }
}

function executeSandboxTool() {
    const toolName = document.getElementById("sandboxToolSelect").value;
    const argsStr = document.getElementById("sandboxArgsInput").value;
    const output = document.getElementById("sandboxOutput");

    let args = {};
    try {
        if (argsStr.trim()) args = JSON.parse(argsStr);
    } catch (e) {
        alert("Invalid JSON format in arguments textarea.");
        return;
    }

    output.innerText = "Executing tool...";

    fetch("/api/tools/execute", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tool_name: toolName, arguments: args })
    })
    .then(res => res.json())
    .then(data => {
        output.innerText = JSON.stringify(data, null, 2);
    })
    .catch(err => {
        output.innerText = "Error executing tool: " + err;
    });
}

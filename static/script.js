// Application State
let currentSessionId = generateSessionId();
let currentAnalysis = null;
let isAnalyzing = false;

// DOM Elements
const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendButton = document.getElementById('send-button');
const analysisContent = document.getElementById('analysis-content');
const analysisUrl = document.getElementById('analysis-url');
const loadingOverlay = document.getElementById('loading-overlay');
const loadingText = document.getElementById('loading-text');
const statusIndicator = document.getElementById('status-indicator');
const inputSuggestions = document.getElementById('input-suggestions');

// Initialize Application
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    updateStatus('ready', 'Ready');
    showFollowUpSuggestions();
});

// Event Listeners
function setupEventListeners() {
    // Chat input events
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    chatInput.addEventListener('input', function() {
        updateSendButton();
        handleInputSuggestions();
    });
    
    // Send button
    sendButton.addEventListener('click', sendMessage);
    
    // Prevent form submission
    document.addEventListener('submit', function(e) {
        e.preventDefault();
    });
}

// Core Functions
async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message || isAnalyzing) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    chatInput.value = '';
    updateSendButton();
    clearSuggestions();
    
    // Determine if this is a URL or follow-up question
    const isUrl = isValidUrl(message);
    
    if (isUrl) {
        await analyzeCompetitor(message);
    } else {
        await askFollowUpQuestion(message);
    }
}

async function analyzeCompetitor(url) {
    try {
        isAnalyzing = true;
        updateStatus('analyzing', 'Analyzing...');
        showLoading('Scraping website content...');
        
        // Update loading messages
        const loadingMessages = [
            'Scraping website content...',
            'Extracting business intelligence...',
            'Analyzing competitive positioning...',
            'Generating strategic insights...'
        ];
        
        let messageIndex = 0;
        const loadingInterval = setInterval(() => {
            messageIndex = (messageIndex + 1) % loadingMessages.length;
            updateLoadingText(loadingMessages[messageIndex]);
        }, 2000);
        
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: url,
                session_id: currentSessionId
            })
        });
        
        clearInterval(loadingInterval);
        hideLoading();
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }
        
        // Store analysis and update UI
        currentAnalysis = data.data;
        updateAnalysisUrl(url);
        renderAnalysis(currentAnalysis);
        
        // Add bot response
        addMessage('✅ Analysis complete! I\'ve generated a comprehensive competitive intelligence report. Ask me anything about this competitor.', 'bot');
        
        // Show follow-up suggestions
        showFollowUpSuggestions();
        updateStatus('ready', 'Ready');
        
    } catch (error) {
        console.error('Analysis error:', error);
        hideLoading();
        updateStatus('error', 'Error');
        addMessage(`❌ Analysis failed: ${error.message}`, 'bot');
        showFollowUpSuggestions();
    } finally {
        isAnalyzing = false;
        updateSendButton();
    }
}

async function askFollowUpQuestion(question) {
    if (!currentAnalysis) {
        addMessage('❌ Please analyze a competitor URL first before asking questions.', 'bot');
        return;
    }
    
    try {
        isAnalyzing = true;
        updateStatus('analyzing', 'Thinking...');
        
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question: question,
                session_id: currentSessionId
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Question failed');
        }
        
        // Add bot response
        addMessage(data.data.answer, 'bot');
        showFollowUpSuggestions();
        updateStatus('ready', 'Ready');
        
    } catch (error) {
        console.error('Follow-up error:', error);
        updateStatus('error', 'Error');
        addMessage(`❌ Sorry, I couldn't answer that: ${error.message}`, 'bot');
        showFollowUpSuggestions();
    } finally {
        isAnalyzing = false;
        updateSendButton();
    }
}

// UI Helper Functions
function addMessage(content, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message fade-in`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = formatMessageContent(content);
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatMessageContent(content) {
    // Convert URLs to links
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    content = content.replace(urlRegex, '<a href="$1" target="_blank">$1</a>');
    
    // Convert line breaks
    content = content.replace(/\n/g, '<br>');
    
    return content;
}

function updateSendButton() {
    const hasContent = chatInput.value.trim().length > 0;
    sendButton.disabled = !hasContent || isAnalyzing;
}

function updateStatus(type, text) {
    const statusDot = statusIndicator.querySelector('.status-dot');
    const statusText = statusIndicator.querySelector('.status-text');
    
    statusDot.className = `status-dot ${type}`;
    statusText.textContent = text;
}

function showLoading(message) {
    updateLoadingText(message);
    loadingOverlay.classList.add('show');
}

function hideLoading() {
    loadingOverlay.classList.remove('show');
}

function updateLoadingText(text) {
    loadingText.textContent = text;
}

function updateAnalysisUrl(url) {
    analysisUrl.textContent = url;
}

// Analysis Rendering - UPDATED WITH SAFE PROPERTY ACCESS
function renderAnalysis(analysis) {
    analysisContent.innerHTML = '';
    
    // Safely access nested properties with fallbacks
    const companyOverview = analysis.company_overview || {};
    const productsServices = analysis.products_services || {};
    const targetAudience = analysis.target_audience || {};
    const competitiveAnalysis = analysis.competitive_analysis || {};
    const recommendations = analysis.actionable_recommendations || {};
    const techAssessment = analysis.technology_assessment || {};
    const strategicInsights = analysis.strategic_insights || {};
    const riskAssessment = analysis.risk_assessment || {};
    
    // Company Overview
    renderOverviewSection(companyOverview, productsServices);
    
    // SWOT Analysis
    renderSwotSection(competitiveAnalysis);
    
    // Strategic Insights
    renderInsightsSection(strategicInsights, techAssessment);
    
    // Recommendations
    renderRecommendationsSection(recommendations);
    
    // Risk Assessment
    renderRiskSection(riskAssessment);
    
    // Add fade-in animation
    analysisContent.classList.add('fade-in');
}

function renderOverviewSection(overview, products) {
    const section = createSection('🏢', 'Company Overview');
    
    const grid = document.createElement('div');
    grid.className = 'overview-grid';
    
    const overviewData = [
        { label: 'Company', value: overview.name || 'Unknown' },
        { label: 'Industry', value: overview.industry || 'Unknown' },
        { label: 'Business Model', value: overview.business_model || 'Unknown' },
        { label: 'Stage', value: overview.company_stage || 'Unknown' },
        { label: 'Primary Offering', value: products.primary_offering || 'Unknown' },
        { label: 'Target Market', value: products.target_market || 'Unknown' },
        { label: 'Pricing Strategy', value: products.pricing_strategy || 'Unknown' },
        { label: 'Pricing Details', value: products.pricing_details || 'Not specified' }
    ];
    
    overviewData.forEach(item => {
        const card = document.createElement('div');
        card.className = 'overview-card';
        card.innerHTML = `
            <h4>${item.label}</h4>
            <p>${item.value}</p>
        `;
        grid.appendChild(card);
    });
    
    // Value Proposition
    if (overview.key_value_proposition) {
        const valueProposition = document.createElement('div');
        valueProposition.className = 'overview-card';
        valueProposition.style.gridColumn = '1 / -1';
        valueProposition.innerHTML = `
            <h4>Value Proposition</h4>
            <p>${overview.key_value_proposition}</p>
        `;
        grid.appendChild(valueProposition);
    }
    
    section.appendChild(grid);
    analysisContent.appendChild(section);
}

function renderSwotSection(swot) {
    const section = createSection('⚖️', 'SWOT Analysis');
    
    const swotGrid = document.createElement('div');
    swotGrid.className = 'swot-grid';
    
    const swotData = [
        { title: '💪 Strengths', items: swot.strengths || [], class: 'strengths' },
        { title: '⚠️ Weaknesses', items: swot.weaknesses || [], class: 'weaknesses' },
        { title: '🚀 Opportunities', items: swot.opportunities || [], class: 'opportunities' },
        { title: '⚡ Threats', items: swot.threats || [], class: 'threats' }
    ];
    
    swotData.forEach(quadrant => {
        const quadrantDiv = document.createElement('div');
        quadrantDiv.className = `swot-quadrant ${quadrant.class}`;
        
        const title = document.createElement('h4');
        title.textContent = quadrant.title;
        quadrantDiv.appendChild(title);
        
        const list = document.createElement('ul');
        quadrant.items.forEach(item => {
            const listItem = document.createElement('li');
            listItem.textContent = item;
            list.appendChild(listItem);
        });
        quadrantDiv.appendChild(list);
        
        swotGrid.appendChild(quadrantDiv);
    });
    
    section.appendChild(swotGrid);
    analysisContent.appendChild(section);
}

function renderInsightsSection(insights, tech) {
    const section = createSection('🎯', 'Strategic Insights');
    
    const grid = document.createElement('div');
    grid.className = 'overview-grid';
    
    const insightData = [
        { label: 'Market Position', value: insights.market_position || 'Analysis needed' },
        { label: 'Growth Stage', value: insights.growth_stage || 'Unknown' },
        { label: 'Innovation Level', value: insights.innovation_level || 'Unknown' },
        { label: 'Competitive Moat', value: insights.competitive_moat || 'Unknown' },
        { label: 'Website Quality', value: tech.website_quality || 'Unknown' },
        { label: 'User Experience', value: tech.user_experience || 'Unknown' },
        { label: 'Mobile Optimized', value: tech.mobile_optimization || 'Unknown' },
        { label: 'Tech Sophistication', value: tech.tech_sophistication || 'Unknown' }
    ];
    
    insightData.forEach(item => {
        const card = document.createElement('div');
        card.className = 'overview-card';
        card.innerHTML = `
            <h4>${item.label}</h4>
            <p>${item.value}</p>
        `;
        grid.appendChild(card);
    });
    
    section.appendChild(grid);
    analysisContent.appendChild(section);
}

function renderRecommendationsSection(recommendations) {
    const section = createSection('💡', 'Strategic Recommendations');
    
    const container = document.createElement('div');
    container.className = 'recommendations-list';
    
    const recData = [
        { title: 'Direct Competition', items: recommendations.direct_competition_tactics || [] },
        { title: 'Differentiation Opportunities', items: recommendations.differentiation_opportunities || [] },
        { title: 'Market Gaps', items: recommendations.market_gaps || [] },
        { title: 'Go-to-Market Insights', items: recommendations.go_to_market_insights || [] }
    ];
    
    recData.forEach(category => {
        if (category.items.length > 0) {
            category.items.forEach(item => {
                const recItem = document.createElement('div');
                recItem.className = 'recommendation-item';
                recItem.innerHTML = `
                    <h4>${category.title}</h4>
                    <p>${item}</p>
                `;
                container.appendChild(recItem);
            });
        }
    });
    
    // Pricing Strategy
    if (recommendations.pricing_strategy) {
        const pricingItem = document.createElement('div');
        pricingItem.className = 'recommendation-item';
        pricingItem.innerHTML = `
            <h4>Pricing Strategy</h4>
            <p>${recommendations.pricing_strategy}</p>
        `;
        container.appendChild(pricingItem);
    }
    
    section.appendChild(container);
    analysisContent.appendChild(section);
}

function renderRiskSection(risks) {
    const section = createSection('⚠️', 'Risk Assessment');
    
    const container = document.createElement('div');
    container.className = 'recommendations-list';
    
    const riskData = [
        { title: 'Competitive Threats', items: risks.competitive_threats || [] },
        { title: 'Market Risks', items: risks.market_risks || [] },
        { title: 'Strategic Vulnerabilities', items: risks.strategic_vulnerabilities || [] }
    ];
    
    riskData.forEach(category => {
        if (category.items.length > 0) {
            category.items.forEach(item => {
                const riskItem = document.createElement('div');
                riskItem.className = 'recommendation-item';
                riskItem.style.borderLeftColor = '#ef4444';
                riskItem.innerHTML = `
                    <h4>${category.title}</h4>
                    <p>${item}</p>
                `;
                container.appendChild(riskItem);
            });
        }
    });
    
    section.appendChild(container);
    analysisContent.appendChild(section);
}

function createSection(icon, title) {
    const section = document.createElement('div');
    section.className = 'analysis-section slide-in';
    
    const header = document.createElement('div');
    header.className = 'section-header';
    header.innerHTML = `
        <span class="section-icon">${icon}</span>
        <h3 class="section-title">${title}</h3>
    `;
    
    const content = document.createElement('div');
    content.className = 'section-content';
    
    section.appendChild(header);
    section.appendChild(content);
    
    return content;
}

// Suggestion System
function showFollowUpSuggestions() {
    const suggestions = currentAnalysis ? [
        "What are their main weaknesses?",
        "How should I price against them?",
        "What's their go-to-market strategy?",
        "How can I differentiate from them?",
        "What opportunities are they missing?"
    ] : [
        "Try: stripe.com",
        "Try: notion.so", 
        "Try: figma.com"
    ];
    
    inputSuggestions.innerHTML = '';
    suggestions.forEach(suggestion => {
        const chip = document.createElement('button');
        chip.className = 'suggestion-chip';
        chip.textContent = suggestion;
        chip.onclick = () => {
            chatInput.value = suggestion;
            chatInput.focus();
            updateSendButton();
        };
        inputSuggestions.appendChild(chip);
    });
}

function clearSuggestions() {
    inputSuggestions.innerHTML = '';
}

function handleInputSuggestions() {
    // Could implement smart suggestions based on input
    const input = chatInput.value.toLowerCase();
    
    if (!currentAnalysis) return;
    
    const smartSuggestions = [];
    
    if (input.includes('pric')) {
        smartSuggestions.push("Analyze their pricing strategy");
        smartSuggestions.push("How should I price against them?");
    }
    
    if (input.includes('weak')) {
        smartSuggestions.push("What are their main weaknesses?");
        smartSuggestions.push("How can I exploit their vulnerabilities?");
    }
    
    if (input.includes('compet')) {
        smartSuggestions.push("How do I compete directly?");
        smartSuggestions.push("What's their competitive advantage?");
    }
    
    if (input.includes('market')) {
        smartSuggestions.push("What market opportunities exist?");
        smartSuggestions.push("How do they position in the market?");
    }
    
    if (smartSuggestions.length > 0 && input.length > 2) {
        inputSuggestions.innerHTML = '';
        smartSuggestions.slice(0, 3).forEach(suggestion => {
            const chip = document.createElement('button');
            chip.className = 'suggestion-chip';
            chip.textContent = suggestion;
            chip.onclick = () => {
                chatInput.value = suggestion;
                chatInput.focus();
                updateSendButton();
                clearSuggestions();
            };
            inputSuggestions.appendChild(chip);
        });
    }
}

// Utility Functions
function isValidUrl(string) {
    try {
        // Check if it's a URL pattern
        const urlPattern = /^(https?:\/\/)?([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/;
        const domainPattern = /^[\da-z\.-]+\.([a-z\.]{2,6})$/;
        
        return urlPattern.test(string) || domainPattern.test(string);
    } catch (_) {
        return false;
    }
}

function generateSessionId() {
    return 'session_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
}

function setExampleUrl(url) {
    chatInput.value = url;
    chatInput.focus();
    updateSendButton();
    clearSuggestions();
}

function clearAnalysis() {
    // Reset application state
    currentAnalysis = null;
    currentSessionId = generateSessionId();
    
    // Clear chat messages (keep welcome message)
    const welcomeMessage = chatMessages.querySelector('.bot-message');
    chatMessages.innerHTML = '';
    if (welcomeMessage) {
        chatMessages.appendChild(welcomeMessage);
    }
    
    // Reset analysis panel
    analysisContent.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">📊</div>
            <h3>Ready for Analysis</h3>
            <p>Enter a competitor URL in the chat to generate a comprehensive business intelligence report with:</p>
            <ul>
                <li>Company overview & positioning</li>
                <li>Product & pricing strategy</li>
                <li>SWOT analysis</li>
                <li>Actionable recommendations</li>
                <li>Strategic insights & opportunities</li>
            </ul>
        </div>
    `;
    
    // Reset URL display
    analysisUrl.textContent = '';
    
    // Reset status
    updateStatus('ready', 'Ready');
    
    // Show initial suggestions
    showFollowUpSuggestions();
    
    // Focus input
    chatInput.focus();
}

// Error Handling
window.addEventListener('error', function(e) {
    console.error('Application error:', e.error);
    updateStatus('error', 'Error');
    hideLoading();
});

window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    updateStatus('error', 'Error');
    hideLoading();
});

// Keyboard Shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K to focus input
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        chatInput.focus();
    }
    
    // Escape to clear input
    if (e.key === 'Escape') {
        chatInput.value = '';
        updateSendButton();
        clearSuggestions();
        chatInput.blur();
    }
});

// Auto-resize chat input
chatInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
});

// Smooth scrolling for analysis sections
function scrollToSection(sectionTitle) {
    const section = Array.from(document.querySelectorAll('.section-title'))
        .find(el => el.textContent === sectionTitle);
    
    if (section) {
        section.closest('.analysis-section').scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// Export functions for global access
window.setExampleUrl = setExampleUrl;
window.clearAnalysis = clearAnalysis;
window.scrollToSection = scrollToSection;
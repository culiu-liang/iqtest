document.addEventListener('DOMContentLoaded', () => {
    // State
    let questions = [];
    let currentQuestionIndex = 0;
    let userAnswers = []; // Stores {q_id, answer}
    let selectedOption = null;

    // DOM Elements
    const startScreen = document.getElementById('start-screen');
    const quizScreen = document.getElementById('quiz-screen');
    const resultScreen = document.getElementById('result-screen');
    
    const btnStart = document.getElementById('btn-start');
    const btnRestart = document.getElementById('btn-restart');
    const btnSubmitAnswer = document.getElementById('btn-submit-answer');
    
    const questionText = document.getElementById('question-text');
    const optionsContainer = document.getElementById('options-container');
    const currentQNum = document.getElementById('current-q-num');
    const progressFill = document.getElementById('progress-fill');
    
    const iqValue = document.getElementById('iq-value');
    const iqLevel = document.getElementById('iq-level');
    const iqSummary = document.getElementById('iq-summary');

    // Event Listeners
    btnStart.addEventListener('click', startTest);
    btnRestart.addEventListener('click', startTest);
    btnSubmitAnswer.addEventListener('click', submitCurrentAnswer);

    function startTest() {
        // Reset State
        questions = [];
        currentQuestionIndex = 0;
        userAnswers = [];
        selectedOption = null;

        // UI Transition
        showScreen('quiz-screen');
        
        // Fetch new questions from backend
        fetch('/api/start', { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                questions = data.questions;
                renderQuestion();
            })
            .catch(err => {
                console.error("Error starting test:", err);
                alert("Failed to load questions. Please try again.");
            });
    }

    function renderQuestion() {
        if (currentQuestionIndex >= questions.length) {
            finishTest();
            return;
        }

        const q = questions[currentQuestionIndex];
        
        // Update UI Text
        questionText.textContent = q.question;
        currentQNum.textContent = currentQuestionIndex + 1;
        
        // Update Progress Bar
        const progress = ((currentQuestionIndex) / questions.length) * 100;
        progressFill.style.width = `${progress}%`;

        // Render Options
        optionsContainer.innerHTML = '';
        selectedOption = null;
        btnSubmitAnswer.disabled = true;

        q.options.forEach((opt, idx) => {
            const label = String.fromCharCode(65 + idx); // A, B, C, D
            const btn = document.createElement('button');
            btn.className = 'option-btn';
            btn.textContent = `${label}. ${opt}`;
            btn.dataset.value = label;
            
            btn.addEventListener('click', () => selectOption(btn, label));
            optionsContainer.appendChild(btn);
        });
    }

    function selectOption(btnElement, value) {
        // Remove selected class from all
        document.querySelectorAll('.option-btn').forEach(b => b.classList.remove('selected'));
        
        // Add to clicked
        btnElement.classList.add('selected');
        selectedOption = value;
        btnSubmitAnswer.disabled = false;
    }

    function submitCurrentAnswer() {
        if (!selectedOption) return;

        const currentQ = questions[currentQuestionIndex];
        
        // Save answer
        userAnswers.push({
            q_id: currentQ.id,
            answer: selectedOption
        });

        // Move to next
        currentQuestionIndex++;
        renderQuestion();
    }

    function finishTest() {
        // Show loading state or just switch screen
        showScreen('result-screen');
        progressFill.style.width = '100%';

        // Send answers to backend
        fetch('/api/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ answers: userAnswers })
        })
        .then(response => response.json())
        .then(data => {
            displayResults(data);
        })
        .catch(err => {
            console.error("Error submitting results:", err);
            iqSummary.textContent = "An error occurred while calculating results.";
        });
    }

    function displayResults(data) {
        iqValue.textContent = data.iq;
        iqLevel.textContent = data.level;
        iqSummary.textContent = data.summary;
    }

    function showScreen(screenId) {
        startScreen.classList.remove('active');
        quizScreen.classList.remove('active');
        resultScreen.classList.remove('active');
        
        // Hide all first
        startScreen.style.display = 'none';
        quizScreen.style.display = 'none';
        resultScreen.style.display = 'none';

        // Show target
        const target = document.getElementById(screenId);
        target.style.display = 'block';
        // Small timeout to allow display:block to apply before adding active class for animation
        setTimeout(() => {
            target.classList.add('active');
        }, 10);
    }
});
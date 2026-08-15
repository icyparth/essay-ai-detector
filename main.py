import math
import re
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="College Essay AI Inspector")

# --- EXPANDED AI PATTERN DICTIONARY ---
AI_PATTERNS = [
    (r"\bin conclusion\b", "Overused AI concluding phrase"),
    (r"\bfurthermore\b", "Formal transition common in AI output"),
    (r"\bmoreover\b", "Formal transition common in AI output"),
    (r"\btestament to\b", "Cliché AI evaluation metric"),
    (r"\bdelve into\b", "Classic ChatGPT vocabulary trope"),
    (r"\bintricate web\b", "Over-embellished AI metaphor"),
    (r"\bvibrant tapestry\b", "Classic ChatGPT sensory trope"),
    (r"\bseamlessly\b", "Overused AI adverb"),
    (r"\bfostering a\b", "Generic AI action phrase"),
    (r"\bparamount importance\b", "Unnecessarily formal AI phrasing"),
    (r"\bshaping my\b", "Generic admissions essay trope"),
    (r"\bleveraging\b", "Corporate/AI jargon"),
    (r"\bmultifaceted\b", "Generic AI descriptor"),
    (r"\bgrowing up\b", "Common formulaic narrative setup"),
    (r"\bas i prepare for college\b", "Formulaic essay transition"),
    (r"\bmeaningful opportunities\b", "Vague AI abstraction"),
    (r"\bclose-knit\b", "Overused descriptive cliché"),
    (r"\bcarried with me\b", "Generic essay resolution phrase"),
]

class EssayRequest(BaseModel):
    text: str

def calculate_burstiness(sentences):
    if len(sentences) <= 1:
        return 0.0
    lengths = [len(s.split()) for s in sentences if s.strip()]
    if not lengths:
        return 0.0
    mean = sum(lengths) / len(lengths)
    variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
    return round(math.sqrt(variance), 2)

def calculate_ttr(words):
    if not words:
        return 0.0
    unique_words = set(w.lower() for w in words if w.isalnum())
    return round(len(unique_words) / len(words), 2)

@app.post("/api/analyze")
def analyze_essay(req: EssayRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Essay text cannot be empty.")

    # Split into sentences using regular expression
    raw_sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    words = re.findall(r'\b\w+\b', text)
    
    total_words = len(words)
    total_sentences = len(raw_sentences)
    avg_sentence_len = round(total_words / total_sentences, 1) if total_sentences > 0 else 0
    
    burstiness = calculate_burstiness(raw_sentences)
    ttr = calculate_ttr(words)
    
    # Sentence-level evidence scoring
    analyzed_sentences = []
    flagged_count = 0
    
    for sent in raw_sentences:
        sent_words = len(sent.split())
        reasons = []
        
        # Check against regex clichés
        for pattern, label in AI_PATTERNS:
            if re.search(pattern, sent, re.IGNORECASE):
                reasons.append(label)
        
        # Check for sentence length monotony (stiff length)
        if 14 <= sent_words <= 22 and burstiness < 4.5:
            reasons.append(f"Monotonous AI length ({sent_words} words)")
            
        is_flagged = len(reasons) > 0
        if is_flagged:
            flagged_count += 1
            
        analyzed_sentences.append({
            "text": sent,
            "flagged": is_flagged,
            "reasons": reasons,
            "word_count": sent_words
        })
        
    # Calculate Overall Risk Score
    risk_score = 0
    if burstiness < 4.5: risk_score += 40
    elif burstiness < 6.0: risk_score += 20
    
    flag_ratio = (flagged_count / total_sentences) if total_sentences > 0 else 0
    risk_score += int(flag_ratio * 40)
    
    if ttr < 0.45: risk_score += 20
    
    if risk_score >= 60:
        risk_label = "HIGH RISK (AI Likely)"
        risk_color = "#ef4444"
    elif risk_score >= 35:
        risk_label = "MEDIUM RISK (Mixed Evidence)"
        risk_color = "#f59e0b"
    else:
        risk_label = "LOW RISK (Likely Human)"
        risk_color = "#10b981"

    return {
        "metrics": {
            "total_words": total_words,
            "total_sentences": total_sentences,
            "avg_sentence_len": avg_sentence_len,
            "burstiness": burstiness,
            "vocabulary_richness": ttr,
            "flagged_sentences": flagged_count,
            "risk_label": risk_label,
            "risk_color": risk_color,
            "risk_score": min(risk_score, 100)
        },
        "sentences": analyzed_sentences
    }

@app.get("/", response_class=HTMLResponse)
def get_dashboard():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>College Essay AI Inspector</title>
        <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
        <style>
            body { background-color: #0f172a; color: #f8fafc; font-family: sans-serif; }
            .card { background-color: #1e293b; border: 1px solid #334155; }
            .flagged-sentence { background-color: rgba(234, 179, 8, 0.2); border-left: 4px solid #eab308; }
            .clean-sentence { background-color: rgba(30, 41, 59, 0.5); border-left: 4px solid #475569; }
        </style>
    </head>
    <body class="p-6">
        <div class="max-w-6xl mx-auto">
            <header class="mb-8 border-b border-gray-700 pb-4 flex justify-between items-center">
                <div>
                    <h1 class="text-3xl font-bold text-blue-400">🔍 College Essay AI Inspector</h1>
                    <p class="text-gray-400 text-sm mt-1">Heuristic & Statistical Evidence Engine (Non-LLM Wrapper)</p>
                </div>
                <div id="risk-badge" class="px-4 py-2 rounded-lg font-bold text-sm hidden"></div>
            </header>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Left Pane: Input -->
                <div class="card p-6 rounded-xl shadow-lg flex flex-col">
                    <label class="block text-sm font-medium mb-2 text-gray-300">Paste Essay Text Below:</label>
                    <textarea id="essayInput" class="w-full flex-grow p-4 bg-gray-900 border border-gray-700 rounded-lg text-gray-200 focus:outline-none focus:border-blue-500 h-96" placeholder="Paste essay here..."></textarea>
                    <button onclick="analyzeText()" class="mt-4 w-full bg-blue-600 hover:bg-blue-500 text-white font-semibold py-3 px-6 rounded-lg transition duration-200 shadow-md">
                        Analyze Essay Evidence
                    </button>
                </div>

                <!-- Right Pane: Analysis -->
                <div class="card p-6 rounded-xl shadow-lg">
                    <h2 class="text-xl font-semibold mb-4 text-blue-400">Statistical & Sentence Breakdown</h2>
                    
                    <!-- Metrics Cards -->
                    <div id="metricsGrid" class="grid grid-cols-3 gap-3 mb-6 hidden">
                        <div class="bg-gray-800 p-3 rounded-lg border border-gray-700 text-center">
                            <span class="text-xs text-gray-400 block">Burstiness (SD)</span>
                            <span id="metricBurstiness" class="text-lg font-bold text-yellow-400">-</span>
                        </div>
                        <div class="bg-gray-800 p-3 rounded-lg border border-gray-700 text-center">
                            <span class="text-xs text-gray-400 block">Vocab Richness</span>
                            <span id="metricTTR" class="text-lg font-bold text-green-400">-</span>
                        </div>
                        <div class="bg-gray-800 p-3 rounded-lg border border-gray-700 text-center">
                            <span class="text-xs text-gray-400 block">Flagged Sentences</span>
                            <span id="metricFlagged" class="text-lg font-bold text-red-400">-</span>
                        </div>
                    </div>

                    <!-- Sentence Results -->
                    <div id="resultsPane" class="space-y-3 max-h-96 overflow-y-auto pr-2 text-gray-300 text-sm">
                        <p class="text-gray-500 italic">Paste an essay and click analyze to view evidence.</p>
                    </div>
                </div>
            </div>
        </div>

        <script>
            async function analyzeText() {
                const text = document.getElementById('essayInput').value;
                if(!text.trim()) return alert('Please enter text to analyze.');

                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text})
                });

                const data = await response.json();
                const m = data.metrics;

                // Update Risk Badge
                const badge = document.getElementById('risk-badge');
                badge.style.backgroundColor = m.risk_color;
                badge.innerText = `${m.risk_label} (${m.risk_score}%)`;
                badge.classList.remove('hidden');

                // Update Metrics
                document.getElementById('metricBurstiness').innerText = m.burstiness;
                document.getElementById('metricTTR').innerText = m.vocabulary_richness;
                document.getElementById('metricFlagged').innerText = `${m.flagged_sentences}/${m.total_sentences}`;
                document.getElementById('metricsGrid').classList.remove('hidden');

                // Update Sentences
                const container = document.getElementById('resultsPane');
                container.innerHTML = '';

                data.sentences.forEach(s => {
                    const div = document.createElement('div');
                    div.className = `p-3 rounded-lg ${s.flagged ? 'flagged-sentence' : 'clean-sentence'}`;
                    
                    let reasonsHTML = '';
                    if(s.reasons.length > 0) {
                        reasonsHTML = s.reasons.map(r => `<span class="inline-block bg-yellow-600 text-white text-xs px-2 py-0.5 rounded mt-2 mr-1">${r}</span>`).join('');
                    }

                    div.innerHTML = `<p class="leading-relaxed">${s.text}</p>${reasonsHTML}`;
                    container.appendChild(div);
                });
            }
        </script>
    </body>
    </html>
    """
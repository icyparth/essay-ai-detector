import re
import math
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, List

app = FastAPI(title="College Essay AI Inspector")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# AI clichés common in college essays
AI_CLICHES = [
    r"\bin conclusion\b", r"\bfurthermore\b", r"\bmoreover\b", r"\btestament to\b",
    r"\bdelve into\b", r"\bintricate web\b", r"\bvibrant tapestry\b", r"\bseamlessly\b",
    r"\bfostering a\b", r"\bparamount importance\b", r"\bshaping my\b", r"\bleveraging\b",
    r"\bmultifaceted\b", r"\bhumble abode\b", r"\brich history\b",
    r"\bgrowing up\b", r"\bas i prepare for college\b", r"\bcarried with me\b",
    r"\bmeaningful opportunities\b", r"\bclose-knit\b"
]

def custom_sentence_tokenize(text: str) -> List[str]:
    """Splits text into sentences using standard python regex (no NLTK needed)."""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]

def custom_word_tokenize(text: str) -> List[str]:
    """Extracts words using regex."""
    return re.findall(r'\b\w+\b', text)

def analyze_sentence(sentence: str, avg_doc_len: float) -> Dict[str, Any]:
    words = custom_word_tokenize(sentence)
    word_count = len(words)
    
    if word_count == 0:
        return {"text": sentence, "score": 0, "reasons": []}
    
    reasons = []
    score = 0.0

    # Metric 1: Uniformity in sentence length
    len_diff = abs(word_count - avg_doc_len)
    if len_diff < 3 and word_count > 10:
        score += 0.35
        reasons.append(f"Uniform length ({word_count} words vs doc avg {avg_doc_len:.1f}). Machine prose lacks length variance.")

    # Metric 2: AI Clichés
    matched_cliches = [pattern.replace(r"\b", "") for pattern in AI_CLICHES if re.search(pattern, sentence, re.IGNORECASE)]
    if matched_cliches:
        score += 0.45 * len(matched_cliches)
        reasons.append(f"Contains overused AI transition phrase(s): {', '.join(matched_cliches)}")

    # Metric 3: Type-Token Ratio
    unique_words = len(set(w.lower() for w in words))
    ttr = unique_words / max(word_count, 1)
    if ttr < 0.65 and word_count > 12:
        score += 0.25
        reasons.append(f"Repetitive vocabulary (Type-Token Ratio: {ttr:.2f})")

    final_score = round(min(score, 1.0), 2)
    return {
        "text": sentence,
        "score": final_score,
        "flagged": final_score >= 0.4,
        "reasons": reasons
    }

def analyze_essay(text: str) -> Dict[str, Any]:
    sentences = custom_sentence_tokenize(text)
    if not sentences:
        return {"error": "No text provided"}

    sentence_lengths = [len(custom_word_tokenize(s)) for s in sentences]
    avg_len = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 0
    
    variance = sum((x - avg_len) ** 2 for x in sentence_lengths) / max(len(sentence_lengths), 1)
    std_dev = math.sqrt(variance)

    analyzed_sentences = [analyze_sentence(s, avg_len) for s in sentences]
    flagged_count = sum(1 for s in analyzed_sentences if s["flagged"])

    return {
        "sentences": analyzed_sentences,
        "total_sentences": len(sentences),
        "flagged_sentences": flagged_count,
        "burstiness_score": round(std_dev, 2),
        "burstiness_verdict": "Low (Typical of AI)" if std_dev < 5.0 else "High (Typical of Human writing)"
    }

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>College Essay AI Inspector</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-900 text-slate-100 min-h-screen p-8 font-sans">
    <div class="max-w-6xl mx-auto">
        <header class="mb-8 border-b border-slate-700 pb-4">
            <h1 class="text-3xl font-bold text-indigo-400">🔍 College Essay AI Inspector</h1>
            <p class="text-slate-400 text-sm mt-1">Heuristic & Statistical Evidence Engine (Non-LLM Wrapper)</p>
        </header>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div class="flex flex-col">
                <label class="font-semibold text-slate-200 mb-2">Paste Essay Below:</label>
                <textarea id="essayInput" rows="16" class="w-full bg-slate-800 border border-slate-700 rounded-lg p-4 text-slate-200 focus:outline-none focus:border-indigo-500 font-mono text-sm resize-none" placeholder="Paste an admissions essay here..."></textarea>
                <button onclick="inspectEssay()" class="mt-4 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold py-3 px-6 rounded-lg transition-colors">
                    Analyze Sentence Evidence
                </button>
            </div>

            <div class="bg-slate-800 border border-slate-700 rounded-lg p-6 flex flex-col">
                <h2 class="text-xl font-semibold mb-4 text-indigo-300">Sentence Analysis & Evidence</h2>
                
                <div id="statsSummary" class="grid grid-cols-2 gap-4 mb-4 hidden">
                    <div class="bg-slate-900 p-3 rounded border border-slate-700 text-xs">
                        <span class="text-slate-400 block">Burstiness (Length SD)</span>
                        <span id="burstinessVal" class="text-lg font-bold"></span>
                    </div>
                    <div class="bg-slate-900 p-3 rounded border border-slate-700 text-xs">
                        <span class="text-slate-400 block">Flagged Sentences</span>
                        <span id="flaggedVal" class="text-lg font-bold text-amber-400"></span>
                    </div>
                </div>

                <div id="outputArea" class="prose text-slate-300 leading-relaxed overflow-y-auto max-h-[420px] p-4 bg-slate-900 rounded border border-slate-700 text-sm">
                    <p class="text-slate-500 italic">Paste an essay and click analyze to see sentence-level breakdown.</p>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function inspectEssay() {
            const text = document.getElementById('essayInput').value;
            if (!text.trim()) return;

            const res = await fetch('/api/analyze', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ text })
            });
            const data = await res.json();

            document.getElementById('statsSummary').classList.remove('hidden');
            document.getElementById('burstinessVal').innerText = `${data.burstiness_score} (${data.burstiness_verdict})`;
            document.getElementById('flaggedVal').innerText = `${data.flagged_sentences} / ${data.total_sentences}`;

            let html = '';
            data.sentences.forEach(s => {
                if (s.flagged) {
                    const reasons = s.reasons.map(r => `• ${r}`).join('\\n');
                    html += `<mark class="bg-amber-500/30 text-amber-200 border-b-2 border-amber-500 cursor-pointer p-1 rounded my-1 inline-block" title="${reasons}" onclick="alert('Evidence Breakdown:\\n\\n${reasons}')">${s.text}</mark> `;
                } else {
                    html += `<span>${s.text}</span> `;
                }
            });

            document.getElementById('outputArea').innerHTML = html;
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_TEMPLATE

@app.post("/api/analyze")
async def analyze(payload: dict):
    return analyze_essay(payload.get("text", ""))
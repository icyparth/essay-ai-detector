# College Essay AI Inspector

A deterministic, multi-factor statistical inspection engine built with FastAPI and Python to evaluate AI-generated characteristics in college admissions essays without relying on external LLM wrappers.

## 🌟 Key Features
- **Multi-Factor Weighted Risk Score:** Synthesizes cadence variance, vocabulary richness, and pattern density into a 0–100% risk index with visual risk badges (Low, Medium, High).
- **Burstiness Metric ($\sigma$):** Calculates sentence length standard deviation to detect monotonous AI structure vs. natural human rhythm.
- **Lexical Diversity (Type-Token Ratio):** Measures the ratio of unique words to total words to flag repetitive or generic vocabulary choices.
- **Diagnostic Sentence Evidence:** Highlights flagged sentences and appends specific diagnostic tags explaining *why* a sentence was flagged.

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, Pydantic, Regular Expressions (`re`), Math
- **Frontend:** HTML5, Tailwind CSS, JavaScript (Fetch API)

## 🚀 How to Run Locally
1. Clone the repository:
   ```bash
   git clone https://github.com/icyparth/essay-ai-detector.git
   cd essay-ai-detector
# College Essay AI Inspector

A lightweight, statistical inspection engine built with FastAPI and Python to detect AI-generated characteristics in college admissions essays without relying on an LLM wrapper.

## Key Features
- **Burstiness Metric:** Uses sentence length standard deviation ($\sigma$) to measure structural variation.
- **Pattern Recognition:** Detects overused AI transitions, generic introductory tropes, and vocabulary density.
- **Deterministic & Local:** Runs entirely on custom rules and regex without external API calls or non-transparent judgment calls.

## How to Run Locally
1. Clone the repository:
   ```bash
   git clone <YOUR-REPOSITORY-URL>
   cd essay-ai-detector
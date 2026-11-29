# After the Status
### From Government Response to Citizen Action

**India Runs on Voice Hackathon | Civic Services Track | Andhra Pradesh Pilot**

## Problem Statement

Citizens applying for government services often receive application statuses such as:

- Deficient
- Returned for clarification
- Pending verification
- Rejected
- Bank verification failed

These statuses communicate that something is wrong, but frequently leave citizens uncertain about what went wrong, which documents are required, whom to approach and what to do next.

This uncertainty can result in repeated office visits, unnecessary expenses, dependence on intermediaries and delays in accessing essential public services.

## Our Solution

After the Status is a multilingual, voice-first civic assistance platform that transforms confusing government application responses into understandable and actionable guidance.

Instead of simply explaining a status, the application conducts a contextual conversation, identifies missing information and generates a structured Civic Action Card.

The objective is not merely to explain what happened, but to help citizens understand what they can do next.

## Key Features

- **Two-way voice interaction:** Citizens speak naturally and receive spoken guidance.
- **Multilingual communication:** English, Telugu, Hindi and mixed-language interaction.
- **Context-aware conversations:** Retains relevant information across follow-up questions.
- **Progressive questioning:** Asks focused questions instead of presenting lengthy forms.
- **Civic Action Card:** Organizes guidance into three stages, covering the issue, practical next steps and further assistance.
- **Source-backed guidance:** Incorporates official references for selected Andhra Pradesh civic-service scenarios.
- **Multiple input options:** Voice, typed text, pasted notices and screenshot uploads.
- **Fictional demonstrations:** Explore representative civic-service problems without providing personal information.
- **Privacy safeguards:** Temporary sessions, best-effort sensitive-information masking and backend-only API credentials.

## What Makes It Different?

After the Status is designed around the post-application journey rather than general-purpose question answering.

It combines conversational AI with structured civic knowledge, conversation continuity, workflow safeguards and actionable guidance.

The application distinguishes confirmed information from possible explanations and avoids presenting unverified administrative procedures as facts.

It is designed to support citizens in making informed decisions rather than making decisions on their behalf.

## Supported Pilot Scenarios

### 1. Income Certificate — Address Deficiency

Helps citizens understand discrepancies between their application address and supporting documents, including situations where updated address proof is unavailable.

### 2. Residence Certificate — Address Clarification

Helps citizens understand address-related clarification notices and identify information that may need to be verified.

### 3. Post-Matric Scholarship — Bank Verification Failure

Helps citizens distinguish possible bank-validation issues from Aadhaar-based Direct Benefit Transfer requirements without assuming that NPCI mapping is necessarily the cause.

Detailed source-backed rules focus on Andhra Pradesh income-certificate and post-matric scholarship scenarios. Other scenarios receive more conservative guidance.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI |
| Speech-to-Text | Sarvam AI — Saaras v4 |
| Conversational AI | Sarvam AI |
| Text-to-Speech | Sarvam AI — Bulbul v3 |
| Screenshot Processing | Tesseract OCR |
| Civic Knowledge | Structured Python rules and official references |
| Testing | Python unittest, Node.js test runner |
| Containerization | Docker, Docker Compose |

## System Architecture

```text
Citizen
   |
Voice / Text / Notice / Screenshot
   |
React Frontend
   |
FastAPI Backend
   |
Speech Processing and Information Extraction
   |
Conversation Context and Civic Knowledge
   |
Workflow and Safety Validation
   |
Civic Action Card + Spoken Guidance
```

## Getting Started

### Prerequisites

- Docker
- Docker Compose

### Run the Application

Clone this repository and open its root directory.

Run:

```bash
docker compose up --build
```

Open:

http://localhost:8000

The frontend and backend are served through port 8000.

To stop the application:

```bash
docker compose down
```

### API Key Configuration

The application starts and displays its main interface without an API key or a `.env` file.

For full voice and AI-powered functionality, copy the example environment file:

```bash
cp .env.example .env
```

Configure your own Sarvam API key:

```env
SARVAM_API_KEY=your_api_key_here
```

Restart the application after configuring the key.

API credentials remain on the backend and must never be committed to the repository.

Without an API key, the main interface remains accessible and unavailable AI services display a warning. Full conversation and fictional demo progression are not guaranteed in keyless mode.

## Demonstration Scenarios

### Income Certificate

Try saying:

"My Andhra Pradesh income certificate says address deficient."

Explain that the application contains your new address, but your supporting documents contain your old address.

The assistant identifies relevant information and provides guidance without inventing accepted alternative documents or guaranteed correction procedures.

### Scholarship

Try saying:

"My Andhra Pradesh post-matric scholarship says bank verification failed."

Explain that no specific failure reason is shown and that your account details appear correct.

The assistant provides conditional verification guidance and relevant official references without assuming the exact cause of failure.

Use fictional information during demonstrations.

## Official References

The civic knowledge layer incorporates references from:

- [AP Seva SOP](https://apseva.ap.gov.in/assets/User-Manuals/EoDB%20SOP%20final.pdf)
- [AP Seva Citizen Service Manual](https://apseva.ap.gov.in/assets/User-Manuals/CSP-User-Manual.pdf)
- [Jnanabhumi Official Portal](https://jnanabhumi.ap.gov.in/)
- [Jnanabhumi Student Manual](https://jnanabhumi.ap.gov.in/downloads/User_manual_Student_login_ver01.pdf)
- [G.O. Ms. 18 (2022)](https://jnanabhumi.ap.gov.in/GOs/2022SW_MS18.pdf)
- [UIDAI DBT Guidance](https://uidai.gov.in/en/about-uidai/legal-framework/regulations/277-english-uk/faqs.html?start=300)
- [NPCI Aadhaar Payments Bridge SOP](https://www.npci.org.in/pdf/nach/notofied-document/aadhaar_payments_bridge_%28apb%29_system-sop_v3_0_1.pdf)

These references are maintained in the local civic knowledge layer and are not retrieved dynamically at runtime.

## Privacy and Responsible AI

- No persistent citizen database.
- Temporary in-memory conversation sessions.
- Backend-only API credentials.
- Best-effort sensitive-information masking.
- Confirmation of extracted notices before processing.
- Bounded uploads and provider-request limits.
- No
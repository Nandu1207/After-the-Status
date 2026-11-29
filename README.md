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

These statuses frequently leave citizens uncertain about what went wrong, which documents are required, whom to approach and what to do next.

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
- **Civic Action Card:** Organizes guidance into three stages covering the issue, practical next steps and further assistance.
- **Dynamic guidance:** Updates existing recommendations when citizens provide additional information.
- **Source-backed guidance:** Incorporates official references for selected Andhra Pradesh civic-service scenarios.
- **Multiple input options:** Voice, typed text, pasted notices and screenshot uploads.
- **Fictional demonstrations:** Explore representative civic-service problems without providing personal information.
- **Automatic keyless mode:** Provides limited local rule-based guidance without an external AI API key.
- **Privacy safeguards:** Temporary sessions, best-effort sensitive-information masking and backend-only API credentials.

## What Makes It Different?

After the Status is designed around the post-application journey rather than general-purpose question answering.

It combines conversational AI with structured civic knowledge, conversation continuity, workflow safeguards and actionable guidance.

Unlike a conventional chatbot, the application progressively investigates the citizen's situation and organizes recommendations into a navigable Action Card.

It distinguishes confirmed information from possible explanations and avoids presenting unverified administrative procedures as facts.

The application supports citizens in making informed decisions rather than making decisions on their behalf.

## Supported Pilot Scenarios

### 1. Income Certificate - Address Deficiency

Helps citizens understand discrepancies between their application address and supporting documents, including situations where updated address proof is unavailable.

### 2. Residence Certificate - Address Clarification

Helps citizens understand address-related clarification notices and identify information that may need to be verified.

### 3. Post-Matric Scholarship - Bank Verification Failure

Helps citizens distinguish possible bank-validation issues from Aadhaar-based Direct Benefit Transfer requirements without assuming that NPCI mapping is necessarily the cause.

Detailed source-backed rules focus on Andhra Pradesh income-certificate and post-matric scholarship scenarios. Other scenarios receive more conservative guidance.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI |
| Speech-to-Text | Sarvam AI - Saaras v4 |
| Conversational AI | Sarvam AI |
| Text-to-Speech | Sarvam AI - Bulbul v3 |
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
API Key Availability
   |
   +-- Online: Sarvam AI Processing
   |
   +-- Keyless: Local Rule-Based Processing
   |
Conversation Context and Civic Knowledge
   |
Workflow and Safety Validation
   |
Civic Action Card
   |
Spoken Guidance (when API access is available)
```

## Getting Started

### Prerequisites

- Docker
- Docker Compose

### Run Without an API Key

Clone the repository:

```bash
git clone https://github.com/Nandu1207/After-the-Status.git
cd After-the-Status
```

Start the application:

```bash
docker compose up
```

Open:

http://localhost:8000

The frontend and backend are served through port 8000.

No API key or .env file is required to start the application.

### Operating Modes

| Feature | Online Mode | Keyless Mode |
|---|---|---|
| Voice recording | Available | Displays an API key alert |
| Spoken responses | Available | Unavailable |
| AI-powered reasoning | Available | Limited local rules |
| Typed input | Available | Available |
| Pasted notices | Available | Available |
| Fictional demos | Available | Supported pilot scenarios |
| Civic Action Cards | Available | Available for supported cases |
| Conversation continuity | Available | Available |
| Official reference links | Available | Available for relevant cases |

Online mode requires a valid Sarvam API key, internet access and available provider credits.

Keyless mode uses local rule-based guidance without making Sarvam API requests for supported text conversations.

### Enable Full Voice Functionality

Create a local environment file:

```bash
cp .env.example .env
```

Configure your own Sarvam API key:

```env
SARVAM_API_KEY=your_api_key_here
```

Restart the application:

```bash
docker compose down
docker compose up
```

API credentials remain on the backend and must never be committed to GitHub.

### Explicitly Test Without API Credentials

If a local API key is already configured, stop the running application and execute:

```bash
env SARVAM_API_KEY= docker compose --env-file /dev/null up --build
```

This allows keyless testing without modifying the saved .env file.

### Stop the Application

```bash
docker compose down
```

## Judge Testing Guide

The following scenarios help evaluators explore the application without sharing personal information or configuring an API key.

### Quick Interface Test

1. Open http://localhost:8000.
2. Click **Speak about your application**.
3. Click **Start recording**.
4. In keyless mode, an alert explains that voice recording requires an API key.
5. Continue using typed input or select **Try a fictional demo**.

### How to Enter Follow-Up Responses

1. Click **Paste SMS or type / Upload screenshot**.
2. Enter your response in the text area.
3. Click **Use my explanation**.
4. Answer relevant follow-up questions or select **Get safe next steps** when available.

### Scenario 1: Income Certificate - Address Deficiency

Select **Try a fictional demo** and choose:

**Income certificate - address deficient**

Suggested follow-up responses:

> I recently moved to a new house. My application has my current address, but my supporting documents have my old address.

> I do not have new address proof.

> I live in a rented house.

> My owner is not willing to provide a rental agreement.

Observe how the assistant investigates the situation and generates practical guidance without inventing accepted alternative documents.

### Scenario 2: Residence Certificate - Address Mismatch

Select **Try a fictional demo** and choose:

**Residence certificate - address mismatch**

Review and confirm the fictional notice.

Select **Get safe next steps**, or answer the follow-up question.

Provide additional context:

> I recently moved to a new house. My application has my current address, but my supporting documents have my old address. I don't have new address proof.

If asked about your housing situation, respond:

> I live in a rented house.

Observe how the guidance updates while retaining the previous conversation.

### Scenario 3: Scholarship - Bank Verification Failed

Select **Try a fictional demo** and choose:

**Scholarship - bank verification failed**

Suggested responses to relevant follow-up questions:

> No specific reason for the verification failure is shown.

> My name matches the bank records.

> My bank account is active and the IFSC is correct.

The guidance aims to distinguish possible verification issues from scheme-specific DBT requirements without assuming that NPCI mapping is necessarily the cause.

These are suggested test inputs, not fixed scripts. Follow-up questions and guidance may vary depending on conversation context and operating mode.

### Exploring the Civic Action Card

The Civic Action Card presents guidance in three stages:

**Stage 1 - Understanding the issue**

Explains the known information, possible causes and remaining uncertainty.

**Stage 2 - Practical next steps**

Provides an actionable checklist and relevant official references where available.

**Stage 3 - Final assistance**

Provides further guidance or a specific question to ask the issuing authority.

Users can navigate between stages using **Next** and **Back**.

Additional information can update existing guidance without automatically returning to Stage 1.

The final **Done** button completes the current guidance while keeping the Action Card and conversation available.

**Start again** creates a fresh conversation.

## Online Voice Demonstration

With a valid Sarvam API key, users can speak naturally in English, Telugu, Hindi or mixed languages.

Example English input:

> My income certificate application says address deficient. What should I do?

Example Telugu-English input:

> నేను income certificate కి apply చేశాను, but address deficient అని చూపిస్తుంది.

Example Hindi-English input:

> मैंने scholarship के लिए apply किया था, लेकिन bank verification failed दिखा रहा है।

The assistant aims to detect the user's language, ask contextual follow-up questions and provide spoken guidance in a matching conversational style.

Use fictional information throughout testing.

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
- Raw voice is sent to Sarvam AI for transcription in online mode.
- Do not provide Aadhaar numbers, OTPs, passwords, full addresses or other sensitive personal information.
- No direct access to government systems.
- No guaranteed approvals or invented official procedures.

## Testing

The repository includes backend and frontend automated tests.

Manual prototype testing has covered:

- Docker startup without API credentials.
- Telugu-English voice interaction in online mode.
- Contextual follow-up questions.
- Keyless Civic Action Card generation.
- Conversation continuity.
- Dynamic guidance updates.
- Action Card navigation.
- Offline recording alert.
- Final Action Card completion.

Online voice functionality was tested before the final minor frontend modifications. The final recording alert and Done button were verified in keyless mode.

## Current Limitations

- This is an independent hackathon prototype, not an official government service.
- Detailed civic knowledge focuses on selected Andhra Pradesh pilot scenarios.
- Full voice and AI-powered reasoning require Sarvam API access.
- Local rule-based guidance is more limited than online reasoning.
- Some follow-up questions or terminology explanations may be incomplete or repetitive.
- Language recognition and speech quality may vary.
- Official references are maintained locally and may require updating when government procedures change.
- Official reference websites require internet access.
- The application cannot guarantee acceptance of documents, application correction or government approval.

## Future Scope

- Expand coverage across civic services and Indian states.
- Improve regional-language explanations.
- Extend source-backed civic knowledge.
- Conduct usability testing with citizens.

---

**Government systems tell citizens their application status. After the Status helps them understand what to do next, in the language they naturally speak.**

Developed for the India Runs on Voice Hackathon using AI-assisted development.

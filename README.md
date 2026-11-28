# 🍃 WasteWise AI – An Autonomous Waste Management Agent

> **"Turning Waste Into Intelligent Action."**  
> *A Next-Generation Environmental Technology Solution for College Hackathons and Smart Campuses.*

---

## 📌 1. Project Overview

**WasteWise AI** is an Agentic AI-powered waste management platform designed to automate waste segregation, detect recurring garbage hotspots, prioritize sanitation dispatches, and foster campus sustainability.

Unlike ordinary passive AI models that merely classify an image and stop, WasteWise AI acts as an **autonomous operational agent**. It continuously monitors campus reports, correlates data across time and location, formulates response plans, and executes database actions to coordinate custodial teams.

---

## 🌍 2. The Environmental Problem & Our Solution

### The Problem
* **Improper Segregation:** Organic wet waste, recyclable dry plastics, sanitary discards, and hazardous materials (batteries, chemical glassware) are frequently dumped into single mixed bins.
* **Delayed Response:** Waste bins overflow during peak dining and event hours, attracting pests and scattering litter before custodial staff are informed.
* **Lack of Data Telemetry:** Facilities managers lack real-time visibility into which campus zones suffer from chronic waste accumulation.

### Our Solution
* **AI Waste Identification:** Instant classification into 4 streams (*Wet Waste*, *Dry Waste*, *Sanitary Waste*, *Special Care Waste*) with customized disposal and recycling guidance.
* **Community Reporting:** Quick reporting with image evidence and automatic geo-tagging.
* **Autonomous Agent Loop:** The **Observe → Analyse → Decide → Act** agentic workflow diagnoses issues and generates collection tasks without requiring manual human triage.
* **Collection Management:** Real-time crew dispatch and status transition tracking (*Pending → Approved → In Progress → Completed*).
* **Sustainability Analytics:** Interactive Plotly charts, spatial hotspots, and data-driven environmental insight bulletins.

---

## 🧠 3. Ordinary AI vs. Agentic AI

| Feature | Ordinary / Passive AI | WasteWise Agentic AI |
| :--- | :--- | :--- |
| **Action Capability** | Read-only; labels an object and stops. | **Closed-loop;** executes software actions and tasks in the database. |
| **Situational Awareness** | Single-prompt memory; unaware of context. | **Synthesizes telemetry** across reports, locations, and time windows. |
| **Problem Diagnosis** | Cannot detect that 3 reports came from the Canteen. | **Diagnoses root causes** (e.g., peak lunch bin deficit at Canteen). |
| **Operational Impact** | Requires human to read and re-type task. | **Dispatches collection orders** directly to the appropriate team. |

---

## 🏗️ 4. System Architecture

```mermaid
flowchart TD
    subgraph Input_Layer ["Input & Telemetry Layer"]
        A1[User Photo Upload] --> B1[Gemini Vision AI Engine]
        A2[User Incident Report] --> B2[SQLite Database Engine]
        B1 -->|Structured JSON| B2
    end

    subgraph Agent_Loop ["Waste Intelligence Agent (Autonomous Loop)"]
        B2 --> C1[1. OBSERVE: Query Reports, Tasks & Streams]
        C1 --> C2[2. ANALYSE: Correlate Hotspots, Hazards & Bin Breaches]
        C2 --> C3[3. DECIDE: Determine Priorities & Assign Crew Units]
        C3 --> C4[4. ACT: Create Dispatch Tasks & Update Audit Log]
        C4 -->|Persist Tasks & Actions| B2
    end

    subgraph Operations_Layer ["Operations & Analytics Layer"]
        B2 --> D1[Overview Dashboard]
        B2 --> D2[Collection Management Queue]
        B2 --> D3[Plotly Sustainability Analytics]
    end
```

---

## 🛠️ 5. Technology Stack

* **Programming Language:** Python 3.10+ (Recommended: Python 3.12; confirmed stable in this project environment)
* **Frontend Framework:** Streamlit (v1.35+)
* **Styling:** Custom CSS with environmental color palette (*Forest Green, Emerald, Off-White, Teal, Lime*)
* **Vision Model:** Google Gemini Vision via official Google Gen AI SDK & Google Generative AI
* **Database:** SQLite 3 with Write-Ahead Logging (WAL) and parameterised queries
* **Data Processing:** Pandas
* **Data Visualisation:** Plotly Express & Plotly Graph Objects
* **Testing:** Pytest

---

## 📂 6. Project Directory Structure

```text
WasteWise-AI/
├── app.py                      # Main application entry point & sidebar routing
│
├── pages/                      # Modular application pages
│   ├── dashboard.py            # Page 1: Overview Dashboard & KPIs
│   ├── identify_waste.py       # Page 2: Gemini Vision AI Waste Identifier
│   ├── report_waste.py         # Page 3: Incident reporting & real-time triage
│   ├── ai_agent.py             # Page 4: Waste Intelligence Agent control & audit log
│   ├── collection.py           # Page 5: Collection task queue & status transitions
│   ├── analytics.py            # Page 6: Plotly analytics & AI sustainability insights
│   └── settings.py             # Page 7: API configuration & database maintenance
│
├── agent/                      # Autonomous agent reasoning modules
│   ├── decision_engine.py      # Core Observe -> Analyse -> Decide -> Act engine
│   ├── action_planner.py       # Real-time report triage and priority escalation
│   └── recommendations.py      # Campus sustainability prevention recommendations
│
├── utils/                      # Helper libraries & database access
│   ├── database.py             # SQLite schema, WAL mode, CRUD & seed data
│   ├── image_classifier.py     # Gemini Vision API integration & demo fallback
│   ├── rag.py                  # Local TF-IDF retrieval over the waste dataset
│   ├── analytics_utils.py      # Plotly chart builders & insight generator
│   └── styles.py               # Custom CSS styles, cards, and status badges
│
├── data/
│   └── waste_management_dataset_.csv  # RAG reference dataset
│
├── database/
│   └── waste_data.db           # Persistent SQLite database file
│
├── assets/
│   └── logo.png                # WasteWise AI leaf & tech brand emblem
│
├── tests/
│   └── test_wastewise.py       # Automated unit test suite (8 tests)
│
├── .streamlit/
│   ├── config.toml             # Streamlit visual theme configuration
│   └── secrets.toml.example    # Template for API secrets
│
├── requirements.txt            # Python package dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Git untracked files specification
└── README.md                   # Complete documentation
```

---

## 🚀 7. Installation & Quick Start

### Step 1: Open Terminal in the Project Directory
```powershell
cd c:\Users\rohit\OneDrive\WASTEMANAGMENTAGENT
```

### Step 2: Install Dependencies (if not already installed)
```powershell
python -m pip install -r requirements.txt
```

### Step 3: Run the Application
```powershell
python -m streamlit run app.py
```
The application will launch automatically in your web browser at:
👉 **`http://localhost:8501`**

### LangChain Tool Integration

The existing waste agents are registered as LangChain tools in
`agent/langchain_tools.py`. The application exposes three tools:

* `triage_waste_report`
* `run_waste_agent_scan`
* `get_sustainability_recommendations`

This integration does not replace the existing rule-based agent behavior. The
Streamlit pages use these tool adapters while the underlying agent modules
remain responsible for triage, dispatch, and recommendation logic.

### Gemini LangChain Chat Agent

Configure `GEMINI_API_KEY` or enter the key in **Settings and About**. The
Waste Intelligence Agent page then provides a chat interface backed by
Gemini 2.5 Flash. It can use the three registered WasteWise tools to scan
campus telemetry, triage reports, or generate sustainability recommendations.

### LangGraph Autonomous Workflow

The Observe → Analyse → Decide → Act cycle is also compiled as a LangGraph
state workflow in `agent/langgraph_workflow.py`. The Waste Intelligence Agent
button executes this graph, which calls the existing agent methods and persists
database tasks and audit records through the same SQLite implementation.

---

## 🔑 8. Configuring the Gemini API (Optional)

WasteWise AI comes with an **Interactive Demo Mode** pre-loaded with benchmark samples so you can present the application immediately without an API key!

To enable live image classification on your own camera photos:
1. Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).
2. You can configure it in one of three easy ways:
   * **In the App:** Navigate to **Page 7 (Settings and About)** and paste your key in the Session Key box.
   * **In a `.env` file:** Copy `.env.example` to `.env` and add:
     ```env
     GEMINI_API_KEY=AIzaSyYourActualKeyHere
     ```
   * **In Streamlit Secrets:** Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add:
     ```toml
     GEMINI_API_KEY = "AIzaSyYourActualKeyHere"
     ```

*Security Note: API keys are never exposed in the UI and are excluded from version control.*

---

## 🧪 9. Running Automated Tests

Run the automated test suite to verify database tables, safety rules, triage escalation, and the agent cycle:
```powershell
python -m pytest tests/test_wastewise.py
```
All 8 unit tests should pass with **100% success**.

---

## 🏆 10. Hackathon Presentation Walkthrough (5-Minute Pitch)

Follow this 5-step narrative to impress the judges:

1. **Step 1: The Command Center (Page 1 - Overview Dashboard)**  
   Showcase the 4 KPI cards, live category donut chart, weekly timeline, and recycling gauge. Point out that all data is dynamically linked to SQLite.
2. **Step 2: AI Waste Identification (Page 2 - AI Waste Identifier)**  
   Select a benchmark sample (e.g., *AA Battery - Special Care Waste* or *PET Plastic Bottle*). Point out the structured JSON output with confidence score, safe disposal steps, and recycling potential.
3. **Step 3: Community Incident Report (Page 3 - Report Waste)**  
   Submit a report for *"Overflowing bin outside College Canteen"*. Watch the autonomous agent instantly triage the report, escalate the priority, and create a dispatch task.
4. **Step 4: The Agentic Engine (Page 4 - Waste Intelligence Agent)**  
   Hit **"Run Autonomous Agent Scan"**. Walk the judges through the 4 steps: **Observe → Analyse → Decide → Act**. Show the comparison card highlighting why Agentic AI beats passive classification.
5. **Step 5: Operational Resolution (Page 5 - Collection Management)**  
   Show the dispatched task in the queue. Click **"Approve Task"** and **"Mark Done"** to demonstrate closed-loop execution.

---

## 📜 11. Known Limitations & Future Roadmap

* **Edge IoT Integration:** Future versions could integrate ultrasonic fullness sensors on physical smart bins to stream fill-level telemetry via MQTT directly into the Observe stage.
* **Municipal ERP API:** Connecting dispatch tasks to municipal waste vehicle GPS routing systems.
* **Multi-Lingual Voice Guidance:** Audio disposal instructions in regional languages for cafeteria and custodial staff.

---

## 👥 Credits
Built with 💚 for the College Hackathon by the **WasteWise AI Team**.
*"Turning Waste Into Intelligent Action."*
# WasteWiseAI.

# MosaicLens
### Understanding the risks hidden in everyday AI conversations.

MosaicLens is a project built around a problem that is becoming increasingly common: employees using external AI tools for everyday work without always realising what information they might be sharing.

An employee might mention an internal project, discuss a supplier, or share a tentative product launch date while asking an AI tool for help. None of these details may seem particularly sensitive on their own. But when information from multiple conversations is connected, it can reveal much more than the employee originally intended.

That's the problem MosaicLens aims to address.

Instead of looking at each prompt separately, MosaicLens looks at how information builds up over time. It connects disclosed facts, analyses the relationships between them, and checks whether someone outside the organisation could use those facts to work out something confidential.

## The Problem

The use of AI tools at workplaces has made it easier for employees to get things done, but it has also introduced a less obvious security concern: Shadow AI.

Employees may use tools that haven't been approved by their organisation and unknowingly share information such as:

- Internal project details and unreleased plans.
- Supplier names and business relationships.
- Upcoming product launches and timelines.
- Customer or operational information.
- Credentials and other sensitive data.

The difficult part is that a data leak does not always happen through one obvious disclosure.

Consider a simple example:

- In one conversation, an employee mentions that Project Falcon works with Supplier X.
- In another, someone mentions that Project Falcon is expected to launch in March.
- Over time, more details about the same project are shared.

Each disclosure might appear harmless when viewed individually. However, connecting them could reveal information about the organisation's business activities and plans.

MosaicLens is designed to identify this kind of cumulative exposure.

## What MosaicLens Does

The platform brings together a few different layers of analysis:

1. Detects and masks sensitive information in prompts.
2. Extracts entities, facts, and relationships using an AI-powered extraction pipeline.
3. Stores and connects disclosed information in a knowledge graph.
4. Simulates what an external observer might infer from the available information.
5. Checks relevant inferences against public information using Tavily.
6. Calculates an exposure risk and generates a security decision.

The idea is to look beyond individual keywords and understand the context in which information is being shared.

## How It Works

### 1. Prompt masking

Before information is sent for external AI processing, sensitive values should be identified and replaced with placeholders.

For example:

**Original prompt**

`Project Falcon is working with Supplier X on its upcoming March launch.`

**Masked prompt**

`[PROJECT_1] is working with [SUPPLIER_1] on its upcoming [DATE_1] launch.`

The purpose is to retain enough context for analysis without unnecessarily exposing the original sensitive values.

### 2. Fact extraction

The AI engine takes the masked text and converts it into structured information.

It identifies entities such as projects, suppliers, and organisations, along with the relationships between them.

For example, the sentence:

`Project Falcon works with Supplier X.`

can be represented as:

- Entity: Project Falcon
- Entity: Supplier X
- Relationship: works_with

This structured output makes it possible to connect information from different prompts instead of treating every conversation as a completely separate event.

### 3. Knowledge graph

The security engine uses NetworkX to maintain a knowledge graph of entities and their relationships.

<escape>```text
             Project Falcon
               /        
              /          
       works_with       launches_in
            /                
      Supplier X            March
```</escape>

The graph also maintains disclosure history for relationships. This helps track when information was introduced and whether it has appeared across multiple sessions.

Some of the operations supported by the graph include:

- Adding and reusing entities.
- Creating relationships between entities.
- Recording disclosures and their references.
- Analysing an entity's exposure across sessions.
- Identifying combinations of connected facts.
- Exporting graph data for visualisation.

This is an important part of MosaicLens because the risk may come from the combination of several disclosures rather than one individual fact.

### 4. Reverse inference

This is where MosaicLens goes a step further than simply detecting sensitive words.

The system looks at the information already present in the knowledge graph and attempts to identify what an outsider could reasonably infer from it.

For instance, knowing that a project is associated with a particular supplier and that it has an upcoming launch could reveal something about the organisation's plans.

The AI inference component generates possible conclusions using connected facts. The security engine then checks whether those conclusions are supported by the available disclosures and evaluates their risk.

The aim is to identify information that may not have been directly shared but can still be reconstructed from what has been disclosed.

### 5. Public information checking with Tavily

An important part of risk assessment is knowing whether the information is actually confidential.

For example, a product launch might already have been announced publicly. Treating every mention of that launch as a serious security incident would create unnecessary warnings.

MosaicLens uses the Tavily Search API to look for relevant public information related to generated inferences.

The results are used as additional context during risk assessment. This helps the system distinguish between information that may already be publicly available and information that could represent a genuine exposure.

Only sanitized inference text should be sent for public searches. Original prompts, credentials, and unmasked secrets should not be passed to Tavily.

### 6. Risk assessment

After analysing the disclosures and possible inferences, the security engine calculates a risk score.

The assessment considers factors such as:

- Sensitivity of the supporting facts.
- Confidence in the generated inference.
- Number of facts involved.
- Diversity of the disclosure sources.
- Whether relevant information is already publicly available.

The system then maps the assessment to one of four risk levels.

| Risk level | Action | Description |
|---|---|---|
| LOW | ALLOW | No significant exposure identified. |
| MEDIUM | WARN | Potential exposure that needs attention. |
| HIGH | BLOCK | Significant risk of information exposure. |
| CRITICAL | BLOCK | Severe cumulative exposure risk. |

These decisions are intended to help organisations respond proportionately rather than blocking every prompt that contains an internal reference.

---

## Technology Stack

| Technology | Where it is used |
|---|---|
| Python | Core application and security logic |
| NetworkX | Knowledge graph construction and analysis |
| Nebius AI | AI model integration for structured extraction and reasoning |
| Tavily Search API | Public information search and verification |
| FastAPI | Backend API layer |
| JSON | Structured data exchange |
| HTML, CSS, JavaScript and frontend framework | User interface |

## External Integrations

### Nebius AI

Nebius is used through the AI engine's model client.

The integration is intended to support the extraction of entities, relationships, and facts from natural-language prompts, producing structured JSON that can be processed by the rest of the pipeline.

The client also supports a mock mode, which is useful while developing and testing the application without making live model requests.

Live inference requires the appropriate Nebius API credentials and model configuration.

### Tavily

Tavily is integrated into the security engine to check whether information generated through reverse inference can also be found in public sources.

It provides search results that can be considered during the final risk assessment. This adds another layer of context to the decision-making process instead of relying only on the information stored in the knowledge graph.

---

## Project Structure

```text
MosaicLens/
│
├── ai-engine/
│   ├── fact_extraction.py
│   ├── nebius_client.py
│   ├── outsider_simulation.py
│   ├── inference_scoring.py
│   ├── evaluator.py
│   └── test_full_pipeline.py
│
├── backend/
│   └── ...
│
├── frontend/
│   └── ...
│
├── security-engine/
│   ├── graph_manager.py
│   ├── tavily_checker.py
│   ├── config.py
│   ├── test_graph.py
│   └── test_tavily.py
│
├── .gitignore
└── README.md
```

## Getting Started

### Requirements

- Python 3.10 or later.
- Git.
- Node.js and npm for the frontend.
- Nebius and Tavily API credentials for their respective live integrations.

### 1. Clone the repository

```bash
git clone https://github.com/pranjalkohli/MosaicLens.git
cd MosaicLens
```

### 2. Set up Python

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the dependencies listed in the relevant component's requirements file.

### 3. Configure environment variables

For the AI engine:

```env
USE_MOCK_LLM=true
NEBIUS_API_KEY=your_nebius_api_key
NEBIUS_BASE_URL=your_nebius_base_url
NEBIUS_MODEL=your_nebius_model
```

For the security engine:

```env
TAVILY_API_KEY=your_tavily_api_key
```

Use mock mode while testing without live Nebius credentials. Set `USE_MOCK_LLM=false` when the live configuration is ready.

Keep API keys in local environment files and never commit them to the repository.

### 4. Test the security engine

From the repository root:

```powershell
python security-engine\test_graph.py
```

To test the Tavily integration:

```powershell
python security-engine\test_tavily.py
```

### 5. Run the AI pipeline

```powershell
python ai-engine\test_full_pipeline.py
```

This launches the interactive pipeline test. You can enter prompts and inspect how the system processes them, from fact extraction to graph ingestion, inference generation, and risk assessment.

Enter `exit` to stop the program.

### 6. Frontend and backend

The frontend and backend have their own dependencies and development commands. Follow the instructions and configuration provided in their respective directories.

---

## Security Considerations

Since MosaicLens itself deals with potentially sensitive information, protecting the information being analysed is just as important as detecting exposure.

Some of the principles considered during development are:

- Mask sensitive information before external AI processing.
- Avoid sending raw prompts or secrets to public search services.
- Keep track of the disclosures supporting an inference.
- Avoid exposing original employee messages unnecessarily in visualisations.
- Use synthetic data for development and demonstrations.
- Keep API credentials outside the source code and version control.

## Current Development Status

MosaicLens is being developed as a hackathon prototype. The following components have been implemented or tested during development:

- NetworkX-based knowledge graph.
- Entity and relationship management.
- Disclosure history tracking.
- Entity-level exposure analysis.
- Inference validation and risk assessment.
- Security decision generation.
- Graph data export for visualisation.
- Tavily search integration and testing.
- Nebius client abstraction with mock mode.
- Interactive AI pipeline testing.

Live Nebius inference depends on configuring and validating the required API credentials and model settings. The extraction and inference logic is still a prototype and needs further refinement, particularly for handling varied natural-language disclosures and more complex relationships.

The complete frontend and backend integration is part of the ongoing application build.

## What's Next?

There is plenty of room to take the idea further. Some areas we would like to explore include:

- Better entity recognition and matching across different conversations.
- More reliable multi-hop inference across connected facts.
- Improved verification of public information.
- Persistent graph storage for larger datasets.
- More detailed explanations behind individual risk scores.
- Real-time monitoring of interactions with external AI tools.
- Better integration with enterprise security dashboards.
- Safer prompt rewriting and remediation suggestions.

---

## The Idea Behind MosaicLens

A single conversation might not reveal much. But several conversations, when connected, can tell a very different story.

MosaicLens is built around that observation. It looks at the bigger picture, connects information that might otherwise go unnoticed, and tries to identify what an outsider could piece together from seemingly ordinary disclosures.

**Because information doesn't have to be shared all at once to become a security risk.**

---

**Built for:** Hack the New Year 2027  
**Challenge:** Challenge 2 – Shadow AI  
**Repository:** [MosaicLens on GitHub](https://github.com/pranjalkohli/MosaicLens)

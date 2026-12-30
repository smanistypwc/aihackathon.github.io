# aihackathon.github.io
pwc ai hackathon submission
rocess Re-imagined 

Reimagine work. Understand the value before you commit. 

Process Re-imagined is a browser-based demonstration that helps business users map an existing process, explore an AI-enabled future state, identify candidate AI agents and assess the investment case before committing to delivery. 

The business problem 

Companies want to leverage AI, but often commit to AI spending without understanding how much value can be unlocked. That value depends on their existing processes and how those processes could operate in the future. Without a clear as-is baseline, an explicit to-be design and transparent assumptions, AI investment decisions risk being disconnected from operational reality. 

Objective and value 

The objective is to rapidly import or draw up existing business processes, then use agentic AI to reimagine how work could be performed. The application generates a proposed future-state process and an AI agent build list, while making the division between AI tasks and human oversight explicit. 

Business users can directly edit both current and reimagined processes to fit their needs. The longer-term proposition is to enrich the redesign with authorised PwC proprietary process benchmarks from prior transformation engagements, creating a stronger evidence-based business case for the next stage. The current public prototype uses synthetic benchmark examples, not a live PwC proprietary-data integration. 

How the five tabs work 

1. Business and labour costs 

Enter the process volume, resource roles, salaries and working-time assumptions. These inputs establish the current operating baseline and provide the basis for modelling potential capacity value. 

2. As-is process map 

Import or draw the current workflow and edit individual activities, roles, handling times, sequence and connections. This map is the source of truth for the AI redesign request; changes made here are passed to the Python harness when Reimagine is run. 

3. AI to-be and AI agent opportunities 

Enter an approved LLM API endpoint, model identifier and temporary key, then select Reimagine. The model proposes five future-state activities in the structured format the app can display. Each activity distinguishes its AI task description from its human task description, including review, exceptions and approvals. Users can refine the generated activities before proceeding. 

4. Investment 

Review agent-by-agent implementation build hours, consultant rates, token assumptions and monthly AI run costs. The model assumes shared AI agent infrastructure already exists, so implementation cost reflects incremental use-case development rather than establishing a new enterprise platform. 

5. Business Case 

Review potential capacity savings, implementation expenditure, AI operating costs, phased rollout and the resulting net benefit. The waterfall explains the investment-to-benefit bridge, while monthly charts show costs and benefits as individual agents are completed. Export an editable executive PowerPoint deck using the application’s current assumptions and outputs. 

Technical design and LLM integration 

The application is hosted as static HTML on GitHub Pages. PyScript runs process_pyscript.py inside the browser, without a separate Python application server. On Reimagine, the current edited process, roles, timings and connections are serialised into a JSON request and combined with a documented prompt and synthetic AI deployment examples. The harness asks an OpenAI-compatible chat-completions endpoint for strictly structured JSON, validates the response and returns it to the HTML to populate Tab 3. The model does not directly replace the editable financial assumptions. 

The endpoint must support HTTPS requests and browser CORS. API keys entered into the browser are visible to that browser environment and should be restricted, temporary demonstration credentials. Do not enter confidential or unapproved process data into an external model. 

How to run the demonstration 

Open https://smanistypwc.github.io/aihackathon.github.io/ and work through the five tabs in order. First enter or adjust current business assumptions, then edit or import the as-is map. Continue to Tab 3, enter the approved model endpoint, model ID and API key, and click Reimagine. Review the generated AI and human task descriptions, adjust assumptions in Investment, inspect the Business Case and export the editable PowerPoint if needed. 

For a separate GitHub Pages deployment, publish the application HTML and process_pyscript.py in the same directory, enable Pages for that repository and ensure the HTML references the Python file correctly. No Python backend server is needed. 

Responsible use and assessment access 

Important: use only PwC-approved LLMs for PwC work and data. 

The demonstration guidance states that Claude Sonnet 5.5 was used through a Copilot account. Personal Copilot access cannot be shared and agents cannot be provisioned for assessors. An assessor who wishes to test the live Reimagine capability must supply their own suitable LLM API access and ensure the model and endpoint are authorised for any submitted data. 

Limitations and status 

This is a demonstration and decision-support prototype, not a production workflow engine or a validated investment forecast. Synthetic benchmarks are illustrative, capacity savings are not guaranteed cash savings, and generated process designs require human review. A live model call depends on the assessor’s API credentials, provider compatibility and browser CORS support. The insurance accounts payable workflow is an example; the application is intended for business processes across functions and industries. 

Launch 

Application: https://smanistypwc.github.io/aihackathon.github.io/ 

Files: the published HTML application and process_pyscript.py. For GitHub, use the accompanying README.md as the repository front-page description. 

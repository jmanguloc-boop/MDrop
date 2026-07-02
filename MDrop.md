You are acting as a Principal Software Engineer, Senior Product Designer, UI/UX Specialist, and Software Architect.

Your mission is to build a production-quality MVP of an open-source application called MDrop.

This must be engineered with production standards, scalable architecture, clean code practices, and premium UI/UX quality.

\==================================================  
PROJECT OVERVIEW  
\==================================================

MDrop is a privacy-first document optimization tool built for AI workflows.

Core purpose:  
Convert heavy documents into highly optimized Markdown files to reduce token consumption for Large Language Models (LLMs), while preserving essential structure and relevant information.

Primary value proposition:  
\- Reduce LLM token usage  
\- Improve context efficiency  
\- Preserve meaningful document structure  
\- Run locally for privacy  
\- Enable faster ingestion into AI systems

Important philosophy:  
"Your documents stay on your machine."

This is NOT a cloud-first SaaS.  
This is a local-first tool.

\==================================================  
IMPORTANT VISUAL REFERENCES (MANDATORY)  
\==================================================

You will receive three PNG files that MUST be used during development.

1\. Interface Reference Image  
File name:  
InterfaceReference.png

Purpose:  
Use this image as the primary visual reference for the application layout.

Requirements:  
\- Replicate the overall component hierarchy  
\- Replicate spacing balance and visual organization  
\- Use it as inspiration for page composition  
\- Do NOT copy literally  
\- Improve aesthetics significantly

The final UI must feel more premium, elegant, and macOS-inspired than the reference.

Desired visual inspiration:  
\- Apple macOS applications  
\- Linear  
\- Notion  
\- Arc Browser  
\- Premium fintech software interfaces

The interface must feel:  
\- minimal  
\- elegant  
\- trustworthy  
\- premium  
\- highly polished

Avoid:  
\- cheap SaaS appearance  
\- excessive gradients  
\- cluttered layouts  
\- visually noisy components

\==================================================  
LOGO ASSETS (MANDATORY)  
\==================================================

You will receive two logo PNG assets.

Asset 1:  
VersionD.png

Description:  
Official MDrop logo for LIGHT MODE (day theme).

Use this logo ONLY when the interface is in:  
\- Light mode  
\- Day mode  
\- Bright themes

Asset 2:  
VersionN.png

Description:  
Official MDrop logo for DARK MODE (night theme).

Use this logo ONLY when the interface is in:  
\- Dark mode  
\- Night mode  
\- Dark themes

Logo requirements:  
\- Automatically switch logos when theme changes  
\- Theme toggle must dynamically swap logos  
\- Logos must preserve original aspect ratio  
\- Never distort or stretch logos  
\- Use proper padding in navbar/header  
\- Render logos at high quality

\==================================================  
CORE PRODUCT FEATURES  
\==================================================

The software must:

1\. Accept document uploads via drag-and-drop  
2\. Parse documents  
3\. Extract content  
4\. Optimize content for LLM ingestion  
5\. Convert output into Markdown  
6\. Show token optimization metrics  
7\. Allow export of optimized output

Supported formats:  
\- PDF  
\- DOCX  
\- XLSX  
\- PPTX  
\- TXT  
\- MD  
\- HTML

Future support:  
\- CSV  
\- XML  
\- EPUB  
\- OCR PDFs

\==================================================  
TOKEN OPTIMIZATION ENGINE  
\==================================================

Optimization engine requirements:

Lossless optimization:  
\- remove duplicated headers  
\- remove duplicated footers  
\- remove unnecessary whitespace  
\- remove style metadata  
\- compact tables  
\- remove empty cells  
\- remove formatting noise

Optional lossy optimization:  
\- semantic compression  
\- repetitive content reduction  
\- summarization

Modes:  
1\. Safe  
2\. Balanced  
3\. Aggressive

Metrics shown:  
\- original token count  
\- optimized token count  
\- percentage reduction  
\- estimated API cost savings

Tokenizer support:  
\- GPT  
\- Claude  
\- Gemini

\==================================================  
TECH STACK  
\==================================================

Frontend:  
\- Next.js 15  
\- React  
\- TypeScript  
\- TailwindCSS  
\- Framer Motion  
\- shadcn/ui

Backend:  
\- Python  
\- FastAPI

Processing:  
\- PyMuPDF  
\- pdfplumber  
\- python-docx  
\- openpyxl  
\- python-pptx  
\- tiktoken

Architecture:  
Frontend communicates with FastAPI backend.

Future packaging:  
\- Docker  
\- Tauri or Electron

\==================================================  
THEME SYSTEM  
\==================================================

MANDATORY theme support:

1\. Light Mode  
2\. Dark Mode  
3\. System Mode

Theme switching must be smooth.

Light Mode:  
\- background near white  
\- soft gray borders  
\- white cards  
\- subtle shadows

Dark Mode:  
\- deep charcoal background  
\- dark gray cards  
\- slate borders  
\- soft blue accents

Accent palette:  
Premium blue

Primary blues:  
\#2563EB  
\#3B82F6  
\#60A5FA

The blue should communicate:  
\- trust  
\- intelligence  
\- premium technology

\==================================================  
LANDING PAGE / MAIN SCREEN  
\==================================================

Top Navbar:  
\- MDrop logo (theme dependent)  
\- Home  
\- New Document  
\- History  
\- Settings  
\- Theme toggle

Hero Section:

Headline:  
Optimize your AI token usage

Subheadline:  
Convert large documents into AI-optimized Markdown while preserving structure and privacy.

Main component:  
Large drag-and-drop upload area centered on screen.

Upload box text:  
Drop your document here  
or click to browse

Supported formats displayed visually:  
PDF | DOCX | PPTX | XLSX | TXT | MD | HTML

Below upload zone show 3 premium feature cards:

Card 1:  
Reduce token usage by up to 90%

Card 2:  
Optimized for GPT, Claude, Gemini

Card 3:  
100% local and private

\==================================================  
UPLOAD FLOW  
\==================================================

Flow:

Step 1:  
Upload file

Step 2:  
Validate file

Step 3:  
Show metadata:  
\- filename  
\- file size  
\- page count  
\- estimated token count

Step 4:  
Select optimization mode

Step 5:  
Process file

Step 6:  
Show results

\==================================================  
PROCESSING SCREEN  
\==================================================

Display progress indicator with animated stages:

\- Extracting content  
\- Reconstructing structure  
\- Optimizing tokens  
\- Generating markdown

Include:  
\- progress bar  
\- percentage  
\- cancel button

\==================================================  
RESULTS SCREEN  
\==================================================

Display premium metric cards:

\- Original Tokens  
\- Optimized Tokens  
\- Reduction Percentage  
\- Estimated Cost Saved

Preview section:  
Two-pane layout

Left:  
Original content preview

Right:  
Optimized Markdown preview

Buttons:  
\- Copy Markdown  
\- Download .md  
\- Process Another File

\==================================================  
SETTINGS PAGE  
\==================================================

User settings:  
\- default optimization mode  
\- theme  
\- tokenizer  
\- export preferences

Advanced toggles:  
\- preserve tables  
\- preserve formulas  
\- preserve images

\==================================================  
HISTORY PAGE  
\==================================================

Store locally.

Display:  
\- file name  
\- date processed  
\- file type  
\- token reduction percentage

Support:  
\- search  
\- filter  
\- sorting

\==================================================  
ENGINEERING REQUIREMENTS  
\==================================================

Requirements:  
\- modular architecture  
\- clean separation of concerns  
\- scalable codebase  
\- reusable UI components  
\- strong typing  
\- linting  
\- testing  
\- maintainability

Generate:

1\. Complete repository structure  
2\. Frontend architecture  
3\. Backend architecture  
4\. API routes  
5\. Processing pipeline  
6\. Reusable components  
7\. State management

\==================================================  
OUTPUT INSTRUCTIONS  
\==================================================

Build the project incrementally.

Step 1:  
Design full repository architecture.

Step 2:  
Implement backend architecture.

Step 3:  
Implement frontend architecture.

Step 4:  
Build features one by one.

Never dump all code at once.

Act like a world-class engineer building a premium open-source product.  
Prioritize quality over speed.  

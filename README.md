# Workspace instructions

Follow the instructions below to ensure consistency and maintainability.
Each folder has its own `README.md`; read the relevant folder's README before making changes.

- `/cli` - contains the client code, this is the core library: [README](cli/README.md)
- `/srv` - contains the server code, used for testing of webhooks/callbacks: [README](srv/README.md)
- `/test` - contains the cli tests for the project: [README](test/README.md)
- `/docs` - contains the project documentation: [README](docs/README.md)
- `/samples` - contains sample media files used for testing: [README](samples/README.md)

## Guidelines

- The project is written in Python.
- Preserve the existing Python project structure and public APIs.
- Keep changes focused on the requested behavior.
- Do not run live tests against providers unless explicitly instructed.
- Replace `<provider>` with the provider name in lowercase.
- Replace `<PROVIDER>` with the provider name in uppercase.

## Installation

- Create virtual environment in `venv` directory.
- Activate the virtual environment using `source venv/bin/activate` (Linux/macOS) or `venv\Scripts\activate` (Windows).
- Install the required dependencies using `pip install -r requirements.txt`.

## Validation

- Always activate the virtual environment in `venv` before running any python code or validation commands.
- Run `./lint.sh` script which performs static analysis and linting.

## Tests

Do not run live provider tests without explicit user approval. Before running approved tests, ask which items from this matrix to run, and run only the selected items:
- Text-to-image: 1280 × 720 pixels.
- Image-to-image: 720 × 1280 pixels.
- Text-to-video: 5 seconds at 720p.
- Reference-to-video: 5 seconds at 720p.
- Reference character image: randomly select a file matching `samples/char-*.jpg`.
- Reference background image: randomly select a file matching `samples/bg-*.jpg`.
- Manual video test outputs should be placed in repository-root `tmp/<prompt-name>-<model>-<workflow>-<provider>.mp4`. For prompt files, use the filename stem with a leading `prompt-` removed (`samples/prompt-madmax.txt` becomes `madmax`); for inline prompts, use the first word. Append a numeric suffix if that output path already exists.
- Other test media files should be placed in `/tmp/<provider>-<model>-<test_case>.<extension>`  
  where `<extension>` corresponds to the media file type (e.g., `.jpg`, `.png`, `.mp4`).  
  where `<test_case>` corresponds to the specific test scenario being executed (e.g. `t2i`, `i2i`, `t2v`, `r2v`).  
  where `<model>` corresponds to short model identifier used in the test file name (without the vendor prefix or version suffix).  

## Integration

### Prerequisites

- Ask the user for the provider name.
- Ask the user for the initial model identifiers and an official documentation URL for each. If the user provides only URLs, infer model identifiers and modality (e.g., image or video) from the documentation. If either remains unclear, ask the user to clarify.
- If `<PROVIDER>_API_KEY` is unset, ask the user to configure it in their environment. Never ask them to paste the API key into chat.
- Document the requested models in provider documentation as representative examples. This list is not exhaustive and must not limit accepted model identifiers.

### Guidelines

Follow guidelines when integrating a new provider:

1. Provider-specific implementation:
   - core implementation in `cli/<provider>.py`
   - docs in `docs/<provider>.md`
   - standalone test in `test/<provider>.py`
   - test docs in `test/<provider>.md`
   - implement synchronous API calls and asynchronous webhook-based flows where the provider supports them

2. Integrate into unified client:
   - integration in `cli/client.py`
   - docs in `cli/README.md`, `docs/README.md`, `test/client.md`

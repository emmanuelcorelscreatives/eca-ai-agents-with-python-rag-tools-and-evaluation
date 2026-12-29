#!/usr/bin/env python3
"""Glossary/spelling pass for Lesson 2 captions (.srt and .vtt), keeping Whisper timings."""
import re
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson02")
FIXES = [
    (r"\ba mast key\b", "a masked key"),
    (r"\bOlamma\b", "Ollama"), (r"\bOlama\b", "Ollama"), (r"\bolama\b", "Ollama"), (r"\bllama\b", "Ollama"),
    (r"\bolamma\.com\b", "ollama.com"),
    (r"\bopen AI compatible\b", "OpenAI-compatible"), (r"\bopen AI\b", "OpenAI"),
    (r"\bUV\b", "uv"), (r"\buv3\b", "uv tree"), (r"\buvlockcheck\b", "uv lock --check"), (r"\buvsync locked\b", "uv sync --locked"),
    (r"\bPyTest\b", "pytest"),
    (r"\bPyProject\.tomo\b", "pyproject.toml"), (r"\bpyproject\.tom\.el\b", "pyproject.toml"),
    (r"\bpyproject\.tomlow\b", "pyproject.toml"),
    (r"\bAstrault\b", "Astral"), (r"\bdocs\.astrault\.sh\b", "docs.astral.sh"),
    (r"\bdocumentation leaves at\b", "documentation lives at"),
    (r"\bDeletting\b", "Deleting"), (r"\bhard coded\b", "hardcoded"), (r"\bHard coded\b", "Hardcoded"),
    (r"\btips the storeroom\b", "tapes the storeroom"), (r"\bnever tip to the door\b", "never taped to the door"),
    (r"\ba label toolbox\b", "a labeled toolbox"), (r"\bis the label toolbox\b", "is the labeled toolbox"),
    (r"\bQN2\.5\b", "Qwen 2.5"), (r"\bquen model\b", "Qwen model"), (r"\bQ1 2\.5\b", "Qwen 2.5"),
    (r"\bPython 3 version prints Python 3\.1\.3\.5\b", "python3 --version prints Python 3.13.5"),
    (r"\bThe file\.python-version\b", "The file .python-version"),
    (r"\bUV version prints\b", "uv --version prints"), (r"\buv version prints\b", "uv --version prints"),
    (r"\bUV Python lists, with only installed\b", "uv python list, with --only-installed,"),
    (r"\brequires Python greater\b", "requires-python greater"),
    (r"\bhatchlin\b", "hatchling"), (r"\bhatch will set in\b", "hatch wheel setting"), (r"\bhatch wheel set in\b", "hatch wheel setting"),
    (r"\bSRC folder\b", "src folder"), (r"\bSrc helpdesk walkspace\b", "src/helpdesk_workspace"),
    (r"\bworkspace leaves\b", "workspace lives"),
    (r"\btest leave in the test folder\b", "tests live in the tests folder"), (r"\bdash ra\b", "-ra"),
    (r"\bthe log file\b", "the lock file"), (r"\bdrifted log file fills\b", "drifted lock file fails"),
    (r"\bSave to commit\b", "safe to commit"), (r"\bSave summary\b", "safe_summary"),
    (r"\bAgent provider\b", "AGENT_PROVIDER"), (r"\bagent provider\b", "AGENT_PROVIDER"),
    (r"\bAgent model\b", "AGENT_MODEL"), (r"\bAgent base URL\b", "AGENT_BASE_URL"), (r"\bAgent timeout seconds?\b", "AGENT_TIMEOUT_SECONDS"),
    (r"\bAgent API key\b", "AGENT_API_KEY"), (r"\bagent API key\b", "AGENT_API_KEY"),
    (r"\.getignore\b", ".gitignore"), (r"\bfile\.env\.example\b", "file .env.example"),
    (r"\bprovider name is a literal\b", "ProviderName is a Literal"),
    (r"\bpedantic\b", "Pydantic"), (r"\bPyDantik\b", "Pydantic"), (r"\bpandantic\b", "Pydantic"),
    (r"\bsecret strag\b", "SecretStr"), (r"\bwho sprinted from his task\b", "whose printed form is stars,"),
    (r"\bvalidator field defaults\b", "validator fill_defaults_and_check_key"),
    (r"\bDefault base URLs\b", "DEFAULT_BASE_URLS"), (r"\bConfig error\b", "ConfigError"), (r"\bconfig error\b", "CONFIG ERROR"),
    (r"\bclass provider config\b", "class ProviderConfig"),
    (r"\bSecret value returns\b", "secret_value returns"), (r"\bRead ANV file\b", "read_env_file"), (r"\bLoad config\b", "load_config"),
    (r"\bending in \.v1\b", "ending in /v1"),
    (r"\bMock provider is\b", "MockProvider is"), (r"\bChat completions provider\b", "ChatCompletionsProvider"),
    (r"\bhosted providers 7v2\b", "hosted providers serve it too"),
    (r"\bbuild provider\b", "build_provider"),
    (r"\bpython-m helpdesk workspace\.cli\b", "python -m helpdesk_workspace.cli"),
    (r"\bpython-mp test-v\b", "python -m pytest -v"), (r"\bthe sweet verbosely\b", "the suite verbosely"),
    (r"\bConf test\.py\b", "conftest.py"),
    (r"\beach rejection on non-provider\b", "each rejection: unknown provider,"),
    (r"\bin the repra\b", "in the repr"), (r"\bHTTPx\b", "httpx"), (r"\bHTTPX\b", "httpx"),
    (r"\bfixed server inside the test\b", "fake server inside the test"), (r"\breply is passed that\b", "reply is parsed, that"),
    (r"\bbase URL known offline\b", "base URL none, offline"),
    (r"\bdash dash provider\b", "--provider"), (r"\bThe answer is known only\b", "The answer is none: only"),
    (r"\bvalidator feels in\b", "validator fills in"),
    (r"\bQ4 km\b", "Q4_K_M"), (r"\bcolon 0\.5 B\b", ":0.5b"),
    (r"\bdot ENV\b", ".env"), (r"\bdot env\b", ".env"),
    (r"\bwhy lose environments\b", "why loose environments"),
    (r"\bthe rag lessons\b", "the RAG lessons"),
    (r"\bmock or llama\b", "mock, Ollama"), (r"\bmock or Ollama\b", "mock, Ollama"),
    (r"\bhelp desk\b", "help-desk"),
    (r"\bHTTP4 on zero\b", "HTTP 401"),
]

def fix(t):
    for pat, rep in FIXES:
        t = re.sub(pat, rep, t)
    return t

for name in ("lesson02.srt", "lesson02.vtt"):
    p = BASE / name
    out = []
    for line in p.read_text().split("\n"):
        if "-->" in line or line.strip().isdigit() or line.strip() == "WEBVTT":
            out.append(line)
        else:
            out.append(fix(line))
    p.write_text("\n".join(out))
print("captions polished")

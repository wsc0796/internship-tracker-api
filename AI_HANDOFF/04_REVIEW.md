# JD Analysis Career Loop Review

## Scope

- Created a local career loop under `docs/career`.
- Added a rule-based JD analysis endpoint without changing database schema.
- Kept existing Jobs and Applications CRUD intact.

## Changed Files

- `src/schemas/jd_analysis.py`
- `src/services/jd_analysis.py`
- `src/api/routes/jd_analysis_router.py`
- `src/api/dependencies.py`
- `src/main.py`
- `tests/test_jd_analysis.py`
- `docs/career/*.md`
- `README.md`

## Validation

Passed locally:

```powershell
ruff check .
pytest -v
pytest -v --cov=src --cov-report=term-missing --cov-fail-under=80
```

Final result: 81 tests passed, total coverage 90.23%.

## Real JD Screenshot Update

- Source folder: `D:\岗位JD`
- 10 screenshots were merged into 7 JD samples.
- Main finding: AI Agent / AI application roles dominate this batch; Java backend appears once; no standalone test-development JD appears yet.
- Keyword rules were expanded for real JD terms such as TypeScript, Node.js, Dify, Coze, n8n, LangChain, Function Calling, Multi-Agent, Memory, Spring MVC, Spring Cloud, and Oracle.

## Positioning Update

- User preference: full-stack + Agent productivity, because future mainstream work is likely to combine product-facing full-stack delivery with Agent-assisted efficiency.
- Career docs were adjusted from "AI application backend first" to "full-stack + Agent first".
- Recommended proof path: keep FastAPI backend as the reliable API base, add a minimal TypeScript/React/Vue entrypoint, then add Dify/Coze/n8n workflow evidence.

## Additional JD Update

- Source folder now contains 18 screenshots, merged into 13 JD samples.
- New signal: 4 test-development roles appeared, including Huawei, PingCAP, unit-test tooling, and security testing.
- Positioning was refined: full-stack + Agent remains the main line; test automation / quality engineering becomes the second ability label.
- Added `docs/career/testing_evidence.md` to map pytest, TestClient, mocks, and coverage to test-development JD requirements.

## User Should Understand

- JD Analysis is currently keyword/rule based, not LLM based.
- It is intended as a stable first version for daily JD triage.
- Real JD samples are still needed before the frequency report becomes trustworthy.

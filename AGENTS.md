# AGENTS.md

This repository follows Spec Driven Development.

The source of truth is:

- product/
- specs/
- .cursor/rules/

Code is a generated artifact.

Before modifying implementation:

1. Read relevant specification
2. Validate specification
3. Create implementation plan
4. Generate code
5. Generate tests
6. Run validation
7. Create PR

Agents MUST:

- Follow Figma as UI source of truth
- Follow OpenAPI as API source of truth
- Follow Database Spec as schema source of truth
- Generate tests
- Update documentation

Agents MUST NOT:

- Invent screens
- Hardcode colors
- Hardcode secrets
- Skip testing
- Change architecture without spec update

When uncertain:
Update the specification first.
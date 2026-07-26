# 🤝 Contributing Guidelines

Thank you for contributing to the **AI SaaS Engineering Playbook**! This knowledge base is maintained as a strict production standard for AI software engineering.

---

## 📜 Principles for Contributions

1. **Empirical Justification:** Every rule, pattern, or advice added must be backed by real production experience or postmortem analysis. No theoretical fluff.
2. **Actionable Over Descriptive:** Explain *HOW* to implement and *WHY* it works, not just *WHAT* it is.
3. **Strict Formatting:** Follow standard GitHub Flavored Markdown (GFM). Use clear headings, tables, alerts (`> [!NOTE]`, `> [!WARNING]`), and fenced code blocks with language identifiers.

---

## 🛠️ Contribution Workflow

1. **Fork & Clone:** Clone the repository locally.
2. **Branch Naming:** Create a feature branch using `docs/description` or `pattern/description`.
   ```bash
   git checkout -b pattern/adding-vector-search
   ```
3. **Make Changes:** Add or update files following the established folder structure:
   - Playbooks & SOPs → `docs/playbooks/`
   - Architecture & Systems → `docs/architecture/`
   - Security → `docs/security/`
   - Design Patterns → `patterns/`
   - Quality Checklists → `checklists/`
4. **Link Verification:** Ensure all internal links use relative paths and valid targets.
5. **Commit Message Standard:** Use Conventional Commits format:
   - `docs: add vector search design pattern`
   - `fix: update pre-deployment checklist links`
   - `chore: update changelog for v1.1.0`
6. **Submit PR:** Open a Pull Request targeting the `main` branch with a clear summary of changes.

---

## 📏 Markdown Style Guide

- Use standard headers (`#`, `##`, `###`).
- Wrap code blocks with specific language tags (`python`, `sql`, `yaml`, `json`, `bash`).
- Keep lines concise for scannability.
- Use bold text for key terms and tables for comparative data.

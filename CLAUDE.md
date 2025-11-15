# 📊 PhotoTwin - Project Documentation

**Version actuelle** : v1.2.1
**Branche** : refactoring
**Dernière mise à jour** : 15 Janvier 2025

---

## 🎯 Quick Links

### For Current Status & Recent Changes
👉 **See [.claude/STATUS.md](.claude/STATUS.md)** - Lightweight status file with recent modification history

### For Complete Analysis
👉 **See [.claude/ANALYSIS_COMPLETE.md](.claude/ANALYSIS_COMPLETE.md)** - Full project analysis, recommendations, and TODO list

### For Development Workflow
👉 **See [.claude/instructions.md](.claude/instructions.md)** - Development workflow and commit guidelines

---

## 📚 Documentation Structure

This project uses a modular documentation approach to optimize token consumption:

| File | Purpose | When to Read |
|------|---------|--------------|
| **[.claude/STATUS.md](.claude/STATUS.md)** | Current status & recent changes | Every session (lightweight) |
| **[.claude/ANALYSIS_COMPLETE.md](.claude/ANALYSIS_COMPLETE.md)** | Full analysis & recommendations | When planning major changes |
| **[.claude/instructions.md](.claude/instructions.md)** | Development workflow | When committing changes |
| **[README.md](README.md)** | User documentation | For end users |
| **[CHANGELOG.md](CHANGELOG.md)** | Version history | For release notes |
| **[VERSION_MANAGEMENT.md](VERSION_MANAGEMENT.md)** | Versioning guide | When bumping versions |

---

## 🚀 Current Version: v1.2.1

### Recent Achievements
- ✅ Modular MVC architecture (11 files from monolith)
- ✅ Functions decomposed (complexity < 5)
- ✅ Non-blocking UI with threading
- ✅ 3.25× faster hash calculation
- ✅ Optimized documentation structure

### Next Priorities
See **[.claude/ANALYSIS_COMPLETE.md](.claude/ANALYSIS_COMPLETE.md)** for full TODO list

---

## 💡 Why This Structure?

**Token Efficiency**: The previous CLAUDE.md (100 KB, 3,242 lines) consumed ~25,000 tokens per session. This new structure:
- STATUS.md: ~1,500 tokens (lightweight status)
- ANALYSIS_COMPLETE.md: ~25,000 tokens (loaded on-demand)
- **Savings**: ~20,000 tokens per session (19% of budget)

**Better Organization**: Separate concerns (status vs analysis vs workflow)

---

*For the complete project analysis, recommendations, architecture guide, and detailed TODO list, please refer to [.claude/ANALYSIS_COMPLETE.md](.claude/ANALYSIS_COMPLETE.md)*

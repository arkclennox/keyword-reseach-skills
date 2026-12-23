# Keyword Research Skills + Google Keyword Planner MCP

A free, local **Model Context Protocol (MCP) server** and cross-agent **Agent Skill (`keyword-research`)** for organic SEO, blog, content, and affiliate keyword research — powered by live **Google Keyword Planner (`KeywordPlanIdeaService`)** and **Google Autocomplete** data, with zero third-party subscriptions.

Compatible with **Antigravity, Claude Code, Claude Desktop, Cursor, Codex, Gemini CLI, OpenCode**, and any MCP-compatible AI agent.

📖 Full guide: [English](https://www.arkclennox.com/google-keyword-planner-mcp-for-ai-agents.html) · [Bahasa Indonesia](https://www.arkclennox.com/id/riset-keyword-dengan-ai-google-keyword-planner.html)

---

## Features

### MCP Server (`server.py`)
- **`generate_keyword_ideas`** — Discover keyword ideas from seed keywords (up to 20) or competitor URLs, complete with search volume, competition index, CPC range, automatic trend summaries, and built-in filters (`min_monthly_searches`, `max_monthly_searches`, `max_competition_index`, `include_terms`, `exclude_terms`).
- **`get_google_autocomplete`** — Mine fresh long-tail queries and user questions directly from Google Search Autocomplete (free, no API key required).
- **`get_historical_metrics`** — Retrieve historical search volumes, monthly breakdowns, and automatic trend/seasonality summaries (`direction`, `trend_3m_pct`, `yoy_pct`, `yoy_3m_pct`, `seasonality`, `peak_month`) for up to 10,000 keywords.
- **`search_geo_targets`** — Look up Google Ads location IDs (`geo_target_ids`) for any country, region, or city.
- **`list_accessible_customers`** — Verify connected Google Ads Customer IDs.

### Agent Skill (`skills/keyword-research/SKILL.md`)
- Combines **Google Keyword Planner + Google Autocomplete** to uncover fresh long-tail opportunities with verified search volume.
- Automatic **trend & seasonality detection** (*Rising / Stable / Declining*, *Evergreen vs. Seasonal*), checked against the same months last year.
- **SERP Reality Check** to evaluate actual page-1 organic competition (forums/UGC vs. high-authority domains).
- **Fast-ranking low-competition filtering** with title-saturation thresholds based on `intitle:"keyword"` and one-click verification links.
- **Anti-cannibalization Content Clusters** (1 Pillar Page + Supporting Articles mapped by search intent).

---

## 1. Install the MCP Server

### Prerequisites
- Python 3.11+ and [`uv`](https://docs.astral.sh/uv/)
- An active Google Ads account + a Google Cloud Project with the **Google Ads API** enabled and **Basic Access** approved (OAuth Brand Verification completed).

### Local Setup
```bash
git clone https://github.com/arkclennox/keyword-reseach-skills.git
cd keyword-reseach-skills
uv sync
```

### Generate OAuth Credentials (`google-ads.yaml`)
1. In Google Cloud Console, create an **OAuth 2.0 Client ID** (type: **Desktop app**) and download the JSON file as `client_secret.json` in the repository root.
2. Run the OAuth setup helper:
   ```bash
   uv run auth_setup.py --client-secrets client_secret.json
   ```
   *(Add `--login-customer-id 1234567890` if accessing accounts under a Google Ads Manager/MCC account.)*

---

## 2. Connect the MCP Server to Your AI Agent

Replace `/PATH/TO/keyword-reseach-skills` with your cloned repository path, `uv` with the full `uv` binary path (`which uv`), and `1234567890` with your 10-digit Google Ads Customer ID (no hyphens).

### Antigravity (`~/.gemini/config/mcp_config.json`) / Claude Desktop (`claude_desktop_config.json`) / Cursor (`.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "google-keyword-planner": {
      "command": "uv",
      "args": [
        "--directory",
        "/PATH/TO/keyword-reseach-skills",
        "run",
        "server.py"
      ],
      "env": {
        "GOOGLE_ADS_CUSTOMER_ID": "1234567890"
      }
    }
  }
}
```

### Claude Code (CLI)
```bash
claude mcp add google-keyword-planner \
  -e GOOGLE_ADS_CUSTOMER_ID=1234567890 \
  -- uv --directory /PATH/TO/keyword-reseach-skills run server.py
```

---

## 3. Install the `keyword-research` Skill Globally (Any Agent)

The skill at [`skills/keyword-research/SKILL.md`](./skills/keyword-research/SKILL.md) follows the open **Agent Skills** standard and works globally across AI coding agents.

### Quick Install (Cross-Agent CLI)
```bash
npx skills add arkclennox/keyword-reseach-skills -g
```

### Manual Global Install
| Agent | Global Skill Path |
| :--- | :--- |
| **Cross-Agent Standard** (Codex, OpenCode, Antigravity, etc.) | `~/.agents/skills/keyword-research/SKILL.md` |
| **Claude Code** | `~/.claude/skills/keyword-research/SKILL.md` |
| **Antigravity** | `~/.gemini/config/skills/keyword-research/SKILL.md` |
| **Cursor** | `~/.cursor/skills/keyword-research/SKILL.md` |

Example manual copy:
```bash
mkdir -p ~/.agents/skills/keyword-research
cp skills/keyword-research/SKILL.md ~/.agents/skills/keyword-research/SKILL.md
```

---

## Example Prompts
- *"Use the keyword-research skill to find 15 fast-ranking low-competition long-tail keywords for home espresso brewing in the US, including a page-1 SERP check."*
- *"Research affiliate keywords for budget wireless earbuds in Indonesia, combining Google Keyword Planner and Autocomplete, then build a 1-Pillar + 4-Supporting content cluster."*
- *"Extract keyword opportunities from competitor URL `https://example.com/guide`, filter for low competition and rising or evergreen trends."*

# How-to Guides

Short, task-shaped guides for the Uderia platform — the runtime implementation of the Uderia
framework. Each guide does one job: what you will have at the end, what you need first, the
steps, how to check it worked, and where to go next. They link to the reference documents
([Install](../INSTALL.md), [User Guide](../USER_GUIDE.md), [documentation index](../../README.md))
instead of repeating them.

**In the platform:** every deployment serves these guides as web pages at `/static/howto/` — open them
from the user menu → **How-to guides**, or from the welcome screen. **@UDERIA**, the built-in help agent,
answers from them and points to the matching page.

## Track 1 — Getting started

| # | Guide | You will have |
|---|---|---|
| 01 | [From zero to a first answer](01-zero-to-first-answer.md) | A running server, a secured admin account, one LLM, and an answer from the bundled Uderia Expert |
| 02 | [Connect an LLM provider](02-connect-an-llm-provider.md) | A second tested LLM, provider credentials understood, two models compared on one question |
| 03 | [Connect a data source](03-connect-a-data-source.md) | A tested connection to the public, read-only demo database — and your own MCP server, remote or local |
| 04 | [Build your first data agent](04-build-your-first-data-agent.md) | @FIT, an Optimize agent you built, answering, charting and following up on `fitness_db`, with every answer checked |
| 05 | [Choose a profile class](05-choose-a-profile-class.md) | A decision between Ideate, Focus, Optimize and Coordinate, with the same question asked of each |
| 34 | [Get help from @UDERIA, the built-in help agent](34-get-help-from-uderia.md) | Good questions, readable sources, @UDERIA beside your other agents and over REST, kept current after an upgrade |

## Track 2 — Building agents

| # | Guide |
|---|---|
| 06 | [Create a knowledge repository and a Focus agent](06-create-a-knowledge-repository-and-a-focus-agent.md) |
| 07 | [Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) |
| 08 | [Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) |
| 09 | [Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) |
| 10 | [Control what the agent sees: tool surface, components, skills](10-control-what-the-agent-sees.md) |
| 11 | [Tune the context window](11-tune-the-context-window.md) |

## Track 3 — Components in practice

| # | Guide |
|---|---|
| 12 | [From a chart to a dashboard tile](12-from-a-chart-to-a-dashboard-tile.md) |
| 13 | [Schedule a recurring report](13-schedule-a-recurring-report.md) |
| 14 | [Build a flow](14-build-a-flow.md) |
| 15 | [Use Agent Memory across sessions](15-use-agent-memory-across-sessions.md) |
| 16 | [Work with files and file stores](16-work-with-files-and-file-stores.md) |

## Track 4 — Trust and governance

| # | Guide |
|---|---|
| 17 | [Read the Trust Circle in ten minutes](17-read-the-trust-circle.md) |
| 18 | [Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) |
| 19 | [Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) |
| 20 | [Work the review queue](20-work-the-review-queue.md) |
| 21 | [Publish a signed data product (OBDA-READ)](21-publish-a-signed-data-product.md) |

## Track 5 — Sharing

| # | Guide |
|---|---|
| 22 | [Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) |
| 23 | [Publish to the marketplace; subscribe or fork](23-publish-to-the-marketplace.md) |

## Track 6 — Integration and automation

| # | Guide |
|---|---|
| 24 | [Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) |
| 25 | [Use the Uderia platform as an MCP server](25-use-the-uderia-platform-as-an-mcp-server.md) |
| 26 | [Automate with n8n, Airflow or Flowise](26-automate-with-n8n-airflow-or-flowise.md) |
| 27 | [Add a tool without forking the MCP server](27-add-a-tool-without-forking-the-mcp-server.md) |
| 28 | [Connect Google, Microsoft 365 or Slack accounts](28-connect-google-microsoft-365-or-slack.md) |

## Track 7 — Operating a deployment

| # | Guide |
|---|---|
| 29 | [Users, tiers and single sign-on](29-users-tiers-and-single-sign-on.md) |
| 30 | [Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) |
| 31 | [Choose vector and graph stores](31-choose-vector-and-graph-stores.md) |
| 32 | [Upgrade a deployment safely](32-upgrade-a-deployment-safely.md) |
| 33 | [Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) |

## Writing a guide

- One goal per guide; the title is the task (*Build…*, *Connect…*, *Schedule…*).
- Fixed sections: **You will have** · **Before you start** · **Steps** · **Check it worked** · **If something goes wrong** · **Next**.
- Use the class names Ideate, Focus, Optimize and Coordinate, never the internal type strings.
- Say *the Uderia platform* for the runtime and *Uderia* or *the framework* for the whole.
- Link only to documents the public core carries; name any other file as a code reference.
- Numbers are stable: a guide keeps its number when others are added.
- After any edit, re-render the web pages: `python scripts/render_howto_guides.py` (needs the docs tooling:
  `pip install markdown pymdown-extensions`). The gate `test/test_howto_pages.py` fails while a page is
  stale, a guide misses a fixed section, the index misses a guide, or a link is dead.

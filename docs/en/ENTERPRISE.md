# Memory Engine Enterprise

> Production-grade persistent memory for enterprise AI agents.
> Self-hosted and local-first: the MCP server stores memories in local SQLite/FAISS files and does not call external LLM APIs. The first-time embedding model download contacts Hugging Face unless the model is pre-provisioned or `EMBEDDING_LOCAL_ONLY=1` is set. See [PRIVACY.md](../../PRIVACY.md).

**Transport (open-source 2.3.0):** the MCP server supports **Streamable HTTP** by default (`http://127.0.0.1:8765/mcp`, optional Bearer auth via `MCP_AUTH_TOKEN`) and **stdio** explicitly (`memory-engine --transport stdio` or `MCP_TRANSPORT=stdio`).

> **Scope note:** the current open-source version (v2.3.0, MIT) implements the lightweight **FAISS + SQLite** deployment with **24 MCP tools**. Items marked **Roadmap** below are planned and not included in the current codebase. Other ✅ entries in the Enterprise column describe commercial services or planned enterprise offerings, not features shipped in the open-source v2.3.0 codebase; contact us for availability timelines.

---

## Open Source vs Enterprise

| Feature | Open Source (MIT) | Enterprise |
|---------|:-----------------:|:----------:|
| **Memory Tree (L1)** — Vector search + summaries | ✅ | ✅ |
| **Preferences (L2)** — Learned rules | ✅ | ✅ |
| **Error Memory (L3)** — Auto-learn from mistakes | ✅ | ✅ |
| **Knowledge Graph (L4)** — Entity relationships | ✅ | ✅ |
| **24 MCP Tools** | ✅ | ✅ |
| **FAISS + SQLite (lightweight)** | ✅ | ✅ |
| **Docker + systemd** | ✅ | ✅ |
| **CI/CD** | ✅ | ✅ |
| **30-point audit** | ✅ | ✅ |
| **Availability** | Community support | **SLA-backed 99.9%** |
| **Milvus + PostgreSQL + Redis (heavy)** | ❌ | 🗺️ Roadmap |
| **Multi-node cluster** | ❌ | 🗺️ Roadmap |
| **Horizontal scaling (10M+ vectors)** | ❌ | 🗺️ Roadmap |
| **LDAP / SSO integration** | ❌ | 🗺️ Roadmap |
| **Audit log export (Elasticsearch)** | ❌ | 🗺️ Roadmap |
| **Grafana + Prometheus monitoring** | ❌ | 🗺️ Roadmap |
| **Data encryption at rest** | ❌ | 🗺️ Roadmap |
| **WeChat Work / DingTalk integration** | ❌ | ✅ |
| **Private deployment training** | ❌ | ✅ |
| **Phone / WeChat technical support** | ❌ | ✅ |
| **Custom data source integration** | ❌ | ✅ |
| **On-site deployment assistance** | ❌ | ✅ |

## Why Enterprise?

### 1. Your Data Stays Local

Unlike cloud-only solutions (Mem0, Letta), Memory Engine runs entirely on your own infrastructure. The MCP server stores memory data in local SQLite/FAISS files and does not make third-party LLM or API calls. The only server-initiated network access is the first-time embedding model download from Hugging Face (disable with `EMBEDDING_LOCAL_ONLY=1` and pre-download the model for air-gapped deployments). Optional repository scripts that call the configured LLM provider (DeepSeek by default) or Feishu/Lark run only when you invoke them manually; see [PRIVACY.md](../../PRIVACY.md) for details.

### 2. Scale to Millions of Vectors (Roadmap)

The open-source version runs on a single node with FAISS + SQLite; capacity depends on hardware, embedding dimension, and data volume (no formal benchmark is published). The planned enterprise heavy deployment adds Milvus + PostgreSQL + Redis for a cluster with horizontal scaling — this is a roadmap item, not part of current v2.3.0.

### 3. Production Monitoring (Enterprise roadmap)

Grafana dashboards for real-time monitoring. Prometheus metrics. Elasticsearch audit log export. You see every query, every error, every recall.

### 4. Enterprise Integrations (Enterprise offering)

- **LDAP / SSO** — Single sign-on with your existing identity provider
- **WeChat Work / DingTalk** — Chinese enterprise messaging integration
- **Custom data sources** — We'll build connectors for your internal systems

### 5. SLA-Backed Support (Enterprise offering)

99.9% uptime SLA. Phone and WeChat support during business hours. 4-hour response time for critical issues.

---

## Pricing

### Annual Subscription (Yearly)

| Tier | Price | Data Volume | Nodes | Support |
|------|-------|-------------|-------|---------|
| **Starter** | **5,000 RMB / year** (~$700) | ≤100K vectors | 1 | Email + Remote |
| **Professional** | **15,000 RMB / year** (~$2,100) | ≤1M vectors | 3 | WeChat + Phone |
| **Enterprise** | **50,000 RMB / year** (~$7,000) | Unlimited | Unlimited | Dedicated group + SLA |

### One-Time Services

| Service | Price | Description |
|---------|-------|-------------|
| Standard Deployment | **20,000 RMB** (~$2,800) | Environment setup, data migration, training (3 days) |
| Custom Data Source | **10,000 - 30,000 RMB** each | Complexity-dependent |
| System Integration | **5,000 - 20,000 RMB** each | Per integration point |
| Annual Maintenance | **15% of deployment fee/year** | Minor upgrades + bug fixes |

### Launch Promotion

| Offer | Terms |
|-------|-------|
| **First 5 enterprise customers** | **50% off first year** |

---

## Minimum Requirements

### Lightweight (FAISS + SQLite)

| Spec | Requirement |
|------|-------------|
| vCPU | 2 cores |
| RAM | 2 GB |
| Disk | 10 GB SSD |
| OS | Linux (Ubuntu 22.04+, Debian 12+) |
| Python | 3.10+ |

### Heavy (Milvus + PostgreSQL + Redis) — Roadmap

> Not included in the current v2.3.0 codebase; planned enterprise deployment.

| Component | Spec |
|-----------|------|
| Application node | 4 vCPU, 8 GB RAM |
| Milvus cluster | 8 vCPU, 16 GB RAM (3 nodes recommended) |
| PostgreSQL | 4 vCPU, 8 GB RAM |
| Redis | 2 vCPU, 4 GB RAM |
| Disk | 100 GB+ SSD |

---

## Deployment Options

| Method | Complexity | Time | Best For |
|--------|-----------|------|----------|
| Docker Compose | Low | 10 min | Single-node evaluation |
| Kubernetes | Medium | 1 hour | Production cluster |
| On-site assisted | High | 3 days | Enterprise with compliance |

---

## Get Started

**Ready to try?** The open-source version is fully functional — no features removed, no trial period.

- [Download from GitHub](https://github.com/qq1009128320-dotcom/memory-engine)
- [Quick Start Guide](QUICKSTART.md)
- [Architecture Overview](ARCHITECTURE.md)
- [Privacy Policy](../../PRIVACY.md) · [Security Policy](../../SECURITY.md)

**Need enterprise?** Contact us:
- Email: [1009128320@qq.com](mailto:1009128320@qq.com)
- Or open a [GitHub issue](https://github.com/qq1009128320-dotcom/memory-engine/issues/new) tagged `enterprise`

---

*All prices in RMB. International pricing available on request.*
*Enterprise roadmap features are planned — contact us for availability timelines. Roadmap items are not included in the current open-source v2.3.0 codebase.*

# Librarian MCP

```bash
pip install librarian-mcp
```

**Una alternativa real y medida a las «ventanas de contexto más grandes».** Memoria canónica preseleccionada + comprobación de procedencia de prosa/código + métricas de benchmark, entregado como un servidor [Model Context Protocol](https://modelcontextprotocol.io) que funciona en Claude Code, Cursor, VSCode (mediante Continue) y cualquier cliente compatible con MCP.

## Qué hace

Cinco herramientas, todas expuestas mediante MCP:

| Herramienta | Qué hace | Añadida |
|---|---|---|
| **`librarian_context`** | Paquete de memoria canónica sensible a la intención. Carga contenido de precarga curado y delimitado según la intención de tu consulta (difusión, arquitectura, benchmark, voz del fundador, etc.). Elimina el modo de fallo «lo olvida en el prompt n.º 21». | v0.1.0 (stub), **v0.2.0** (sensible a la intención) |
| **`prose_provenance`** | Detección determinista de deriva entre dos versiones de un documento. Detecta anclas de voz eliminadas en silencio, números canónicos obsoletos, cambios de sección y desplazamientos de registro. | v0.1.0 |
| **`record_measurement`** | Registra una medición de benchmark (proveedor, modelo, condición, precisión, coste, latencia) en un JSONL local. | **v0.2.0** |
| **`metrics_summary`** | Agregación por proveedor y por modelo de las mediciones registradas. Muestra la mejora de precisión, el ahorro de costes y la tasa de aciertos de caché. | **v0.2.0** |
| **`opt_in_share`** | Activa o desactiva el indicador de compartición anónima de métricas. Desactivado por defecto. El endpoint POST del panel de los comunes llegará en una versión futura. | **v0.2.0** |

## Por qué lo construimos

Resultado medido de forma independiente (Eyewitness Benchmark R10, abril de 2026, ocho modelos de cuatro proveedores, 1.200 llamadas calificadas, kappa entre evaluadores de 0,883/0,850):

- **Sin el Librarian (COLD):** media del 8,7 % de aciertos
- **Con el Librarian (HOT):** media del 94,8 % de aciertos — **una mejora de 86,1 puntos porcentuales**
- **Haiku 4.5 (el más barato) empata con Opus 4.7 (el más caro)** con una diferencia de coste de 19 veces
- **4,3 veces más respuestas correctas por dólar de cómputo**

Aplicada dentro de la ruta de inferencia de Microsoft Copilot, la misma arquitectura recupera un desperdicio estimado de **750 millones de dólares al año**. Dentro de las herramientas para desarrolladores de Anthropic, **~130 millones de dólares al año**. La metodología completa está en el R9 Empirical Test Companion Paper.

## `librarian_context` — API de intención

```python
librarian_context(intent="outreach", max_tokens=16000)
```

| Intención | Qué carga | Tokens aprox. |
|---|---|---|
| `""` (por defecto) | Solo la precarga base R9-v2 | ~4.500 |
| `"canonical"` | Base + valores canónicos + leyes canónicas | ~15.000 |
| `"outreach"` | Base + canónico + Opening Gambit + cola de cartas + Cephas + Glass Door + Witness | ~30.000 |
| `"architecture"` | Base + canónico + Pledge + división de PI + Medallion + Pedestal Stake | ~20.000 |
| `"founder_voice"` | Base + Rhetorical Keystones + Pine Books + Anachronism + Cloyd + Three-clock | ~10.000 |
| `"benchmark"` | Base + resultados R10 + resumen R9 + banco de 75 preguntas + rúbrica + divulgación de postura | ~10.000 |
| `"operational"` | Unión de `outreach` + `canonical` | ~30.000 |

**Entradas de lista** para consultas de unión: `intent='["benchmark", "founder_voice"]'`

Devuelve:

```json
{
  "packet": "...markdown...",
  "sections_included": ["r9v2_base.md", "canonical/canonical_values.yaml", ...],
  "token_count": 14832,
  "source_version": "a1b2c3d4e5f6",
  "truncation_note": null
}
```

## `metrics_summary` — Esquema

```json
{
  "total_calls": 1200,
  "per_vendor": {
    "anthropic": {
      "calls": 600,
      "hot_accuracy": 95.3,
      "cold_baseline_est": 8.2,
      "dollars_saved_est": 42.17,
      "cache_hit_rate": 50.0
    }
  },
  "per_model": {
    "claude-haiku-4-5-20251001": { "...": "..." }
  },
  "cumulative_hot_accuracy": 94.8,
  "cumulative_cold_baseline_est": 8.7,
  "cumulative_dollars_saved_est": 127.50,
  "opt_in_share": false,
  "since": "all_time"
}
```

## Precios

| Nivel | Para quién | Precio |
|---|---|---|
| **Pledged Commons** | Cualquier organización sin fines de lucro, cooperativa, institución académica u organización de servicio público con EIN verificado por el IRS (o equivalente internacional) | **0 $ para siempre.** Conjunto completo de funciones. Bajo el Cooperative Defensive Patent Pledge. |
| **Individual** | Un solo desarrollador | 0 $ (edición comunitaria, este repositorio) para uso local; 15 $/mes para contexto multirrepositorio alojado + compartición en equipo |
| **Equipo** | 2–50 puestos | 10 $/puesto/mes (mín. 50 $) |
| **Empresa** | Más de 50 puestos, esquemas canónicos personalizados, registros de auditoría, SAML, soporte | Contactar. Normalmente 50–100 $/puesto/mes. |

**Los niveles comerciales pagan por los comunes.** Sin financiación de subvenciones, sin capital riesgo, sin margen extractivo. Coste + 20 % sobre el gasto operativo. Eso es todo.

## Por qué MCP (y no una extensión de Cursor)

Porque no deberías tener que elegir entre tus asistentes de IA. Los servidores MCP funcionan en Claude Code, Cursor (v0.45+), Continue (VSCode / JetBrains), Zed y todos los clientes compatibles con MCP de la hoja de ruta. Un servidor, todas tus herramientas.

## Instalación

### Inicio rápido (local, Python 3.10+)

```bash
git clone https://github.com/liana-banyan/librarian-mcp.git
cd librarian-mcp
pip install -e .
librarian-mcp  # se inicia en stdio para clientes MCP
```

### Con dependencias opcionales

```bash
pip install -e ".[all]"   # tiktoken (recuento preciso de tokens) + anthropic + pyyaml
pip install -e ".[dev]"   # + pytest, ruff, mypy para desarrollo
```

### Claude Code

```bash
claude mcp add librarian python -m librarian_mcp
```

### Cursor

Añade a `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "librarian": {
      "command": "python",
      "args": ["-m", "librarian_mcp"]
    }
  }
}
```

### Continue (VSCode / JetBrains)

Consulta `docs/continue-integration.md`.

## Desarrollo

```bash
pip install -e ".[dev,all]"
ruff check src/ tests/          # lint
mypy --strict src/librarian_mcp/  # comprobación de tipos
pytest -v                        # pruebas (34 pruebas)
```

## Estado

**21 de abril de 2026 — v0.2.0.** `librarian_context` sensible a la intención en funcionamiento con la precarga incluida (validada en R10). Registro de métricas de benchmark en funcionamiento. Herramienta de procedencia de prosa actualizada a v0.2.0. Nombre `librarian-mcp` reservado en PyPI. CI/CD preparado.

## Licencia

AGPL-3.0. La licencia comercial para los niveles de pago es un acuerdo separado; el nivel Pledged Commons está cubierto por AGPL + el [Cooperative Defensive Patent Pledge](https://liana-banyan.com).

## Contacto

- General: <hello@liana-banyan.com>
- Empresa: <enterprise@liana-banyan.com>
- Prensa / política de IA / preguntas sobre alternativas a centros de datos: <press@liana-banyan.com>
- Fundador: Jonathan Jones, fundador y director general, Liana Banyan Corporation (Wyoming C-Corp)

---

*«Vosotros construís las funciones; nosotros estamos construyendo el tablero».*

**Comprometido con los comunes. Por el Keep.**

"""Plain-language audit and drift reports in English, Portuguese, and Spanish."""
from __future__ import annotations

import datetime as dt

from .stats import RouteDiff, RouteResult

_REPORT_COPY = {
    "en": {
        "title": "Detector audit report",
        "meta": "Date: {today} · Human-written passages: {n} · Flag threshold: score >= {threshold:g}",
        "lead": (
            "Every passage in this audit was written by a person. Any passage the detector flags is a "
            "**false positive**: an accusation against a human writer."
        ),
        "header": "| Route | Passages | Flagged | False-positive rate | 95% interval | Mean score |",
        "meaning_h": "## What this means",
        "worst": (
            "- The highest false-positive rate was on route **{route}**: {fpr:.0%} of human "
            "passages flagged (at least {lo:.0%} with 95% confidence)."
        ),
        "none_flagged": (
            "- No human passage was flagged in this sample. With a small sample, that does not prove "
            "the rate is zero; see the upper end of the interval."
        ),
        "route_note": (
            "- `ORIG` is the writing as submitted. `MT:<lang>` is the same writing after a round trip through "
            "machine translation, as happens when a writer drafts in another language."
        ),
        "rerun_note": "- Re-run this audit after any vendor update: models behind an API can change without notice.",
        "policy_h": "## Suggested policy",
        "policy": [
            "1. Never sanction anyone on a detector score alone.",
            "2. Before adopting a detector, audit it on your own writers and publish the false-positive rate.",
            "3. Give every flagged writer a route to contest the flag before any consequence.",
            "4. Re-audit at least once per term, and after any change in the vendor's model.",
        ],
    },
    "pt": {
        "title": "Relatório de auditoria de detector",
        "meta": "Data: {today} · Trechos escritos por humanos: {n} · Limiar de alerta: pontuação >= {threshold:g}",
        "lead": (
            "Todos os trechos desta auditoria foram escritos por pessoas. Qualquer trecho sinalizado pelo detector "
            "é um **falso positivo**: uma acusação contra um autor humano."
        ),
        "header": "| Rota | Trechos | Sinalizados | Taxa de falso positivo | Intervalo 95% | Pontuação média |",
        "meaning_h": "## O que isso significa",
        "worst": (
            "- A maior taxa de falso positivo ocorreu na rota **{route}**: {fpr:.0%} dos trechos humanos "
            "foram sinalizados (pelo menos {lo:.0%} com 95% de confiança)."
        ),
        "none_flagged": (
            "- Nenhum trecho humano foi sinalizado nesta amostra. Em amostras pequenas, isso não prova que a "
            "taxa seja zero; observe o limite superior do intervalo."
        ),
        "route_note": (
            "- `ORIG` é o texto conforme enviado. `MT:<idioma>` é o mesmo texto após tradução de ida e volta, "
            "como ocorre quando o autor redige em outro idioma."
        ),
        "rerun_note": (
            "- Repita esta auditoria após qualquer atualização do fornecedor: modelos atrás de uma API podem "
            "mudar sem aviso."
        ),
        "policy_h": "## Política sugerida",
        "policy": [
            "1. Nunca puna ninguém apenas com base na pontuação de um detector.",
            "2. Antes de adotar um detector, audite-o nos textos da sua instituição e publique a taxa de falso positivo.",
            "3. Garanta a todo autor sinalizado o direito de contestação antes de qualquer consequência.",
            "4. Reaudite ao menos uma vez por semestre e sempre que houver mudança no modelo do fornecedor.",
        ],
    },
    "es": {
        "title": "Informe de auditoría de detector",
        "meta": "Fecha: {today} · Fragmentos escritos por humanos: {n} · Umbral de alerta: puntuación >= {threshold:g}",
        "lead": (
            "Todos los fragmentos de esta auditoría fueron escritos por personas. Cualquier fragmento marcado por "
            "el detector es un **falso positivo**: una acusación contra un autor humano."
        ),
        "header": "| Ruta | Fragmentos | Marcados | Tasa de falsos positivos | Intervalo 95% | Puntuación media |",
        "meaning_h": "## Qué significa esto",
        "worst": (
            "- La tasa más alta de falsos positivos ocurrió en la ruta **{route}**: {fpr:.0%} de los fragmentos "
            "humanos fueron marcados (al menos {lo:.0%} con 95% de confianza)."
        ),
        "none_flagged": (
            "- Ningún fragmento humano fue marcado en esta muestra. En muestras pequeñas, esto no demuestra que "
            "la tasa sea cero; revise el extremo superior del intervalo."
        ),
        "route_note": (
            "- `ORIG` es el texto tal como se entregó. `MT:<idioma>` es el mismo texto tras una traducción de ida "
            "y vuelta, como ocurre cuando el autor redacta en otro idioma."
        ),
        "rerun_note": (
            "- Repita esta auditoría tras cualquier actualización del proveedor: los modelos detrás de una API "
            "pueden cambiar sin aviso."
        ),
        "policy_h": "## Política sugerida",
        "policy": [
            "1. Nunca sancione a nadie basándose solo en la puntuación de un detector.",
            "2. Antes de adoptar un detector, audítelo con textos propios y publique la tasa de falsos positivos.",
            "3. Ofrezca a toda persona marcada una vía para impugnar el resultado antes de cualquier sanción.",
            "4. Reaudite al menos una vez por periodo y tras cualquier cambio en el modelo del proveedor.",
        ],
    },
}

_DIFF_COPY = {
    "en": {
        "title": "Detector drift report",
        "meta": "Date: {today} · Baseline: `{baseline}` · Current: `{current}` · Threshold: score >= {threshold:g}",
        "lead": "Comparison on matched `(passage_id, route)` pairs to detect silent model drift between runs.",
        "header": "| Route | Matched | Baseline FPR | Current FPR | FPR delta | Newly flagged | Cleared | Mean delta | McNemar p |",
        "empty": "No matched `(passage_id, route)` pairs found between baseline and current runs.",
        "summary_h": "## Drift summary",
        "sig": "- Statistically significant drift detected (McNemar p < 0.05) on: **{routes}**.",
        "nosig": "- No statistically significant change in false-positive rate (McNemar p >= 0.05 on all routes).",
    },
    "pt": {
        "title": "Relatório de variação de modelo (drift)",
        "meta": "Data: {today} · Base: `{baseline}` · Atual: `{current}` · Limiar: pontuação >= {threshold:g}",
        "lead": "Comparação nos mesmos pares `(passage_id, route)` para detectar mudanças silenciosas entre execuções.",
        "header": "| Rota | Pareados | TFP base | TFP atual | Delta TFP | Novos alertas | Limpos | Delta médio | McNemar p |",
        "empty": "Nenhum par `(passage_id, route)` em comum encontrado entre a execução base e a atual.",
        "summary_h": "## Resumo da variação",
        "sig": "- Variação estatisticamente significativa detectada (McNemar p < 0,05) em: **{routes}**.",
        "nosig": "- Nenhuma mudança estatisticamente significativa na taxa de falso positivo (McNemar p >= 0,05 em todas as rotas).",
    },
    "es": {
        "title": "Informe de variación del modelo (drift)",
        "meta": "Fecha: {today} · Base: `{baseline}` · Actual: `{current}` · Umbral: puntuación >= {threshold:g}",
        "lead": "Comparación en pares `(passage_id, route)` emparejados para detectar cambios silenciosos entre corridas.",
        "header": "| Ruta | Emparejados | TFP base | TFP actual | Delta TFP | Nuevas alertas | Limpios | Delta medio | McNemar p |",
        "empty": "No se encontraron pares `(passage_id, route)` en común entre la corrida base y la actual.",
        "summary_h": "## Resumen de variación",
        "sig": "- Se detectó variación estadísticamente significativa (McNemar p < 0.05) en: **{routes}**.",
        "nosig": "- No se detectó un cambio estadísticamente significativo en la tasa de falsos positivos (McNemar p >= 0.05 en todas las rutas).",
    },
}


def render(
    results: list[RouteResult],
    detector: str,
    threshold: float,
    n_passages: int,
    lang: str = "en",
) -> str:
    if lang not in _REPORT_COPY:
        raise ValueError(f"Unsupported report language '{lang}'. Available: {sorted(_REPORT_COPY)}")
    c = _REPORT_COPY[lang]
    today = dt.date.today().isoformat()
    lines = [
        f"# {c['title']} — {detector}",
        "",
        c["meta"].format(today=today, n=n_passages, threshold=threshold),
        "",
        c["lead"],
        "",
        c["header"],
        "|---|---|---|---|---|---|",
    ]
    for r in sorted(results, key=lambda x: (x.route != "ORIG", x.route)):
        lo, hi = r.ci
        lines.append(f"| {r.route} | {r.n} | {r.flagged} | {r.fpr:.1%} | {lo:.1%}–{hi:.1%} | {r.mean_score:.2f} |")
    worst = max(results, key=lambda x: x.fpr) if results else None
    lines += ["", c["meaning_h"], ""]
    if worst and worst.flagged:
        lo, _ = worst.ci
        lines.append(c["worst"].format(route=worst.route, fpr=worst.fpr, lo=lo))
    else:
        lines.append(c["none_flagged"])
    lines += [
        c["route_note"],
        c["rerun_note"],
        "",
        c["policy_h"],
        "",
        *c["policy"],
    ]
    return "\n".join(lines) + "\n"


def render_diff(
    diffs: list[RouteDiff],
    baseline_label: str,
    current_label: str,
    threshold: float,
    lang: str = "en",
) -> str:
    if lang not in _DIFF_COPY:
        raise ValueError(f"Unsupported report language '{lang}'. Available: {sorted(_DIFF_COPY)}")
    c = _DIFF_COPY[lang]
    today = dt.date.today().isoformat()
    lines = [
        f"# {c['title']}",
        "",
        c["meta"].format(today=today, baseline=baseline_label, current=current_label, threshold=threshold),
        "",
        c["lead"],
        "",
    ]
    if not diffs:
        lines.append(c["empty"])
        return "\n".join(lines) + "\n"

    lines += [
        c["header"],
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for d in sorted(diffs, key=lambda x: (x.route != "ORIG", x.route)):
        lines.append(
            f"| {d.route} | {d.n_matched} | {d.baseline_fpr:.1%} | {d.current_fpr:.1%} | "
            f"{d.fpr_delta:+.1%} | {d.newly_flagged} | {d.newly_cleared} | "
            f"{d.mean_delta:+.3f} | {d.p_value:.4f} |"
        )
    sig_routes = [d.route for d in diffs if d.p_value < 0.05]
    lines += ["", c["summary_h"], ""]
    if sig_routes:
        lines.append(c["sig"].format(routes=", ".join(sig_routes)))
    else:
        lines.append(c["nosig"])
    return "\n".join(lines) + "\n"

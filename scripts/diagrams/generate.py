#!/usr/bin/env python3
"""Generate Hermod architecture diagrams as editable SVG in EN/ZH/FR."""
import argparse
import html
import math
from pathlib import Path

FONT = "Arial, 'Helvetica Neue', 'PingFang SC', 'Noto Sans CJK SC', 'Microsoft YaHei', sans-serif"
INK = '#1F2937'
MUTED = '#5B6470'
LINE = '#4B5563'

PALETTE = {
    'stage': ('#E8F1FB', '#2F6DB5', '#163A63', '#3F5D7D'),
    'gate': ('#FFF3E2', '#C77700', '#6B3B00', '#7A5420'),
    'executor': ('#FDECE3', '#C2410C', '#7C2D12', '#8A5A44'),
    'knowledge': ('#F3E8FA', '#7E22CE', '#4C1D95', '#6B5A7A'),
    'storage': ('#E7F5EC', '#2E7D32', '#1B5E20', '#4A6B50'),
    'ui': ('#E0F2F1', '#00695C', '#004D40', '#3D625E'),
    'neutral': ('#F5F6F7', '#6B7280', '#374151', '#5B6470'),
    'pass': ('#E8F5E9', '#2E7D32', '#1B5E20', '#4A6B50'),
    'fail': ('#FDECEC', '#C62828', '#7F1D1D', '#8A4A4A'),
    'warn': ('#FFF8E1', '#B26A00', '#6D4200', '#7A5A2A'),
    'blue': ('#E3F2FD', '#1565C0', '#0D3C68', '#3F5D7D'),
    'purple': ('#F3E5F5', '#6A1B9A', '#3F0F5C', '#6B5A7A'),
    'teal': ('#E0F2F1', '#00796B', '#004D40', '#3D625E'),
}


def esc(value):
    return html.escape(str(value), quote=True)


def tw(text, size=12):
    width = 0.0
    for char in text:
        width += 11.4 if ord(char) > 0x2E80 else 6.35
    return width * size / 12.0


class Svg:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.parts = []

    def rect(self, x, y, w, h, fill, stroke='none', rx=8, sw=1.4, dash=None, opacity=1):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr} opacity="{opacity}"/>'
        )

    def text(self, x, y, value, size=12, weight='normal', anchor='middle', fill=INK,
             style='normal', spacing=None, rotate=None):
        spacing_attr = f' letter-spacing="{spacing}"' if spacing is not None else ''
        rotate_attr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ''
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{FONT}" '
            f'font-size="{size}" font-weight="{weight}" font-style="{style}" '
            f'fill="{fill}"{spacing_attr}{rotate_attr}>{esc(value)}</text>'
        )

    def render_lines(self, cx, y_start, lines, fill=INK, default_size=12, leading_extra=3):
        """lines: list of (text, size, weight, fill). Returns final baseline."""
        baseline = y_start
        for index, (text, size, weight, color) in enumerate(lines):
            if index > 0:
                baseline += size + leading_extra
            self.text(cx, baseline, text, size=size, weight=weight, fill=color or fill)
        return baseline

    def box(self, x, y, w, h, title, sub=None, kind='neutral', title_size=12.5,
            sub_size=10.2, dash=None, rx=9):
        fill, stroke, ink, sub_ink = PALETTE[kind]
        self.rect(x, y, w, h, fill, stroke, rx=rx, sw=1.5, dash=dash)
        title_lines = title.split('\n') if title else []
        sub_lines = sub.split('\n') if sub else []
        blocks = []
        for line in title_lines:
            blocks.append((line, title_size, '600', ink))
        for line in sub_lines:
            blocks.append((line, sub_size, 'normal', sub_ink))
        total = 0
        for index, (_, size, _, _) in enumerate(blocks):
            total += size + (2 if index else 0)
        baseline = y + (h - total) / 2 + title_size * 0.82
        for index, (line, size, weight, color) in enumerate(blocks):
            if index:
                baseline += size + 2
            self.text(x + w / 2, baseline, line, size=size, weight=weight, fill=color)

    def chip(self, x, y, w, h, label, kind='neutral', size=10.2):
        fill, stroke, ink, _ = PALETTE[kind]
        self.rect(x, y, w, h, fill, stroke, rx=6, sw=1.2)
        self.text(x + w / 2, y + h / 2 + size * 0.35, label, size=size, weight='600', fill=ink)

    def band(self, x, y, w, h, label, label_y=None):
        self.rect(x, y, w, h, '#FCFBF7', '#D8D4C8', rx=12, sw=1.2, dash='6,4')
        self.text(x + 18, label_y if label_y is not None else y + 22, label, size=10.5, weight='700', anchor='start',
                  fill='#7A7164', spacing=1.0)

    def arrow(self, x1, y1, x2, y2, color=LINE, dash=None, width=1.6, marker='arrow'):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}"{dash_attr} marker-end="url(#{marker}-{self.marker_key(color)})"/>'
        )

    def path(self, points, color=LINE, dash=None, width=1.6, marker='arrow', fill='none'):
        d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in points)
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        end = f' marker-end="url(#{marker}-{self.marker_key(color)})"' if marker else ''
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}"{dash_attr}{end}/>'
        )

    @staticmethod
    def marker_key(color):
        return {
            '#4B5563': 'gray', '#2F6DB5': 'blue', '#2E7D32': 'green',
            '#7E22CE': 'purple', '#C2410C': 'orange', '#C62828': 'red',
            '#C77700': 'amber', '#00695C': 'teal', '#6B7280': 'neutral',
        }.get(color, 'gray')

    def edge_label(self, x, y, label, color=MUTED, size=9.8, anchor='middle', rotate=None):
        width = tw(label, size) + 9
        if rotate is None:
            self.rect(x - width / 2 if anchor == 'middle' else x - 4, y - size - 2, width, size + 6,
                      '#FFFFFF', 'none', rx=3, sw=0, opacity=0.92)
        self.text(x, y, label, size=size, fill=color, anchor=anchor, rotate=rotate)

    def legend(self, x, y, items):
        cursor = x
        for kind, label in items:
            fill, stroke, ink, _ = PALETTE[kind]
            self.rect(cursor, y - 9, 16, 12, fill, stroke, rx=3, sw=1.2)
            self.text(cursor + 22, y + 1, label, size=9.8, anchor='start', fill=MUTED)
            cursor += 22 + tw(label, 9.8) + 26

    def save(self, path):
        markers = []
        colors = {
            'gray': '#4B5563', 'blue': '#2F6DB5', 'green': '#2E7D32',
            'purple': '#7E22CE', 'orange': '#C2410C', 'red': '#C62828',
            'amber': '#C77700', 'teal': '#00695C', 'neutral': '#6B7280',
        }
        for key, color in colors.items():
            markers.append(
                f'<marker id="arrow-{key}" markerWidth="10" markerHeight="8" refX="9" refY="4" '
                f'orient="auto"><polygon points="0 0, 10 4, 0 8" fill="{color}"/></marker>'
            )
        body = '\n  '.join(self.parts)
        document = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" role="img">\n'
            '  <defs>\n    ' + '\n    '.join(markers) + '\n  </defs>\n'
            f'  <rect width="{self.width}" height="{self.height}" fill="#FFFFFF"/>\n  '
            + body + '\n</svg>\n'
        )
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(document)


# ---------------------------------------------------------------------------
# Shared label helpers
# ---------------------------------------------------------------------------
T = {}

T['global'] = {
    'en': {
        'title': 'Hermod: a verifiable mechatronics design loop',
        'subtitle': 'Six deterministic gates turn a proposal into tested electronics, mechanics and firmware — with local, auditable evidence.',
        'canvas_band': 'CANVAS & DECISIONS', 'canvas': 'Engineering canvas', 'canvas_sub': 'graph workspace · evidence↔geometry linking',
        'ccs': 'CCS decision nodes', 'ccs_sub': 'options · recommendation · free text',
        'hot': 'Risk hotspots', 'hot_sub': 'Critical · Warning · Info',
        'tree': 'Design tree & contract', 'tree_sub': 'product → domain → card → artifact',
        'decisions': 'decisions shape the design',
        'loop_band': 'SIX-STAGE DESIGN LOOP',
        'st1': 'Proposal', 'st1s': 'requirement · use case\nconstraints',
        'st2': 'Sourcing', 'st2s': 'candidates · hard constraints\nBOM · quotes',
        'st3': 'Electrical', 'st3s': 'schematic · PCB\nERC / DRC',
        'st4': 'Mechanical', 'st4s': 'STEP · BRep\ninterference · FEA',
        'st5': 'Cross-domain', 'st5s': 'ports · voltage\nprotocol · power budget',
        'st6': 'Debug reflux', 'st6s': 'symptom · evidence\nbuild · upgrades',
        'ev1': 'contract', 'ev2': 'BOM + quotes', 'ev3': 'ERC/DRC + netlist',
        'ev4': 'geometry + FEA', 'ev5': 'interface report', 'ev6': 'firmware + traces',
        'gate': 'HEIMDALL GATE · PASS only with structured evidence',
        'orch_band': 'ORCHESTRATION & GATES',
        'advance': 'advance_stage()', 'advance_sub': 'contract checks · evidence calls\nrevision CAS · Draft on change',
        'pass': 'PASS', 'pass_sub': 'advance stage\nevidence persisted',
        'fail': 'FAIL', 'fail_sub': 'block · Critical hotspot\nreport errors',
        'clarify': 'CLARIFY', 'clarify_sub': 'decision node · 2–4 options\nrecommendation · free text',
        'exec_band': 'EXECUTORS · PYTHON HEAVY COMPUTE',
        'thor': 'Thor · electrical', 'thor_sub': 'KiCad CLI · ERC/DRC · BOM · netlist\nSTEP · manufacturing · DFM · DC',
        'magni': 'Magni · mechanical', 'magni_sub': 'CadQuery/OCP · BRep · AABB\nmesh · FEA · thermal · drawings',
        'brokkr': 'Brokkr · firmware', 'brokkr_sub': 'PlatformIO probe · pio run\nartifacts · error lines',
        'check_req': 'check request', 'evidence': 'JSON evidence',
        'know_band': 'KNOWLEDGE FLYWHEEL · LOCAL ONLY',
        'kvasir': 'Kvasir · reflux', 'kvasir_sub': 'events → symptom → root cause\n→ countermeasure (B tier)',
        'mimir': 'Mimir · knowledge', 'mimir_sub': 'S/A recommendations · B→P thresholds\nhuman review · adoption metrics',
        'store': 'Local store', 'store_sub': '$DSH_HOME · canvas JSON/SQLite\ntraces JSONL · metrics',
        'traces': 'B-tier traces', 'exec_result': 'executor-result',
        'recs': 'S/A recommendations', 'events': 'canvas events',
        'legend': [('stage', 'Stage'), ('gate', 'Gate'), ('executor', 'Executor'), ('knowledge', 'Knowledge'), ('storage', 'Storage'), ('ui', 'UI')],
        'footer': 'No network by default · deterministic outputs · missing tools return structured errors, never fabricated evidence',
    },
    'zh': {
        'title': 'Hermod：可验证的机械电子设计闭环',
        'subtitle': '六个确定性门禁把提案推进为经过验证的电子、机械与固件设计，并留下本地可审计的证据。',
        'canvas_band': '画布与决策', 'canvas': '工程画布', 'canvas_sub': '图工作区 · 证据↔几何联动',
        'ccs': 'CCS 决策节点', 'ccs_sub': '选项 · 推荐 · 自由输入',
        'hot': '风险热点', 'hot_sub': 'Critical · Warning · Info',
        'tree': '设计树与契约', 'tree_sub': '产品 → 域 → 功能卡 → 产物',
        'decisions': '决策持续塑造设计',
        'loop_band': '六阶段设计闭环',
        'st1': '提案', 'st1s': '需求 · 用途\n约束',
        'st2': '选型', 'st2s': '候选 · 硬约束\nBOM · 报价',
        'st3': '电子设计', 'st3s': '原理图 · PCB\nERC / DRC',
        'st4': '机械设计', 'st4s': 'STEP · BRep\n干涉 · FEA',
        'st5': '跨域校验', 'st5s': '端口 · 电压\n协议 · 功率预算',
        'st6': '调试回流', 'st6s': '症状 · 证据\n构建 · 升级',
        'ev1': '契约', 'ev2': 'BOM + 报价', 'ev3': 'ERC/DRC + 网表',
        'ev4': '几何 + FEA', 'ev5': '接口报告', 'ev6': '固件 + 留痕',
        'gate': 'HEIMDALL 门禁 · 只有结构化证据才能 PASS',
        'orch_band': '编排与门禁',
        'advance': 'advance_stage()', 'advance_sub': '契约检查 · 证据调用\nrevision CAS · 修改打回 Draft',
        'pass': 'PASS', 'pass_sub': '推进阶段\n持久化证据',
        'fail': 'FAIL', 'fail_sub': '阻断 · Critical 热点\n返回错误',
        'clarify': 'CLARIFY', 'clarify_sub': '决策节点 · 2–4 个选项\n推荐 · 自由输入',
        'exec_band': '执行器 · Python 重计算',
        'thor': 'Thor · 电子', 'thor_sub': 'KiCad CLI · ERC/DRC · BOM · 网表\nSTEP · 制造包 · DFM · DC',
        'magni': 'Magni · 机械', 'magni_sub': 'CadQuery/OCP · BRep · AABB\n网格 · FEA · 热 · 工程图',
        'brokkr': 'Brokkr · 固件', 'brokkr_sub': 'PlatformIO 探针 · pio run\n产物 · 错误行',
        'check_req': '检查请求', 'evidence': 'JSON 证据',
        'know_band': '知识飞轮 · 仅本地',
        'kvasir': 'Kvasir · 回流', 'kvasir_sub': '事件 → 症状 → 根因\n→ 对策（B 级）',
        'mimir': 'Mimir · 知识', 'mimir_sub': 'S/A 推荐 · B→P 阈值\n人工审核 · 采纳度量',
        'store': '本地存储', 'store_sub': '$DSH_HOME · 画布 JSON/SQLite\n留痕 JSONL · 指标',
        'traces': 'B 级留痕', 'exec_result': '执行器结果',
        'recs': 'S/A 推荐', 'events': '画布事件',
        'legend': [('stage', '阶段'), ('gate', '门禁'), ('executor', '执行器'), ('knowledge', '知识'), ('storage', '存储'), ('ui', '界面')],
        'footer': '默认不联网 · 确定性输出 · 缺失工具返回结构化错误，绝不伪造证据',
    },
    'fr': {
        'title': 'Hermod : une boucle de conception mécatronique vérifiable',
        'subtitle': 'Six portes déterministes transforment une proposition en électronique, mécanique et micrologiciel testés, avec des preuves locales auditables.',
        'canvas_band': 'CANEVAS & DÉCISIONS', 'canvas': 'Canevas d’ingénierie', 'canvas_sub': 'espace graphique · liaison preuve↔géométrie',
        'ccs': 'Nœuds de décision CCS', 'ccs_sub': 'options · recommandation · texte libre',
        'hot': 'Points de risque', 'hot_sub': 'Critical · Warning · Info',
        'tree': 'Arbre de conception & contrat', 'tree_sub': 'produit → domaine → carte → artefact',
        'decisions': 'les décisions façonnent la conception',
        'loop_band': 'BOUCLE DE CONCEPTION EN SIX ÉTAPES',
        'st1': 'Proposition', 'st1s': 'besoin · cas d’usage\ncontraintes',
        'st2': 'Sourcing', 'st2s': 'candidats · contraintes dures\nBOM · devis',
        'st3': 'Conception électrique', 'st3s': 'schéma · PCB\nERC / DRC',
        'st4': 'Conception mécanique', 'st4s': 'STEP · BRep\ninterférences · FEA',
        'st5': 'Validation croisée', 'st5s': 'ports · tension\nprotocole · budget de puissance',
        'st6': 'Reflux de débogage', 'st6s': 'symptôme · preuve\ncompilation · mises à niveau',
        'ev1': 'contrat', 'ev2': 'BOM + devis', 'ev3': 'ERC/DRC + netlist',
        'ev4': 'géométrie + FEA', 'ev5': 'rapport d’interface', 'ev6': 'micrologiciel + traces',
        'gate': 'PORTE HEIMDALL · PASS uniquement avec des preuves structurées',
        'orch_band': 'ORCHESTRATION & PORTES',
        'advance': 'advance_stage()', 'advance_sub': 'contrôles de contrat · appels de preuve\nCAS de révision · retour à Draft',
        'pass': 'PASS', 'pass_sub': 'étape validée\npreuves persistées',
        'fail': 'FAIL', 'fail_sub': 'blocage · point Critical\nrapport d’erreurs',
        'clarify': 'CLARIFY', 'clarify_sub': 'nœud de décision · 2–4 options\nrecommandation · texte libre',
        'exec_band': 'EXÉCUTEURS · CALCUL LOURD EN PYTHON',
        'thor': 'Thor · électronique', 'thor_sub': 'KiCad CLI · ERC/DRC · BOM · netlist\nSTEP · fabrication · DFM · DC',
        'magni': 'Magni · mécanique', 'magni_sub': 'CadQuery/OCP · BRep · AABB\nmaillage · FEA · thermique · plans',
        'brokkr': 'Brokkr · micrologiciel', 'brokkr_sub': 'sonde PlatformIO · pio run\nartefacts · lignes d’erreur',
        'check_req': 'demande de contrôle', 'evidence': 'preuve JSON',
        'know_band': 'VOLANT DE CONNAISSANCES · LOCAL UNIQUEMENT',
        'kvasir': 'Kvasir · reflux', 'kvasir_sub': 'événements → symptôme → cause\n→ contre-mesure (niveau B)',
        'mimir': 'Mimir · connaissances', 'mimir_sub': 'recommandations S/A · seuils B→P\nrevue humaine · métriques d’adoption',
        'store': 'Stockage local', 'store_sub': '$DSH_HOME · canevas JSON/SQLite\ntraces JSONL · métriques',
        'traces': 'traces de niveau B', 'exec_result': 'résultat d’exécuteur',
        'recs': 'recommandations S/A', 'events': 'événements canevas',
        'legend': [('stage', 'Étape'), ('gate', 'Porte'), ('executor', 'Exécuteur'), ('knowledge', 'Connaissance'), ('storage', 'Stockage'), ('ui', 'Interface')],
        'footer': 'Aucun réseau par défaut · sorties déterministes · outils manquants = erreur structurée, jamais de preuve inventée',
    },
}


def diagram_global(lang, out):
    t = T['global'][lang]
    s = Svg(1600, 1080)
    s.text(800, 34, t['title'], size=18, weight='700')
    s.text(800, 58, t['subtitle'], size=11.5, fill=MUTED)
    s.band(50, 86, 1500, 140, t['canvas_band'])
    s.box(75, 118, 330, 80, t['canvas'], t['canvas_sub'], 'ui')
    s.box(430, 118, 330, 80, t['ccs'], t['ccs_sub'], 'ui')
    s.box(785, 118, 330, 80, t['hot'], t['hot_sub'], 'ui')
    s.box(1140, 118, 385, 80, t['tree'], t['tree_sub'], 'ui')
    s.arrow(800, 226, 800, 250, '#00695C')
    s.edge_label(800, 242, t['decisions'], '#00695C', 9.0)

    s.band(50, 252, 1500, 252, t['loop_band'])
    xs = [65, 317, 569, 821, 1073, 1325]
    stages = [(t['st1'], t['st1s']), (t['st2'], t['st2s']), (t['st3'], t['st3s']),
              (t['st4'], t['st4s']), (t['st5'], t['st5s']), (t['st6'], t['st6s'])]
    for x, (title, sub) in zip(xs, stages):
        s.box(x, 282, 210, 86, title, sub, 'stage')
    for index in range(5):
        s.arrow(xs[index] + 210, 325, xs[index + 1] - 2, 325, '#2F6DB5')
    evidence = [t['ev1'], t['ev2'], t['ev3'], t['ev4'], t['ev5'], t['ev6']]
    for x, label in zip(xs, evidence):
        s.chip(x + 10, 384, 190, 40, label, 'neutral', 9.8)
        s.arrow(x + 105, 424, x + 105, 446, '#C77700', width=1.2)
    s.rect(65, 448, 1470, 38, '#FFF3E2', '#C77700', rx=7, sw=1.6)
    s.text(800, 472, t['gate'], size=11.5, weight='700', fill='#6B3B00')

    s.band(50, 520, 1500, 162, t['orch_band'])
    s.box(80, 552, 360, 96, t['advance'], t['advance_sub'], 'gate')
    for x, key, subkey, kind in ((520, 'pass', 'pass_sub', 'pass'),
                                 (880, 'fail', 'fail_sub', 'fail'),
                                 (1240, 'clarify', 'clarify_sub', 'warn')):
        s.box(x, 552, 300, 96, t[key], t[subkey], kind)
    s.arrow(440, 600, 518, 600, '#C77700')
    s.path([(440, 612), (462, 612), (462, 664), (870, 664), (870, 616), (878, 616)], '#C77700')
    s.path([(440, 588), (452, 588), (452, 532), (1230, 532), (1230, 600), (1238, 600)], '#C77700')

    s.band(50, 706, 1500, 150, t['exec_band'])
    s.box(80, 734, 420, 96, t['thor'], t['thor_sub'], 'executor')
    s.box(560, 734, 420, 96, t['magni'], t['magni_sub'], 'executor')
    s.box(1040, 734, 460, 96, t['brokkr'], t['brokkr_sub'], 'executor')
    s.arrow(220, 648, 220, 704, '#C2410C')
    s.edge_label(220, 680, t['check_req'], '#C2410C', 9.2)
    s.arrow(300, 704, 300, 648, '#2E7D32')
    s.edge_label(300, 690, t['evidence'], '#2E7D32', 9.2)

    s.band(50, 876, 1500, 148, t['know_band'])
    s.box(80, 906, 440, 90, t['kvasir'], t['kvasir_sub'], 'knowledge')
    s.box(560, 906, 440, 90, t['mimir'], t['mimir_sub'], 'knowledge')
    s.box(1040, 906, 460, 90, t['store'], t['store_sub'], 'storage')
    s.arrow(520, 951, 558, 951, '#7E22CE')
    s.edge_label(539, 941, t['traces'], '#7E22CE', 8.6)
    s.arrow(430, 856, 430, 904, '#7E22CE')
    s.edge_label(430, 884, t['exec_result'], '#7E22CE', 8.8)
    # Mimir recommendations route up the right edge into the canvas band.
    s.path([(1000, 906), (1000, 868), (1576, 868), (1576, 200)], '#7E22CE', dash='5,4')
    s.text(1568, 540, t['recs'], size=9.3, fill='#7E22CE', rotate=-90, anchor='middle')
    # Canvas events route up the left edge into Kvasir.
    s.path([(75, 158), (58, 158), (58, 951), (78, 951)], '#7E22CE', dash='5,4')
    s.text(48, 560, t['events'], size=9.3, fill='#7E22CE', rotate=-90, anchor='middle')

    s.legend(80, 1048, t['legend'])
    s.text(800, 1068, t['footer'], size=9.5, fill=MUTED)
    s.save(out)


T['runtime'] = {
    'en': {
        'title': 'Hermod runtime architecture',
        'subtitle': 'Cordis plugins on DSH, authenticated JSON-RPC, Python executors and local-only storage.',
        'client_band': 'CLIENT · DSH WEB UI',
        'canvas': 'Canvas UI', 'canvas_sub': 'GraphWorkspace · Inspector · Dock\ndrawing drawers · evidence linking',
        'session': 'Revision session', 'session_sub': 'Agent chat with pre-filled\nrevision requests',
        'watch': 'Realtime sync', 'watch_sub': 'SSE /hermod/events\nlocal wake-up · 1 s external check',
        'transport_band': 'TRANSPORT',
        'transport': 'AUTHENTICATED JSON-RPC  /hermod/*  ·  connection.admit  ·  owner principal',
        'rpc': 'request / response',
        'orch_band': 'HEIMDALL · ORCHESTRATION & PERSISTENCE',
        'stages': 'Stage machine & gates', 'stages_sub': 'advance_stage · evidence rules · CCS decisions\nrisk hotspots · Draft on change',
        'workspace': 'Workspace projection', 'workspace_sub': 'canvas.workspace · 4-layer graph\nnextActions · artifact status',
        'store': 'CanvasStore', 'store_sub': 'revision CAS · file/SQLite backend\nsyncFromPersistence · row-level CAS',
        'diag': 'Diagnostics & metrics', 'diag_sub': 'local diagnostics bundle · JSONL metrics\nrecommendation statistics',
        'svc_band': 'SERVICES & EXECUTORS · PYTHON SUBPROCESSES',
        'thor': 'Thor · hermodElectrical', 'thor_sub': 'KiCad CLI: schematic/PCB, ERC/DRC\nBOM, netlist, STEP, DFM, DC',
        'magni': 'Magni · hermodMechanical', 'magni_sub': 'CadQuery/OCP: BRep, AABB, mesh\nFEA, thermal, tolerance, drawings',
        'brokkr': 'Brokkr · hermodFirmware', 'brokkr_sub': 'PlatformIO probe and pio run\nbuild artifacts and error lines',
        'tool_calls': 'tool calls', 'evidence': 'JSON evidence', 'exec_result': 'executor-result',
        'know_band': 'KNOWLEDGE & LOCAL DATA',
        'mimir': 'Mimir · hermodKnowledge', 'mimir_sub': 'S/A recommendations · B→P promotion\ncandidate pool · simulated quotes',
        'kvasir': 'Kvasir · hermodReflux', 'kvasir_sub': 'canvas events · executor results\nB-tier traces (local JSONL)',
        'local': 'Local toolchain & store', 'local_sub': 'KiCad · CadQuery · PlatformIO\n$DSH_HOME JSON/SQLite/JSONL',
        'events': 'events', 'queries': 'queries / recommendations',
        'footer': 'All heavy computation runs in Python scripts; every child process is owned by ctx.effect; data stays local unless explicitly uploaded.',
    },
    'zh': {
        'title': 'Hermod 运行时架构',
        'subtitle': 'DSH 上的 Cordis 插件、认证 JSON-RPC、Python 执行器与仅本地存储。',
        'client_band': '客户端 · DSH WEB 界面',
        'canvas': '画布界面', 'canvas_sub': '图工作区 · Inspector · Dock\n图纸抽屉 · 证据联动',
        'session': '修订会话', 'session_sub': 'Agent 对话预填\n修订请求',
        'watch': '实时同步', 'watch_sub': 'SSE /hermod/events\n本地唤醒 · 1 秒外部检测',
        'transport_band': '传输层',
        'transport': '认证 JSON-RPC  /hermod/*  ·  connection.admit  ·  owner principal',
        'rpc': '请求 / 响应',
        'orch_band': 'HEIMDALL · 编排与持久化',
        'stages': '阶段状态机与门禁', 'stages_sub': 'advance_stage · 证据规则 · CCS 决策\n风险热点 · 修改打回 Draft',
        'workspace': '工作区投影', 'workspace_sub': 'canvas.workspace · 四层图\nnextActions · 产物状态',
        'store': 'CanvasStore', 'store_sub': 'revision CAS · 文件/SQLite 后端\nsyncFromPersistence · 按行 CAS',
        'diag': '诊断与指标', 'diag_sub': '本地诊断包 · JSONL 指标\n推荐采纳统计',
        'svc_band': '服务与执行器 · PYTHON 子进程',
        'thor': 'Thor · hermodElectrical', 'thor_sub': 'KiCad CLI：原理图/PCB、ERC/DRC\nBOM、网表、STEP、DFM、DC',
        'magni': 'Magni · hermodMechanical', 'magni_sub': 'CadQuery/OCP：BRep、AABB、网格\nFEA、热、公差、工程图',
        'brokkr': 'Brokkr · hermodFirmware', 'brokkr_sub': 'PlatformIO 探针与 pio run\n构建产物与错误行',
        'tool_calls': '工具调用', 'evidence': 'JSON 证据', 'exec_result': '执行器结果',
        'know_band': '知识与本地数据',
        'mimir': 'Mimir · hermodKnowledge', 'mimir_sub': 'S/A 推荐 · B→P 晋升\n候选池 · 模拟报价',
        'kvasir': 'Kvasir · hermodReflux', 'kvasir_sub': '画布事件 · 执行器结果\nB 级留痕（本地 JSONL）',
        'local': '本地工具链与存储', 'local_sub': 'KiCad · CadQuery · PlatformIO\n$DSH_HOME JSON/SQLite/JSONL',
        'events': '事件', 'queries': '查询 / 推荐',
        'footer': '所有重计算在 Python 脚本中执行；每个子进程由 ctx.effect 管理；数据默认留在本地，除非显式上传。',
    },
    'fr': {
        'title': 'Architecture d’exécution Hermod',
        'subtitle': 'Plugins Cordis sur DSH, JSON-RPC authentifié, exécuteurs Python et stockage local uniquement.',
        'client_band': 'CLIENT · INTERFACE WEB DSH',
        'canvas': 'Interface canevas', 'canvas_sub': 'GraphWorkspace · Inspector · Dock\ntiroirs de plans · liaison des preuves',
        'session': 'Session de révision', 'session_sub': 'Conversation Agent avec\ndemandes de révision préremplies',
        'watch': 'Synchronisation temps réel', 'watch_sub': 'SSE /hermod/events\nréveil local · contrôle externe 1 s',
        'transport_band': 'TRANSPORT',
        'transport': 'JSON-RPC AUTHENTIFIÉ  /hermod/*  ·  connection.admit  ·  principal owner',
        'rpc': 'requête / réponse',
        'orch_band': 'HEIMDALL · ORCHESTRATION & PERSISTANCE',
        'stages': 'Machine d’étapes & portes', 'stages_sub': 'advance_stage · règles de preuve · décisions CCS\npoints de risque · retour à Draft',
        'workspace': 'Projection d’espace de travail', 'workspace_sub': 'canvas.workspace · graphe à 4 couches\nnextActions · état des artefacts',
        'store': 'CanvasStore', 'store_sub': 'CAS de révision · backend fichier/SQLite\nsyncFromPersistence · CAS par ligne',
        'diag': 'Diagnostic & métriques', 'diag_sub': 'paquet de diagnostic local · métriques JSONL\nstatistiques de recommandation',
        'svc_band': 'SERVICES & EXÉCUTEURS · SOUS-PROCESSUS PYTHON',
        'thor': 'Thor · hermodElectrical', 'thor_sub': 'KiCad CLI : schéma/PCB, ERC/DRC\nBOM, netlist, STEP, DFM, DC',
        'magni': 'Magni · hermodMechanical', 'magni_sub': 'CadQuery/OCP : BRep, AABB, maillage\nFEA, thermique, tolérance, plans',
        'brokkr': 'Brokkr · hermodFirmware', 'brokkr_sub': 'sonde PlatformIO et pio run\nartefacts de compilation et erreurs',
        'tool_calls': 'appels d’outils', 'evidence': 'preuve JSON', 'exec_result': 'résultat d’exécuteur',
        'know_band': 'CONNAISSANCES & DONNÉES LOCALES',
        'mimir': 'Mimir · hermodKnowledge', 'mimir_sub': 'recommandations S/A · promotion B→P\nvivier de candidats · devis simulés',
        'kvasir': 'Kvasir · hermodReflux', 'kvasir_sub': 'événements canevas · résultats d’exécuteurs\ntraces de niveau B (JSONL local)',
        'local': 'Chaîne d’outils & stockage', 'local_sub': 'KiCad · CadQuery · PlatformIO\n$DSH_HOME JSON/SQLite/JSONL',
        'events': 'événements', 'queries': 'requêtes / recommandations',
        'footer': 'Tous les calculs lourds sont en Python ; chaque sous-processus appartient à ctx.effect ; les données restent locales sauf envoi explicite.',
    },
}


def diagram_runtime(lang, out):
    t = T['runtime'][lang]
    s = Svg(1600, 1080)
    s.text(800, 34, t['title'], size=18, weight='700')
    s.text(800, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 86, 1500, 150, t['client_band'])
    s.box(75, 116, 520, 96, t['canvas'], t['canvas_sub'], 'ui')
    s.box(625, 116, 360, 96, t['session'], t['session_sub'], 'ui')
    s.box(1015, 116, 510, 96, t['watch'], t['watch_sub'], 'ui')

    s.band(50, 258, 1500, 76, t['transport_band'])
    s.rect(250, 272, 1100, 44, '#EEF2F7', '#64748B', rx=8, sw=1.4)
    s.text(800, 299, t['transport'], size=11.5, weight='600', fill='#334155')
    s.arrow(760, 236, 760, 256, '#4B5563')
    s.arrow(840, 256, 840, 236, '#4B5563')
    s.edge_label(800, 250, t['rpc'], '#4B5563', 8.6)

    s.band(50, 356, 1500, 300, t['orch_band'])
    s.box(80, 386, 680, 110, t['stages'], t['stages_sub'], 'gate')
    s.box(800, 386, 720, 110, t['workspace'], t['workspace_sub'], 'gate')
    s.box(80, 516, 680, 110, t['store'], t['store_sub'], 'storage')
    s.box(800, 516, 720, 110, t['diag'], t['diag_sub'], 'gate')
    s.arrow(760, 334, 760, 354, '#4B5563')
    s.arrow(840, 354, 840, 334, '#4B5563')

    s.band(50, 686, 1500, 150, t['svc_band'])
    s.box(80, 714, 420, 96, t['thor'], t['thor_sub'], 'executor')
    s.box(560, 714, 420, 96, t['magni'], t['magni_sub'], 'executor')
    s.box(1040, 714, 460, 96, t['brokkr'], t['brokkr_sub'], 'executor')
    s.arrow(420, 656, 420, 712, '#C2410C')
    s.edge_label(420, 684, t['tool_calls'], '#C2410C', 9.0)
    s.arrow(470, 712, 470, 656, '#2E7D32')
    s.edge_label(470, 692, t['evidence'], '#2E7D32', 9.0)

    s.band(50, 866, 1500, 130, t['know_band'])
    s.box(80, 894, 520, 84, t['mimir'], t['mimir_sub'], 'knowledge')
    s.box(630, 894, 520, 84, t['kvasir'], t['kvasir_sub'], 'knowledge')
    s.box(1180, 894, 320, 84, t['local'], t['local_sub'], 'storage')
    s.arrow(1120, 836, 1120, 892, '#7E22CE')
    s.edge_label(1120, 870, t['exec_result'], '#7E22CE', 8.8)
    # Orchestration <-> knowledge on the outer edges.
    s.path([(80, 640), (58, 640), (58, 936), (78, 936)], '#7E22CE', dash='5,4')
    s.text(48, 790, t['queries'], size=9.0, fill='#7E22CE', rotate=-90)
    s.path([(1520, 640), (1576, 640), (1576, 986), (900, 986), (900, 980)], '#7E22CE', dash='5,4')
    s.text(1568, 800, t['events'], size=9.0, fill='#7E22CE', rotate=90)

    s.text(800, 1036, t['footer'], size=9.5, fill=MUTED)
    s.save(out)


T['thor'] = {
    'en': {
        'title': 'Thor: electrical evidence pipeline',
        'subtitle': 'Every KiCad operation is a Python subprocess returning one JSON evidence envelope.',
        'inputs_band': 'CONTRACT INPUTS',
        'in1': 'schematicPath', 'in2': 'boardPath', 'in3': 'powerDc / powerBudget', 'in4': 'output directory',
        'col_a': 'EXPORT & ELECTRICAL CHECK', 'col_b': 'DATA, GEOMETRY & MANUFACTURING',
        'a1': 'Validate paths', 'a1s': 'files exist · readable · bounded',
        'a2': 'Schematic SVG', 'a2s': 'kicad-cli sch export svg\nwires · pins · nets',
        'a3': 'ERC', 'a3s': 'JSON report · violations\nrefs / nets / sheet paths',
        'a4': 'PCB drawing', 'a4s': 'kicad-cli pcb export svg\nF.Cu · B.Cu · silkscreen · edge',
        'a5': 'DRC', 'a5s': 'pad mapping · ref/pin/net\nuuid + position fallback',
        'b1': 'BOM', 'b1s': 'kicad-cli sch export bom\nrows · CSV · quantities',
        'b2': 'Netlist', 'b2s': '8 formats · line count\ncomponents · nodes',
        'b3': 'STEP', 'b3s': 'kicad-cli pcb export step\nboard solid for Magni',
        'b4': 'Manufacturing', 'b4s': 'Gerber · drill · position\nfile list · Edge.Cuts',
        'b5': 'DFM + DC', 'b5s': 'closed outline · panel · impedance\nrail drop · load windows',
        'output': 'JSON evidence', 'output_sub': 'passed · evidence · library_version\nerrors → Heimdall / Kvasir',
        'guarantees': 'GUARANTEES',
        'g1': 'stdout is one JSON object', 'g2': 'argv only, never a shell string', 'g3': 'ctx.effect owns each child process',
        'footer': 'Heavy compute stays in scripts/*.py · KiCad missing returns KICAD_MISSING · no fabricated geometry',
    },
    'zh': {
        'title': 'Thor：电子证据流水线',
        'subtitle': '每个 KiCad 操作都是 Python 子进程，返回唯一的 JSON 证据信封。',
        'inputs_band': '契约输入',
        'in1': 'schematicPath', 'in2': 'boardPath', 'in3': 'powerDc / powerBudget', 'in4': '输出目录',
        'col_a': '导出与电气检查', 'col_b': '数据、几何与制造',
        'a1': '校验路径', 'a1s': '文件存在 · 可读 · 有界',
        'a2': '原理图 SVG', 'a2s': 'kicad-cli sch export svg\n导线 · 引脚 · 网络',
        'a3': 'ERC', 'a3s': 'JSON 报告 · 违规\n位号 / 网络 / 图纸路径',
        'a4': 'PCB 图纸', 'a4s': 'kicad-cli pcb export svg\nF.Cu · B.Cu · 丝印 · 板框',
        'a5': 'DRC', 'a5s': '焊盘映射 · 位号/引脚/网络\nuuid + 位置回退',
        'b1': 'BOM', 'b1s': 'kicad-cli sch export bom\n行 · CSV · 数量',
        'b2': '网表', 'b2s': '8 种格式 · 行数\n元件 · 节点',
        'b3': 'STEP', 'b3s': 'kicad-cli pcb export step\n供 Magni 使用的板件实体',
        'b4': '制造包', 'b4s': 'Gerber · 钻孔 · 坐标\n文件清单 · Edge.Cuts',
        'b5': 'DFM + DC', 'b5s': '闭合板框 · 拼板 · 阻抗\n压降 · 负载窗口',
        'output': 'JSON 证据', 'output_sub': 'passed · evidence · library_version\nerrors → Heimdall / Kvasir',
        'guarantees': '保证',
        'g1': 'stdout 只有一个 JSON 对象', 'g2': '只传 argv，不拼接 shell', 'g3': '每个子进程由 ctx.effect 管理',
        'footer': '重计算留在 scripts/*.py · 缺 KiCad 返回 KICAD_MISSING · 不伪造几何',
    },
    'fr': {
        'title': 'Thor : pipeline de preuves électriques',
        'subtitle': 'Chaque opération KiCad est un sous-processus Python renvoyant une seule enveloppe de preuve JSON.',
        'inputs_band': 'ENTRÉES DU CONTRAT',
        'in1': 'schematicPath', 'in2': 'boardPath', 'in3': 'powerDc / powerBudget', 'in4': 'répertoire de sortie',
        'col_a': 'EXPORT & CONTRÔLE ÉLECTRIQUE', 'col_b': 'DONNÉES, GÉOMÉTRIE & FABRICATION',
        'a1': 'Valider les chemins', 'a1s': 'fichiers présents · lisibles · bornés',
        'a2': 'SVG du schéma', 'a2s': 'kicad-cli sch export svg\nfils · broches · nets',
        'a3': 'ERC', 'a3s': 'rapport JSON · violations\nréf. / nets / feuilles',
        'a4': 'Plan PCB', 'a4s': 'kicad-cli pcb export svg\nF.Cu · B.Cu · sérigraphie · contour',
        'a5': 'DRC', 'a5s': 'mapping pastilles · réf/broche/net\nuuid + position de repli',
        'b1': 'BOM', 'b1s': 'kicad-cli sch export bom\nlignes · CSV · quantités',
        'b2': 'Netlist', 'b2s': '8 formats · nombre de lignes\ncomposants · nœuds',
        'b3': 'STEP', 'b3s': 'kicad-cli pcb export step\nsolide de carte pour Magni',
        'b4': 'Fabrication', 'b4s': 'Gerber · perçage · position\nliste de fichiers · Edge.Cuts',
        'b5': 'DFM + DC', 'b5s': 'contour fermé · panneau · impédance\nchute de rail · fenêtres de charge',
        'output': 'Preuve JSON', 'output_sub': 'passed · evidence · library_version\nerrors → Heimdall / Kvasir',
        'guarantees': 'GARANTIES',
        'g1': 'stdout = un seul objet JSON', 'g2': 'argv uniquement, jamais de shell', 'g3': 'ctx.effect possède chaque sous-processus',
        'footer': 'Calcul lourd dans scripts/*.py · KiCad absent → KICAD_MISSING · aucune géométrie inventée',
    },
}


def diagram_pipeline(lang, t, out, width=1500, height=950, col_b_count=5, confidence=False):
    s = Svg(width, height)
    s.text(width / 2, 34, t['title'], size=18, weight='700')
    s.text(width / 2, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 120, 300, 470, t['inputs_band'])
    for index, key in enumerate(('in1', 'in2', 'in3', 'in4')):
        s.chip(70, 154 + index * 56, 260, 42, t[key], 'neutral', 10.2)

    s.band(380, 120, 880, 470, t['col_a'] + '   ·   ' + t['col_b'])
    starts = [154, 238, 322, 406, 490]
    for index, start in enumerate(starts[:5]):
        key = f'a{index + 1}'
        s.box(400, start, 390, 70, t[key], t.get(key + 's'), 'stage')
    for index in range(4):
        s.arrow(595, starts[index] + 70, 595, starts[index + 1] - 2, '#2F6DB5')
    for index, start in enumerate(starts[:col_b_count]):
        key = f'b{index + 1}'
        s.box(830, start, 390, 70, t[key], t.get(key + 's'), 'stage')
    for index in range(col_b_count - 1):
        s.arrow(1025, starts[index] + 70, 1025, starts[index + 1] - 2, '#2F6DB5')
    s.arrow(350, 230, 398, 230, '#4B5563')
    s.arrow(792, 189, 828, 189, '#4B5563')

    # Evidence bus from every step to the JSON output.
    s.rect(1244, 150, 4, 430, '#2E7D32', 'none', rx=1, sw=0)
    for start in starts[:5]:
        s.path([(1220, start + 35), (1244, start + 35)], '#2E7D32', width=1.1, marker=None)
    for start in starts[:col_b_count]:
        s.path([(1220, start + 35), (1244, start + 35)], '#2E7D32', width=1.1, marker=None)
    s.arrow(1246, 365, 1262, 365, '#2E7D32')
    s.box(1262, 265, 200, 200, t['output'], t['output_sub'], 'pass')
    s.edge_label(1253, 250, t['output'], '#2E7D32', 8.6)

    s.band(50, 620, 1410, 140, t['guarantees'])
    s.chip(75, 668, 430, 44, t['g1'], 'neutral', 9.8)
    s.chip(535, 668, 430, 44, t['g2'], 'neutral', 9.8)
    s.chip(995, 668, 440, 44, t['g3'], 'neutral', 9.8)
    s.text(width / 2, height - 34, t['footer'], size=9.8, fill=MUTED)
    if confidence:
        s.text(width / 2, height - 12, t.get('conf_footer', ''), size=9.2, fill=MUTED)
    s.save(out)


def diagram_thor(lang, out):
    diagram_pipeline(lang, T['thor'][lang], out, width=1500, height=950)


T['magni'] = {
    'en': {
        'title': 'Magni: mechanical evidence pipeline',
        'subtitle': 'CadQuery/OCP geometry, interference, meshing, drawings and soft-constraint physics — with explicit confidence.',
        'inputs_band': 'CONTRACT INPUTS',
        'in1': 'stepPath / parts[]', 'in2': 'mechanicalTolerance', 'in3': 'fea / thermal options', 'in4': 'output directory',
        'col_a': 'GEOMETRY & DRAWINGS', 'col_b': 'TOLERANCE & PHYSICS (SOFT)',
        'a1': 'Load STEP', 'a1s': 'BRep import · units · bounds',
        'a2': 'Containment & interference', 'a2s': 'volume-level BRep check\ninterferenceRegions',
        'a3': 'AABB clearance', 'a3s': 'axis-aligned gap\nmedium confidence',
        'a4': 'Mesh', 'a4s': 'tessellate · decimate\nvertex / index budgets',
        'a5': 'HLR drawing', 'a5s': 'ISO / front / top / side\neditable SVG',
        'b1': 'Tolerance stack', 'b1s': 'worst case vs requirement\nRSS reference · high',
        'b2': 'Beam FEA', 'b2s': 'linear static · medium\nnever a hard gate',
        'b3': 'Thermal resistance', 'b3s': '1-D network · low\nadvisory only',
        'b4': 'Evidence envelope', 'b4s': 'passed · confidence · errors\n→ Heimdall / Kvasir',
        'output': 'JSON evidence', 'output_sub': 'passed · confidence\nlibrary_version · errors',
        'guarantees': 'GUARANTEES',
        'g1': 'geometry checks return exact regions', 'g2': 'FEA/thermal marked medium/low', 'g3': 'missing CAD → CADQUERY_MISSING',
        'footer': 'Soft constraints never replace a hard gate · interference boxes and DRC points link back to the canvas',
        'conf_footer': 'Confidence: BRep/AABB = medium–high · tolerance = high · FEA = medium · thermal = low',
    },
    'zh': {
        'title': 'Magni：机械证据流水线',
        'subtitle': 'CadQuery/OCP 几何、干涉、网格、工程图与软约束物理分析，并显式标注置信度。',
        'inputs_band': '契约输入',
        'in1': 'stepPath / parts[]', 'in2': 'mechanicalTolerance', 'in3': 'fea / thermal 选项', 'in4': '输出目录',
        'col_a': '几何与工程图', 'col_b': '公差与物理（软约束）',
        'a1': '加载 STEP', 'a1s': 'BRep 导入 · 单位 · 包围盒',
        'a2': '容纳与干涉', 'a2s': 'BRep 体积级检查\ninterferenceRegions',
        'a3': 'AABB 间隙', 'a3s': '轴对齐间隙\n中等置信度',
        'a4': '网格', 'a4s': '三角化 · 降精度\n顶点 / 索引预算',
        'a5': 'HLR 工程图', 'a5s': 'ISO / 前 / 顶 / 侧\n可编辑 SVG',
        'b1': '公差堆叠', 'b1s': '最坏情况对照需求\nRSS 参考 · high',
        'b2': '梁 FEA', 'b2s': '线性静力 · medium\n不能单独作为硬门禁',
        'b3': '热阻', 'b3s': '一维网络 · low\n仅作提示',
        'b4': '证据信封', 'b4s': 'passed · confidence · errors\n→ Heimdall / Kvasir',
        'output': 'JSON 证据', 'output_sub': 'passed · confidence\nlibrary_version · errors',
        'guarantees': '保证',
        'g1': '几何检查返回精确区域', 'g2': 'FEA/热标注 medium/low', 'g3': '缺 CAD → CADQUERY_MISSING',
        'footer': '软约束绝不替代硬门禁 · 干涉盒与 DRC 点可回链到画布',
        'conf_footer': '置信度：BRep/AABB = medium–high · 公差 = high · FEA = medium · 热 = low',
    },
    'fr': {
        'title': 'Magni : pipeline de preuves mécaniques',
        'subtitle': 'Géométrie CadQuery/OCP, interférences, maillage, plans et physique en contraintes souples — avec confiance explicite.',
        'inputs_band': 'ENTRÉES DU CONTRAT',
        'in1': 'stepPath / parts[]', 'in2': 'mechanicalTolerance', 'in3': 'options fea / thermal', 'in4': 'répertoire de sortie',
        'col_a': 'GÉOMÉTRIE & PLANS', 'col_b': 'TOLÉRANCE & PHYSIQUE (SOUPLE)',
        'a1': 'Charger le STEP', 'a1s': 'import BRep · unités · bornes',
        'a2': 'Contenance & interférences', 'a2s': 'contrôle BRep volumique\ninterferenceRegions',
        'a3': 'Jeu AABB', 'a3s': 'écart aligné sur les axes\nconfiance moyenne',
        'a4': 'Maillage', 'a4s': 'tessellation · décimation\nbudgets sommets / indices',
        'a5': 'Plan HLR', 'a5s': 'ISO / face / dessus / côté\nSVG éditable',
        'b1': 'Pile de tolérance', 'b1s': 'pire cas vs exigence\nRSS en référence · high',
        'b2': 'FEA poutre', 'b2s': 'statique linéaire · medium\njamais une porte dure',
        'b3': 'Résistance thermique', 'b3s': 'réseau 1-D · low\nindicatif seulement',
        'b4': 'Enveloppe de preuve', 'b4s': 'passed · confidence · errors\n→ Heimdall / Kvasir',
        'output': 'Preuve JSON', 'output_sub': 'passed · confidence\nlibrary_version · errors',
        'guarantees': 'GARANTIES',
        'g1': 'les contrôles renvoient des régions exactes', 'g2': 'FEA/thermique marqués medium/low', 'g3': 'CAD absent → CADQUERY_MISSING',
        'footer': 'Les contraintes souples ne remplacent jamais une porte dure · les boîtes d’interférence et points DRC reviennent au canevas',
        'conf_footer': 'Confiance : BRep/AABB = medium–high · tolérance = high · FEA = medium · thermique = low',
    },
}


def diagram_magni(lang, out):
    diagram_pipeline(lang, T['magni'][lang], out, width=1500, height=950, col_b_count=4, confidence=True)


T['brokkr'] = {
    'en': {
        'title': 'Brokkr: firmware build evidence',
        'subtitle': 'PlatformIO is located deterministically, invoked with argv, and every build returns structured artifacts and errors.',
        'probe_band': 'PLATFORMIO PROBE · FIRST MATCH WINS',
        'p1': 'explicit pioPath', 'p1s': 'must exist · no fallback',
        'p2': 'plugin config', 'p2s': 'platformIoPath',
        'p3': 'PLATFORMIO_PATH', 'p3s': 'environment',
        'p4': 'repo .venv', 'p4s': 'POSIX / Windows',
        'p5': '~/.platformio/penv', 'p5s': 'user install',
        'p6': 'PATH', 'p6s': 'last resort',
        'build_band': 'BUILD · pio run',
        'v1': 'Validate project', 'v1s': 'projectDir · platformio.ini\n[env:*] · timeout',
        'v2': 'Spawn pio run', 'v2s': 'argv list · no shell\nclean optional · windowsHide',
        'v3': 'Capture output', 'v3s': 'exit code · duration\nerror lines · tail',
        'v4': 'Collect artifacts', 'v4s': '.pio/build/<env>\nfirmware.bin/elf/hex · program',
        'pass': 'PASS', 'pass_sub': 'exit 0 · artifacts listed',
        'fail': 'FAIL', 'fail_sub': 'FIRMWARE_BUILD_FAILED\nstructured errors',
        'missing': 'PIO_MISSING', 'missing_sub': 'no probe hit\ninstall hint',
        'output': 'JSON evidence', 'output_sub': 'passed · evidence · artifacts\nerrors → Heimdall / Kvasir',
        'output_band': 'OUTPUT',
        'guarantees': 'GUARANTEES',
        'g1': 'timeout kills the process group', 'g2': 'no shell string, no telemetry', 'g3': 'flashing/debugging not exposed',
        'footer': 'Every real build emits hermod/executor-result · PlatformIO missing is a structured error, never a fake build',
    },
    'zh': {
        'title': 'Brokkr：固件构建证据',
        'subtitle': '确定性定位 PlatformIO，以 argv 调用，每次构建返回结构化产物与错误。',
        'probe_band': 'PLATFORMIO 探针 · 首个命中生效',
        'p1': '显式 pioPath', 'p1s': '必须存在 · 不回退',
        'p2': '插件配置', 'p2s': 'platformIoPath',
        'p3': 'PLATFORMIO_PATH', 'p3s': '环境变量',
        'p4': '仓库 .venv', 'p4s': 'POSIX / Windows',
        'p5': '~/.platformio/penv', 'p5s': '用户安装',
        'p6': 'PATH', 'p6s': '最后回退',
        'build_band': '构建 · pio run',
        'v1': '校验工程', 'v1s': 'projectDir · platformio.ini\n[env:*] · 超时',
        'v2': '启动 pio run', 'v2s': 'argv 列表 · 不拼接 shell\n可选 clean · windowsHide',
        'v3': '捕获输出', 'v3s': '退出码 · 耗时\n错误行 · 尾部输出',
        'v4': '收集产物', 'v4s': '.pio/build/<env>\nfirmware.bin/elf/hex · program',
        'pass': 'PASS', 'pass_sub': '退出码 0 · 产物清单',
        'fail': 'FAIL', 'fail_sub': 'FIRMWARE_BUILD_FAILED\n结构化错误',
        'missing': 'PIO_MISSING', 'missing_sub': '探针无命中\n安装提示',
        'output': 'JSON 证据', 'output_sub': 'passed · evidence · artifacts\nerrors → Heimdall / Kvasir',
        'output_band': '输出',
        'guarantees': '保证',
        'g1': '超时结束整个进程组', 'g2': '不拼接 shell · 关闭遥测', 'g3': '烧录/调试不暴露',
        'footer': '每次真实构建发出 hermod/executor-result · 缺 PlatformIO 返回结构化错误，绝不伪造构建',
    },
    'fr': {
        'title': 'Brokkr : preuves de compilation micrologiciel',
        'subtitle': 'PlatformIO est localisé de façon déterministe, invoqué via argv, et chaque compilation renvoie artefacts et erreurs structurés.',
        'probe_band': 'SONDE PLATFORMIO · PREMIÈRE CORRESPONDANCE',
        'p1': 'pioPath explicite', 'p1s': 'doit exister · sans repli',
        'p2': 'configuration plugin', 'p2s': 'platformIoPath',
        'p3': 'PLATFORMIO_PATH', 'p3s': 'environnement',
        'p4': '.venv du dépôt', 'p4s': 'POSIX / Windows',
        'p5': '~/.platformio/penv', 'p5s': 'installation utilisateur',
        'p6': 'PATH', 'p6s': 'dernier recours',
        'build_band': 'COMPILATION · pio run',
        'v1': 'Valider le projet', 'v1s': 'projectDir · platformio.ini\n[env:*] · délai',
        'v2': 'Lancer pio run', 'v2s': 'liste argv · sans shell\nclean optionnel · windowsHide',
        'v3': 'Capturer la sortie', 'v3s': 'code de sortie · durée\nlignes d’erreur · fin de sortie',
        'v4': 'Collecter les artefacts', 'v4s': '.pio/build/<env>\nfirmware.bin/elf/hex · program',
        'pass': 'PASS', 'pass_sub': 'code 0 · artefacts listés',
        'fail': 'FAIL', 'fail_sub': 'FIRMWARE_BUILD_FAILED\nerreurs structurées',
        'missing': 'PIO_MISSING', 'missing_sub': 'aucune sonde\nconseil d’installation',
        'output': 'Preuve JSON', 'output_sub': 'passed · evidence · artifacts\nerrors → Heimdall / Kvasir',
        'output_band': 'SORTIE',
        'guarantees': 'GARANTIES',
        'g1': 'le délai tue le groupe de processus', 'g2': 'pas de shell, pas de télémétrie', 'g3': 'flash/débogage non exposés',
        'footer': 'Chaque compilation réelle émet hermod/executor-result · PlatformIO absent = erreur structurée, jamais une fausse compilation',
    },
}


def diagram_brokkr(lang, out):
    t = T['brokkr'][lang]
    s = Svg(1400, 880)
    s.text(700, 34, t['title'], size=18, weight='700')
    s.text(700, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 92, 1300, 190, t['probe_band'])
    xs = [70, 285, 500, 715, 930, 1145]
    for index, x in enumerate(xs):
        key = f'p{index + 1}'
        s.box(x, 128, 185, 74, t[key], t[key + 's'], 'stage', title_size=11.2, sub_size=9.6)
        if index < 5:
            s.arrow(x + 185, 165, xs[index + 1] - 2, 165, '#2F6DB5')

    s.band(50, 312, 1300, 280, t['build_band'])
    s.box(80, 346, 280, 100, t['v1'], t['v1s'], 'gate')
    s.box(400, 346, 300, 100, t['v2'], t['v2s'], 'executor')
    s.box(740, 346, 260, 100, t['v3'], t['v3s'], 'stage')
    s.box(1040, 346, 280, 100, t['v4'], t['v4s'], 'stage')
    s.arrow(360, 396, 398, 396, '#C2410C')
    s.arrow(700, 396, 738, 396, '#C2410C')
    s.arrow(1000, 396, 1038, 396, '#C2410C')
    s.box(80, 470, 340, 90, t['pass'], t['pass_sub'], 'pass')
    s.box(450, 470, 340, 90, t['fail'], t['fail_sub'], 'fail')
    s.box(820, 470, 340, 90, t['missing'], t['missing_sub'], 'warn')
    # Build result bus: exit 0, build failure, or missing tool.
    s.path([(1180, 446), (1180, 458), (250, 458)], '#4B5563', marker=None)
    s.arrow(250, 458, 250, 468, '#2E7D32')
    s.arrow(625, 458, 625, 468, '#C62828')
    s.arrow(985, 458, 985, 468, '#C77700')

    s.band(50, 622, 1300, 150, t['output_band'])
    s.box(80, 648, 400, 96, t['output'], t['output_sub'], 'pass')
    s.box(520, 648, 360, 96, t['guarantees'], '\n'.join((t['g1'], t['g2'], t['g3'])), 'neutral')
    s.text(700, 848, t['footer'], size=9.8, fill=MUTED)
    s.save(out)


T['mimir'] = {
    'en': {
        'title': 'Mimir: knowledge tiers and promotion gates',
        'subtitle': 'Only curated S and human-approved A knowledge is recommendable; P and B never enter recommendations.',
        'tier_band': 'TIER LADDER',
        'b': 'B · traces', 'b_sub': 'Kvasir events\nread-only search',
        'p': 'P · pending', 'p_sub': 'thresholds met\nhuman review required',
        'a': 'A · approved', 'a_sub': 'human-approved\nrecommendable',
        's': 'S · curated', 's_sub': 'curated seed\nrecommendable',
        'r': 'Rejected', 'r_sub': 'permanent\nnever recommendable',
        'thr': 'occurrences + distinct days', 'approve': 'approve', 'reject': 'reject',
        'decisions': 'Decision recommendations', 'decisions_sub': 'S/A only · optionId · tier\nconfidence · basis · downstream',
        'pool': 'Candidate pool', 'pool_sub': '22 candidates · 20 selection types\nLCSC-first · simulated quotes',
        'metrics': 'Adoption metrics', 'metrics_sub': 'recommended vs chosen\nby tier / target · stale · divergent',
        'traces': 'Kvasir traces', 'traces_sub': 'B-tier JSONL · refs.field\noptionId · caseId',
        'callout': 'P is never recommended', 'callout_sub': 'promotion stays deterministic + human review',
        'footer': 'No B/P data is injected into recommendations · promotion is deterministic rules plus human approval',
    },
    'zh': {
        'title': 'Mimir：知识分档与晋升门禁',
        'subtitle': '只有策展 S 与人工批准的 A 可参与推荐；P 与 B 永不进入推荐。',
        'tier_band': '分档阶梯',
        'b': 'B · 留痕', 'b_sub': 'Kvasir 事件\n只读检索',
        'p': 'P · 待审', 'p_sub': '达到阈值\n需要人工审核',
        'a': 'A · 已批准', 'a_sub': '人工批准\n可推荐',
        's': 'S · 策展', 's_sub': '策展种子\n可推荐',
        'r': '已拒绝', 'r_sub': '永久\n不可推荐',
        'thr': 'occurrences + distinct days', 'approve': '批准', 'reject': '拒绝',
        'decisions': '决策推荐', 'decisions_sub': '仅 S/A · optionId · tier\nconfidence · basis · downstream',
        'pool': '候选池', 'pool_sub': '22 个候选 · 20 类选型\n立创优先 · 模拟报价',
        'metrics': '采纳度量', 'metrics_sub': '推荐 vs 实际选择\n分档/目标 · 过期 · 分歧',
        'traces': 'Kvasir 留痕', 'traces_sub': 'B 级 JSONL · refs.field\noptionId · caseId',
        'callout': 'P 永不参与推荐', 'callout_sub': '晋升保持确定性规则 + 人工审核',
        'footer': 'B/P 数据绝不注入推荐 · 晋升只使用确定性规则与人工批准',
    },
    'fr': {
        'title': 'Mimir : niveaux de connaissance et portes de promotion',
        'subtitle': 'Seules les connaissances S curatées et A approuvées par un humain sont recommandables ; P et B n’entrent jamais dans les recommandations.',
        'tier_band': 'ÉCHELLE DES NIVEAUX',
        'b': 'B · traces', 'b_sub': 'événements Kvasir\nrecherche en lecture seule',
        'p': 'P · en attente', 'p_sub': 'seuils atteints\nrevue humaine requise',
        'a': 'A · approuvé', 'a_sub': 'approuvé par un humain\nrecommandable',
        's': 'S · curaté', 's_sub': 'graines curatées\nrecommandable',
        'r': 'Rejeté', 'r_sub': 'permanent\njamais recommandable',
        'thr': 'occurrences + jours distincts', 'approve': 'approuver', 'reject': 'rejeter',
        'decisions': 'Recommandations de décision', 'decisions_sub': 'S/A uniquement · optionId · tier\nconfidence · basis · downstream',
        'pool': 'Vivier de candidats', 'pool_sub': '22 candidats · 20 types de sélection\nLCSC d’abord · devis simulés',
        'metrics': 'Métriques d’adoption', 'metrics_sub': 'recommandé vs choisi\npar niveau / cible · obsolète · divergent',
        'traces': 'Traces Kvasir', 'traces_sub': 'JSONL niveau B · refs.field\noptionId · caseId',
        'callout': 'P n’est jamais recommandé', 'callout_sub': 'la promotion reste déterministe + revue humaine',
        'footer': 'Aucune donnée B/P injectée dans les recommandations · promotion = règles déterministes + approbation humaine',
    },
}


def diagram_mimir(lang, out):
    t = T['mimir'][lang]
    s = Svg(1400, 900)
    s.text(700, 34, t['title'], size=18, weight='700')
    s.text(700, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 92, 1300, 300, t['tier_band'])
    tiers = [('b', 70, 140, 'knowledge'), ('p', 370, 140, 'warn'),
             ('a', 670, 140, 'pass'), ('s', 970, 140, 'storage')]
    for key, x, y, kind in tiers:
        s.box(x, y, 240, 84, t[key], t[key + '_sub'], kind)
    s.box(970, 260, 240, 84, t['r'], t['r_sub'], 'fail')
    s.arrow(310, 182, 368, 182, '#7E22CE')
    s.edge_label(339, 170, t['thr'], '#7E22CE', 8.2)
    s.arrow(610, 182, 668, 182, '#2E7D32')
    s.edge_label(639, 170, t['approve'], '#2E7D32', 8.4)
    s.path([(490, 224), (490, 250), (968, 250), (968, 258)], '#C62828')
    s.edge_label(730, 242, t['reject'], '#C62828', 8.4)

    s.box(70, 470, 380, 100, t['decisions'], t['decisions_sub'], 'stage')
    s.box(490, 470, 380, 100, t['pool'], t['pool_sub'], 'storage')
    s.box(910, 470, 400, 100, t['metrics'], t['metrics_sub'], 'neutral')
    s.box(490, 610, 380, 90, t['traces'], t['traces_sub'], 'knowledge')
    s.box(910, 610, 400, 90, t['callout'], t['callout_sub'], 'fail')
    # S/A feed recommendations; the candidate pool feeds decision nodes.
    s.path([(1210, 182), (1240, 182), (1240, 400), (260, 400), (260, 468)], '#2E7D32', dash='5,4')
    s.path([(790, 224), (790, 400), (260, 400)], '#2E7D32', dash='5,4')
    s.arrow(488, 520, 452, 520, '#6B7280')
    # Kvasir writes B-tier traces; adoption metrics read them.
    s.path([(490, 655), (460, 655), (460, 450), (140, 450), (140, 226)], '#7E22CE', dash='5,4')
    s.edge_label(300, 442, t['traces'], '#7E22CE', 8.4)
    s.path([(790, 610), (790, 588), (1000, 588), (1000, 572)], '#6B7280', dash='4,3')
    s.text(700, 870, t['footer'], size=9.8, fill=MUTED)
    s.save(out)


T['kvasir'] = {
    'en': {
        'title': 'Kvasir: event reflux and B-tier traces',
        'subtitle': 'Canvas and executor events are compressed into deterministic symptom → root cause → countermeasure traces.',
        'sources_band': 'EVENT SOURCES',
        'canvas': 'Canvas events', 'canvas_sub': 'decision-resolved · revised\nhotspot-marked · advance',
        'exec': 'Executor results', 'exec_sub': 'Thor / Magni / Brokkr\nhermod/executor-result',
        'debug': 'Debug & upgrade events', 'debug_sub': 'debug-reported · debug-confirmed\nupgrade apply / defer',
        'norm_band': 'NORMALIZE · COMPRESS · PERSIST',
        'n1': 'Normalize', 'n1_sub': 'event type · action\ncanvas · executor · tool',
        'n2': 'Compress', 'n2_sub': 'symptom → root cause\n→ countermeasure',
        'n3': 'B-tier trace', 'n3_sub': 'refs.field · optionId · caseId\ntier B · timestamp',
        'store': 'JSONL store', 'store_sub': '$DSH_HOME/kvasir-traces.jsonl\nlocal only',
        'store_band': 'LOCAL TRACE STORE',
        'search': 'Read-only search', 'search_sub': 'stage · field · code\nexecutor · tool',
        'promote': 'Mimir promotion', 'promote_sub': 'B→P thresholds\nhuman P→A review',
        'footer': 'Kvasir never promotes and never writes recommendations · it only emits B-tier traces for later review',
    },
    'zh': {
        'title': 'Kvasir：事件回流与 B 级留痕',
        'subtitle': '画布与执行器事件被压缩为确定性的“症状 → 根因 → 对策”留痕。',
        'sources_band': '事件来源',
        'canvas': '画布事件', 'canvas_sub': 'decision-resolved · revised\nhotspot-marked · advance',
        'exec': '执行器结果', 'exec_sub': 'Thor / Magni / Brokkr\nhermod/executor-result',
        'debug': '调试与升级事件', 'debug_sub': 'debug-reported · debug-confirmed\nupgrade apply / defer',
        'norm_band': '归一化 · 压缩 · 持久化',
        'n1': '归一化', 'n1_sub': '事件类型 · action\n画布 · 执行器 · 工具',
        'n2': '压缩', 'n2_sub': '症状 → 根因\n→ 对策',
        'n3': 'B 级留痕', 'n3_sub': 'refs.field · optionId · caseId\ntier B · 时间戳',
        'store': 'JSONL 存储', 'store_sub': '$DSH_HOME/kvasir-traces.jsonl\n仅本地',
        'store_band': '本地留痕存储',
        'search': '只读检索', 'search_sub': 'stage · field · code\nexecutor · tool',
        'promote': 'Mimir 晋升', 'promote_sub': 'B→P 阈值\nP→A 人工审核',
        'footer': 'Kvasir 不做晋升、不写推荐 · 只产出 B 级留痕供后续审核',
    },
    'fr': {
        'title': 'Kvasir : reflux d’événements et traces de niveau B',
        'subtitle': 'Les événements du canevas et des exécuteurs sont compressés en traces déterministes symptôme → cause → contre-mesure.',
        'sources_band': 'SOURCES D’ÉVÉNEMENTS',
        'canvas': 'Événements canevas', 'canvas_sub': 'decision-resolved · revised\nhotspot-marked · advance',
        'exec': 'Résultats d’exécuteurs', 'exec_sub': 'Thor / Magni / Brokkr\nhermod/executor-result',
        'debug': 'Événements debug & upgrade', 'debug_sub': 'debug-reported · debug-confirmed\nupgrade apply / defer',
        'norm_band': 'NORMALISER · COMPRESSER · PERSISTER',
        'n1': 'Normaliser', 'n1_sub': 'type d’événement · action\ncanevas · exécuteur · outil',
        'n2': 'Compresser', 'n2_sub': 'symptôme → cause\n→ contre-mesure',
        'n3': 'Trace niveau B', 'n3_sub': 'refs.field · optionId · caseId\ntier B · horodatage',
        'store': 'Stockage JSONL', 'store_sub': '$DSH_HOME/kvasir-traces.jsonl\nlocal uniquement',
        'store_band': 'STOCKAGE LOCAL',
        'search': 'Recherche en lecture seule', 'search_sub': 'stage · field · code\nexecutor · tool',
        'promote': 'Promotion Mimir', 'promote_sub': 'seuils B→P\nrevue humaine P→A',
        'footer': 'Kvasir ne promeut jamais et n’écrit aucune recommandation · il émet seulement des traces de niveau B',
    },
}


def diagram_kvasir(lang, out):
    t = T['kvasir'][lang]
    s = Svg(1400, 800)
    s.text(700, 34, t['title'], size=18, weight='700')
    s.text(700, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 92, 1300, 210, t['sources_band'])
    s.box(80, 126, 380, 90, t['canvas'], t['canvas_sub'], 'ui')
    s.box(500, 126, 380, 90, t['exec'], t['exec_sub'], 'executor')
    s.box(920, 126, 400, 90, t['debug'], t['debug_sub'], 'gate')

    s.band(50, 330, 1300, 200, t['norm_band'], label_y=516)
    s.box(80, 364, 340, 104, t['n1'], t['n1_sub'], 'stage')
    s.box(460, 364, 380, 104, t['n2'], t['n2_sub'], 'knowledge')
    s.box(880, 364, 440, 104, t['n3'], t['n3_sub'], 'knowledge')
    s.path([(270, 216), (270, 340)], '#7E22CE', marker=None)
    s.path([(690, 216), (690, 340)], '#7E22CE', marker=None)
    s.path([(1140, 216), (1140, 340)], '#7E22CE', marker=None)
    s.path([(1140, 340), (250, 340)], '#7E22CE', marker=None)
    s.arrow(250, 340, 250, 362, '#7E22CE')
    s.arrow(420, 416, 458, 416, '#7E22CE')
    s.arrow(840, 416, 878, 416, '#7E22CE')

    s.band(50, 570, 1300, 150, t['store_band'])
    s.box(80, 598, 380, 96, t['store'], t['store_sub'], 'storage')
    s.box(500, 598, 380, 96, t['search'], t['search_sub'], 'stage')
    s.box(920, 598, 400, 96, t['promote'], t['promote_sub'], 'knowledge')
    s.path([(1100, 468), (1100, 548), (250, 548), (250, 596)], '#2E7D32')
    s.arrow(460, 646, 498, 646, '#6B7280')
    s.arrow(880, 646, 918, 646, '#7E22CE', dash='4,3')
    s.text(700, 770, t['footer'], size=9.8, fill=MUTED)
    s.save(out)


T['heimdall'] = {
    'en': {
        'title': 'Heimdall: gates, evidence and canvas state',
        'subtitle': 'The orchestrator owns the stage machine, deterministic evidence checks, CCS decisions and revision-safe persistence.',
        'state_band': 'CANVAS STATE MACHINE',
        'draft': 'Draft', 'draft_sub': 'editable · decisions open',
        'proposed': 'Proposed', 'proposed_sub': 'gate passed\nawaiting acceptance',
        'accepted': 'Accepted', 'accepted_sub': 'design approved',
        'rejected': 'Rejected', 'rejected_sub': 'design declined',
        'advance': 'advance_stage', 'accept': 'accept', 'reject': 'reject', 'edit': 'any edit reopens Draft',
        'gate_band': 'GATE EXECUTION · hermod_advance_stage',
        'adv': 'advance_stage()', 'adv_sub': 'stage + contract\nrevision CAS',
        'fields': 'Required fields', 'fields_sub': 'contract schema\npath / evidence fields',
        'exec': 'Executor evidence', 'exec_sub': 'ERC · DRC · geometry\nFEA · thermal · firmware',
        'result': 'Evidence envelope', 'result_sub': 'passed · evidence\nerrors · details',
        'pass': 'PASS', 'pass_sub': 'advance stage\npersist gate report',
        'fail': 'FAIL', 'fail_sub': 'block · Critical hotspot\nstructured errors',
        'clarify': 'CLARIFY', 'clarify_sub': 'decision node · 2–4 options\nrecommendation · free text',
        'ev1': 'ERC · DRC', 'ev2': 'geometry · FEA', 'ev3': 'thermal · tolerance', 'ev4': 'firmware · DC',
        'persist_band': 'PERSISTENCE & REALTIME SYNC',
        'store': 'CanvasStore', 'store_sub': 'revision CAS · state machine\nin-memory snapshot',
        'file': 'JSON backend', 'file_sub': 'atomic write\n.bak rotation',
        'sqlite': 'SQLite backend', 'sqlite_sub': 'WAL · BEGIN IMMEDIATE\nrow-level CAS',
        'watch': 'Sync & watch', 'watch_sub': 'syncFromPersistence\ncanvas.watch / SSE events',
        'migration': 'JSON → SQLite migration', 'backup': 'VACUUM INTO backup', 'diag': 'diagnostics bundle',
        'footer': 'Missing evidence is never silently released · read-only projections never write a revision',
    },
    'zh': {
        'title': 'Heimdall：门禁、证据与画布状态',
        'subtitle': '编排层负责阶段状态机、确定性证据检查、CCS 决策与 revision 安全的持久化。',
        'state_band': '画布状态机',
        'draft': 'Draft', 'draft_sub': '可编辑 · 决策未决',
        'proposed': 'Proposed', 'proposed_sub': '门禁通过\n等待接受',
        'accepted': 'Accepted', 'accepted_sub': '设计已接受',
        'rejected': 'Rejected', 'rejected_sub': '设计已拒绝',
        'advance': 'advance_stage', 'accept': '接受', 'reject': '拒绝', 'edit': '任何修改打回 Draft',
        'gate_band': '门禁执行 · hermod_advance_stage',
        'adv': 'advance_stage()', 'adv_sub': '阶段 + 契约\nrevision CAS',
        'fields': '必填字段', 'fields_sub': '契约 Schema\n路径 / 证据字段',
        'exec': '执行器证据', 'exec_sub': 'ERC · DRC · 几何\nFEA · 热 · 固件',
        'result': '证据信封', 'result_sub': 'passed · evidence\nerrors · details',
        'pass': 'PASS', 'pass_sub': '推进阶段\n持久化门禁报告',
        'fail': 'FAIL', 'fail_sub': '阻断 · Critical 热点\n结构化错误',
        'clarify': 'CLARIFY', 'clarify_sub': '决策节点 · 2–4 个选项\n推荐 · 自由输入',
        'ev1': 'ERC · DRC', 'ev2': '几何 · FEA', 'ev3': '热 · 公差', 'ev4': '固件 · DC',
        'persist_band': '持久化与实时同步',
        'store': 'CanvasStore', 'store_sub': 'revision CAS · 状态机\n内存快照',
        'file': 'JSON 后端', 'file_sub': '原子写入\n.bak 轮换',
        'sqlite': 'SQLite 后端', 'sqlite_sub': 'WAL · BEGIN IMMEDIATE\n按行 CAS',
        'watch': '同步与监听', 'watch_sub': 'syncFromPersistence\ncanvas.watch / SSE 事件',
        'migration': 'JSON → SQLite 迁移', 'backup': 'VACUUM INTO 备份', 'diag': '诊断包',
        'footer': '缺失证据绝不静默放行 · 只读投影不写 revision',
    },
    'fr': {
        'title': 'Heimdall : portes, preuves et état du canevas',
        'subtitle': 'L’orchestrateur possède la machine d’étapes, les contrôles de preuve déterministes, les décisions CCS et la persistance sûre en révision.',
        'state_band': 'MACHINE À ÉTATS DU CANEVAS',
        'draft': 'Draft', 'draft_sub': 'modifiable · décisions ouvertes',
        'proposed': 'Proposed', 'proposed_sub': 'porte franchie\nen attente d’acceptation',
        'accepted': 'Accepted', 'accepted_sub': 'conception approuvée',
        'rejected': 'Rejected', 'rejected_sub': 'conception refusée',
        'advance': 'advance_stage', 'accept': 'accepter', 'reject': 'rejeter', 'edit': 'toute modification rouvre Draft',
        'gate_band': 'EXÉCUTION DE PORTE · hermod_advance_stage',
        'adv': 'advance_stage()', 'adv_sub': 'étape + contrat\nCAS de révision',
        'fields': 'Champs requis', 'fields_sub': 'schéma du contrat\nchemins / champs de preuve',
        'exec': 'Preuves d’exécuteur', 'exec_sub': 'ERC · DRC · géométrie\nFEA · thermique · micrologiciel',
        'result': 'Enveloppe de preuve', 'result_sub': 'passed · evidence\nerrors · details',
        'pass': 'PASS', 'pass_sub': 'étape validée\nrapport de porte persisté',
        'fail': 'FAIL', 'fail_sub': 'blocage · point Critical\nerreurs structurées',
        'clarify': 'CLARIFY', 'clarify_sub': 'nœud de décision · 2–4 options\nrecommandation · texte libre',
        'ev1': 'ERC · DRC', 'ev2': 'géométrie · FEA', 'ev3': 'thermique · tolérance', 'ev4': 'micrologiciel · DC',
        'persist_band': 'PERSISTANCE & SYNCHRONISATION TEMPS RÉEL',
        'store': 'CanvasStore', 'store_sub': 'CAS de révision · machine à états\ninstantané en mémoire',
        'file': 'Backend JSON', 'file_sub': 'écriture atomique\nrotation .bak',
        'sqlite': 'Backend SQLite', 'sqlite_sub': 'WAL · BEGIN IMMEDIATE\nCAS par ligne',
        'watch': 'Sync & veille', 'watch_sub': 'syncFromPersistence\ncanvas.watch / événements SSE',
        'migration': 'Migration JSON → SQLite', 'backup': 'Sauvegarde VACUUM INTO', 'diag': 'Paquet de diagnostic',
        'footer': 'Une preuve manquante n’est jamais libérée silencieusement · les projections en lecture seule n’écrivent aucune révision',
    },
}


def diagram_heimdall(lang, out):
    t = T['heimdall'][lang]
    s = Svg(1500, 970)
    s.text(750, 34, t['title'], size=18, weight='700')
    s.text(750, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 86, 1400, 200, t['state_band'])
    s.box(80, 122, 240, 76, t['draft'], t['draft_sub'], 'neutral')
    s.box(390, 122, 240, 76, t['proposed'], t['proposed_sub'], 'stage')
    s.box(700, 122, 240, 76, t['accepted'], t['accepted_sub'], 'pass')
    s.box(1010, 122, 300, 76, t['rejected'], t['rejected_sub'], 'fail')
    s.arrow(322, 160, 388, 160, '#2F6DB5')
    s.edge_label(355, 150, t['advance'], '#2F6DB5', 8.2)
    s.arrow(632, 160, 698, 160, '#2E7D32')
    s.edge_label(665, 150, t['accept'], '#2E7D32', 8.4)
    s.path([(510, 198), (510, 246), (1160, 246), (1160, 200)], '#C62828')
    s.edge_label(900, 238, t['reject'], '#C62828', 8.4)
    s.path([(820, 198), (820, 222), (200, 222), (200, 200)], '#6B7280', dash='5,3')
    s.path([(1160, 198), (1160, 266), (240, 266), (240, 200)], '#6B7280', dash='5,3')
    s.edge_label(540, 214, t['edit'], '#6B7280', 8.4)

    s.band(50, 318, 1400, 330, t['gate_band'])
    s.box(80, 352, 320, 88, t['adv'], t['adv_sub'], 'gate')
    s.box(440, 352, 300, 88, t['fields'], t['fields_sub'], 'stage')
    s.box(780, 352, 300, 88, t['exec'], t['exec_sub'], 'executor')
    s.box(1120, 352, 300, 88, t['result'], t['result_sub'], 'stage')
    s.arrow(400, 396, 438, 396, '#C77700')
    s.arrow(740, 396, 778, 396, '#C2410C')
    s.arrow(1080, 396, 1118, 396, '#2E7D32')
    s.path([(1270, 440), (1270, 470), (230, 470)], '#4B5563', marker=None)
    s.arrow(230, 470, 230, 488, '#2E7D32')
    s.arrow(580, 470, 580, 488, '#C62828')
    s.arrow(950, 470, 950, 488, '#C77700')
    s.box(80, 490, 300, 84, t['pass'], t['pass_sub'], 'pass')
    s.box(420, 490, 320, 84, t['fail'], t['fail_sub'], 'fail')
    s.box(780, 490, 340, 84, t['clarify'], t['clarify_sub'], 'warn')
    s.chip(1150, 486, 270, 34, t['ev1'], 'neutral', 9.4)
    s.chip(1150, 526, 270, 34, t['ev2'], 'neutral', 9.4)
    s.chip(1150, 566, 270, 34, t['ev3'], 'neutral', 9.4)
    s.chip(1150, 606, 270, 34, t['ev4'], 'neutral', 9.4)

    s.band(50, 676, 1400, 200, t['persist_band'])
    s.box(80, 706, 320, 96, t['store'], t['store_sub'], 'storage')
    s.box(440, 706, 240, 96, t['file'], t['file_sub'], 'stage')
    s.box(720, 706, 280, 96, t['sqlite'], t['sqlite_sub'], 'stage')
    s.box(1040, 706, 380, 96, t['watch'], t['watch_sub'], 'ui')
    s.arrow(400, 754, 438, 754, '#2E7D32')
    s.path([(400, 774), (420, 774), (420, 814), (720, 814), (720, 804)], '#2E7D32')
    s.arrow(1000, 754, 1038, 754, '#2E7D32')
    s.chip(80, 822, 250, 32, t['migration'], 'neutral', 9.0)
    s.chip(350, 822, 250, 32, t['backup'], 'neutral', 9.0)
    s.chip(620, 822, 250, 32, t['diag'], 'neutral', 9.0)
    s.text(750, 946, t['footer'], size=9.8, fill=MUTED)
    s.save(out)


T['bundle'] = {
    'en': {
        'title': 'Hermod Bundle: local pre-release assembly',
        'subtitle': 'Eight tarballs, one profile, seven Cordis plugins — installed without a registry and verified locally.',
        'pkg_band': 'TARBALLS · LOCAL PRE-RELEASE',
        'install': 'install-beta', 'install_sub': 'merge profile manifest\npnpm.overrides pin tarballs',
        'profile': 'DSH profile', 'profile_sub': 'hermod profile · patch\n+ overrides',
        'dsh': 'DSH 0.2.2-rc.5', 'dsh_sub': 'Cordis runtime\nauthenticated web',
        'plugins_band': 'RUNTIME PLUGINS · CORDIS',
        'checks_band': 'COLD-START CHECKS',
        'doctor': 'doctor', 'sample': 'sample', 'acceptance': 'acceptance', 'validate': 'bundle validate',
        'footer': 'No package is fetched from npm during the beta · local tarballs are installed with explicit version ranges',
    },
    'zh': {
        'title': 'Hermod Bundle：本地预发布装配',
        'subtitle': '八个 tarball、一个 profile、七个 Cordis 插件——无需 registry，本地完成安装与验证。',
        'pkg_band': 'TARBALL · 本地预发布',
        'install': 'install-beta', 'install_sub': '合并 profile manifest\npnpm.overrides 钉住 tarball',
        'profile': 'DSH profile', 'profile_sub': 'hermod profile · patch\n+ overrides',
        'dsh': 'DSH 0.2.2-rc.5', 'dsh_sub': 'Cordis 运行时\n认证 Web',
        'plugins_band': '运行时插件 · CORDIS',
        'checks_band': '冷启动检查',
        'doctor': 'doctor', 'sample': 'sample', 'acceptance': 'acceptance', 'validate': 'bundle validate',
        'footer': '内测不从 npm 拉取包 · 本地 tarball 通过显式版本范围安装',
    },
    'fr': {
        'title': 'Bundle Hermod : assemblage local de préversion',
        'subtitle': 'Huit archives, un profil, sept plugins Cordis — installés sans registre et vérifiés localement.',
        'pkg_band': 'ARCHIVES · PRÉVERSION LOCALE',
        'install': 'install-beta', 'install_sub': 'fusionner le manifeste de profil\npnpm.overrides épingle les archives',
        'profile': 'Profil DSH', 'profile_sub': 'profil hermod · patch\n+ overrides',
        'dsh': 'DSH 0.2.2-rc.5', 'dsh_sub': 'runtime Cordis\nweb authentifié',
        'plugins_band': 'PLUGINS D’EXÉCUTION · CORDIS',
        'checks_band': 'CONTRÔLES DE DÉMARRAGE À FROID',
        'doctor': 'doctor', 'sample': 'sample', 'acceptance': 'acceptance', 'validate': 'bundle validate',
        'footer': 'Aucun paquet npm n’est téléchargé pendant la bêta · les archives locales utilisent des plages de versions explicites',
    },
}


def diagram_bundle(lang, out):
    t = T['bundle'][lang]
    s = Svg(1400, 950)
    s.text(700, 34, t['title'], size=18, weight='700')
    s.text(700, 58, t['subtitle'], size=11.5, fill=MUTED)
    s.band(50, 92, 720, 250, t['pkg_band'])
    packages = ['dsh-hermod', 'heimdall', 'thor', 'magni', 'brokkr', 'mimir', 'kvasir', 'canvas']
    for index, name in enumerate(packages):
        col, row = index % 2, index // 2
        s.chip(70 + col * 340, 126 + row * 52, 320, 42,
               name if name == 'dsh-hermod' else 'dsh-hermod-' + name, 'neutral', 10.0)
    s.box(800, 140, 280, 110, t['install'], t['install_sub'], 'gate')
    s.arrow(770, 195, 798, 195, '#C77700')
    s.box(800, 290, 280, 100, t['profile'], t['profile_sub'], 'storage')
    s.arrow(940, 250, 940, 288, '#2E7D32')
    s.box(800, 440, 280, 100, t['dsh'], t['dsh_sub'], 'ui')
    s.arrow(940, 390, 940, 438, '#00695C')

    s.band(50, 580, 1300, 230, t['plugins_band'])
    plugins = ['Heimdall', 'Thor', 'Magni', 'Brokkr', 'Mimir', 'Kvasir', 'Canvas']
    for index, name in enumerate(plugins):
        if index < 4:
            x, y = 70 + index * 310, 614
        else:
            x, y = 225 + (index - 4) * 310, 706
        s.box(x, y, 280, 76, name, None, 'ui' if name == 'Canvas' else 'stage', title_size=13)
    s.arrow(940, 540, 940, 578, '#00695C')

    s.band(50, 830, 1300, 90, t['checks_band'])
    for index, key in enumerate(('doctor', 'sample', 'acceptance', 'validate')):
        s.chip(80 + index * 315, 866, 280, 36, t[key], 'neutral', 9.8)
    s.text(700, 940, t['footer'], size=9.6, fill=MUTED)
    s.save(out)


T['canvas'] = {
    'en': {
        'title': 'Hermod Canvas: engineering workspace data flow',
        'subtitle': 'One graph workspace, one selection model, deterministic projections and revision-safe mutations.',
        'rpc': 'Authenticated JSON-RPC · /hermod/*',
        'rpc_band': 'RPC LAYER',
        'rpc_sub': 'list · get · open · revise · gate · answer · workspace · schematic · mesh · impact · watch · events',
        'state_band': 'CLIENT STATE',
        'snap': 'CanvasSnapshot', 'snap_sub': 'revision · contract · state\ndecisions · hotspots · history',
        'ws': 'Workspace projection', 'ws_sub': '4 layers · nodes / edges\nnextActions · badges',
        'sel': 'Selection model', 'sel_sub': 'node / edge / evidence / annotation\nschematic & geometry focus',
        'mut': 'Mutations', 'mut_sub': 'CAS revision\nconflict → reload',
        'conflict': 'Conflict handling', 'conflict_sub': 'reload authoritative snapshot\nprompt retry',
        'sync': 'SSE sync', 'sync_sub': 'GET /hermod/events · 1 s server check\ncanvas.watch fallback · 2 s retry',
        'lens': 'Stage lens', 'lens_sub': 'filter / color only\nnever calls open or gate',
        'store': 'Local persistence', 'store_sub': 'JSON / SQLite\n$DSH_HOME',
        'views_band': 'VIEWS & INSPECTOR',
        'graph': 'Graph view', 'graph_sub': 'layout · pan / zoom · minimap\nkeyboard · search',
        'inspector': 'Inspector tabs', 'inspector_sub': 'requirements · contract · selection\nBOM · evidence · drawings · debug',
        'drawers': 'Drawing drawers', 'drawers_sub': 'schematic SVG · 3D STEP mesh\nPCB top view',
        'knowledge': 'Knowledge panel', 'knowledge_sub': 'adoption metrics\nread-only',
        'evidence': 'Evidence ↔ geometry', 'evidence_sub': 'interferenceRegions · DRC points\nhighlight & focus · source banner',
        'queue': 'Mutation queue', 'queue_sub': 'serial writes · latest revision\nno parallel generation',
        'note': 'Artifact status', 'note_sub': 'planned · ready · failed\nnext action',
        'feedback_band': 'REALTIME FEEDBACK & RECOVERY',
        'watch': 'GET /hermod/events', 'watch_sub': 'SSE push · local write wakes waiters · external revision within 1 s\nadopt newer revision · refresh workspace and canvas list · canvas.watch fallback',
        'footer': 'Read-only projections never write a revision · every mutation returns the authoritative snapshot',
    },
    'zh': {
        'title': 'Hermod 画布：工程工作区数据流',
        'subtitle': '单一图工作区、单一选择模型、确定性投影与 revision 安全的写操作。',
        'rpc': '认证 JSON-RPC · /hermod/*',
        'rpc_band': 'RPC 层',
        'rpc_sub': 'list · get · open · revise · gate · answer · workspace · schematic · mesh · impact · watch · events',
        'state_band': '客户端状态',
        'snap': 'CanvasSnapshot', 'snap_sub': 'revision · 契约 · 状态\n决策 · 热点 · 历史',
        'ws': '工作区投影', 'ws_sub': '四层 · 节点 / 边\nnextActions · 徽标',
        'sel': '选择模型', 'sel_sub': '节点 / 边 / 证据 / 注记\n原理图与几何聚焦',
        'mut': '写操作', 'mut_sub': 'CAS revision\n冲突 → 重载',
        'conflict': '冲突处理', 'conflict_sub': '重载权威快照\n提示重试',
        'sync': 'SSE 同步', 'sync_sub': 'GET /hermod/events · 服务端 1 秒检测\ncanvas.watch 回退 · 断线 2 秒重试',
        'lens': '阶段镜头', 'lens_sub': '仅过滤/着色\n不调用 open 或 gate',
        'store': '本地持久化', 'store_sub': 'JSON / SQLite\n$DSH_HOME',
        'views_band': '视图与 INSPECTOR',
        'graph': '图视图', 'graph_sub': '布局 · 平移/缩放 · 缩略图\n键盘 · 搜索',
        'inspector': 'Inspector 标签', 'inspector_sub': '需求 · 契约 · 选型\nBOM · 证据 · 图纸 · 调试',
        'drawers': '图纸抽屉', 'drawers_sub': '原理图 SVG · 3D STEP 网格\nPCB 顶视',
        'knowledge': '知识面板', 'knowledge_sub': '采纳度量\n只读',
        'evidence': '证据 ↔ 几何', 'evidence_sub': 'interferenceRegions · DRC 点\n高亮聚焦 · 来源横幅',
        'queue': '写操作队列', 'queue_sub': '串行写入 · 最新 revision\n不并行生成',
        'note': '产物状态', 'note_sub': 'planned · ready · failed\n下一动作',
        'feedback_band': '实时反馈与恢复',
        'watch': 'GET /hermod/events', 'watch_sub': 'SSE 推送 · 本地写入立即唤醒 · 外部 revision 1 秒内检测\n采纳更高 revision · 刷新工作区与画布列表 · canvas.watch 回退',
        'footer': '只读投影不写 revision · 每个写操作返回权威快照',
    },
    'fr': {
        'title': 'Canevas Hermod : flux de données de l’espace d’ingénierie',
        'subtitle': 'Un espace graphique, un modèle de sélection, des projections déterministes et des mutations sûres en révision.',
        'rpc': 'JSON-RPC authentifié · /hermod/*',
        'rpc_band': 'COUCHE RPC',
        'rpc_sub': 'list · get · open · revise · gate · answer · workspace · schematic · mesh · impact · watch · events',
        'state_band': 'ÉTAT CLIENT',
        'snap': 'CanvasSnapshot', 'snap_sub': 'révision · contrat · état\ndécisions · risques · historique',
        'ws': 'Projection d’espace', 'ws_sub': '4 couches · nœuds / arêtes\nnextActions · badges',
        'sel': 'Modèle de sélection', 'sel_sub': 'nœud / arête / preuve / annotation\nfocus schéma & géométrie',
        'mut': 'Mutations', 'mut_sub': 'CAS de révision\nconflit → rechargement',
        'conflict': 'Gestion des conflits', 'conflict_sub': 'recharger l’instantané autoritaire\ninviter à réessayer',
        'sync': 'Sync SSE', 'sync_sub': 'GET /hermod/events · contrôle serveur 1 s\nrepli canvas.watch · reprise après 2 s',
        'lens': 'Lentille d’étape', 'lens_sub': 'filtre / couleur uniquement\nn’appelle jamais open ou gate',
        'store': 'Persistance locale', 'store_sub': 'JSON / SQLite\n$DSH_HOME',
        'views_band': 'VUES & INSPECTOR',
        'graph': 'Vue graphe', 'graph_sub': 'layout · pan / zoom · mini-carte\nclavier · recherche',
        'inspector': 'Onglets Inspector', 'inspector_sub': 'besoins · contrat · sélection\nBOM · preuves · plans · debug',
        'drawers': 'Tiroirs de plans', 'drawers_sub': 'SVG schéma · maillage STEP 3D\nvue de dessus PCB',
        'knowledge': 'Panneau connaissances', 'knowledge_sub': 'métriques d’adoption\nlecture seule',
        'evidence': 'Preuve ↔ géométrie', 'evidence_sub': 'interferenceRegions · points DRC\nsurbrillance & focus · bandeau source',
        'queue': 'File de mutations', 'queue_sub': 'écritures série · dernière révision\npas de génération parallèle',
        'note': 'État des artefacts', 'note_sub': 'planned · ready · failed\naction suivante',
        'feedback_band': 'RETOUR TEMPS RÉEL & RÉCUPÉRATION',
        'watch': 'GET /hermod/events', 'watch_sub': 'push SSE · une écriture locale réveille les attentes · révision externe en 1 s\nadopter la révision récente · rafraîchir l’espace et la liste · repli canvas.watch',
        'footer': 'Les projections en lecture seule n’écrivent aucune révision · chaque mutation renvoie l’instantané autoritaire',
    },
}


def diagram_canvas(lang, out):
    t = T['canvas'][lang]
    s = Svg(1500, 950)
    s.text(750, 34, t['title'], size=18, weight='700')
    s.text(750, 58, t['subtitle'], size=11.5, fill=MUTED)

    s.band(50, 90, 1400, 110, t['rpc_band'])
    s.box(80, 114, 1340, 60, t['rpc'], t['rpc_sub'], 'ui', title_size=12.5, sub_size=9.8)
    s.arrow(240, 174, 240, 256, '#00695C')

    s.band(50, 232, 1400, 240, t['state_band'])
    s.box(80, 258, 320, 102, t['snap'], t['snap_sub'], 'storage')
    s.box(430, 258, 340, 102, t['ws'], t['ws_sub'], 'stage')
    s.box(800, 258, 320, 102, t['sel'], t['sel_sub'], 'knowledge')
    s.box(1150, 258, 280, 102, t['mut'], t['mut_sub'], 'gate')
    s.arrow(400, 309, 428, 309, '#2E7D32')
    s.arrow(770, 309, 798, 309, '#7E22CE')
    s.box(80, 388, 320, 64, t['conflict'], t['conflict_sub'], 'fail')
    s.box(430, 388, 340, 64, t['sync'], t['sync_sub'], 'ui')
    s.box(800, 388, 320, 64, t['lens'], t['lens_sub'], 'neutral')
    s.box(1150, 388, 280, 64, t['store'], t['store_sub'], 'storage')

    s.band(50, 500, 1400, 250, t['views_band'])
    s.box(80, 530, 320, 100, t['graph'], t['graph_sub'], 'stage')
    s.box(430, 530, 380, 100, t['inspector'], t['inspector_sub'], 'gate')
    s.box(840, 530, 300, 100, t['drawers'], t['drawers_sub'], 'ui')
    s.box(1170, 530, 260, 100, t['knowledge'], t['knowledge_sub'], 'knowledge')
    s.box(80, 658, 500, 70, t['evidence'], t['evidence_sub'], 'fail')
    s.box(610, 658, 400, 70, t['queue'], t['queue_sub'], 'neutral')
    s.box(1040, 658, 390, 70, t['note'], t['note_sub'], 'neutral')
    s.path([(600, 360), (600, 376), (410, 376), (410, 510), (300, 510), (300, 528)], '#2F6DB5')
    s.path([(960, 360), (960, 376), (1135, 376), (1135, 510), (620, 510), (620, 528)], '#7E22CE')
    s.arrow(400, 580, 428, 580, '#6B7280')
    s.arrow(810, 580, 838, 580, '#6B7280')

    s.band(50, 780, 1400, 120, t['feedback_band'])
    s.box(80, 808, 1340, 72, t['watch'], t['watch_sub'], 'ui')
    s.path([(80, 844), (58, 844), (58, 320), (78, 320)], '#00695C', dash='5,4')
    s.text(750, 930, t['footer'], size=9.8, fill=MUTED)
    s.save(out)


def main():
    parser = argparse.ArgumentParser(
        description='Generate the 30 Hermod architecture SVGs (10 topics x EN/ZH/FR).'
    )
    parser.add_argument(
        '--root',
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help='Multi-repo workspace root (default: the repository that contains .github)',
    )
    root = parser.parse_args().root.resolve()
    org_dir = root / '.github/docs/diagrams'
    for lang in ('en', 'zh', 'fr'):
        diagram_global(lang, org_dir / f'global-loop.{lang}.svg')
        diagram_runtime(lang, org_dir / f'runtime-architecture.{lang}.svg')
        diagram_thor(lang, root / f'dsh-hermod-thor/docs/diagrams/electrical-pipeline.{lang}.svg')
        diagram_magni(lang, root / f'dsh-hermod-magni/docs/diagrams/mechanical-pipeline.{lang}.svg')
        diagram_brokkr(lang, root / f'dsh-hermod-brokkr/docs/diagrams/firmware-pipeline.{lang}.svg')
        diagram_mimir(lang, root / f'dsh-hermod-mimir/docs/diagrams/knowledge-flywheel.{lang}.svg')
        diagram_kvasir(lang, root / f'dsh-hermod-kvasir/docs/diagrams/reflux-flow.{lang}.svg')
        diagram_heimdall(lang, root / f'dsh-hermod-heimdall/docs/diagrams/gate-flow.{lang}.svg')
        diagram_bundle(lang, root / f'dsh-hermod/docs/diagrams/bundle-assembly.{lang}.svg')
        diagram_canvas(lang, root / f'dsh-hermod-canvas/docs/diagrams/workspace-flow.{lang}.svg')
    print('generated all diagrams')


if __name__ == '__main__':
    main()

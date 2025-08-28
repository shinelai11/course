#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

OUTPUT = Path('/workspace/指标逻辑梳理模板.xlsx')

# Minimal XLSX from scratch with sharedStrings and sheet data.
SHEETS = [
    ('填写说明', ['章节', '填写要点'], [
        ['目录', '登记模块/主题域、表/接口、负责人、优先级与状态'],
        ['口径总览', '概述业务口径、统计范围/粒度与时间口径，记录启停时间'],
        ['指标清单', '维护指标基础属性与是否核心'],
        ['指标逻辑', '清晰给出口径、SQL片段、对象、维度、过滤与依赖'],
        ['口径依赖', '标注依赖类型与影响评估，识别强依赖'],
        ['口径字典', '沉淀术语定义、同义词与取值范围'],
        ['维度与枚举', '维护维度层级与码表枚举'],
        ['数据源与映射', '记录字段类型、值域、清洗规则、主键与增量策略'],
        ['口径变更记录', '逐次记录变更点、影响与重算范围'],
        ['数质校验', '设置阈值、检查SQL、执行频率与告警'],
        ['发布与SLA', '明确调度频率、SLA与下游消费方和订阅渠道'],
    ]),
    ('目录', ['模块','主题域','表/接口','负责人','优先级','状态','备注'], []),
    ('口径总览', ['指标名称','英文名','归属主题域','业务口径概述','统计范围','统计粒度','时间口径','口径变更记录','启用日期','废止日期','备注'], []),
    ('指标清单', ['指标名称','英文名','指标分类','口径版本','口径编号','口径来源','是否核心指标','负责人','使用频率','数据敏感级别','备注'], []),
    ('指标逻辑', ['指标名称','指标唯一编码','计算口径（中文）','计算公式（伪代码/SQL片段）','统计对象定义','维度说明','过滤条件','业务规则/例外','口径依赖的上游指标/维度','指标口径变更点','取数优先级与回填策略','产出表位置（库.表）','更新周期','延迟SLA','数据质量校验规则','口径负责人','口径评审结论','备注'], []),
    ('口径依赖', ['下游指标','依赖类型','依赖对象（指标/维度/表）','依赖对象标识','依赖说明','变更影响评估','是否强依赖','备注'], []),
    ('口径字典', ['术语/口径名','英文名','分类','定义','取值范围','同义词/别名','反义词','相关指标','备注'], []),
    ('维度与枚举', ['维度名','维度英文名','层级结构','枚举项/代码','枚举含义','是否可扩展','主数据来源','备注'], []),
    ('数据源与映射', ['源系统','源表/接口','字段名','字段类型','值域/码表','清洗/标准化规则','去重规则','主键/唯一键','分区键','增量策略','数据落地表','备注'], []),
    ('口径变更记录', ['变更日期','变更人','变更单/需求单','变更内容概述','影响范围','回溯处理方案','是否需要重算','重算范围/时间','生产变更窗口','评审结论','备注'], []),
    ('数质校验', ['规则ID','指标/表','检查类型','规则描述','阈值/容忍度','检查SQL','执行频率','告警级别','责任人','处置SOP','备注'], []),
    ('发布与SLA', ['指标/主题','产出表','调度频率','SLA时间点','依赖上游任务','失败重试策略','下游消费方','订阅渠道','发布负责人','备注'], []),
]


def build_shared_strings(strings):
    items = ''.join(f'<si><t>{escape(s)}</t></si>' for s in strings)
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(strings)}" uniqueCount="{len(strings)}">{items}</sst>'


def cell_ref(row, col):
    letters = ''
    while col:
        col, rem = divmod(col-1, 26)
        letters = chr(65+rem) + letters
    return f'{letters}{row}'


def build_sheet_xml(sheet_idx, header, rows, sst_map):
    # Sheet data: first row headers, then rows
    cels = []
    # header row (bold style not applied in minimal version)
    r = 1
    for c, text in enumerate(header, start=1):
        idx = sst_map[text]
        cels.append(f'<c r="{cell_ref(r,c)}" t="s"><v>{idx}</v></c>')
    # data
    for ridx, row in enumerate(rows, start=2):
        for c, text in enumerate(row, start=1):
            idx = sst_map[text]
            cels.append(f'<c r="{cell_ref(ridx,c)}" t="s"><v>{idx}</v></c>')
    # group by row
    rows_xml = []
    max_col = len(header) if header else 1
    max_row = 1 + len(rows)
    # Create row-wise structure fast
    pos = 0
    # header
    header_cells = cels[:len(header)]
    rows_xml.append(f'<row r="1">{"".join(header_cells)}</row>')
    # data
    for ridx, row in enumerate(rows, start=2):
        cnt = len(row)
        cur = []
        for c in range(cnt):
            cur.append(cels[len(header) + pos])
            pos += 1
        rows_xml.append(f'<row r="{ridx}">{"".join(cur)}</row>')
    sheet = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheetData>{"".join(rows_xml)}</sheetData></worksheet>'
    return sheet


def main():
    # Collect all shared strings
    all_strings = []
    for _, header, rows in SHEETS:
        all_strings.extend(header)
        for row in rows:
            all_strings.extend(row)
    # de-dup preserving order
    seen = {}
    uniq = []
    for s in all_strings:
        if s not in seen:
            seen[s] = len(seen)
            uniq.append(s)
    sst = build_shared_strings(uniq)

    # Build sheet xmls
    sheet_xmls = []
    for i, (name, header, rows) in enumerate(SHEETS, start=1):
        sheet_xmls.append(build_sheet_xml(i, header, rows, seen))

    # Build workbook and relationships
    workbook = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' + \
        ''.join(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>' for i, (name,_,_) in enumerate(SHEETS, start=1)) + \
        '</sheets></workbook>'

    wb_rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + \
        ''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(SHEETS)+1)) + \
        '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' + \
        '<Relationship Id="rIdSst" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>' + \
        '</Relationships>'

    # Minimal styles to avoid Excel warnings
    styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts><fills count="1"><fill><patternFill patternType="none"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs></styleSheet>'

    content_types = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + \
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' + \
        '<Default Extension="xml" ContentType="application/xml"/>' + \
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' + \
        ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(SHEETS)+1)) + \
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + \
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>' + \
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>' + \
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>' + \
        '</Types>'

    root_rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + \
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="/xl/workbook.xml"/>' + \
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="/docProps/core.xml"/>' + \
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="/docProps/app.xml"/>' + \
        '</Relationships>'

    core_props = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>指标逻辑梳理模板</dc:title><dc:creator>Generator</dc:creator><cp:lastModifiedBy>Generator</cp:lastModifiedBy></cp:coreProperties>'

    app_props = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>XLSX-Gen</Application></Properties>'

    with zipfile.ZipFile(OUTPUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('docProps/core.xml', core_props)
        z.writestr('docProps/app.xml', app_props)
        z.writestr('xl/workbook.xml', workbook)
        z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
        for i, xml in enumerate(sheet_xmls, start=1):
            z.writestr(f'xl/worksheets/sheet{i}.xml', xml)
        z.writestr('xl/styles.xml', styles)
        z.writestr('xl/sharedStrings.xml', sst)
    print(f'Generated: {OUTPUT}')

if __name__ == '__main__':
    main()

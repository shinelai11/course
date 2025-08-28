#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
from typing import Dict, List
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.worksheet.datavalidation import DataValidation

OUTPUT_PATH = Path('/workspace/指标逻辑梳理模板.xlsx')

SHEETS: Dict[str, List[str]] = {
    '目录': [
        '模块',
        '主题域',
        '表/接口',
        '负责人',
        '优先级',
        '状态',
        '备注',
    ],
    '口径总览': [
        '指标名称',
        '英文名',
        '归属主题域',
        '业务口径概述',
        '统计范围',
        '统计粒度',
        '时间口径',
        '口径变更记录',
        '启用日期',
        '废止日期',
        '备注',
    ],
    '指标清单': [
        '指标名称',
        '英文名',
        '指标分类',
        '口径版本',
        '口径编号',
        '口径来源',
        '是否核心指标',
        '负责人',
        '使用频率',
        '数据敏感级别',
        '备注',
    ],
    '指标逻辑': [
        '指标名称',
        '指标唯一编码',
        '计算口径（中文）',
        '计算公式（伪代码/SQL片段）',
        '统计对象定义',
        '维度说明',
        '过滤条件',
        '业务规则/例外',
        '口径依赖的上游指标/维度',
        '指标口径变更点',
        '取数优先级与回填策略',
        '产出表位置（库.表）',
        '更新周期',
        '延迟SLA',
        '数据质量校验规则',
        '口径负责人',
        '口径评审结论',
        '备注',
    ],
    '口径依赖': [
        '下游指标',
        '依赖类型',
        '依赖对象（指标/维度/表）',
        '依赖对象标识',
        '依赖说明',
        '变更影响评估',
        '是否强依赖',
        '备注',
    ],
    '口径字典': [
        '术语/口径名',
        '英文名',
        '分类',
        '定义',
        '取值范围',
        '同义词/别名',
        '反义词',
        '相关指标',
        '备注',
    ],
    '维度与枚举': [
        '维度名',
        '维度英文名',
        '层级结构',
        '枚举项/代码',
        '枚举含义',
        '是否可扩展',
        '主数据来源',
        '备注',
    ],
    '数据源与映射': [
        '源系统',
        '源表/接口',
        '字段名',
        '字段类型',
        '值域/码表',
        '清洗/标准化规则',
        '去重规则',
        '主键/唯一键',
        '分区键',
        '增量策略',
        '数据落地表',
        '备注',
    ],
    '口径变更记录': [
        '变更日期',
        '变更人',
        '变更单/需求单',
        '变更内容概述',
        '影响范围',
        '回溯处理方案',
        '是否需要重算',
        '重算范围/时间',
        '生产变更窗口',
        '评审结论',
        '备注',
    ],
    '数质校验': [
        '规则ID',
        '指标/表',
        '检查类型',
        '规则描述',
        '阈值/容忍度',
        '检查SQL',
        '执行频率',
        '告警级别',
        '责任人',
        '处置SOP',
        '备注',
    ],
    '发布与SLA': [
        '指标/主题',
        '产出表',
        '调度频率',
        'SLA时间点',
        '依赖上游任务',
        '失败重试策略',
        '下游消费方',
        '订阅渠道',
        '发布负责人',
        '备注',
    ],
}

FILL_GUIDE: List[List[str]] = [
    ['章节', '填写要点'],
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
]


def create_workbook() -> Workbook:
    wb = Workbook()
    wb.remove(wb.active)

    header_fill = PatternFill('solid', fgColor='F3F3F3')
    header_font = Font(bold=True, color='000000')
    thin = Side(style='thin', color='DDDDDD')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(vertical='center', wrap_text=True)

    ws_help = wb.create_sheet('填写说明')
    ws_help.append(FILL_GUIDE[0])
    for row in FILL_GUIDE[1:]:
        ws_help.append(row)
    style_header(ws_help, header_fill, header_font, center, border)
    ws_help.freeze_panes = 'A2'
    autosize_columns(ws_help)

    for name, headers in SHEETS.items():
        ws = wb.create_sheet(name)
        ws.append(headers)
        style_header(ws, header_fill, header_font, center, border)
        ws.freeze_panes = 'A2'
        autosize_columns(ws)

    add_list_validation(wb['指标清单'], 'G', ['是', '否'])
    add_list_validation(wb['目录'], 'F', ['未开始', '进行中', '已完成', '搁置'])
    add_list_validation(wb['目录'], 'E', ['P0', 'P1', 'P2', 'P3'])
    if '发布与SLA' in wb.sheetnames:
        add_list_validation(wb['发布与SLA'], 'C', ['小时', '日', '周', '月', '季度', '年'])

    return wb


def style_header(ws: Worksheet, header_fill: PatternFill, header_font: Font, alignment: Alignment, border: Border) -> None:
    max_col = ws.max_column
    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = alignment
        cell.border = border


def autosize_columns(ws: Worksheet, min_width: float = 12.0, max_width: float = 42.0) -> None:
    for column_cells in ws.columns:
        first_cell = column_cells[0]
        value = str(first_cell.value) if first_cell.value is not None else ''
        width = max(min_width, min(max_width, len(value) * 1.8))
        ws.column_dimensions[first_cell.column_letter].width = width


def add_list_validation(ws: Worksheet, column_letter: str, options: List[str], start_row: int = 2, end_row: int = 1000) -> None:
    dv = DataValidation(type='list', formula1='"' + ','.join(options) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    cell_range = f"{column_letter}{start_row}:{column_letter}{end_row}"
    dv.add(cell_range)


def main() -> None:
    wb = create_workbook()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_PATH)
    print(f'Generated: {OUTPUT_PATH}')


if __name__ == '__main__':
    main()

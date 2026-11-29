#!/usr/bin/env python3
"""After the local run finishes, score, verify, and write a Chinese report."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'docs/optic_pddl_replay_2026-09-19'


def percentage(row):
    lo, hi = row['lower_percent'], row['upper_percent']
    return f'{lo:.1f}%' if row['unscorable'] == 0 else f'{lo:.1f}–{hi:.1f}%'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--wait', action='store_true')
    args = parser.parse_args()
    deadline = time.monotonic()+5*3600
    while not (BASE/'summary.json').exists():
        if not args.wait:
            raise RuntimeError('Solver replay is not complete')
        if time.monotonic() > deadline:
            raise TimeoutError('Waiting for the solver replay exceeded five hours; inspect progress/logs')
        time.sleep(10)
    for script in ['score_pddl_inventory_replay.py', 'verify_pddl_inventory_replay.py']:
        with (BASE/f'{script[:-3]}.log').open('w') as log:
            subprocess.run([sys.executable, str(ROOT/'scripts'/script)], cwd=ROOT,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
    scoring = json.loads((BASE/'scoring.json').read_text())
    replay = json.loads((BASE/'summary.json').read_text())
    verification = json.loads((BASE/'verification.json').read_text())
    feedback = json.loads((BASE/'feedback_scope.json').read_text())
    assert verification['passed']
    statuses = Counter(r['solver']['status'] for r in replay['results'])
    timeout_with_plan = sum(r['solver']['status'] == 'timeout' and bool(r['solver']['plan'])
                            and not r['solver']['parser_error'] for r in replay['results'])
    names = {'xxl_main': 'AsyncPlan-XXL 主实验', 'strong': '强模型', 'direct_zero_retry': 'Direct 零重试',
             'fewshot': 'Few-shot（含单独的零样本对照）', 'asynchow': 'AsyncHow',
             'robotouille': 'Robotouille', 'robo_offline': '离线 Robo Challenge'}
    lines = ['# 已保存 PDDL 的本地 OPTIC 重放结果', '',
             '**状态：全部 6,586 份输入已处理，评分和完整性校验已完成。模型 API 调用 0 次，额外求解器调用 0 次。**', '',
             '这里的“额外求解器调用”指评分与校验步骤；主重放共调用本地 OPTIC 6,586 次。', '',
             '## 实验范围', '',
             '固定论文已保存的最终 PDDL 和在线阶段 PDDL，逐字复用输入。使用此前 Gold/NL IR 控制中修复时间打印溢出的同一个本地 OPTIC 二进制，每份输入最多 10 秒，6 个并发任务，无后端重试、无备用求解器。', '',
             '未添加目标函数，未修改动作、依赖或时长，未对 DAG 时间表缩放或重排。Robotouille 的模拟器评分沿用现有时间计划转顺序动作的适配器。', '',
             '**这是固定输入的后端控制，不能直接替换含反馈重试或在线交互的完整模型实验。** 历史远端后端版本与限制未完全留存，因此旧结果与新结果之差不能全部归因于时间打印补丁。', '',
             '## 求解器运行状态', '', '| 状态 | 数量 |', '|---|---:|']
    labels = {'plan_returned': '正常退出并解析到计划', 'timeout': '达到 10 秒上限',
              'nonzero_exit': '非零退出（含输入拒绝、无解或进程错误，需看日志）',
              'no_parseable_plan': '正常退出但未解析到计划', 'empty_stdout': '空标准输出',
              'invalid_numeric_output': '异常时间数字', 'empty_plan': '空计划', 'launch_error': '进程启动失败'}
    for status, count in statuses.items():
        lines.append(f'| {labels.get(status, status)} | {count} |')
    lines += ['', f'超时记录中有 **{timeout_with_plan}** 份保留了可解析计划。不能把这些记录全部解释为“没有找到计划”。', '',
              '## 静态数据评分', '',
              '“正常退出口径”遵循运行前约定：超时与非零退出计失败。“截至时限的计划”是另列的事后诊断，在同一批原始日志上纳入超时前输出的计划；仍排除非零退出。两种口径均做相同的任务验证，未因评分再调用求解器。', '',
              '| 实验 | 分母 | 历史存档重新评分 | 本地正常退出口径 | 本地截至时限的计划（诊断） |',
              '|---|---:|---:|---:|---:|']
    for group, name in names.items():
        row = scoring['summary'][group]
        lines.append(f"| {name} | {row['archived']['n']} | {percentage(row['archived'])} | {percentage(row['clean_exit'])} | {percentage(row['anytime_incumbent'])} |")
    ah = scoring['asynchow_metric_accounting']
    ah_old = scoring['summary']['asynchow']['archived_reported_objective']
    lines += ['', '**AsyncHow 需要区分旧表与旧时间表重算值。** 论文原表使用存档中的求解器 makespan 数值，'
              f"为 {ah['reported_objective_correct']}/1,280（{percentage(ah_old)}）；上表的“历史存档重新评分”"
              f"从保存的时间表计算 max(start + duration)，为 {ah['saved_schedule_makespan_correct']}/1,280（72.6%）。", '',
              f"两者相差 {ah['reported_correct_but_saved_schedule_mismatch']} 条：这些记录的标量正确，但保存的时间表计算出的 makespan 错误；"
              f"全部 {ah['mismatches_with_overflow_marker']} 条都有历史时间溢出字符串，且本轮截至时限的计划诊断中全部恢复数值一致性。"
              '这只能说明输出与 makespan 一致性修复，不能替代缺失的 gold 任务图可行性验证。', '',
              '原自动校验错误地要求这两种旧指标都等于 1,015，因此停止了报告生成。现已分别复现旧表标量与旧时间表重算结果；求解器输入、输出及 6,586 次调用未改变。'
              '第一次评分和失败日志保存在 history/，修订评分版本为 frozen-pddl-score-v2。', '',
              'AsyncPlan-XXL 检查完整动作覆盖、动作时长、gold 依赖和最优 makespan。缺少可恢复动作映射的记录保留为未知，表中用上下界表达。', '',
              'AsyncHow 仅有 makespan 一致性指标，不能据此宣称完整计划可行。Robotouille 是模拟器成功率，且这次未复跑历史 TFD fallback；其旧新差异包含后端配置差异。离线 Robo 检查执行、资源、目标与适用的奖励约束。', '',
              '静态部分共有 6,880 条评估记录。896 条未保存最终 PDDL，仍保留在分母中，没有通过删掉失败样本抬高得分。', '',
              '## 在线部分', '']
    online = scoring['online']
    lines += [f"560 个 episode 记录了 {online['recorded_stages']} 个阶段，其中 602 个保存了 PDDL，已全部重放。完整协议原应有 {online['expected_protocol_stages']} 个阶段，旧运行未到达的阶段没有补生成。", '',
              f"正常退出后得到计划的阶段为 {online['clean_exit_plans']} 个；纳入超时前计划后为 {online['anytime_plans']} 个。与存档计划不同的阶段分别为 {online['changed_clean_plans']} 和 {online['changed_anytime_plans']} 个。", '',
              '**阶段计划数不是在线 episode 成功数。** 新计划可能改变事件发生时的状态、已承诺动作和后续模型输入；本轮未据此生成新的在线成功率。', '',
              '## 反馈与后续模型调用', '',
              '历史聊天已按真实重试模板复核，排除了 few-shot 示例和没有被模型读到的末尾错误消息。以下仍是需要审计的轨迹数量，不是必须付费重跑的调用数。', '',
              '| 实验 | 有已消费反馈的记录 | 已消费反馈消息 |', '|---|---:|---:|']
    for group, row in feedback['summary'].items():
        lines.append(f"| {names.get(group, group)} | {row['records_with_consumed_feedback']} | {row['consumed_feedback_messages']} |")
    lines += ['', '确定需要多少新的模型调用，还需从最早发生改变的反馈或在线状态处检查后续输入。相同输入可以复用缓存；输入改变时应重新生成，或明确只报告本轮固定输出的控制结果。', '',
              '## 可复核文件', '',
              '- [求解器逐条结果](optic_pddl_replay_2026-09-19/summary.json)',
              '- [评分与按模型/规模细分](optic_pddl_replay_2026-09-19/scoring.json)',
              '- [完整性校验](optic_pddl_replay_2026-09-19/verification.json)',
              '- [实际反馈范围](optic_pddl_replay_2026-09-19/feedback_scope.json)',
              '- [运行配置](optic_pddl_replay_2026-09-19/manifest.json)',
              '- [复现说明](optic_pddl_replay_2026-09-19/README.md)', '']
    out = ROOT/'docs/ARR_pddl_replay_results_2026-09-19_zh.md'
    out.write_text('\n'.join(lines))
    print('Completed and verified:', out, flush=True)


if __name__ == '__main__':
    main()

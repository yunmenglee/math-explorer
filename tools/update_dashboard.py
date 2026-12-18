#!/usr/bin/env python3
"""
生成在线看板数据 data/dashboard_status.json
用法：
  python3 tools/update_dashboard.py
  python3 tools/update_dashboard.py --push-result success --push-msg "Batch 4-5 pushed"
  python3 tools/update_dashboard.py --push-result failed --push-msg "non-fast-forward (fetch first)"
"""
import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / 'data'
OUT_FILE = DATA_DIR / 'dashboard_status.json'

BATCH_MAP = {
    'models/ceva.html': '初期集成 (高中)',
    'models/jiangjun_two_fixed.html': '初期集成',
    'models/jiangjun_same_side.html': '初期集成',
    'models/hand_in_hand.html': '第 1 批',
    'models/half_angle.html': '第 1 批',
    'models/one_line_three_angles.html': '第 1 批',
    'models/parallelogram_half.html': '第 1 批',
    'models/fixed_point_circle.html': '第 1 批',
    'models/double_median.html': '第 2 批',
    'models/square_k_sim.html': '第 2 批',
    'models/rect_fold.html': '第 2 批',
    'models/two_lines_one_point.html': '第 2 批',
    'models/pythagoras_tree.html': '第 2 批',
    'models/rect_cross_sim.html': '第 3 批',
    'models/rhombus_jiangjun.html': '第 3 批',
    'models/parallelogram_outside_half.html': '第 3 批',
    'models/jiangjun_perp_inside.html': '第 3 批',
    'models/non_collinear_three_angles.html': '第 3 批',
    'models/square_half_angle.html': '第 4 批',
    'models/equal_adj_supp_opp.html': '第 4 批',
    'models/bridge_model.html': '第 4 批',
    'models/triangle_fold_inside.html': '第 4 批',
    'models/a_similarity.html': '第 4 批',
    'models/triangle_fold_outside.html': '第 5 批',
    'models/three_seg_min.html': '第 5 批',
    'models/two_inner_bisectors.html': '第 5 批',
    'models/inner_outer_bisector.html': '第 5 批',
    'models/eight_similarity.html': '第 5 批',
    'models/parallel_pencil.html': '第 6 批',
    'models/parallel_pigfoot.html': '第 6 批',
    'models/two_outer_bisectors.html': '第 6 批',
    'models/three_perp.html': '第 6 批',
    'models/same_height_tri.html': '第 6 批',
    'models/parallel_stinky_foot.html': '第 7 批',
    'models/parallel_fracture.html': '第 7 批',
    'models/parallel_sawtooth.html': '第 7 批',
    'models/parallel_eraser.html': '第 7 批',
    'models/three_parallel.html': '第 7 批',
    'models/translation_congruence.html': '第 8 批',
    'models/double_pythagoras.html': '第 8 批',
    'models/square_shared_vertex.html': '第 8 批',
    'models/back_to_back.html': '第 8 批',
    'models/pythagoras_theorem.html': '第 8 批',
    'models/iso_right_bisector.html': '第 9 批',
    'models/rhombus_symmetry.html': '第 9 批',
    'models/square_symmetry.html': '第 9 批',
    'models/center_sym_bisect_area.html': '第 9 批',
    'models/angle_bisector_prop.html': '第 9 批',
    'models/perp_same_line.html': '第 10 批',
    'models/angle_bisector_def.html': '第 10 批',
    'models/triangle_angle_bisector.html': '第 10 批',
    'models/congruent_figures_def.html': '第 10 批',
    'models/congruent_triangles_def.html': '第 10 批',
    'models/congruent_triangles_prop.html': '第 11 批',
    'models/angle_bisector_judge.html': '第 11 批',
    'models/isosceles_axis.html': '第 11 批',
    'models/perp_bisector_def.html': '第 11 批',
    'models/perp_bisector_prop.html': '第 11 批',
    'models/pythagoras_converse.html': '第 12 批',
    'models/central_sym_fig_def.html': '第 12 批',
    'models/central_symmetry.html': '第 12 批',
    'models/symmetry_axis_def.html': '第 12 批',
    'models/axial_symmetry_def.html': '第 12 批',
    'models/axial_symmetry_prop.html': '第 13 批',
    'models/congruent_figures_prop.html': '第 13 批',
    'models/parallelogram_symmetry.html': '第 13 批',
    'models/rectangle_symmetry.html': '第 13 批',
    'models/rhombus_symmetry_prop.html': '第 13 批',
    'models/rhombus_judge_perp_diag.html': '第 14 批',
    'models/square_adj_perp.html': '第 14 批',
    'models/square_symmetry_prop.html': '第 14 批',
    'models/square_judge_perp_diag_rect.html': '第 14 批',
    'models/circle_def_rotation.html': '第 14 批',
    'models/circle_tangent_cor2.html': '第 15 批',
    'models/incenter_angle_bisectors.html': '第 15 批',
    'models/incenter_prop_concurrence.html': '第 15 批',
    'models/axial_sym_fig_def.html': '第 15 批',
    'models/axial_sym_prop_congruence.html': '第 15 批',
    'models/axial_sym_intersect_axis.html': '第 16 批',
    'models/fig_translation_def.html': '第 16 批',
    'models/translation_def.html': '第 16 批',
    'models/translation_prop_segments.html': '第 16 批',
    'models/translation_prop_pt_links.html': '第 16 批',
    'models/translation_prop_angles.html': '第 17 批',
    'models/translation_prop_congruence.html': '第 17 批',
    'models/central_sym_fig_prop.html': '第 17 批',
    'models/rotation_def.html': '第 17 批',
    'models/rotational_sym_center_def.html': '第 17 批',
    'models/rotation_angle_def.html': '第 18 批',
    'models/rotation_congruence.html': '第 18 批',
    'models/rotation_prop.html': '第 18 批',
    'models/similar_triangles_def.html': '第 18 批',
    'models/similar_figures_def.html': '第 18 批',
    'models/similar_tri_prelim_thm.html': '第 19 批',
    'models/similar_tri_aa.html': '第 19 批',
    'models/similar_tri_sas.html': '第 19 批',
    'models/similar_tri_sss.html': '第 19 批',
    'models/similar_tri_prop_angles.html': '第 19 批',
    'models/similar_tri_prop_sides.html': '第 20 批',
    'models/similar_tri_prop_medians.html': '第 20 批',
    'models/similar_tri_prop_altitudes.html': '第 20 批',
    'models/similar_tri_prop_bisectors.html': '第 20 批',
    'models/similar_tri_prop_perimeter.html': '第 20 批',
    'models/similar_tri_prop_area.html': '第 21 批',
    'models/similar_polygons_def.html': '第 21 批',
    'models/similarity_ratio_def.html': '第 21 批',
    'models/similar_polygons_prop.html': '第 21 批',
    'models/parallel_cointerior_bisectors_perp.html': '第 21 批',
    'models/parallel_midpoint_8_congruence.html': '第 22 批',
    'models/angle_bisector_prop_congruence.html': '第 22 批',
    'models/angle_bisector_eq_sides_congruence.html': '第 22 批',
    'models/angle_bisector_perp_congruence.html': '第 22 批',
    'models/angle_bisector_location.html': '第 22 批',
    'models/general_drink_perp_shortest.html': '第 23 批',
    'models/parallel_bisector_isosceles.html': '第 23 批',
    'models/parallel_isosceles_bisector.html': '第 23 批',
    'models/bisector_isosceles_parallel.html': '第 23 批',
    'models/isosceles_rt_rotation_sq.html': '第 23 批',
    'models/parallelogram_two_diag_congruence.html': '第 24 批',
    'models/parallelogram_one_diag_congruence.html': '第 24 批',
    'models/triangle_midline_4_congruent.html': '第 24 批',
    'models/rect_one_diag_rt_congruent.html': '第 24 批',
    'models/rect_two_diag_4_iso_congruent.html': '第 24 批',
    'models/perp_diag_quad_area.html': '第 25 批',
    'models/rhombus_drink_perp_min.html': '第 25 批',
    'models/square_perp_equal.html': '第 25 批',
    'models/square_center_overlap_area.html': '第 25 批',
    'models/two_centers_bisect_area.html': '第 25 批',
    'models/line_circle_min_dist.html': '第 26 批',
    'models/similar_slant_a.html': '第 26 批',
    'models/similar_slant_8.html': '第 26 批',
    'models/similar_three_perp.html': '第 26 批',
    'models/similar_double_perp.html': '第 26 批',
    'models/similar_one_line_three_eq.html': '第 27 批',
    'models/similar_shared_vertex.html': '第 27 批',
    'models/div_pt_parallel_similar.html': '第 27 批',
    'models/grid_congruent_perp.html': '第 27 批',
    'models/rt_tri_similar_hl.html': '第 27 批',
}

MODEL_KEYWORDS = (
    '模型', '折叠', '饮马', '相似', '平分线', '对称', '旋转', '平移',
    '最值', '全等', '垂直', '勾股', '三平行', '猪蹄', '铅笔', '锯齿', '臭脚', '骨折', '橡皮擦'
)


def run_git(args):
    try:
        res = subprocess.run(
            ['git'] + args,
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True
        )
        return res.stdout.strip()
    except Exception:
        return ''


def get_tree_files(ref):
    out = run_git(['ls-tree', '-r', '--name-only', ref])
    return set(out.splitlines()) if out else set()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--push-result', choices=['success', 'failed'], default='')
    parser.add_argument('--push-msg', default='')
    args = parser.parse_args()

    entries = json.loads((DATA_DIR / 'entries.json').read_text(encoding='utf-8'))
    origin_files = get_tree_files('origin/master')
    known_pushed_files = get_tree_files('f31ce2b')
    pushed_files = origin_files | known_pushed_files
    head_files = get_tree_files('HEAD')

    local_head = run_git(['rev-parse', '--short', 'HEAD'])
    local_head_full = run_git(['rev-parse', 'HEAD'])
    origin_head = run_git(['rev-parse', '--short', 'origin/master'])
    origin_head_full = run_git(['rev-parse', 'origin/master'])
    ahead_str = run_git(['rev-list', '--count', 'origin/master..HEAD'])
    ahead_count = int(ahead_str) if ahead_str.isdigit() else 0

    commits_raw = run_git(['log', '-n', '15', '--format=%h|%ci|%s'])
    recent_commits = []
    for line in commits_raw.splitlines():
        parts = line.split('|', 2)
        if len(parts) == 3:
            recent_commits.append({
                'hash': parts[0],
                'date': parts[1],
                'message': parts[2],
                'pushed': parts[0] in (set(run_git(['log', '-n', '50', '--format=%h', 'origin/master']).splitlines()) | set(run_git(['log', '-n', '50', '--format=%h', 'f31ce2b']).splitlines()))
            })

    # Load existing push history if present
    existing = {}
    if OUT_FILE.exists():
        try:
            existing = json.loads(OUT_FILE.read_text(encoding='utf-8'))
        except Exception:
            existing = {}

    push_history = [
        {
            'time': '2026-12-15 02:56',
            'status': 'failed',
            'commits': '8a21bfb..eef1fb0',
            'note': '第 4-5 批推送被拒：non-fast-forward (remote contains work not locally)，需先 git pull --rebase'
        },
        {
            'time': '2026-12-15 02:40',
            'status': 'success',
            'commits': '8fe2bf7',
            'note': '第 2-3 批经 rebase 后推送成功'
        },
        {
            'time': '2026-12-15 02:15',
            'status': 'success',
            'commits': 'b41bb08',
            'note': '第 1 批 5 个初中几何模型推送成功'
        },
        {
            'time': '2026-12-15 01:30',
            'status': 'success',
            'commits': '7ec4b9f..5252b79',
            'note': '初期集成（塞瓦定理 + 2个将军饮马）推送成功'
        }
    ]
    if existing.get('push_history') and existing['push_history'][0].get('time', '') > '2026-12-15 02:56':
        push_history = existing['push_history']

    if args.push_result:
        push_history.insert(0, {
            'time': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'status': args.push_result,
            'commits': f'{origin_head}..{local_head}' if origin_head else local_head,
            'note': args.push_msg or ('推送成功' if args.push_result == 'success' else '推送失败')
        })
        push_history = push_history[:20]

    generated_models = []
    candidates = []
    seen_model_paths = set()

    for e in entries:
        m_path = (e.get('model') or '').strip()
        if m_path:
            seen_model_paths.add(m_path)
            exists_local = (ROOT / m_path).exists()
            in_origin = m_path in pushed_files
            in_head = m_path in head_files
            if in_origin:
                push_state = 'pushed'
            elif in_head:
                push_state = 'pending_push'
            else:
                push_state = 'uncommitted'

            generated_models.append({
                'title': e.get('t', ''),
                'stage': e.get('m', ''),
                'c1': e.get('c1', ''),
                'c2': e.get('c2', ''),
                'c3': e.get('c3', ''),
                'model': m_path,
                'batch': BATCH_MAP.get(m_path, '其他批次'),
                'generated': exists_local,
                'push_state': push_state,
                'desc': (e.get('d') or '')[:120]
            })
        elif (
            e.get('m') == '初中'
            and not e.get('todo')
            and e.get('c1') in ('几何的初步认识', '图形的变化')
            and any(kw in (e.get('t') or '') for kw in MODEL_KEYWORDS)
        ):
            candidates.append({
                'title': e.get('t', ''),
                'stage': e.get('m', ''),
                'c1': e.get('c1', ''),
                'c2': e.get('c2', ''),
                'c3': e.get('c3', ''),
                'model': '',
                'batch': '待制作候选',
                'generated': False,
                'push_state': 'todo',
                'desc': (e.get('d') or '')[:120]
            })

    # Data quality summary
    empty_shell = sum(1 for e in entries if not (e.get('d') or '').strip() and not (e.get('img') or '').strip())
    todo_cnt = sum(1 for e in entries if e.get('todo'))
    empty_desc = sum(1 for e in entries if not (e.get('d') or '').strip())

    payload = {
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'git': {
            'local_head': local_head,
            'local_head_full': local_head_full,
            'origin_head': origin_head,
            'origin_head_full': origin_head_full,
            'ahead_count': ahead_count,
            'last_push_status': push_history[0]['status'] if push_history else 'unknown',
            'last_push_note': push_history[0]['note'] if push_history else ''
        },
        'summary': {
            'total_entries': len(entries),
            'generated_models': len(generated_models),
            'pushed_models': sum(1 for x in generated_models if x['push_state'] == 'pushed'),
            'pending_push_models': sum(1 for x in generated_models if x['push_state'] != 'pushed'),
            'candidate_models': len(candidates),
            'empty_shell': empty_shell,
            'todo_entries': todo_cnt,
            'empty_desc': empty_desc
        },
        'models': generated_models,
        'candidates': candidates,
        'push_history': push_history,
        'recent_commits': recent_commits,
        'adjudications': [
            {
                'id': 'adj_post_conflict',
                'title': '后置相近冲突_待审核',
                'scale': '96 行 / 38 小节 · 80 KP',
                'repo_file': 'math-explorer-docs/后置相近冲突_待审核.csv',
                'desc': '「后置/相近」规则拦截下来的小节，需人工确认是否真的不能挂载到对应教材小节。',
                'priority': '高'
            },
            {
                'id': 'adj_old_inferred',
                'title': '旧推断冲突审计',
                'scale': '205 行 / 138 条',
                'repo_file': 'math-explorer-docs/旧推断冲突审计.csv',
                'desc': '早期推断挂载的 KP 里，存在同书/前置/后置、精确/相似冲突的部分，需裁决保留或移除。',
                'priority': '高'
            },
            {
                'id': 'adj_dup_intercept',
                'title': '拦截记录_重复类',
                'scale': '500 行（347 同书 + 152 前置）',
                'repo_file': 'math-explorer-docs/拦截记录_重复类.csv',
                'desc': '自动拦截记录：同书重复 + 前置年级已挂。确认是否存在误拦截。',
                'priority': '中'
            }
        ],
        'quality_todos': [
            {'label': '剩余空小节（无 KP）', 'count': 366, 'note': '无匹配 / 结构异常章 / 已拦截 / 后置冲突'},
            {'label': '待更新条目 (todo:true)', 'count': todo_cnt, 'note': '卡片显示「待更新」角标'},
            {'label': '空描述条目', 'count': empty_desc, 'note': 'd 字段为空，待补充文字讲解'},
            {'label': '「规划」版小学教材未导入', 'count': 13, 'note': '工作台尚未提供章节解析'}
        ]
    }

    json_str = json.dumps(payload, ensure_ascii=False, indent=2)
    OUT_FILE.write_text(json_str + '\n', encoding='utf-8')
    (DATA_DIR / 'dashboard_status.js').write_text('window.__DASHBOARD_STATUS__ = ' + json_str + ';\n', encoding='utf-8')
    print(f'Generated {OUT_FILE}: {len(generated_models)} models, {len(candidates)} candidates, ahead={ahead_count}')


if __name__ == '__main__':
    main()

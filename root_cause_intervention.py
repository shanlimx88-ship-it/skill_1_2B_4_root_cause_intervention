#!/usr/bin/env python3
"""
Skill 1.2B-4: Root Cause Diagnosis + Intervention Recommendations
+ A/B Test Validation Framework
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta
from scipy import stats

# ============================================================
# 1. 数据生成
# ============================================================

def generate_sample_data(n_users: int = 10000, output_path: str = "sample_user_data.csv"):
    """生成示例数据"""
    np.random.seed(42)
    start_date = datetime(2024, 1, 1)
    
    users = []
    for i in range(n_users):
        user_id = f"user_{i:05d}"
        signup_date = start_date + timedelta(days=np.random.randint(0, 60))
        
        sent_message = np.random.random() < 0.80
        if not sent_message:
            users.append({
                'user_id': user_id,
                'sent_message': False,
                'has_hva': False,
                'sessions': 0,
                'avg_latency': 0,
                'error_count': 0,
                'regenerate_count': 0,
                'advanced_features_used': 0,
                'shallow_session_ratio': 1.0,
                'hours_since_first_session': 0,
                'churned': True
            })
            continue
        
        has_hva = np.random.random() < 0.60
        sessions = np.random.poisson(5) + 1
        
        # 生成信号数据
        if np.random.random() < 0.10:
            avg_latency = np.random.uniform(6, 12)
            error_count = np.random.poisson(1)
        else:
            avg_latency = np.random.uniform(0.5, 3)
            error_count = 0
        
        if np.random.random() < 0.15:
            regenerate_count = np.random.poisson(3)
        else:
            regenerate_count = np.random.poisson(1)
        
        if np.random.random() < 0.30:
            advanced_features_used = 0
        else:
            advanced_features_used = np.random.poisson(2)
        
        shallow_session_ratio = np.random.beta(2, 5) if np.random.random() < 0.20 else np.random.beta(5, 2)
        hours_since_first_session = np.random.poisson(10)
        
        # 是否流失（80% 的 sustained_usage 用户流失）
        churned = np.random.random() < 0.80
        
        users.append({
            'user_id': user_id,
            'sent_message': sent_message,
            'has_hva': has_hva,
            'sessions': sessions,
            'avg_latency': round(avg_latency, 2),
            'error_count': error_count,
            'regenerate_count': regenerate_count,
            'advanced_features_used': advanced_features_used,
            'shallow_session_ratio': round(shallow_session_ratio, 2),
            'hours_since_first_session': hours_since_first_session,
            'churned': churned
        })
    
    df = pd.DataFrame(users)
    df.to_csv(output_path, index=False)
    print(f"✅ Sample data saved to: {output_path}")
    return df


def load_data(file_path: str = "sample_user_data.csv"):
    if not os.path.exists(file_path):
        print("📊 Generating sample data...")
        generate_sample_data()
    return pd.read_csv(file_path)


# ============================================================
# 2. 根因分类器
# ============================================================

def classify_root_cause(user):
    if user.get('churned', True) == False:
        return 'active'
    
    if user.get('avg_latency', 0) > 5.0 or user.get('error_count', 0) > 0:
        return 'technical_friction'
    
    if user.get('regenerate_count', 0) > 2:
        return 'poor_quality'
    if user.get('sessions', 0) == 1 and user.get('hours_since_first_session', 0) < 24:
        return 'poor_quality'
    
    if user.get('advanced_features_used', 0) == 0 and user.get('sessions', 0) > 0:
        return 'discovery_failure'
    
    if user.get('sessions', 0) >= 3 and user.get('shallow_session_ratio', 0) > 0.8:
        return 'value_not_clear'
    
    return 'external'


def classify_all_users(df):
    classifications = []
    for _, user in df.iterrows():
        classifications.append(classify_root_cause(user))
    df['root_cause'] = classifications
    return df


# ============================================================
# 3. 干预建议 + A/B 测试设计
# ============================================================

INTERVENTIONS = {
    'discovery_failure': {
        'action': '优化新用户引导流程，突出高级功能入口（文件上传、代码执行）',
        'priority': 'P0',
        'effort': 'medium',
        'ab_test': {
            'hypothesis': '新的引导流程能提高 HVA 完成率',
            'treatment': '用户看到新的引导流程（含高级功能演示）',
            'control': '用户看到原有引导流程',
            'primary_metric': '7天内 HVA 完成率',
            'guardrail_metric': '用户满意度（不下降）',
            'duration_days': 14,
            'sample_size': '根据 baseline 计算'
        }
    },
    'poor_quality': {
        'action': '改进模型首次回答质量，增加上下文理解，优化提示词工程',
        'priority': 'P0',
        'effort': 'high',
        'ab_test': {
            'hypothesis': '优化后的回答质量能降低重新生成率',
            'treatment': '用户看到优化后的 AI 回答',
            'control': '用户看到原有 AI 回答',
            'primary_metric': '重新生成率',
            'guardrail_metric': '响应延迟（不增加）',
            'duration_days': 14,
            'sample_size': '根据 baseline 计算'
        }
    },
    'value_not_clear': {
        'action': '推送成功案例，展示效率提升数据，个性化推荐使用场景',
        'priority': 'P1',
        'effort': 'low',
        'ab_test': {
            'hypothesis': '推送成功案例能提高用户活跃度',
            'treatment': '用户收到个性化成功案例推送',
            'control': '用户不收到推送',
            'primary_metric': '7天内会话数',
            'guardrail_metric': '用户投诉数（不增加）',
            'duration_days': 21,
            'sample_size': '根据 baseline 计算'
        }
    },
    'technical_friction': {
        'action': '优化性能，减少响应延迟和错误率',
        'priority': 'P0',
        'effort': 'high',
        'ab_test': {
            'hypothesis': '性能优化能降低用户流失率',
            'treatment': '用户使用优化后的版本（更低延迟）',
            'control': '用户使用原有版本',
            'primary_metric': '7天留存率',
            'guardrail_metric': '系统资源占用（不增加）',
            'duration_days': 14,
            'sample_size': '根据 baseline 计算'
        }
    },
    'external': {
        'action': '用户调研，了解外部原因（换工作、用竞品等）',
        'priority': 'P2',
        'effort': 'medium',
        'ab_test': None
    },
    'active': {
        'action': '持续监控，维持现有策略',
        'priority': 'P3',
        'effort': 'low',
        'ab_test': None
    }
}


def get_root_cause_distribution(df):
    distribution = df[df['churned'] == True]['root_cause'].value_counts()
    all_causes = ['technical_friction', 'poor_quality', 'discovery_failure', 'value_not_clear', 'external']
    for cause in all_causes:
        if cause not in distribution.index:
            distribution[cause] = 0
    return distribution


def build_intervention_plan(df, distribution):
    total_churned = df['churned'].sum()
    plans = []
    
    for cause, count in distribution.items():
        if cause == 'active':
            continue
        pct = count / total_churned * 100 if total_churned > 0 else 0
        intervention = INTERVENTIONS.get(cause, {})
        
        plans.append({
            'cause': cause,
            'cause_label': get_cause_label(cause),
            'users': count,
            'pct': round(pct, 1),
            'action': intervention.get('action', '待定义'),
            'priority': intervention.get('priority', 'P2'),
            'effort': intervention.get('effort', 'medium'),
            'ab_test': intervention.get('ab_test')
        })
    
    # 按优先级排序
    priority_order = {'P0': 0, 'P1': 1, 'P2': 2, 'P3': 3}
    plans.sort(key=lambda x: priority_order.get(x['priority'], 4))
    return plans


def get_cause_label(cause):
    labels = {
        'technical_friction': '技术摩擦',
        'poor_quality': '质量差',
        'discovery_failure': '发现失败',
        'value_not_clear': '价值不清晰',
        'external': '外部原因',
        'active': '活跃用户'
    }
    return labels.get(cause, cause)


def calculate_sample_size(baseline_rate=0.50, mde=0.10, power=0.80, alpha=0.05):
    """
    计算 A/B 测试所需样本量
    公式基于两比例 Z 检验
    """
    from statsmodels.stats.power import NormalIndPower
    from statsmodels.stats.proportion import proportion_effectsize
    
    effect_size = proportion_effectsize(baseline_rate, baseline_rate * (1 + mde))
    power_analysis = NormalIndPower()
    sample_size = power_analysis.solve_power(
        effect_size=effect_size,
        power=power,
        alpha=alpha,
        ratio=1
    )
    return int(np.ceil(sample_size))


# ============================================================
# 4. HTML 报告生成
# ============================================================

def generate_html_report(df, distribution, plans, output_path="output/intervention_report.html"):
    """生成干预建议 + A/B 测试框架报告"""
    
    total_churned = df['churned'].sum()
    
    # 生成干预表格
    plan_rows = ""
    for p in plans:
        ab_test_html = ""
        if p['ab_test']:
            ab_test_html = f"""
            <details>
                <summary style="cursor:pointer;color:#667eea;font-size:0.85rem;">📋 A/B测试设计</summary>
                <div style="padding:10px;background:#f8f9fa;border-radius:8px;margin-top:8px;font-size:0.85rem;">
                    <p><strong>假设:</strong> {p['ab_test'].get('hypothesis', '')}</p>
                    <p><strong>实验组:</strong> {p['ab_test'].get('treatment', '')}</p>
                    <p><strong>对照组:</strong> {p['ab_test'].get('control', '')}</p>
                    <p><strong>主要指标:</strong> {p['ab_test'].get('primary_metric', '')}</p>
                    <p><strong>护栏指标:</strong> {p['ab_test'].get('guardrail_metric', '')}</p>
                    <p><strong>实验时长:</strong> {p['ab_test'].get('duration_days', '')} 天</p>
                    <p><strong>样本量:</strong> {calculate_sample_size()} 用户/组</p>
                </div>
            </details>
            """
        else:
            ab_test_html = '<span style="color:#95a5a6;font-size:0.85rem;">无需A/B测试</span>'
        
        priority_badge = f"priority-{p['priority']}"
        plan_rows += f"""
        <tr>
            <td><strong>{p['cause_label']}</strong></td>
            <td>{p['users']:,}</td>
            <td>{p['pct']}%</td>
            <td><span class="priority-badge {priority_badge}">{p['priority']}</span></td>
            <td style="font-size:0.9rem;">{p['action']}</td>
            <td>{ab_test_html}</td>
        </tr>
        """
    
    # 生成优先级摘要
    p0_count = len([p for p in plans if p['priority'] == 'P0'])
    p1_count = len([p for p in plans if p['priority'] == 'P1'])
    p2_count = len([p for p in plans if p['priority'] == 'P2'])
    
    # 生成 distribution 卡片（修复语法错误）
    dist_cards = ""
    for cause, count in distribution.items():
        if cause == 'active':
            continue
        label = get_cause_label(cause)
        pct = count / total_churned * 100 if total_churned > 0 else 0
        dist_cards += f'''
        <div style="background:#f8f9fa;padding:15px;border-radius:12px;text-align:center;">
            <div style="font-size:0.8rem;color:#888;">{label}</div>
            <div style="font-size:1.6rem;font-weight:bold;color:#1a1a2e;">{count:,}</div>
            <div style="font-size:0.8rem;color:#888;">{pct:.1f}%</div>
        </div>'''
    
    html = f'''<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Intervention Plan + A/B Test Design | Skill 1.2B-4</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f0f2f5;
            padding: 40px 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        
        .header {{
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }}
        .header h1 {{ color: #1a1a2e; font-size: 1.8rem; margin-bottom: 10px; }}
        .header .subtitle {{ color: #666; }}
        
        .stats-grid {{
            display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;
            margin-top: 15px;
        }}
        .stat-card {{
            background: #f8f9fa; padding: 15px 25px; border-radius: 12px;
            text-align: center; min-width: 100px;
        }}
        .stat-card .label {{ font-size: 0.75rem; color: #888; }}
        .stat-card .value {{ font-size: 1.5rem; font-weight: bold; }}
        
        .section {{
            background: white;
            border-radius: 20px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }}
        .section h2 {{
            color: #1a1a2e;
            font-size: 1.2rem;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}
        
        .table-wrapper {{ overflow-x: auto; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
        th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #eee; vertical-align: top; }}
        th {{ background: #f8f9fa; font-weight: 600; color: #667eea; }}
        tr:hover td {{ background: #f5f5f5; }}
        
        .priority-badge {{
            display: inline-block; padding: 3px 12px; border-radius: 20px;
            font-size: 0.75rem; font-weight: 600;
        }}
        .priority-P0 {{ background: #fee2e2; color: #991b1b; }}
        .priority-P1 {{ background: #fef3c7; color: #92400e; }}
        .priority-P2 {{ background: #d1fae5; color: #065f46; }}
        .priority-P3 {{ background: #e5e7eb; color: #4b5563; }}
        
        details summary {{
            font-weight: 500;
            color: #667eea;
        }}
        details summary:hover {{
            color: #764ba2;
        }}
        
        .footer {{ text-align: center; padding: 20px; color: #aaa; font-size: 0.8rem; }}
        
        @media (max-width: 768px) {{
            th, td {{ padding: 6px 8px; font-size: 0.75rem; }}
            .stat-card {{ padding: 10px 15px; min-width: 70px; }}
            .stat-card .value {{ font-size: 1.2rem; }}
        }}
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>📋 Intervention Plan + A/B Test Framework</h1>
        <div class="subtitle">Root cause diagnosis with actionable recommendations and validation design</div>
        <div class="stats-grid">
            <div class="stat-card"><div class="label">Churned Users</div><div class="value">{total_churned:,}</div></div>
            <div class="stat-card"><div class="label">P0 (紧急)</div><div class="value">{p0_count}</div></div>
            <div class="stat-card"><div class="label">P1 (重要)</div><div class="value">{p1_count}</div></div>
            <div class="stat-card"><div class="label">P2 (观察)</div><div class="value">{p2_count}</div></div>
        </div>
    </div>
    
    <div class="section">
        <h2>📋 Intervention Plan</h2>
        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>
                        <th>Root Cause</th>
                        <th>Users</th>
                        <th>% of Churned</th>
                        <th>Priority</th>
                        <th>Recommended Action</th>
                        <th>A/B Test Design</th>
                    </tr>
                </thead>
                <tbody>
                    {plan_rows}
                </tbody>
            </table>
        </div>
    </div>
    
    <div class="section">
        <h2>🧪 A/B Test Design Principles</h2>
        <div style="background:#f8f9fa;padding:20px;border-radius:12px;">
            <p style="margin-bottom:12px;"><strong>样本量计算（基于两比例 Z 检验）：</strong></p>
            <p style="font-family:monospace;background:#fff;padding:12px;border-radius:8px;border:1px solid #eee;">
                baseline_rate = 50% (对照组基准率)<br>
                MDE = 10% (最小可检测效应)<br>
                power = 80% (统计功效)<br>
                alpha = 5% (显著性水平)<br>
                <strong style="color:#667eea;">→ 每组需要 {calculate_sample_size()} 用户</strong>
            </p>
            <p style="margin-top:12px;color:#888;font-size:0.85rem;">
                ⚠️ 实际样本量需根据具体指标的 baseline 重新计算
            </p>
        </div>
    </div>
    
    <div class="section">
        <h2>📊 Root Cause Distribution</h2>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;">
            {dist_cards}
        </div>
    </div>
    
    <div class="footer">
        <p>Generated by Skill 1.2B-4: Root Cause Diagnosis + Intervention + A/B Test Framework</p>
        <p>Priority: P0 (紧急) > P1 (重要) > P2 (观察) > P3 (正常)</p>
    </div>
</div>
</body>
</html>'''
    
    # 确保 output 目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"\n✅ Report saved to: {output_path}")
    return output_path


# ============================================================
# 5. 主函数
# ============================================================

def main():
    print("=" * 60)
    print("Skill 1.2B-4: Root Cause Diagnosis + Intervention + A/B Test")
    print("=" * 60)
    
    df = load_data()
    print(f"\n📂 Loaded {len(df)} users")
    print(f"   Churned: {df['churned'].sum()}")
    
    print("\n🔍 Classifying root causes...")
    df = classify_all_users(df)
    
    distribution = get_root_cause_distribution(df)
    plans = build_intervention_plan(df, distribution)
    
    print("\n" + "-" * 50)
    print("INTERVENTION PLAN")
    print("-" * 50)
    for p in plans:
        print(f"  [{p['priority']}] {p['cause_label']}: {p['users']:,} ({p['pct']}%)")
        print(f"      → {p['action']}")
        if p['ab_test']:
            print(f"      → A/B测试: {p['ab_test']['hypothesis']}")
    
    report_path = generate_html_report(df, distribution, plans)
    
    print("\n" + "=" * 60)
    print("✅ ANALYSIS COMPLETE!")
    print("=" * 60)
    print(f"\n📁 Open report: {report_path}")


if __name__ == "__main__":
    main()

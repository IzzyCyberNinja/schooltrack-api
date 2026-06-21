"""Anthropic Claude AI integration for personalised recommendations."""
from ..config import settings

_client = None


def _get_client():
    global _client
    if _client is None and settings.ANTHROPIC_API_KEY:
        try:
            import anthropic
            _client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        except Exception:
            pass  # fall back to rule-based recommendations
    return _client


def generate_recommendation(
    student_name: str,
    risk_level: str,
    predicted_cgpa: float,
    weak_areas: list,
    strong_areas: list,
    features: dict,
) -> str:
    """
    Ask Claude Sonnet to generate personalised academic recommendations.
    Falls back to rule-based text if no API key is configured.
    """
    client = _get_client()
    if client is None:
        return _rule_based_recommendation(risk_level, weak_areas, strong_areas, features)

    weak_str   = ', '.join([w.get('subject', '') for w in weak_areas]) or 'none identified'
    strong_str = ', '.join([s.get('subject', '') for s in strong_areas]) or 'none identified'

    prompt = f"""You are an academic advisor AI at a Nigerian university. Based on the student data below,
generate 4-5 concise, actionable recommendations to improve their academic performance.
Focus on specific actions the student can take. Keep each point brief (one sentence).

Student: {student_name}
Risk Level: {risk_level.upper()}
Predicted CGPA: {predicted_cgpa:.2f}
Weak Areas: {weak_str}
Strong Areas: {strong_str}
LMS Login Frequency (per week): {features.get('lms_login_freq', 'N/A')}
Assignment Submission Rate: {features.get('assignment_submit_rate', 'N/A')}
Attendance Rate: {features.get('attendance_rate', 'N/A')}
Missed Deadlines: {features.get('missed_deadlines', 'N/A')}

Format the output as a numbered list (1. 2. 3. ...) without extra headers."""

    try:
        message = client.messages.create(
            model='claude-sonnet-4-6',
            max_tokens=400,
            messages=[{'role': 'user', 'content': prompt}],
        )
        return message.content[0].text.strip()
    except Exception:
        return _rule_based_recommendation(risk_level, weak_areas, strong_areas, features)


def _rule_based_recommendation(
    risk_level: str,
    weak_areas: list,
    strong_areas: list,
    features: dict,
) -> str:
    lines = []
    if risk_level == 'high':
        lines.append('1. Schedule an urgent meeting with your academic advisor this week.')
    elif risk_level == 'medium':
        lines.append('1. Meet with your course lecturers during office hours to review areas of difficulty.')
    else:
        lines.append('1. Maintain your current study routine — your performance is on track.')

    if weak_areas:
        subjects = ', '.join([w.get('subject', '') for w in weak_areas[:2]])
        lines.append(f'2. Allocate extra study time to {subjects} — focus on understanding core concepts before attempting exercises.')
    else:
        lines.append('2. Continue consistent engagement with all course materials.')

    login = features.get('lms_login_freq', 0)
    if isinstance(login, (int, float)) and login < 3:
        lines.append('3. Increase your LMS login frequency to at least 5 times per week to stay current with course updates.')
    else:
        lines.append('3. Keep up your LMS engagement and use the discussion forums to clarify difficult topics.')

    submit = features.get('assignment_submit_rate', 1)
    if isinstance(submit, (int, float)) and submit < 0.8:
        lines.append('4. Set calendar reminders for assignment deadlines — every missed submission reduces your CA score.')
    else:
        lines.append('4. Continue submitting assignments on time; timely submission contributes to a consistent CA score.')

    if strong_areas:
        s = strong_areas[0].get('subject', '')
        lines.append(f'5. Your strong performance in {s} shows effective study skills — apply the same structured approach to weaker subjects.')
    else:
        lines.append('5. Consider forming a peer study group to reinforce concepts and stay motivated.')

    return '\n'.join(lines)


def generate_detailed_analysis(
    student_name: str,
    level: int,
    current_cgpa: float,
    predicted_cgpa: float,
    calculated_cgpa: float,
    risk_level: str,
    coverage_pct: int,
    missing_courses: list,
    course_impact: list,
    risk_drivers: list,
    top_factors: list,
    data_note: str,
) -> str:
    """
    Generate a detailed plain-language explanation of a student's CGPA prediction.
    Falls back to a structured rule-based narrative if Claude is unavailable.
    """
    client = _get_client()

    worst  = [c for c in course_impact if c.get('grade_point', 5) < 2.0]
    best   = [c for c in course_impact if c.get('grade_point', 0) >= 4.0]
    top_f  = ', '.join(f['feature'] for f in top_factors[:3]) if top_factors else 'engagement metrics'
    drivers_str = '; '.join(risk_drivers) if risk_drivers else 'no significant risk factors identified'
    worst_str  = ', '.join(f'{c["course"]} ({c["total"]}%, {c["grade"]})' for c in worst) or 'none'
    best_str   = ', '.join(f'{c["course"]} ({c["total"]}%, {c["grade"]})' for c in best) or 'none'

    if client:
        prompt = f"""You are an academic advisor AI at a Nigerian university. Write a concise, honest, student-facing analysis (3–4 paragraphs) explaining the ScholarTrack AI CGPA prediction for {student_name}.

Key facts:
- Academic level: {level}
- Current CGPA on record: {current_cgpa:.2f}
- CGPA calculated from available results: {calculated_cgpa:.2f}
- AI-predicted CGPA trajectory: {predicted_cgpa:.2f}
- Risk level: {risk_level.upper()}
- Data coverage: {coverage_pct}% of registered courses have full results
- Missing courses: {', '.join(missing_courses) if missing_courses else 'None'}
- Courses with critically low scores: {worst_str}
- Courses with strong scores: {best_str}
- Top ML features driving the prediction: {top_f}
- Risk drivers: {drivers_str}

In your analysis:
1. Explain what the predicted CGPA means and whether it is reliable (based on data coverage).
2. Identify which courses most significantly helped or hurt the CGPA, and explain the mathematical weight.
3. Name specific behavioural factors (from the risk drivers) that the model detected.
4. Give 1–2 honest sentences about what the student should focus on.

Be direct and specific. Use plain English. Do not use bullet points — write in paragraphs."""

        try:
            message = client.messages.create(
                model='claude-sonnet-4-6',
                max_tokens=600,
                messages=[{'role': 'user', 'content': prompt}],
            )
            return message.content[0].text.strip()
        except Exception:
            pass

    # Rule-based fallback
    parts = []

    # Para 1 — prediction basis
    if coverage_pct < 100:
        parts.append(
            f'The predicted CGPA of {predicted_cgpa:.2f} for {student_name} is based on '
            f'{coverage_pct}% of registered courses — {data_note} '
            f'This means the prediction carries some uncertainty and will become more accurate '
            f'as more results are entered.'
        )
    else:
        parts.append(
            f'The predicted CGPA of {predicted_cgpa:.2f} for {student_name} is derived from '
            f'a full set of results across all {len(course_impact)} registered courses, '
            f'giving the model a complete picture to work with. '
            f'The CGPA computed directly from available grades is {calculated_cgpa:.2f}; '
            f'the AI prediction of {predicted_cgpa:.2f} factors in behavioural signals to '
            f'project how the trajectory is likely to continue.'
        )

    # Para 2 — course impact
    if worst:
        worst_detail = '; '.join(
            f'{c["course"]} (total {c["total"]}% = {c["grade"]}, contributing only {c["grade_point"]} GP × {c["units"]} units)'
            for c in worst[:2]
        )
        parts.append(
            f'The courses pulling the CGPA downward are {worst_detail}. '
            f'In the Nigerian 5-point grading scale, a grade below E (below 40%) contributes 0 grade points, '
            f'which disproportionately lowers the cumulative average. '
            + (f'By contrast, strong performances in {best_str} are providing a positive offset.' if best else '')
        )
    elif best:
        parts.append(
            f'All courses show passing grades. Particularly strong performances in {best_str} '
            f'are the primary positive contributors to the CGPA. '
            f'Bringing weaker courses up to the same standard would improve the overall average significantly.'
        )

    # Para 3 — behavioural factors
    if risk_drivers:
        parts.append(
            f'Beyond grades, the prediction engine identified these behavioural signals: '
            f'{drivers_str}. The model assigns the highest predictive weight to {top_f}, '
            f'meaning changes in these behaviours have the greatest influence on future predictions.'
        )

    return '\n\n'.join(parts)

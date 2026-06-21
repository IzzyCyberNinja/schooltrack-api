"""
Email service — powered by Resend (https://resend.com).
All functions are best-effort: exceptions are swallowed so a mail failure
never breaks the main request flow.
"""
import resend
from ..config import settings


def _client_ready() -> bool:
    return bool(settings.RESEND_API_KEY)


def send_email(to_email: str, subject: str, body_html: str) -> bool:
    """
    Send a transactional email via Resend.
    Returns True on success, False if API key not configured or send failed.
    """
    if not _client_ready():
        return False

    resend.api_key = settings.RESEND_API_KEY
    try:
        resend.Emails.send({
            'from':    settings.EMAILS_FROM,
            'to':      [to_email],
            'subject': subject,
            'html':    body_html,
        })
        return True
    except Exception:
        return False


# ─── Transactional templates ──────────────────────────────────────────────────

def send_welcome_email(
    to_email: str,
    full_name: str,
    role: str,
    raw_password: str,
    matric_number: str = None,
    institution: str = 'Bowen University',
) -> bool:
    """Welcome email with login credentials sent to newly created accounts."""
    role_label  = role.capitalize()
    matric_row  = (
        f'<tr>'
        f'  <td style="padding:6px 0;color:#64748B;width:140px">Matric No.</td>'
        f'  <td style="padding:6px 0;font-weight:600">{matric_number}</td>'
        f'</tr>'
    ) if matric_number else ''

    html = f"""
    <html><body style="font-family:'Segoe UI',Arial,sans-serif;background:#F8FAFC;margin:0;padding:0">
    <div style="max-width:560px;margin:40px auto;background:white;border-radius:16px;
                box-shadow:0 4px 24px rgba(0,0,0,0.08);overflow:hidden">

      <div style="background:linear-gradient(135deg,#1346A3,#0D9488);padding:32px;text-align:center">
        <div style="font-size:36px;margin-bottom:8px">&#127891;</div>
        <h1 style="color:white;margin:0;font-size:22px;font-weight:800">SchoolTrack AI</h1>
        <p style="color:rgba(255,255,255,0.8);margin:4px 0 0;font-size:13px">
          Academic Intelligence Platform &mdash; {institution}
        </p>
      </div>

      <div style="padding:32px">
        <p style="color:#1E293B;font-size:16px;margin-top:0">
          Dear <strong>{full_name}</strong>,
        </p>
        <p style="color:#475569;font-size:14px;line-height:1.7">
          Your <strong>{role_label}</strong> account on <strong>SchoolTrack AI</strong>
          has been created by the system administrator. Use the credentials below to log in.
        </p>

        <div style="background:#F1F5F9;border-radius:10px;padding:20px;margin:20px 0">
          <p style="margin:0 0 12px;font-size:12px;font-weight:700;
                    color:#64748B;text-transform:uppercase;letter-spacing:0.5px">
            Your Login Credentials
          </p>
          <table style="width:100%;border-collapse:collapse;font-size:12px;color:#1E293B">
            <tr>
              <td style="padding:6px 0;color:#64748B;width:140px">Role</td>
              <td style="padding:6px 0;font-weight:600">{role_label}</td>
            </tr>
            {matric_row}
            <tr>
              <td style="padding:6px 0;color:#64748B">Email</td>
              <td style="padding:6px 0;font-weight:600">{to_email}</td>
            </tr>
            <tr>
              <td style="padding:6px 0;color:#64748B">Password</td>
              <td style="padding:6px 0">
                <span style="background:#1346A3;color:white;padding:4px 12px;
                             border-radius:5px;font-family:monospace;font-size:15px;
                             letter-spacing:2px">{raw_password}</span>
              </td>
            </tr>
          </table>
        </div>

        <p style="color:#EF4444;font-size:12px;border-left:3px solid #EF4444;
                  padding-left:10px;margin:0 0 20px">
          &#9888; This email contains your temporary password. Log in and update it under
          <strong>Settings &rarr; Account</strong> immediately.
        </p>

        <p style="color:#475569;font-size:14px;line-height:1.7">
          ScholarTrack AI uses machine learning to track your academic performance
          and provide personalised recommendations.
        </p>
      </div>

      <div style="background:#F8FAFC;padding:20px 32px;border-top:1px solid #E2E8F0;text-align:center">
        <p style="margin:0;color:#94A3B8;font-size:12px">
          Automated message from ScholarTrack AI &middot; {institution}<br>
          Do not reply to this email.
        </p>
      </div>
    </div>
    </body></html>
    """
    return send_email(to_email, f'Welcome to ScholarTrack AI — Your {role_label} Account', html)


def notify_at_risk(
    student_name: str,
    student_email: str,
    risk_level: str,
    recommendation: str,
) -> bool:
    """Notify a student when the AI flags them as at-risk."""
    risk_color = {'high': '#DC2626', 'medium': '#D97706', 'low': '#059669'}.get(risk_level, '#1346A3')
    html = f"""
    <html><body style="font-family:'Segoe UI',Arial,sans-serif;background:#F8FAFC;margin:0;padding:0">
    <div style="max-width:560px;margin:40px auto;background:white;border-radius:16px;
                box-shadow:0 4px 24px rgba(0,0,0,0.08);overflow:hidden">

      <div style="background:linear-gradient(135deg,#1346A3,#0D9488);padding:24px 32px">
        <h1 style="color:white;margin:0;font-size:20px;font-weight:800">SchoolTrack AI</h1>
        <p style="color:rgba(255,255,255,0.75);margin:4px 0 0;font-size:13px">Academic Risk Alert</p>
      </div>

      <div style="padding:32px">
        <p style="color:#1E293B;font-size:15px;margin-top:0">Dear <strong>{student_name}</strong>,</p>

        <div style="background:{risk_color}14;border:1px solid {risk_color}33;
                    border-radius:10px;padding:16px;margin-bottom:20px;text-align:center">
          <div style="font-size:28px;font-weight:900;color:{risk_color}">
            {risk_level.upper()} RISK
          </div>
          <p style="margin:6px 0 0;font-size:13px;color:#475569">
            Your academic trajectory has been flagged by the AI prediction engine.
          </p>
        </div>

        <h3 style="color:#1E293B;font-size:14px;margin-bottom:10px">AI Recommendations</h3>
        <div style="background:#F8FAFC;border-radius:8px;padding:16px;font-size:14px;
                    color:#475569;line-height:1.8;white-space:pre-line">{recommendation}</div>

        <p style="color:#475569;font-size:13px;margin-top:20px">
          Log in to ScholarTrack AI to view your full prediction and weak-area breakdown.
        </p>
      </div>

      <div style="background:#F8FAFC;padding:16px 32px;border-top:1px solid #E2E8F0;text-align:center">
        <p style="margin:0;color:#94A3B8;font-size:12px">ScholarTrack AI &middot; Bowen University</p>
      </div>
    </div>
    </body></html>
    """
    return send_email(
        student_email,
        f'ScholarTrack AI — Academic Risk Alert ({risk_level.capitalize()})',
        html,
    )


def notify_lecturer_alert(
    lecturer_email: str,
    student_name: str,
    course_code: str,
    risk_level: str,
) -> bool:
    """Alert a lecturer when a student in their course is flagged at-risk."""
    html = f"""
    <html><body style="font-family:'Segoe UI',Arial,sans-serif;background:#F8FAFC;margin:0;padding:0">
    <div style="max-width:560px;margin:40px auto;background:white;border-radius:16px;
                box-shadow:0 4px 24px rgba(0,0,0,0.08);overflow:hidden">

      <div style="background:linear-gradient(135deg,#1346A3,#0D9488);padding:24px 32px">
        <h1 style="color:white;margin:0;font-size:20px;font-weight:800">SchoolTrack AI</h1>
        <p style="color:rgba(255,255,255,0.75);margin:4px 0 0;font-size:13px">At-Risk Student Alert</p>
      </div>

      <div style="padding:32px">
        <p style="color:#1E293B;font-size:15px;margin-top:0">Dear Lecturer,</p>
        <p style="color:#475569;font-size:14px;line-height:1.7">
          The AI prediction engine has flagged student <strong>{student_name}</strong> as
          <strong style="color:#DC2626">{risk_level.upper()} RISK</strong>
          in course <strong>{course_code}</strong>.
        </p>
        <p style="color:#475569;font-size:14px;line-height:1.7">
          Please log in to the Educator Dashboard to view the full risk breakdown
          and consider scheduling a follow-up or intervention.
        </p>
      </div>

      <div style="background:#F8FAFC;padding:16px 32px;border-top:1px solid #E2E8F0;text-align:center">
        <p style="margin:0;color:#94A3B8;font-size:12px">ScholarTrack AI &middot; Bowen University</p>
      </div>
    </div>
    </body></html>
    """
    return send_email(
        lecturer_email,
        f'ScholarTrack AI — At-Risk Student: {student_name} ({course_code})',
        html,
    )

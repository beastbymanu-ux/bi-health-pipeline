import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random, hashlib

st.set_page_config(
    page_title="Patient Data Pipeline",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
[data-testid="stMetricValue"] { font-size:1.6rem; font-weight:700; }
.card-ok    { background:#0a3d1a; border-left:5px solid #00d4aa; padding:12px 16px; border-radius:6px; margin:5px 0; color:#ffffff !important; font-size:1.05rem; font-weight:600; line-height:1.6; }
.card-warn  { background:#3d2e00; border-left:5px solid #ffcc00; padding:12px 16px; border-radius:6px; margin:5px 0; color:#ffffff !important; font-size:1.05rem; font-weight:600; line-height:1.6; }
.card-err   { background:#5a0a0a; border-left:5px solid #ff4444; padding:12px 16px; border-radius:6px; margin:5px 0; color:#ffffff !important; font-size:1.05rem; font-weight:600; line-height:1.6; }
.card-info  { background:#1a2a3a; border-left:5px solid #4a90e2; padding:12px 16px; border-radius:6px; margin:5px 0; color:#ffffff !important; font-size:1.05rem; line-height:1.6; }
.card-info b{ color:#00d4aa !important; }
.section-tag{ background:#1a2a3a; border-left:4px solid #4a90e2; padding:8px 14px; border-radius:4px; margin:8px 0; color:#ffffff !important; font-size:0.95rem; font-weight:600; letter-spacing:0.04em; }
.gdpr-badge { background:#0a3d1a; border:2px solid #00d4aa; padding:10px 16px; border-radius:8px; margin:6px 0; color:#ffffff !important; font-size:1.05rem; font-weight:700; text-align:center; }
.fine-tag   { background:#5a0a0a; border-left:5px solid #ff4444; padding:12px 16px; border-radius:6px; margin:6px 0; color:#ffffff !important; font-size:1.1rem; font-weight:700; }
</style>
""", unsafe_allow_html=True)

# ── Synthetic data ────────────────────────────────────────────
random.seed(99)

DEPARTMENTS = ["Cardiology","Oncology","Neurology","Pediatrics","Emergency","Surgery","Radiology","ICU"]
DATA_SOURCES = ["EHR (Epic)","Lab System (HL7)","Imaging (DICOM)","Pharmacy (Rx)","Wearable (IoT)","Insurance Claims"]
RECORD_TYPES = ["Patient Demographics","Diagnosis (ICD-10)","Lab Results","Imaging Report","Prescription","Vital Signs","Discharge Summary"]
CONSENT_STATUS = ["Consented","Withdrawn","Pending","Expired"]

def pseudo_id(name: str) -> str:
    return "PAT-" + hashlib.sha256(name.encode()).hexdigest()[:8].upper()

PATIENT_NAMES = [
    "María García","Carlos López","Ana Martínez","Luis Fernández","Carmen Sánchez",
    "José Torres","Isabel Díaz","Manuel Pérez","Pilar Rodríguez","Antonio Herrera",
    "Elena Morales","Francisco Romero","Dolores Jiménez","Pablo Alonso","Rosa Gutiérrez",
    "Miguel Núñez","Concepción Reyes","Rafael Vázquez","Teresa Molina","Jorge Castro",
]

def make_records(n=60):
    rows = []
    for i in range(n):
        name = PATIENT_NAMES[i % len(PATIENT_NAMES)]
        dept = random.choice(DEPARTMENTS)
        src  = random.choice(DATA_SOURCES)
        rtype= random.choice(RECORD_TYPES)
        days_ago = random.randint(0, 89)
        encrypted = random.choices([True, False], weights=[95, 5])[0]
        consent   = random.choices(CONSENT_STATUS, weights=[75,5,12,8])[0]
        audit_ok  = encrypted and consent == "Consented"
        rows.append({
            "patient_id":  pseudo_id(name + str(i)),
            "department":  dept,
            "source":      src,
            "record_type": rtype,
            "date":        (datetime.today() - timedelta(days=days_ago)).strftime("%Y-%m-%d"),
            "encrypted":   encrypted,
            "consent":     consent,
            "audit_status": "✅ Compliant" if audit_ok else ("⚠️ Review" if consent=="Pending" else "❌ Violation"),
            "size_kb":     random.randint(2, 4800),
            "retention_days": random.randint(30, 3650),
        })
    return pd.DataFrame(rows)

def make_audit_log(n=40):
    actions = ["READ","WRITE","EXPORT","DELETE","ANONYMISE","CONSENT_UPDATE","ACCESS_DENIED"]
    roles   = ["Cardiologist","Nurse","Data Engineer","Radiologist","Admin","External Auditor"]
    rows = []
    for i in range(n):
        mins_ago = random.randint(1, 2880)
        action   = random.choices(actions, weights=[40,25,10,5,8,7,5])[0]
        rows.append({
            "timestamp": (datetime.now()-timedelta(minutes=mins_ago)).strftime("%Y-%m-%d %H:%M"),
            "patient_id": "PAT-" + hashlib.sha256(str(i).encode()).hexdigest()[:8].upper(),
            "action":    action,
            "role":      random.choice(roles),
            "department":random.choice(DEPARTMENTS),
            "ip_hash":   hashlib.sha256(f"192.168.1.{random.randint(1,50)}".encode()).hexdigest()[:12],
            "status":    "ALLOWED" if action != "ACCESS_DENIED" else "BLOCKED",
            "gdpr_article": random.choice(["Art.9(2)(h)","Art.5(1)(f)","Art.32","Art.17","Art.7"]),
        })
    return pd.DataFrame(rows).sort_values("timestamp", ascending=False).reset_index(drop=True)

df_records = make_records(60)
df_audit   = make_audit_log(40)

# Compliance stats
total     = len(df_records)
compliant = len(df_records[df_records["audit_status"]=="✅ Compliant"])
encrypted = df_records["encrypted"].sum()
violations= len(df_records[df_records["audit_status"]=="❌ Violation"])
pending   = len(df_records[df_records["consent"]=="Pending"])

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 Patient Data Pipeline")
    st.caption("GDPR Art.9 compliant clinical data processing")
    st.divider()
    st.markdown("### View")
    view = st.radio("", ["📊 Compliance Dashboard","🔒 Encryption & Consent","📋 Audit Trail","⚖️ GDPR Risk & ROI"], label_visibility="collapsed")
    st.divider()
    st.markdown("### Pipeline Status")
    st.metric("EHR Connector",    "✅ Live",   "Epic HL7 FHIR")
    st.metric("Encryption",       "✅ Active", "Fernet AES-128")
    st.metric("Audit Logger",     "✅ Active", "SQLAlchemy")
    st.metric("Consent Engine",   "✅ Active", "Art.7 compliant")
    st.metric("Anonymisation",    "✅ Active", "k-anonymity k=5")
    st.divider()
    st.markdown("### Infrastructure")
    st.code("PostgreSQL (encrypted)\nFernet (cryptography)\nFastAPI REST\nDocker on Vultr VPS", language="text")
    st.caption("Zero patient data leaves hospital infrastructure")
    st.markdown('<div class="gdpr-badge">🛡️ GDPR Art.9 Compliant<br>ISO 27001 Ready</div>', unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────
st.title("🏥 GDPR-Compliant Patient Data Pipeline")
st.markdown("**Private clinical data processing** — Fernet encryption · consent management · Art.9 audit trail · anonymisation · zero cloud exposure")
st.divider()

# ══════════════════════════════════════════════════════════════
if "📊 Compliance Dashboard" in view:
    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("Records Processed", f"{total:,}")
    k2.metric("Compliant Records", f"{compliant}", f"{compliant/total*100:.1f}%")
    k3.metric("Encrypted", f"{encrypted}", f"{encrypted/total*100:.1f}%")
    k4.metric("Violations", f"{violations}", "❌ Immediate action" if violations else "✅ Clean")
    k5.metric("Pending Consent", f"{pending}", "⚠️ Review required" if pending else "✅ Clear")
    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="section-tag">📊 COMPLIANCE BY DEPARTMENT</div>', unsafe_allow_html=True)
        dept_comp = df_records.groupby("department").apply(
            lambda x: round(len(x[x["audit_status"]=="✅ Compliant"])/len(x)*100, 1)
        ).sort_values()
        colors = ["#ff4444" if v<80 else "#ffcc00" if v<95 else "#00d4aa" for v in dept_comp.values]
        fig_dept = go.Figure(go.Bar(
            x=dept_comp.values, y=dept_comp.index, orientation="h",
            marker_color=colors,
            text=[f"{v}%" for v in dept_comp.values], textposition="outside",
            textfont=dict(color="#ffffff", size=12)
        ))
        fig_dept.add_vline(x=95, line_dash="dot", line_color="#00d4aa",
                           annotation_text="95% target", annotation_font_color="#00d4aa")
        fig_dept.update_layout(
            paper_bgcolor="#0e1117", plot_bgcolor="#0e1117",
            font=dict(color="#ffffff"),
            xaxis=dict(gridcolor="#1f2937", title="Compliance %"),
            yaxis=dict(gridcolor="#1f2937"),
            margin=dict(t=10,b=10,r=60)
        )
        st.plotly_chart(fig_dept, use_container_width=True)

    with c2:
        st.markdown('<div class="section-tag">🗂️ RECORDS BY TYPE</div>', unsafe_allow_html=True)
        type_counts = df_records["record_type"].value_counts()
        fig_pie = go.Figure(go.Pie(
            labels=type_counts.index, values=type_counts.values,
            marker=dict(
                colors=["#4a90e2","#00d4aa","#ff9900","#ff6b6b","#a78bfa","#ffcc00","#00cfff"],
                line=dict(color="#000000", width=1)
            ),
            hole=0.38
        ))
        fig_pie.update_traces(
            textposition="inside", textinfo="percent+label",
            insidetextfont=dict(color="#FFFFFF", size=11, family="sans-serif"),
        )
        fig_pie.update_layout(
            paper_bgcolor="#0e1117", font=dict(color="#ffffff"),
            legend=dict(bgcolor="#111827", font=dict(color="#ffffff")),
            margin=dict(t=10,b=10)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown('<div class="section-tag">🚨 VIOLATIONS & PENDING REVIEWS</div>', unsafe_allow_html=True)
    flagged = df_records[df_records["audit_status"] != "✅ Compliant"].head(8)
    for _, row in flagged.iterrows():
        css  = "card-err" if "Violation" in row["audit_status"] else "card-warn"
        icon = "❌" if "Violation" in row["audit_status"] else "⚠️"
        st.markdown(
            f'<div class="{css}">{icon} <strong>{row["patient_id"]}</strong> — '
            f'{row["record_type"]} · {row["department"]}<br>'
            f'Source: {row["source"]} &nbsp;|&nbsp; '
            f'Consent: <strong>{row["consent"]}</strong> &nbsp;|&nbsp; '
            f'Encrypted: {"✅" if row["encrypted"] else "❌"} &nbsp;|&nbsp; '
            f'Date: {row["date"]}</div>',
            unsafe_allow_html=True
        )

# ══════════════════════════════════════════════════════════════
elif "🔒 Encryption & Consent" in view:
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Fernet Encrypted", f"{encrypted}/{total}", f"{encrypted/total*100:.1f}%")
    c2.metric("Consented (Art.7)", f"{len(df_records[df_records['consent']=='Consented'])}", "")
    c3.metric("Withdrawn", f"{len(df_records[df_records['consent']=='Withdrawn'])}", "→ Purge queue")
    c4.metric("Encryption Coverage", f"{encrypted/total*100:.1f}%", "Target: 100%")
    st.divider()

    st.markdown('<div class="section-tag">🔑 ENCRYPTION STATUS BY DATA SOURCE</div>', unsafe_allow_html=True)
    src_enc = df_records.groupby("source").apply(
        lambda x: round(x["encrypted"].sum()/len(x)*100, 1)
    ).sort_values()
    colors = ["#ff4444" if v<90 else "#ffcc00" if v<99 else "#00d4aa" for v in src_enc.values]
    fig_enc = go.Figure(go.Bar(
        x=src_enc.values, y=src_enc.index, orientation="h",
        marker_color=colors,
        text=[f"{v}%" for v in src_enc.values], textposition="outside",
        textfont=dict(color="#ffffff", size=12)
    ))
    fig_enc.add_vline(x=100, line_dash="dot", line_color="#00d4aa",
                      annotation_text="100% target (Art.32)", annotation_font_color="#00d4aa")
    fig_enc.update_layout(
        paper_bgcolor="#0e1117", plot_bgcolor="#0e1117", font=dict(color="#ffffff"),
        xaxis=dict(gridcolor="#1f2937", title="Encrypted %"),
        yaxis=dict(gridcolor="#1f2937"), margin=dict(t=10,b=10,r=80)
    )
    st.plotly_chart(fig_enc, use_container_width=True)

    st.markdown('<div class="section-tag">📋 CONSENT REGISTER — GDPR Art.7</div>', unsafe_allow_html=True)
    consent_counts = df_records["consent"].value_counts()
    c1, c2 = st.columns(2)
    with c1:
        fig_con = go.Figure(go.Pie(
            labels=consent_counts.index, values=consent_counts.values,
            marker=dict(
                colors=["#00d4aa","#ff4444","#ffcc00","#ff9900"],
                line=dict(color="#000000", width=1)
            ),
            hole=0.4
        ))
        fig_con.update_traces(
            textposition="inside", textinfo="percent+label",
            insidetextfont=dict(color="#FFFFFF", size=12, family="sans-serif"),
        )
        fig_con.update_layout(
            paper_bgcolor="#0e1117", font=dict(color="#ffffff"),
            legend=dict(bgcolor="#111827", font=dict(color="#ffffff")),
            margin=dict(t=10,b=10)
        )
        st.plotly_chart(fig_con, use_container_width=True)
    with c2:
        for status, css, desc in [
            ("Consented",  "card-ok",   "Art.7 consent recorded. Data processing lawful."),
            ("Pending",    "card-warn",  "Awaiting patient confirmation. Processing suspended."),
            ("Withdrawn",  "card-err",   "Art.17 right to erasure triggered. Purge scheduled."),
            ("Expired",    "card-warn",  "Consent past retention window. Re-consent required."),
        ]:
            n = len(df_records[df_records["consent"]==status])
            st.markdown(f'<div class="{css}"><strong>{status}</strong>: {n} records<br><span style="font-size:0.95rem;color:#d1d5db;">{desc}</span></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
elif "📋 Audit Trail" in view:
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Audit Events (48h)", len(df_audit))
    k2.metric("Access Denied", len(df_audit[df_audit["status"]=="BLOCKED"]), "🛡️ Prevented")
    k3.metric("Export Events", len(df_audit[df_audit["action"]=="EXPORT"]), "⚠️ High risk")
    k4.metric("Anonymise Events", len(df_audit[df_audit["action"]=="ANONYMISE"]), "✅ Compliant")
    st.divider()

    st.markdown('<div class="section-tag">📋 REAL-TIME AUDIT LOG — ALL ACCESS EVENTS</div>', unsafe_allow_html=True)
    for _, row in df_audit.head(20).iterrows():
        if row["status"] == "BLOCKED":
            css, icon = "card-err", "🚫"
        elif row["action"] in ["EXPORT","DELETE"]:
            css, icon = "card-warn", "⚠️"
        elif row["action"] == "ANONYMISE":
            css, icon = "card-ok", "🛡️"
        else:
            css, icon = "card-info", "📋"
        st.markdown(
            f'<div class="{css}">{icon} <strong>{row["action"]}</strong> &nbsp;'
            f'<span style="color:#9ca3af;font-size:0.9rem;">[{row["patient_id"]}]</span><br>'
            f'<span style="font-size:0.9rem;">'
            f'Role: <strong>{row["role"]}</strong> · {row["department"]} &nbsp;|&nbsp; '
            f'{row["timestamp"]} &nbsp;|&nbsp; '
            f'IP hash: <code>{row["ip_hash"]}</code> &nbsp;|&nbsp; '
            f'GDPR: <strong>{row["gdpr_article"]}</strong>'
            f'</span></div>',
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown('<div class="section-tag">📊 AUDIT EVENTS BY ACTION TYPE</div>', unsafe_allow_html=True)
    action_counts = df_audit["action"].value_counts()
    action_colors = {"READ":"#4a90e2","WRITE":"#00d4aa","EXPORT":"#ffcc00","DELETE":"#ff4444",
                     "ANONYMISE":"#00ff88","CONSENT_UPDATE":"#a78bfa","ACCESS_DENIED":"#ff6b6b"}
    fig_actions = go.Figure(go.Bar(
        x=action_counts.index,
        y=action_counts.values,
        marker_color=[action_colors.get(a,"#888888") for a in action_counts.index],
        text=action_counts.values, textposition="outside",
        textfont=dict(color="#ffffff", size=13)
    ))
    fig_actions.update_layout(
        paper_bgcolor="#0e1117", plot_bgcolor="#0e1117", font=dict(color="#ffffff"),
        yaxis=dict(gridcolor="#1f2937"), xaxis=dict(gridcolor="#1f2937"),
        margin=dict(t=10,b=10)
    )
    st.plotly_chart(fig_actions, use_container_width=True)

# ══════════════════════════════════════════════════════════════
elif "⚖️ GDPR Risk & ROI" in view:
    annual_revenue = 12_000_000
    max_fine       = annual_revenue * 0.04
    saas_cost_mo   = 1_800
    setup_cost     = 8_400
    payback_mo     = round(setup_cost / saas_cost_mo, 1)

    st.markdown('<div class="section-tag">⚖️ GDPR ART.9 FINE EXPOSURE</div>', unsafe_allow_html=True)
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Org Annual Revenue (est.)", f"€{annual_revenue/1e6:.0f}M")
    k2.metric("Max GDPR Art.9 Fine", f"€{max_fine/1e6:.2f}M", "4% global turnover")
    k3.metric("Current Violation Count", f"{violations}", "❌ Requires action" if violations else "✅ Clean")
    k4.metric("Fine Risk (current)", f"€{violations * 50000:,}", f"@€50K avg per incident")

    if violations:
        st.markdown(
            f'<div class="fine-tag">🚨 <strong>ACTIVE RISK:</strong> {violations} unencrypted Art.9 records detected. '
            f'Estimated fine exposure: <span style="font-size:1.3rem; color:#FF4B4B;">€{violations*50000:,}</span>. '
            f'Remediation: encrypt + obtain consent within 72 hours (Art.33 breach notification window).</div>',
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown('<div class="section-tag">💰 TCO: ON-PREMISE vs. CLOUD HEALTH SaaS</div>', unsafe_allow_html=True)
    months = list(range(1,37))
    saas_cum  = [saas_cost_mo * m for m in months]
    selfh_cum = [setup_cost + 72 * m / 12 for m in months]   # €72/yr VPS share
    fig_tco = go.Figure()
    fig_tco.add_trace(go.Scatter(x=[f"M{m}" for m in months], y=saas_cum,
        name="Cloud SaaS (e.g. Veeva / Salesforce Health)", line=dict(color="#ff4444",width=2.5),
        fill="tozeroy", fillcolor="rgba(255,68,68,0.08)"))
    fig_tco.add_trace(go.Scatter(x=[f"M{m}" for m in months], y=selfh_cum,
        name="This platform (self-hosted)", line=dict(color="#00d4aa",width=2.5),
        fill="tozeroy", fillcolor="rgba(0,212,170,0.08)"))
    fig_tco.update_layout(
        paper_bgcolor="#0e1117", plot_bgcolor="#0e1117", font=dict(color="#ffffff"),
        legend=dict(bgcolor="#111827", font=dict(color="#ffffff")),
        yaxis=dict(gridcolor="#1f2937", title="Cumulative Cost (€)"),
        xaxis=dict(gridcolor="#1f2937"), margin=dict(t=10,b=10)
    )
    st.plotly_chart(fig_tco, use_container_width=True)

    st.markdown('<div class="section-tag">📋 GDPR COMPLIANCE CHECKLIST</div>', unsafe_allow_html=True)
    checks = [
        ("Art.9(2)(h)", "Processing for medical diagnosis/treatment", "✅","Consent framework active"),
        ("Art.5(1)(f)", "Integrity & confidentiality (encryption)", "✅" if encrypted/total>0.95 else "⚠️", f"Fernet AES-128 — {encrypted/total*100:.1f}% coverage"),
        ("Art.32",      "Appropriate technical security measures", "✅","Encrypted at rest + in transit (TLS 1.3)"),
        ("Art.7",       "Conditions for consent", "✅" if pending<5 else "⚠️", f"{len(df_records[df_records['consent']=='Consented'])} consented · {pending} pending"),
        ("Art.17",      "Right to erasure", "✅","Withdrawal triggers automated purge queue"),
        ("Art.30",      "Records of processing activities", "✅","Full audit log — SQLite, on-premise"),
        ("Art.33",      "Breach notification within 72h", "✅","Automated alerting on violation detection"),
        ("Art.28",      "Processor obligations", "✅","Zero data sent to third-party processors"),
    ]
    for article, name, status, note in checks:
        css = "card-ok" if status=="✅" else "card-warn"
        st.markdown(
            f'<div class="{css}">{status} <strong>{article}</strong> — {name}<br>'
            f'<span style="font-size:0.95rem;color:#d1d5db;">{note}</span></div>',
            unsafe_allow_html=True
        )

st.caption("Built by OpenClaw Labs · Senior AI/Data Engineering · openclawlabs-ai.duckdns.org")

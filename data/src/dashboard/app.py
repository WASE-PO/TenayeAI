"""
Interactive Dashboard for Public Health Sentinel - Ethiopia
Multi-language support: English, Amharic, Oromia, Tigray
Run with: python -m streamlit run data/src/dashboard/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta, date, timezone
import warnings
import os
import joblib
import subprocess
import sys
import csv
import time
import uuid
import json
import hashlib
import shutil
import io
from pathlib import Path

# Add project src to path for db_manager import
sys.path.append(str(Path(__file__).resolve().parents[1]))
try:
    from db_manager import HealthDBManager
except ImportError:
    HealthDBManager = None

warnings.filterwarnings('ignore')

def _safe_set_page_config():
    try:
        st.set_page_config(
            page_title="Public Health Sentinel - Ethiopia",
            page_icon="🏥",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    except Exception:
        return


_safe_set_page_config()

# Translations dictionary
TRANSLATIONS = {
    'English': {
        'title': '🏥 Public Health Sentinel - Ethiopia',
        'subtitle': 'AI-Powered Disease Surveillance & Analytics Dashboard',
        'controls': '📊 Dashboard Controls',
        'select_lang': 'Select Language',
        'select_date': 'Select Date Range',
        'select_region': 'Select Region',
        'select_disease': 'Select Disease',
        'select_age': 'Select Age Group',
        'all': 'All',
        'metrics_header': '📈 Key Metrics',
        'total_cases': 'Total Cases',
        'total_deaths': 'Total Deaths',
        'mortality_rate': 'Mortality Rate',
        'avg_severity': 'Avg Severity Index',
        'trends_header': '📊 Disease Trends & Analysis',
        'cases_over_time': 'Disease Cases Over Time',
        'daily_cases': 'Daily Disease Cases',
        'cases_by_region': 'Cases by Region',
        'cases_by_disease': 'Cases by Disease',
        'demographic_header': '### Demographic Analysis',
        'cases_by_age': 'Cases by Age Group',
        'cases_by_gender': 'Cases by Gender',
        'advanced_header': '## 🔍 Advanced Analytics',
        'env_tab': 'Environmental Factors',
        'risk_tab': 'Risk Assessment',
        'seasonal_tab': 'Seasonal Analysis',
        'corr_tab': 'Disease Correlation',
        'env_corr': '### Correlation with Environmental Factors',
        'risk_map': '### Regional Vulnerability Map',
        'vuln_score': 'Average Vulnerability Score by Region',
        'seasonal_trends': '### Average Cases by Month (Seasonal Trends)',
        'disease_corr': '### Inter-Disease Correlation Heatmap',
        'pattern_header': '## 📌 Disease Pattern Insights',
        'top_diseases': 'Top Diseases by Prevalence',
        'severity_by_region': 'Severity Index by Region',
        'prevalence_desc': 'Prevalence is calculated as cases per 100,000 people (proxy by population density).',
        'seasonal_pattern': 'Seasonal Pattern Heatmap',
        'smart_insights': '🤖 AI-Powered Smart Insights & Forecasting',
        'forecast_tab': 'Disease Forecasting',
        'alerts_tab': 'Risk Alerts',
        'forecast_title': '### Predicted Cases for Next Month',
        'risk_level': 'Risk Level',
        'recommendation': 'Recommendation',
        'low_risk': '🟢 Low Risk',
        'med_risk': '🟡 Moderate Risk',
        'high_risk': '🔴 High Risk',
        'outbreak_alert': '⚠️ Potential Outbreak Detected!',
        'automation_header': '⚙️ Automation & Live Data',
        'refresh_data': 'Refresh Dashboard Data',
        'simulate_live': 'Simulate Live Data Update',
        'generating': 'Generating new health data...',
        'success_gen': 'Successfully updated with new data records!',
        'mdss_tab': 'Medical Decision Support',
        'mdss_header': '🩺 Medical Decision Support System (MDSS)',
        'mdss_subheader': 'Symptom Analysis & Triage Recommendation',
        'input_symptoms': 'Select Symptoms',
        'input_age': 'Patient Age',
        'input_gender': 'Patient Gender',
        'input_history': 'Medical History / Notes',
        'analyze_btn': 'Analyze Symptoms',
        'possible_conditions': 'Possible Conditions (Ranked by Probability)',
        'red_flags': '🚩 Red-Flag Symptoms Detected',
        'recommendation_header': '🏥 Action Recommendation',
        'self_care': '🟢 Self-Care: Monitor symptoms at home. Rest and hydrate.',
        'visit_clinic': '🟡 Visit Clinic: Schedule an appointment with a healthcare provider soon.',
        'emergency': '🔴 EMERGENCY CARE: Seek immediate medical attention at the nearest hospital.',
        'disclaimer': '⚠️ DISCLAIMER: This system provides support based on patterns but is NOT a final diagnosis. Always consult a qualified medical professional.',
        'lifestyle_tab': 'Lifestyle Assessment',
        'lifestyle_header': '🥗 Lifestyle-Based Chronic Disease Risk Assessment',
        'lifestyle_subheader': 'Analyze your lifestyle factors to predict chronic disease risk levels.',
        'diet_label': 'Diet Quality',
        'diet_poor': 'Poor (High sugar/processed)',
        'diet_avg': 'Average (Mixed)',
        'diet_good': 'Good (Balanced/Whole foods)',
        'activity_label': 'Physical Activity (hrs/week)',
        'sleep_label': 'Average Sleep (hrs/night)',
        'smoking_label': 'Smoking Status',
        'alcohol_label': 'Alcohol Consumption',
        'family_history_label': 'Family History of Chronic Disease',
        'risk_analysis_header': '📊 Risk Analysis Result',
        'overall_risk': 'Overall Chronic Disease Risk',
        'reasoning_header': '💡 Reasoning & Observations',
        'preventive_header': '🛡️ Preventive Recommendations',
        'medication_tab': 'Medication Safety',
        'medication_header': '💊 Medication Safety & Interaction Checker',
        'medication_subheader': 'Review drug interactions, risks, and contraindications.',
        'input_meds': 'Select Current Medications',
        'input_conditions': 'Existing Patient Conditions',
        'interaction_found': '⚠️ Interaction Detected',
        'contraindication_found': '🚫 Contraindication Detected',
        'side_effects': 'Common Side Effects',
        'safe_alternatives': 'Possible Safer Alternatives',
        'clear_explanation': 'Simplified Explanation',
        'automated_report': '📋 Automated Health Insights Report',
        'pattern_summary_header': '### 📊 Pattern & Trend Analysis',
        'abnormalities_header': '### 🚨 Detected Abnormalities & Outliers',
        'age_risk_header': '### 👥 Demographic Risk Profile',
        'seasonal_changes_header': '### 🌡️ Seasonal Health Changes',
        'recommendations_header': '### 💡 Strategic Recommendations',
        'common_diseases_label': 'Most Common Diseases',
        'high_risk_age_label': 'Highest Risk Age Group',
        'peak_season_label': 'Peak Health Burden Season',
        'abnormality_detected': 'Abnormal spike detected in {region} for {disease} ({value} cases).',
        'urgency_level': 'Urgency Level',
        'non_urgent': '🟢 Non-Urgent',
        'urgent': '🟡 Urgent',
        'emergency_urgency': '🔴 EMERGENCY',
        'immediate_actions': '🏃 Immediate Actions',
        'reasoning_triage': '🧠 Triage Reasoning',
        'report_tab': 'Health Report',
        'report_header': '📋 Comprehensive Patient Health Report',
        'report_subheader': 'Generate a professional clinical summary for the patient.',
        'report_clinical_summary': '1. Clinical Summary',
        'report_diff_diagnosis': '2. Differential Diagnosis Possibilities',
        'report_lab_interpret': '3. Lab Test Interpretations',
        'report_risk_factors': '4. Risk Factor Analysis',
        'report_physician_recs': '5. Physician Recommendations',
        'generate_report_btn': 'Generate Hospital Report',
        'download_report': 'Download Report (Text)',
        'treatment_tab': 'Treatment Planner',
        'treatment_header': '📋 Personalized Treatment & Care Planner',
        'treatment_subheader': 'Generate evidence-based care plans based on patient profile.',
        'input_weight': 'Weight (kg)',
        'input_labs': 'Lab Results (e.g., HbA1c: 7.5, BP: 140/90)',
        'plan_diet': '🥗 Dietary Plan',
        'plan_exercise': '🏃 Exercise Guidance',
        'plan_meds': '💊 Medication & Safety',
        'plan_lifestyle': '🧘 Lifestyle Adjustments',
        'generate_plan_btn': 'Generate Personalized Plan',
        'disclaimer_short': '⚠️ Support only. Consult a doctor.',
        'resource_tab': 'Resource Optimization',
        'resource_header': '🏥 Hospital Resource & Flow Optimization',
        'resource_subheader': 'Analyze patient flow and resource usage to improve efficiency.',
        'input_staff': 'Available Staff (Doctors/Nurses)',
        'input_beds': 'Total Available Beds',
        'input_flow': 'Current Patient Inflow (patients/hour)',
        'optimize_btn': 'Analyze & Optimize Flow',
        'waiting_time_label': 'Estimated Waiting Time',
        'efficiency_label': 'Operational Efficiency',
        'resource_status_label': 'Resource Status',
        'strategy_header': '📋 Recommended Optimization Strategies',
        'strategy_staffing': 'Staffing Adjustment',
        'strategy_beds': 'Bed Management',
        'strategy_waiting': 'Wait Time Reduction',
        'note': '💡 Note: Vulnerability score is calculated based on age risk, healthcare access, and disease severity.',
        'raw_data': '## 📋 Raw Data Preview',
        'footer': '© 2026 Public Health Sentinel - Ethiopia. All Rights Reserved.',
        'subscribe_header': 'Subscribe to email/SMS alerts',
        'subscribe_method': 'Method',
        'subscribe_contact': 'Email address / Phone number',
        'subscribe_region': 'Region',
        'subscribe_disease': 'Disease',
        'subscribe_save': 'Subscribe',
        'subscribe_missing': 'Please enter email/phone.',
        'subscribe_done': 'Subscribed.',
        'daily_summary_header': 'Daily summary report',
        'daily_report_date': 'Report date',
        'generate_daily_report': 'Generate daily summary report',
        'save_report': 'Save report to file',
        'pre_generated_reports': 'Pre-generated reports',
        'no_reports': 'No pre-generated reports found yet.',
        'select_report': 'Select report',
        'preview_report': 'Preview report',
        'download_daily_report': 'Download report (text)',
        'education_header': 'Educational content',
        'education_expand': 'Open educational content',
        'officer_toolkit': 'Field Officer toolkit',
        'toolkit_submit': 'Submit and update case reports',
        'toolkit_upload': 'Upload anonymized patient data',
        'toolkit_outbreak': 'Report outbreak incidents',
        'toolkit_followup': 'Assign follow-up tasks',
        'toolkit_access': 'Request data access for research studies',
        'data_access_header': 'Request data access for studies',
        'full_name': 'Full name',
        'organization': 'Organization / Institution',
        'purpose': 'Research purpose and use case',
        'data_requested': 'Data requested',
        'submit_request': 'Submit access request',
        'request_missing': 'Please enter your name and research purpose.',
        'request_done': 'Data access request submitted. Our team will review it.',
        'login_title': 'Public Health Sentinel - Ethiopia',
        'choose_access': 'Choose access type:',
        'public_access': 'Public access',
        'public_features': '- View disease trends and dashboards\n- Download pre-generated reports\n- Subscribe to email/SMS alerts\n- View educational content',
        'view_public_btn': 'Enter public dashboard',
        'officer_login': 'Data reporter login',
        'admin_login': 'Admin login',
        'username': 'Username',
        'password': 'Password',
        'login_officer_btn': 'Login as reporter',
        'login_admin_btn': 'Login as admin',
        'invalid_login': 'Invalid username or password.',
        'male': 'Male',
        'female': 'Female',
        'other': 'Other',
        'role_admin': 'Admin',
        'role_reporter': 'Reporter',
        'role_public': 'Public',
        'med_doctor_note': 'Consult your doctor about these potential safer options if you experience side effects:',
        'med_explanation': 'Some medicines don\'t play well together. When two medicines interact, one might make the other too strong (risking side effects) or too weak (so it doesn\'t work). Always tell your doctor about everything you are taking.',
        'no_interaction': 'No common drug-drug interactions found among selected medications.',
        'no_contraindication': 'No specific contraindications found for selected conditions.',
        'select_one_med': 'Please select at least one medication.',
        'role_label': 'Role',
        'user_label': 'User',
        'mdss_reason_emergency': 'Presence of life-threatening \'Red Flag\' symptoms requires immediate stabilization.',
        'mdss_action_emergency_1': 'Call emergency services or go to the nearest ER immediately.',
        'mdss_action_emergency_2': 'Do not wait for symptoms to worsen.',
        'mdss_action_emergency_3': 'Keep patient calm and in a comfortable position.',
        'mdss_reason_urgent': 'Symptoms match patterns for acute conditions requiring professional evaluation.',
        'mdss_action_urgent_1': 'Schedule an urgent appointment with your primary care clinic.',
        'mdss_action_urgent_2': 'Monitor for new \'Red Flag\' symptoms.',
        'mdss_action_urgent_3': 'Document symptom progression for the doctor.',
        'mdss_reason_non_urgent': 'Symptoms appear mild and do not currently match high-risk clinical patterns.',
        'mdss_action_non_urgent_1': 'Monitor symptoms at home.',
        'mdss_action_non_urgent_2': 'Rest, hydrate, and use over-the-counter support if appropriate.',
        'mdss_action_non_urgent_3': 'Visit a clinic if symptoms persist for more than 3 days.'
    },
    'አማርኛ': {
        'title': '🏥 የሕዝብ ጤና ጠባቂ - ኢትዮጵያ',
        'subtitle': 'በአርቴፊሻል ኢንተለጀንስ የታገዘ የበሽታ ክትትል እና ትንተና ዳሽቦርድ',
        'controls': '📊 የዳሽቦርድ መቆጣጠሪያዎች',
        'select_lang': 'ቋንቋ ይምረጡ',
        'select_date': 'የቀን ክልል ይምረጡ',
        'select_region': 'ክልል ይምረጡ',
        'select_disease': 'የበሽታ ዓይነት ይምረጡ',
        'select_age': 'የዕድሜ ክልል ይምረጡ',
        'all': 'ሁሉም',
        'metrics_header': '📈 ዋና ዋና መለኪያዎች',
        'total_cases': 'አጠቃላይ በሽተኞች',
        'total_deaths': 'አጠቃላይ ሞት',
        'mortality_rate': 'የሞት መጠን',
        'avg_severity': 'አማካይ የክብደት መለኪያ',
        'trends_header': '📊 የበሽታ አዝማሚያዎች እና ትንተና',
        'cases_over_time': 'የበሽታዎች ሁኔታ በጊዜ ሂደት',
        'daily_cases': 'ዕለታዊ የበሽታ ሁኔታዎች',
        'cases_by_region': 'በሽተኞች በክልል',
        'cases_by_disease': 'በሽተኞች በበሽታ ዓይነት',
        'demographic_header': '### የስነ-ህዝብ ትንተና',
        'cases_by_age': 'በሽተኞች በዕድሜ ክልል',
        'cases_by_gender': 'በሽተኞች በጾታ',
        'advanced_header': '## 🔍 የላቀ ትንተና',
        'env_tab': 'የአካባቢ ሁኔታዎች',
        'risk_tab': 'የአደጋ ግምገማ',
        'seasonal_tab': 'ወቅታዊ ትንተና',
        'corr_tab': 'የበሽታዎች ዝምድና',
        'env_corr': '### ከአካባቢ ሁኔታዎች ጋር ያለው ዝምድና',
        'risk_map': '### የክልሎች ተጋላጭነት ካርታ',
        'vuln_score': 'አማካይ የክልሎች ተጋላጭነት መጠን',
        'seasonal_trends': '### አማካይ በሽተኞች በወር (ወቅታዊ አዝማሚያዎች)',
        'disease_corr': '### በበሽታዎች መካከል ያለው ዝምድና',
        'pattern_header': '## 📌 የሕማም ኣቀማመጥ ውሳኔ',
        'top_diseases': 'ከፍተኛ የስርጭት መጠን ያላቸው በሽታዎች',
        'severity_by_region': 'የበሽታው ክብደት በክልል',
        'prevalence_desc': 'የስርጭት መጠን የሚሰላው በየ100,000 ሰው በሚገኝ የሕመምተኞች ቁጥር ነው።',
        'seasonal_pattern': 'የወቅታዊ በሽታዎች ሁኔታ ካርታ',
        'urgency_level': 'የአስቸኳይነት ደረጃ',
        'non_urgent': '🟢 አስቸኳይ ያልሆነ',
        'urgent': '🟡 አስቸኳይ',
        'emergency_urgency': '🔴 በጣም አስቸኳይ (Emergency)',
        'immediate_actions': '🏃 ወዲያውኑ ሊወሰዱ የሚገቡ እርምጃዎች',
        'reasoning_triage': '🧠 የአስቸኳይነት ምክንያት',
        'smart_insights': '🤖 በAI የታገዙ ግንዛቤዎች እና ትንበያዎች',
        'report_tab': 'የጤና ሪፖርት',
        'report_header': '📋 አጠቃላይ የታካሚ ጤና ሪፖርት',
        'report_subheader': 'ለታካሚው ሙያዊ የሕክምና ማጠቃለያ ያመንጩ።',
        'report_clinical_summary': '1. ክሊኒካዊ ማጠቃለያ',
        'report_diff_diagnosis': '2. ሊሆኑ የሚችሉ ምርመራዎች',
        'report_lab_interpret': '3. የላቦራቶሪ ምርመራ ትርጓሜ',
        'report_risk_factors': '4. የስጋት ሁኔታዎች ትንተና',
        'report_physician_recs': '5. የሐኪም ምክረ-ሀሳቦች',
        'generate_report_btn': 'የሆስፒታል ሪፖርት ያመንጩ',
        'download_report': 'ሪፖርቱን ያውርዱ (ጽሑፍ)',
        'treatment_tab': 'የሕክምና ዕቅድ አውጪ',
        'treatment_header': '📋 የግል ሕክምና እና እንክብካቤ ዕቅድ አውጪ',
        'treatment_subheader': 'በታካሚው ሁኔታ ላይ በመመስረት በማስረጃ ላይ የተመሠረተ የእንክብካቤ ዕቅዶችን ያመንጩ።',
        'input_weight': 'ክብደት (ኪሎግራም)',
        'input_labs': 'የላቦራቶሪ ውጤቶች (ለምሳሌ HbA1c: 7.5, BP: 140/90)',
        'plan_diet': '🥗 የአመጋገብ ዕቅድ',
        'plan_exercise': '🏃 የአካል ብቃት እንቅስቃሴ መመሪያ',
        'plan_meds': '💊 መድኃኒት እና ደህንነት',
        'plan_lifestyle': '🧘 የአኗኗር ዘይቤ ማስተካከያዎች',
        'generate_plan_btn': 'የግል ዕቅድ ያመንጩ',
        'disclaimer_short': '⚠️ ድጋፍ ብቻ። ሐኪም ያማክሩ።',
        'resource_tab': 'የሀብት አጠቃቀም',
        'resource_header': '🏥 የሆስፒታል ሀብት እና የሥራ ፍሰት ማመቻቻ',
        'resource_subheader': 'ቅልጥፍናን ለማሻሻል የታካሚዎችን ፍሰት እና የሀብት አጠቃቀምን ይመርምሩ።',
        'input_staff': 'ያሉ ሠራተኞች (ሐኪሞች/ነርሶች)',
        'input_beds': 'ጠቅላላ ያሉ አልጋዎች',
        'input_flow': 'የታካሚዎች ፍሰት (ታካሚ በሰዓት)',
        'optimize_btn': 'ፍሰቱን ይመርምሩ እና ያመቻቹ',
        'waiting_time_label': 'የሚገመት የጥበቃ ጊዜ',
        'efficiency_label': 'የሥራ ቅልጥፍና',
        'resource_status_label': 'የሀብት ሁኔታ',
        'strategy_header': '📋 የሚመከሩ የማመቻቻ ስልቶች',
        'strategy_staffing': 'የሠራተኛ ማስተካከያ',
        'strategy_beds': 'የአልጋ አስተዳደር',
        'strategy_waiting': 'የጥበቃ ጊዜ ቅነሳ',
        'forecast_tab': 'የበሽታ ትንበያ',
        'alerts_tab': 'የአደጋ ማስጠንቀቂያዎች',
        'forecast_title': '### ለሚቀጥለው ወር የተተነበዩ ታካሚዎች',
        'risk_level': 'የአደጋ ደረጃ',
        'recommendation': 'ምክረ ሀሳብ',
        'low_risk': '🟢 ዝቅተኛ አደጋ',
        'med_risk': '🟡 መካከለኛ አደጋ',
        'high_risk': '🔴 ከፍተኛ አደጋ',
        'outbreak_alert': '⚠️ የበሽታ ወረርሽኝ ስጋት ተገኝቷል!',
        'automation_header': '⚙️ አውቶሜሽን እና የቀጥታ መረጃ',
        'refresh_data': 'ዳሽቦርዱን ያድሱ',
        'simulate_live': 'የቀጥታ መረጃን ያስመስሉ',
        'generating': 'አዲስ የጤና መረጃ በማመንጨት ላይ...',
        'success_gen': 'በአዳዲስ መረጃዎች በተሳካ ሁኔታ ተዘምኗል!',
        'mdss_tab': 'የሕክምና ውሳኔ ድጋፍ',
        'mdss_header': '🩺 የሕክምና ውሳኔ ድጋፍ ሥርዓት (MDSS)',
        'mdss_subheader': 'የምልክት ትንተና እና የሕክምና ምክረ-ሀሳብ',
        'input_symptoms': 'ምልክቶችን ይምረጡ',
        'input_age': 'የታካሚ ዕድሜ',
        'input_gender': 'የታካሚ ጾታ',
        'input_history': 'የሕክምና ታሪክ / ማስታወሻዎች',
        'analyze_btn': 'ምልክቶችን ይመርምሩ',
        'possible_conditions': 'ሊሆኑ የሚችሉ ሁኔታዎች (በዕድል ቅደም ተከተል)',
        'red_flags': '🚩 አስጊ ምልክቶች ተገኝተዋል',
        'recommendation_header': '🏥 የድርጊት ምክረ-ሀሳብ',
        'self_care': '🟢 ራስን መንከባከብ፡ ምልክቶችን ቤት ውስጥ ይከታተሉ። እረፍት ያድርጉ እና ፈሳሽ ይውሰዱ።',
        'visit_clinic': '🟡 ክሊኒክ ይጎብኙ፡ በቅርቡ ከጤና ባለሙያ ጋር ቀጠሮ ይያዙ።',
        'emergency': '🔴 የአስቸኳይ ጊዜ ሕክምና፡ በአቅራቢያዎ ወደሚገኝ ሆስፒታል በአስቸኳይ ይሂዱ።',
        'disclaimer': '⚠️ ማሳሰቢያ፡ ይህ ሥርዓት በቅጦች ላይ የተመሠረተ ድጋፍ ይሰጣል እንጂ የመጨረሻ ምርመራ አይደለም። ሁልጊዜ ብቁ የሕክምና ባለሙያ ያማክሩ።',
        'lifestyle_tab': 'የአኗኗር ዘይቤ ግምገማ',
        'lifestyle_header': '🥗 በአኗኗር ዘይቤ ላይ የተመሠረተ ሥር የሰደዱ በሽታዎች ስጋት ግምገማ',
        'lifestyle_subheader': 'ሥር የሰደዱ በሽታዎች ስጋት ደረጃን ለመተንበይ የአኗኗር ሁኔታዎችዎን ይመርምሩ።',
        'diet_label': 'የአመጋገብ ጥራት',
        'diet_poor': 'ዝቅተኛ (ከፍተኛ ስኳር/የተቀነባበረ)',
        'diet_avg': 'መካከለኛ (የተቀላቀለ)',
        'diet_good': 'ጥሩ (የተመጣጠነ/ተፈጥሯዊ)',
        'activity_label': 'አካላዊ እንቅስቃሴ (በሳምንት ስንት ሰዓት)',
        'sleep_label': 'አማካይ እንቅልፍ (በሌሊት ስንት ሰዓት)',
        'smoking_label': 'ሲጋራ ማጨስ',
        'alcohol_label': 'የአልኮል መጠጥ አጠቃቀም',
        'family_history_label': 'በቤተሰብ ውስጥ ሥር የሰደደ በሽታ ታሪክ',
        'risk_analysis_header': '📊 የስጋት ትንተና ውጤት',
        'overall_risk': 'አጠቃላይ ሥር የሰደደ በሽታ ስጋት',
        'reasoning_header': '💡 ምክንያቶች እና ምልከታዎች',
        'preventive_header': '🛡️ የመከላከያ ምክረ-ሀሳቦች',
        'medication_tab': 'የመድኃኒት ደህንነት',
        'medication_header': '💊 የመድኃኒት ደህንነት እና የግንኙነት መርማሪ',
        'medication_subheader': 'የመድኃኒቶችን ግንኙነት፣ ስጋቶች እና ተቃርኖዎችን ይገምግሙ።',
        'input_meds': 'አሁን የሚወስዱትን መድኃኒቶች ይምረጡ',
        'input_conditions': 'ያሉ የታካሚ ሕመሞች',
        'interaction_found': '⚠️ የመድኃኒት ግንኙነት ተገኝቷል',
        'contraindication_found': '🚫 ተቃርኖ ተገኝቷል',
        'side_effects': 'የተለመዱ የጎንዮሽ ጉዳቶች',
        'safe_alternatives': 'ሊሆኑ የሚችሉ ደህንነታቸው የተጠበቀ አማራጮች',
        'clear_explanation': 'ቀላል ማብራሪያ',
        'automated_report': '📋 አውቶማቲክ የጤና ግንዛቤ ሪፖርት',
        'pattern_summary_header': '### 📊 የስርዓተ-ጥለት እና የአዝማሚያ ትንተና',
        'abnormalities_header': '### 🚨 የተገኙ ያልተለመዱ ሁኔታዎች እና ውጫዊ ነገሮች',
        'age_risk_header': '### 👥 የስነ-ህዝብ ስጋት መገለጫ',
        'seasonal_changes_header': '### 🌡️ ወቅታዊ የጤና ለውጦች',
        'recommendations_header': '### 💡 ስልታዊ ምክረ-ሀሳቦች',
        'common_diseases_label': 'በጣም የተለመዱ በሽታዎች',
        'high_risk_age_label': 'ከፍተኛ ስጋት ያለበት የዕድሜ ክልል',
        'peak_season_label': 'ከፍተኛ የጤና ጫና የሚኖርበት ወቅት',
        'abnormality_detected': 'በ {region} ውስጥ ለ {disease} ያልተለመደ ጭማሪ ተገኝቷል ({value} ታካሚዎች)።',
        'note': '💡 ማሳሰቢያ፡ የተጋላጭነት መጠን የሚሰላው በዕድሜ አደጋ፣ በጤና አገልግሎት ተደራሽነት እና በበሽታው ክብደት ላይ በመመስረት ነው።',
        'raw_data': '## 📋 ጥሬ መረጃ ቅድመ እይታ',
        'footer': '© 2026 የሕዝብ ጤና ጠባቂ - ኢትዮጵያ። መብቱ በሕግ የተጠበቀ ነው።',
        'subscribe_header': 'በኢሜይል/በኤስኤምኤስ ማንቂያዎችን ለመቀበል ይመዝገቡ',
        'subscribe_method': 'ዘዴ',
        'subscribe_contact': 'ኢሜይል / ስልክ ቁጥር',
        'subscribe_region': 'ክልል',
        'subscribe_disease': 'በሽታ',
        'subscribe_save': 'ይመዝገቡ',
        'subscribe_missing': 'እባክዎን ኢሜይል ወይም ስልክ ቁጥር ያስገቡ።',
        'subscribe_done': 'ተመዝግበዋል።',
        'daily_summary_header': 'ዕለታዊ ማጠቃለያ ሪፖርት',
        'daily_report_date': 'የሪፖርት ቀን',
        'generate_daily_report': 'ዕለታዊ ማጠቃለያ ሪፖርት ያመንጩ',
        'save_report': 'ሪፖርቱን በፋይል ያስቀምጡ',
        'pre_generated_reports': 'ቀደም ብለው የተዘጋጁ ሪፖርቶች',
        'no_reports': 'እስካሁን ምንም ቀደም ብሎ የተዘጋጀ ሪፖርት አልተገኘም።',
        'select_report': 'ሪፖርት ይምረጡ',
        'preview_report': 'ሪፖርቱን ይመልከቱ',
        'download_daily_report': 'ሪፖርቱን ያውርዱ (ጽሑፍ)',
        'education_header': 'ትምህርታዊ ይዘቶች',
        'education_expand': 'ትምህርታዊ ይዘቶችን ይክፈቱ',
        'officer_toolkit': 'የመስክ መኮንን መሣሪያ ስብስብ',
        'toolkit_submit': 'የጉዳይ ሪፖርቶችን ያስገቡ እና ያዘምኑ',
        'toolkit_upload': 'የታካሚ መረጃን በምስጢር ይጫኑ',
        'toolkit_outbreak': 'የወረርሽኝ ሁኔታዎችን ሪፖርት ያድርጉ',
        'toolkit_followup': 'የክትትል ተግባራትን ይመድቡ',
        'toolkit_access': 'ለምርምር ጥናቶች የመረጃ ተደራሽነት ይጠይቁ',
        'data_access_header': 'ለምርምር የመረጃ ተደራሽነት ይጠይቁ',
        'full_name': 'ሙሉ ስም',
        'organization': 'ድርጅት / ተቋም',
        'purpose': 'የምርምር ዓላማ እና አጠቃቀም',
        'data_requested': 'የተጠየቀው መረጃ',
        'submit_request': 'የመረጃ ተደራሽነት ጥያቄን ያስገቡ',
        'request_missing': 'እባክዎን ስምዎን እና የምርምር ዓላማዎን ያስገቡ።',
        'request_done': 'የመረጃ ተደራሽነት ጥያቄ ገብቷል። ቡድናችን ይገመግመዋል።',
        'login_title': 'የሕዝብ ጤና ጠባቂ - ኢትዮጵያ',
        'choose_access': 'የመግቢያ ዓይነት ይምረጡ፡',
        'public_access': 'የሕዝብ ተደራሽነት',
        'public_features': '- የበሽታ አዝማሚያዎችን እና ዳሽቦርዶችን ይመልከቱ\n- ቀደም ብለው የተዘጋጁ ሪፖርቶችን ያውርዱ\n- በኢሜይል/በኤስኤምኤስ ማንቂያዎችን ለማግኘት ይመዝገቡ\n- ትምህርታዊ ይዘቶችን ይመልከቱ',
        'view_public_btn': 'ወደ ሕዝብ ዳሽቦርድ ይግቡ',
        'officer_login': 'የመረጃ ሪፖርተር መግቢያ',
        'admin_login': 'የአስተዳዳሪ መግቢያ',
        'username': 'የተጠቃሚ ስም',
        'password': 'የይለፍ ቃል',
        'login_officer_btn': 'እንደ ሪፖርተር ይግቡ',
        'login_admin_btn': 'እንደ አስተዳዳሪ ይግቡ',
        'invalid_login': 'ትክክል ያልሆነ የተጠቃሚ ስም ወይም የይለፍ ቃል',
        'male': 'ወንድ',
        'female': 'ሴት',
        'other': 'ሌላ',
        'role_admin': 'አስተዳዳሪ',
        'role_reporter': 'ሪፖርተር',
        'role_public': 'የሕዝብ',
        'med_doctor_note': 'የጎንዮሽ ጉዳቶች ካጋጠሙዎት ስለነዚህ ደህንነታቸው የተጠበቀ አማራጮች ሐኪምዎን ያማክሩ፡',
        'med_explanation': 'አንዳንድ መድኃኒቶች አብረው አይሰሩም። ሁለት መድኃኒቶች ሲገናኙ አንደኛው ሌላውን በጣም ጠንካራ (የጎንዮሽ ጉዳት ሊያስከትል ይችላል) ወይም በጣም ደካማ (ስለማይሠራ) ሊያደርገው ይችላል። ሁልጊዜ ለሐኪምዎ የሚወስዱትን ሁሉ ይንገሩ።',
        'no_interaction': 'በተመረጡት መድኃኒቶች መካከል ምንም ዓይነት የተለመደ የመድኃኒት ግንኙነት አልተገኘም።',
        'no_contraindication': 'ለተመረጡት የጤና ሁኔታዎች ምንም የተለየ ተቃርኖ አልተገኘም።',
        'select_one_med': 'እባክዎን ቢያንስ አንድ መድኃኒት ይምረጡ።',
        'role_label': 'ተግባር',
        'user_label': 'ተጠቃሚ',
        'mdss_reason_emergency': 'ለሕይወት አስጊ የሆኑ ምልክቶች መታየት አፋጣኝ የሕክምና እርዳታ ያስፈልጋቸዋል።',
        'mdss_action_emergency_1': 'ወዲያውኑ ወደ አምቡላንስ ይደውሉ ወይም በአቅራቢያዎ ወደሚገኝ የድንገተኛ ክፍል ይሂዱ።',
        'mdss_action_emergency_2': 'ምልክቶቹ እስኪባባሱ ድረስ አይጠብቁ።',
        'mdss_action_emergency_3': 'ታካሚውን እንዲረጋጋ እና ምቹ በሆነ ሁኔታ እንዲቀመጥ ያድርጉ።',
        'mdss_reason_urgent': 'ምልክቶቹ የሙያዊ ምርመራ የሚያስፈልጋቸው አጣዳፊ ሁኔታዎች ጋር ይመሳሰላሉ።',
        'mdss_action_urgent_1': 'በአቅራቢያዎ በሚገኝ ክሊኒክ አፋጣኝ ቀጠሮ ይያዙ።',
        'mdss_action_urgent_2': 'አዳዲስ አስጊ ምልክቶች ካሉ ይከታተሉ።',
        'mdss_action_urgent_3': 'የምልክቶቹን ሂደት ለሐኪሙ እንዲነግሩ ይመዝግቡ።',
        'mdss_reason_non_urgent': 'ምልክቶቹ ቀላል ይመስላሉ እና በአሁኑ ጊዜ ከፍተኛ ስጋት ካላቸው ክሊኒካዊ ቅጦች ጋር አይዛመዱም።',
        'mdss_action_non_urgent_1': 'ምልክቶቹን ቤት ውስጥ ይከታተሉ።',
        'mdss_action_non_urgent_2': 'እረፍት ያድርጉ፣ ፈሳሽ ይውሰዱ እና አስፈላጊ ከሆነም ቀላል የህመም ማስታገሻዎችን ይጠቀሙ።',
        'mdss_action_non_urgent_3': 'ምልክቶቹ ከ 3 ቀናት በላይ ከቀጠሉ ክሊኒክ ይጎብኙ።'
    },
    'Afaan Oromoo': {
        'title': '🏥 Eegduu Fayyaa Ummataa - Itoophiyaa',
        'subtitle': 'Diraayivii hordoffii fi xiinxala dhukkubaa AI\'n deeggarame',
        'controls': '📊 To\'annoo Daashboordii',
        'select_lang': 'Qooqni Filadhu',
        'select_date': 'Guyyaa Filadhu',
        'select_region': 'Naannoo Filadhu',
        'select_disease': 'Akaakuu Dhukkubaa Filadhu',
        'select_age': 'Garee Umrii Filadhu',
        'all': 'Hunda',
        'metrics_header': '📈 Mallattoo Ijoo',
        'total_cases': 'Waliigala Dhukkubsattootaa',
        'total_deaths': 'Waliigala Du\'aa',
        'mortality_rate': 'Ratiyo Du\'aa',
        'avg_severity': 'Giddu-galeessa Mallattoo Cimaa',
        'trends_header': '📊 Adeemsa Dhukkubaa fi Xiinxala',
        'cases_over_time': 'Dhukkubsattoota Yeroodhaan',
        'daily_cases': 'Dhukkubsattoota Guyyaa',
        'cases_by_region': 'Dhukkubsattoota Naannoon',
        'cases_by_disease': 'Dhukkubsattoota Akaakuu Dhukkubaan',
        'demographic_header': '### Xiinxala Demოგራፊክ',
        'cases_by_age': 'Dhukkubsattoota Garee Umriin',
        'cases_by_gender': 'Dhukkubsattoota Koorniyaan',
        'advanced_header': '## 🔍 Xiinxala Ol-aanaa',
        'env_tab': 'Sababa Naannoo',
        'risk_tab': 'Sakatta\'iinsa Rakkoo',
        'seasonal_tab': 'Xiinxala Yeroo',
        'corr_tab': 'Walitti dhufeenya Dhukkubootaa',
        'env_corr': '### Walitti dhufeenya sababa naannoo waliin',
        'risk_map': '### Kaartaa Saaxilamummaa Naannoo',
        'vuln_score': 'Giddu-galeessa Saaxilamummaa Naannoon',
        'seasonal_trends': '### Giddu-galeessa Dhukkubsattootaa Ji\'aan',
        'disease_corr': '### Walitti dhufeenya Dhukkubootaa gidduu jiru',
        'pattern_header': '## 📌 Xiinxala Haala Dhukkubaa',
        'top_diseases': 'Dhukkuboota Ol-aanaa',
        'severity_by_region': 'Cimina Dhukkubaa Naannoon',
        'prevalence_desc': 'Baballinni dhukkubaa nama 100,000 keessatti shallagama.',
        'seasonal_pattern': 'Kaartaa Haala Yeroo Dhukkubaa',
        'urgency_level': 'Sadarkaa Ariifachiisummaa',
        'non_urgent': '🟢 Ariifachiisaa kan hin taane',
        'urgent': '🟡 Ariifachiisaa',
        'emergency_urgency': '🔴 DHUKKUBA ARIFACHIIISAA',
        'immediate_actions': '🏃 Tarkaanfii Hatattamaa',
        'reasoning_triage': '🧠 Sababa Triage',
        'smart_insights': '🤖 AI-Deeggarame Insights & Forecasting',
        'report_tab': 'Gabaasa Fayyaa',
        'report_header': '📋 Gabaasa Fayyaa Dhukkubsataa Waliigalaa',
        'report_subheader': 'Dhukkubsataaf gabaasa yaalaa ogummaa qabu uumaa.',
        'report_clinical_summary': '1. Maammila Yaalaa',
        'report_diff_diagnosis': '2. Carraawwan Dhukkubaa',
        'report_lab_interpret': '3. Hiika Qorannoo Laaboraatorii',
        'report_risk_factors': '4. Xiinxala Sababa Balaa',
        'report_physician_recs': '5. Gorsa Ogeessa Yaalaa',
        'generate_report_btn': 'Gabaasa Hospiitaalaa Uumi',
        'download_report': 'Gabaasa Buufadhu (Text)',
        'automated_report': '📋 Gabaasa Hubannoo Fayyaa Of-danda\'e',
        'pattern_summary_header': '### 📊 Xiinxala Haala fi Adeemsa',
        'abnormalities_header': '### 🚨 Wantoota Idilee hin taane Argaman',
        'age_risk_header': '### 👥 Haala Balaa Demograafii',
        'seasonal_changes_header': '### 🌡️ Jijjiirama Fayyaa Yeroo',
        'recommendations_header': '### 💡 Gorsa Tarsimoo',
        'common_diseases_label': 'Dhukkuboota Baay\'ee Baraman',
        'high_risk_age_label': 'Garee Umrii Balaa Ol-aanaa',
        'peak_season_label': 'Waqtii Ba\'aa Fayyaa Ol-aanaa',
        'abnormality_detected': 'Naannoo {region} keessatti dhukkuba {disease} irratti daballiin idilee hin taane argameera ({value} dhukkubsattoota).',
        'forecast_tab': 'Raaggaa Dhukkubaa',
        'alerts_tab': 'Akeekkachiisa Balaa',
        'forecast_title': '### Dhukkubsattoota Ji\'a Itti Aanutti Raaggan',
        'risk_level': 'Sadarkaa Balaa',
        'recommendation': 'Gorsa',
        'low_risk': '🟢 Balaa Gad-aanaa',
        'med_risk': '🟡 Balaa Giddu-galeessaa',
        'high_risk': '🔴 Balaa Ol-aanaa',
        'outbreak_alert': '⚠️ Ka\'umsi Dhukkubaa ni Jiraata jedhamee sodaatama!',
        'automation_header': '⚙️ Awutoomeeshinii fi Deetaa Kallattii',
        'refresh_data': 'Daashboordii Haaromsi',
        'simulate_live': 'Deetaa Kallattii Fakkeessi',
        'generating': 'Deetaa fayyaa haaraa uumaa jira...',
        'success_gen': 'Deetaa haaraadhaan milkaa\'inaan haaromeera!',
        'treatment_tab': 'Karoorsituu Yaalaa',
        'treatment_header': '📋 Karoorsituu Yaalaa fi Kunnuunsa Dhuunfaa',
        'treatment_subheader': 'Haala dhukkubsataa irratti hundaa\'uun karoora kunnuunsaa ragaa qabu uumi.',
        'input_weight': 'Ulfaatina (kg)',
        'input_labs': 'Bu\'aa Laaboraatorii (fkn. HbA1c: 7.5, BP: 140/90)',
        'plan_diet': '🥗 Karoora Nyaataa',
        'plan_exercise': '🏃 Qajeelfama Socho\'a Qaamaa',
        'plan_meds': '💊 Qorichaa fi Nageenya',
        'plan_lifestyle': '🧘 Sirreeffama Haala Jireenyaa',
        'generate_plan_btn': 'Karoora Dhuunfaa Uumi',
        'disclaimer_short': '⚠️ Deeggarsa qofa. Ogeessa yaalaa mariisisi.',
        'resource_tab': 'Haala Qabeenyaa',
        'resource_header': '🏥 Qabeenya Hospiitaalaa fi Haala Hojii Mijeessuu',
        'resource_subheader': 'Haala dhukkubsataa fi fayyadama qabeenyaa xiinxaluun hojii mijeessaa.',
        'input_staff': 'Hojjattoota Jiran (Ogeessa Yaalaa/Narsii)',
        'input_beds': 'Waliigala Siree Jiru',
        'input_flow': 'Haala Dhukkubsataa (dhukkubsataa/sa\'aatiitti)',
        'optimize_btn': 'Xiinxali fi Mijeessi',
        'waiting_time_label': 'Yeroo Eegumsaa Tilmaamame',
        'efficiency_label': 'Dandeettii Hojii',
        'resource_status_label': 'Haala Qabeenyaa',
        'strategy_header': '📋 Tarsimoo Mijeessuu Gorfame',
        'strategy_staffing': 'Sirreeffama Hojjattootaa',
        'strategy_beds': 'Bulchiinsa Siree',
        'strategy_waiting': 'Hir\'isuu Yeroo Eegumsaa',
        'mdss_tab': 'Deeggarsa Murtee Yaalaa',
        'mdss_header': '🩺 Sirna Deeggarsa Murtee Yaalaa (MDSS)',
        'mdss_subheader': 'Xiinxala Mallattoo fi Gorsa Triage',
        'input_symptoms': 'Mallattoo Filadhu',
        'input_age': 'Umrii Dhukkubsataa',
        'input_gender': 'Korniyaa Dhukkubsataa',
        'input_history': 'Seenaa Yaalaa / Hubannoo',
        'analyze_btn': 'Mallattoo Xiinxali',
        'possible_conditions': 'Haalota Ta\'uu Danda\'an (Akkaataa carraan danda\'amutti)',
        'red_flags': '🚩 Mallattoon Balaa Argamaniiru',
        'recommendation_header': '🏥 Gorsa Tarkaanfii',
        'self_care': '🟢 Of-kunnuunsuu: Mallattoo manatti hordofaa. Boqodhaa, bishaan dhugaa.',
        'visit_clinic': '🟡 Kiliniika Dhaqaa: Beellama ogeessa fayyaa waliin qabadhaa.',
        'emergency': '🔴 YAALA ARIFACHIIISA: Hatattamaan gara hospiitaala dhiyootti deemaa.',
        'disclaimer': '⚠️ DISCLAIMER: Sirni kun deeggarsa kenna malee qorannoo dhumaa miti. Yeroo hunda ogeessa fayyaa gorsa gaafadhaa.',
        'lifestyle_tab': 'Sakatta\'iinsa Haala Jireenyaa',
        'lifestyle_header': '🥗 Sakatta\'iinsa Balaa Dhukkuba Cimaa Haala Jireenyaa Irratti Hundaa\'e',
        'lifestyle_subheader': 'Sadarkaa balaa dhukkuba cimaa raaguuf haala jireenyaa keessan xiinxalaa.',
        'diet_label': 'Qulqullina Nyaataa',
        'diet_poor': 'Gad-aanaa (Sukaara/Nyaata processed)',
        'diet_avg': 'Giddu-galeessa (Makaa)',
        'diet_good': 'Gaarii (Madaalawaa/Nyaata uumamaa)',
        'activity_label': 'Socho\'a Qaamaa (sa\'aatii/torbanitti)',
        'sleep_label': 'Giddu-galeessa Hirribaa (sa\'aatii/halkanitti)',
        'smoking_label': 'Tamboo Xuuxuu',
        'alcohol_label': 'Dhugaatii Alkoolii',
        'family_history_label': 'Seenaa Maatii Dhukkuba Cimaa',
        'risk_analysis_header': '📊 Bu\'aa Xiinxala Balaa',
        'overall_risk': 'Balaa Waliigala Dhukkuba Cimaa',
        'reasoning_header': '💡 Sababoota fi Hubannoo',
        'preventive_header': '🛡️ Gorsa Ittisaa',
        'medication_tab': 'Nageenya Qorichaa',
        'medication_header': '💊 Nageenya Qorichaa fi Sakatta\'iinsa Wal-nyaatinsaa',
        'medication_subheader': 'Wal-nyaatinsa qorichaa, balaa fi faallaa isaa xiinxali.',
        'input_meds': 'Qorichoota ammaa filadhu',
        'input_conditions': 'Dhukkuboota dhukkubsataa jiran',
        'interaction_found': '⚠️ Wal-nyaatinsi argameera',
        'contraindication_found': '🚫 Faallaan argameera',
        'side_effects': 'Miidhaa cinaa baraman',
        'safe_alternatives': 'Filannoowwan nageenya qaban',
        'clear_explanation': 'Ibsa salphaa',
        'note': '💡 Hubachiisa: Qabxiin saaxilamummaa balaa umrii, tajaajila fayyaa argachuu fi hamma dhukkubaa irratti hundaa\'uun shallagama.',
        'raw_data': '## 📋 Ilaalcha Duratti',
        'footer': '© 2026 Eegduu Fayyaa Ummataa - Itoophiyaa. Mirgi hundi kan eegame.',
        'subscribe_header': 'Maammila ta\'uun akeekkachiisa email/SMS argadhu',
        'subscribe_method': 'Mala',
        'subscribe_contact': 'Email / Lakkoofsa bilbilaa',
        'subscribe_region': 'Naannoo',
        'subscribe_disease': 'Dhukkuba',
        'subscribe_save': 'Galmaa\'i',
        'subscribe_missing': 'Maaloo email ykn bilbila galchi.',
        'subscribe_done': 'Galmoofteetta.',
        'daily_summary_header': 'Gabaasa maammila guyyaa',
        'daily_report_date': 'Guyyaa gabaasaa',
        'generate_daily_report': 'Gabaasa maammila guyyaa uumi',
        'save_report': 'Gabaasa fayilitti ol-kaayi',
        'pre_generated_reports': 'Gabaasota kanaan dura uumaman',
        'no_reports': 'Gabaasni kanaan dura uumame hin jiru.',
        'select_report': 'Gabaasa filadhu',
        'preview_report': 'Gabaasa ilaali',
        'download_daily_report': 'Gabaasa buufadhu (text)',
        'education_header': 'Qabiyyee barnootaa',
        'education_expand': 'Qabiyyee barnootaa banadhu',
        'officer_toolkit': 'Meeshaa Hojjataa Dirree',
        'toolkit_submit': 'Gabaasa dhukkubaa galchi fi haaromsi',
        'toolkit_upload': 'Deetaa dhukkubsataa maqaa malee ol-kaayi',
        'toolkit_outbreak': 'Ka\'umsa dhukkubaa gabaasi',
        'toolkit_followup': 'Hojii hordoffii ramadi',
        'toolkit_access': 'Qorannoof deetaa argachuuf gaafadhu',
        'data_access_header': 'Qorannoof deetaa argachuuf gaafadhu',
        'full_name': 'Maqaa guutuu',
        'organization': 'Dhaabbata / Inistiitiyuutii',
        'purpose': 'Kaayyoo qorannoo fi fayyadama isaa',
        'data_requested': 'Deetaa gaafatame',
        'submit_request': 'Gaaffii deetaa argachuu galchi',
        'request_missing': 'Maaloo maqaa kee fi kaayyoo qorannoo galchi.',
        'request_done': 'Gaaffiin deetaa argachuu galmaa\'eera. Gareen keenya ni xiinxala.',
        'login_title': 'Eegduu Fayyaa Ummataa - Itoophiyaa',
        'choose_access': 'Gosa seensaa filadhu:',
        'public_access': 'Akkasumatti argachuu',
        'public_features': '- Adeemsa dhukkubaa fi daashboordii ilaali\n- Gabaasota kanaan dura uumaman buufadhu\n- Akeekkachiisa email/SMS argachuuf galmaa\'i\n- Qabiyyee barnootaa ilaali',
        'view_public_btn': 'Gara daashboordii ummataatti seeni',
        'officer_login': 'Seensa gabaasaa deetaa',
        'admin_login': 'Seensa bulchiinsaa',
        'username': 'Maqaa fayyadamaa',
        'password': 'Iggitaa (Password)',
        'login_officer_btn': 'Akka gabaasaatti seeni',
        'login_admin_btn': 'Akka bulchiinsaatti seeni',
        'invalid_login': 'Maqaa fayyadamaa ykn iggitaa sirrii hin taane.',
        'male': 'Dhiira',
        'female': 'Dhalaa',
        'other': 'Kan biraa',
        'role_admin': 'Bulchiinsa',
        'role_reporter': 'Gabaasaa',
        'role_public': 'Ummataa',
        'med_doctor_note': 'Yoo miidhaan cinaa isiniitti dhaga\'ame filannoowwan nageenya qaban kana irratti oገessa yaalaa mariisisaa:',
        'med_explanation': 'Qorichoonni tokko tokko waliin hin deeman. Qorichoonni lama yommuu wal-nyaatan, inni tokko isa kaan baay\'ee cimaa (miidhaa cinaa fiduu danda\'a) ykn baay\'ee laafaa (akka hin hojjenne gochuu danda\'a) gochuu danda\'a. Yeroo hunda waan fudhattu ogeessa yaalaa keetti himi.',
        'no_interaction': 'Qorichoota filataman gidduutti wal-nyaatinsi qorichaa baramaa ta\'e hin argamne.',
        'no_contraindication': 'Haala fayyaa filatameef faallaan addaa hin argamne.',
        'select_one_med': 'Maaloo yoo xiqqaate qoricha tokko filadhu.',
        'role_label': 'Gahee',
        'user_label': 'Fayyadamaa',
        'mdss_reason_emergency': 'Mallattooleen lubbuu namaa darbuu danda\'an waan argamaniif hatattamaan yaala argachuu qabu.',
        'mdss_action_emergency_1': 'Hatattamaan ambulaansii waamaa ykn gara hospitaala dhiyootti deemaa.',
        'mdss_action_emergency_2': 'Mallattoon hamma dhumaatti akka hammaatu hin eeginaa.',
        'mdss_action_emergency_3': 'Dhukkubsataa akka nagaa ta\'u fi haala mijaawaa keessa akka jiru godhaa.',
        'mdss_reason_urgent': 'Mallattoon argame dhukkuba cimaa ogeessa yaalaatiin qoratamu qabu waliin wal-fakkata.',
        'mdss_action_urgent_1': 'Kiliniika dhiyoo jiru keessatti hatattamaan beellama qabadhaa.',
        'mdss_action_urgent_2': 'Mallattoolee balaa haaraa dabalataan jiru hordofaa.',
        'mdss_action_urgent_3': 'Adeemsa mallattoolee sanaa ogeessa yaalaaf akka himtan galmeessaa.',
        'mdss_reason_non_urgent': 'Mallattoon argame salphaa fakkaata, yeroo ammaa balaa ol-aanaa qabu jedhamee hin yaadamu.',
        'mdss_action_non_urgent_1': 'Mallattoolee manatti hordofaa.',
        'mdss_action_non_urgent_2': 'Boqodhaa, bishaan dhugaa, yoo barbaachisaa ta\'e qorichoota hamma hirmaannaa keessanii fudhadhaa.',
        'mdss_action_non_urgent_3': 'Mallattoon guyyaa 3 ol yoo ture gara kiliniikaa deemaa.'
    },
    'ትግርኛ': {
        'title': '🏥 ሓላዊ ጥዕና ህዝቢ - ኢትዮጵያ',
        'subtitle': 'ብአርቲፊሻል ኢንተለጀንስ ዝተደገፈ ክትትልን ትንተናን ሕማማት',
        'controls': '📊 መቆጻጸሪ ዳሽቦርድ',
        'select_lang': 'ቋንቋ ይምረጡ',
        'select_date': 'ክልል መዓልቲ ይምረጡ',
        'select_region': 'ክልል ይምረጡ',
        'select_disease': 'ዓይነት ሕማም ይምረጡ',
        'select_age': 'ክፍሊ ዕድመ ይምረጡ',
        'all': 'ኩሎም',
        'metrics_header': '📈 ቀንዲ መለክዒታት',
        'total_cases': 'ጠቕላላ ሕሙማት',
        'total_deaths': 'ጠቕላላ ሞት',
        'mortality_rate': 'መጠን ሞት',
        'avg_severity': 'ማእከላይ መለክዒ ሓደጋ',
        'trends_header': '📊 ምንቅስቓስ ሕማማትን ትንተናን',
        'cases_over_time': 'ሕሙማት ብመስርሕ ግዜ',
        'daily_cases': 'መዓልታዊ ሕሙማት',
        'cases_by_region': 'ሕሙማት ብክልል',
        'cases_by_disease': 'ሕሙማት ብዓይነት ሕማም',
        'demographic_header': '### ትንተና ስነ-ህዝቢ',
        'cases_by_age': 'ሕሙማት ብክፍሊ ዕድመ',
        'cases_by_gender': 'ሕሙማት ብጾታ',
        'advanced_header': '## 🔍 ዝላዓለ ትንተና',
        'env_tab': 'ኩነታት ከባቢ',
        'risk_tab': 'ገምጋም ሓደጋ',
        'seasonal_tab': 'ወቅታዊ ትንተና',
        'corr_tab': 'ርክብ ሕማማት',
        'env_corr': '### ምስ ኩነታት ከባቢ ዘለዎ ዝምድና',
        'risk_map': '### ካርታ ተቓላዕነት ክልላት',
        'vuln_score': 'ማእከላይ መጠን ተቓላዕነት ብክልል',
        'seasonal_trends': '### ማእከላይ ሕሙማት ብወርሒ',
        'disease_corr': '### ኣብ መንጎ ሕማማት ዘሎ ርክብ',
        'pattern_header': '## 📌 ዝተሓለወ ምርማማ ሕማም',
        'top_diseases': 'ልዑል ስርጭት ዘለዎም ሕማማት',
        'severity_by_region': 'ጽንዓት ሕማም ብክልል',
        'prevalence_desc': 'ስርጭት ሕማም ኣብ 100,000 ሰብ ይሕሰብ።',
        'seasonal_pattern': 'ካርታ ወቅታዊ ኩነታት ሕማማት',
        'urgency_level': 'ደረጃ ህጹጽነት',
        'non_urgent': '🟢 ህጹጽ ዘይኮነ',
        'urgent': '🟡 ህጹጽ',
        'emergency_urgency': '🔴 ህጹጽ ሕክምና (Emergency)',
        'immediate_actions': '🏃 ህጹጽ ስጉምቲታት',
        'reasoning_triage': '🧠 ምኽንያት ትሪያዥ',
        'smart_insights': '🤖 ብAI ዝተደገፈ ትንበያን ግንዛበን',
        'report_tab': 'ጸብጻብ ጥዕና',
        'report_header': '📋 ኩለመዳይ ጸብጻብ ጥዕና ሕሙም',
        'report_subheader': 'ንሕሙም ሞያዊ ክሊኒካዊ ማጠቃለያ ኣመንጭው።',
        'report_clinical_summary': '1. ክሊኒካዊ ማጠቃለያ',
        'report_diff_diagnosis': '2. ሊሆኑ ዝኽእሉ ምርመራታት',
        'report_lab_interpret': '3. ትርጉም ምርመራ ላቦራቶሪ',
        'report_risk_factors': '4. ትንተና ረቛሒታት ሓደጋ',
        'report_physician_recs': '5. ምክሪ ሓኪም',
        'generate_report_btn': 'ጸብጻብ ሆስፒታል ኣመንጭው',
        'download_report': 'ጸብጻብ ኣውርድ (ጽሑፍ)',
        'automated_report': '📋 ኣውቶማቲክ ጸብጻብ ግንዛበ ጥዕና',
        'pattern_summary_header': '### 📊 ትንተና ቅጥዕን ምንቅስቓስን',
        'abnormalities_header': '### 🚨 ዝተረኽቡ ዘይስሩዓት ኩነታትን ወጻኢታትን',
        'age_risk_header': '### 👥 መግለጺ ሓደጋ ስነ-ህዝቢ',
        'seasonal_changes_header': '### 🌡️ ወቅታዊ ለውጥታት ጥዕና',
        'recommendations_header': '### 💡 ስልታዊ ለውጥታት',
        'common_diseases_label': 'ልሙዳት ሕማማት',
        'high_risk_age_label': 'ልዑል ሓደጋ ዘለዎ ክፍሊ ዕድመ',
        'peak_season_label': 'ዝለዓለ ጽዕንቶ ጥዕና ዘለዎ ወቕቲ',
        'abnormality_detected': 'ኣብ {region} ንሕማም {disease} ዘይስሩዕ ወሰኽ ተራእዩ ኣሎ ({value} ሕሙማት)።',
        'forecast_tab': 'ትንበያ ሕማም',
        'alerts_tab': 'መጠንቀቕታ ሓደጋ',
        'forecast_title': '### ንዝመጽእ ወርሒ ዝተተነበዩ ሕሙማት',
        'risk_level': 'ደረጃ ሓደጋ',
        'recommendation': 'ምኽሪ',
        'low_risk': '🟢 ትሑት ሓደጋ',
        'med_risk': '🟡 ማእከላይ ሓደጋ',
        'high_risk': '🔴 ልዑል ሓደጋ',
        'outbreak_alert': '⚠️ ተኽእሎ ወረርሽኝ ሕማም ተረኺቡ!',
        'automation_header': '⚙️ አውቶሜሽንን ቀጥታ መረዳእታን',
        'refresh_data': 'ዳሽቦርድ አሐድስ',
        'simulate_live': 'ቀጥታ መረዳእታ ኣምስል',
        'generating': 'ሓድሽ ናይ ጥዕና መረዳእታ ይፍጠር ኣሎ...',
        'success_gen': 'ብሓድሽ መረዳእታ ብዓወት ተሐዲሱ ኣሎ!',
        'treatment_tab': 'መደብ ሕክምና',
        'treatment_header': '📋 ውልቃዊ መደብ ሕክምናን ክንክንን',
        'treatment_subheader': 'ኣብ ኩነታት ሕሙም ተመርኲስካ መርትዖ ዝተሰነዮም መደባት ክንክን ኣመንጭው።',
        'input_weight': 'ክብደት (ኪሎግራም)',
        'input_labs': 'ውጽኢት ላቦራቶሪ (ንኣብነት HbA1c: 7.5, BP: 140/90)',
        'plan_diet': '🥗 መደብ ኣመጋግባ',
        'plan_exercise': '🏃 መምርሒ ኣካላዊ ምንቅስቓስ',
        'plan_meds': '💊 መድሃኒትን ደህንነትን',
        'plan_lifestyle': '🧘 ምትዕርራይ ኣነባብራ',
        'generate_plan_btn': 'ውልቃዊ መደብ ኣመንጭው',
        'disclaimer_short': '⚠️ ደገፍ ጥራይ። ሓኪም አማክሩ።',
        'resource_tab': 'ኣጠቓቕማ ሃብቲ',
        'resource_header': '🏥 ምምሕያሽ ሃብትን መስርሕ ስራሕን ሆስፒታል',
        'resource_subheader': 'ንቕልጥፍና ንምምሕያሽ ዋሕዚ ሕሙማትን ኣጠቓቕማ ሃብትን መርምር።',
        'input_staff': 'ዘለዉ ሰራሕተኛታት (ሓካይም/ነርሳት)',
        'input_beds': 'ጠቕላላ ዘለዉ ዓራት',
        'input_flow': 'ዋሕዚ ሕሙማት (ሕሙም ብሰዓት)',
        'optimize_btn': 'ዋሕዚ መርምርን ኣመሓይሽን',
        'waiting_time_label': 'ዝግመት ግዜ ጽባቐ',
        'efficiency_label': 'ቕልጥፍና ስራሕ',
        'resource_status_label': 'ኩነታት ሃብቲ',
        'strategy_header': '📋 ዝምከሩ ስልትታት ምምሕያሽ',
        'strategy_staffing': 'ምትዕርራይ ሰራሕተኛታት',
        'strategy_beds': 'ምሕደራ ዓራት',
        'strategy_waiting': 'ምቕናስ ግዜ ጽባቐ',
        'mdss_tab': 'ደገፍ ውሳነ ሕክምና',
        'mdss_header': '🩺 ስርዓት ደገፍ ውሳነ ሕክምና (MDSS)',
        'mdss_subheader': 'ትንተና ምልክታትን ምክሪ ትሪያዥን',
        'input_symptoms': 'ምልክታት ይምረጡ',
        'input_age': 'ዕድመ ሕሙም',
        'input_gender': 'ጾታ ሕሙም',
        'input_history': 'ታሪኽ ሕክምና / መዘኻኸሪታት',
        'analyze_btn': 'ምልክታት መርምር',
        'possible_conditions': 'ሊሆኑ ዝኽእሉ ኩነታት (ብተኽእሎ ተሰሪዖም)',
        'red_flags': '🚩 ሓደገኛ ምልክታት ተረኺቦም',
        'recommendation_header': '🏥 ምክሪ ስጉምቲ',
        'self_care': '🟢 ርእሰ-ክንክን፡ ምልክታት ኣብ ገዛ ይከታተሉ። ዕረፍቲ ይግበሩን ፈሳሲ ይውሰዱን።',
        'visit_clinic': '🟡 ክሊኒክ ይበጽሑ፡ ብቕልጡፍ ምስ ሰብ ሞያ ጥዕና ቆጸራ ይሓዙ።',
        'emergency': '🔴 ህጹጽ ሕክምና፡ ብቕልጡፍ ናብ ዝቐረበ ሆስፒታል ይኺዱ።',
        'disclaimer': '⚠️ መተሓሳሰቢ፡ እዚ ስርዓት ደገፍ ዝህብ እምበር ናይ መወዳእታ ምርመራ ኣይኮነን። ኩሉ ግዜ ምስ ብቑዕ ሰብ ሞያ ሕክምና ይማከሩ።',
        'lifestyle_tab': 'ገምጋም ኣነባብራ',
        'lifestyle_header': '🥗 ኣብ ኣነባብራ ዝተሰረተ ገምጋም ሓደጋ ሕዱር ሕማማት',
        'lifestyle_subheader': 'ደረጃ ሓደጋ ሕዱር ሕማማት ንምንባይ ኩነታት ኣነባብራኹም መርምሩ።',
        'diet_label': 'ጽሬት ኣመጋግባ',
        'diet_poor': 'ትሑት (ልዑል ሽኮር/ዝተሰርሐ መግቢ)',
        'diet_avg': 'ማእከላይ (ዝተሓወሰ)',
        'diet_good': 'ጽቡቕ (ዝተመጣጠነ/ተፈጥሮኣዊ)',
        'activity_label': 'ኣካላዊ ንጥፈት (ሰዓት/ሰሙን)',
        'sleep_label': 'ማእከላይ ድቃስ (ሰዓት/ለይቲ)',
        'smoking_label': 'ሽጋራ ምትካኽ',
        'alcohol_label': 'ኣጠቓቕማ ኣልኮል',
        'family_history_label': 'ታሪኽ ሕዱር ሕማም ኣብ ስድራቤት',
        'risk_analysis_header': '📊 ውጽኢት ትንተና ሓደጋ',
        'overall_risk': 'ጠቕላላ ሓደጋ ሕዱር ሕማም',
        'reasoning_header': '💡 ምኽንያታትን ትዕዝብታትን',
        'preventive_header': '🛡️ ምክሪ ምክልኻል',
        'medication_tab': 'ደህንነት መድሃኒት',
        'medication_header': '💊 ደህንነት መድሃኒትን መርማሪ ርክብን',
        'medication_subheader': 'ርክብ መድሃኒታት፣ ሓደጋታትን ተቓርኖታትን ገምግም',
        'input_meds': 'ሕጂ ዝውሰዱ መድሃኒታት ይምረጡ',
        'input_conditions': 'ዘለዉ ሕማማት ሕሙም',
        'interaction_found': '⚠️ ርክብ መድሃኒት ተረኺቡ',
        'contraindication_found': '🚫 ተቓርኖ ተረኺቡ',
        'side_effects': 'ልሙዳት ጎናዊ ሳዕቤናት',
        'safe_alternatives': 'ሊሆኑ ዝኽእሉ ደሓን ዝኾኑ ኣማራጺታት',
        'clear_explanation': 'ቀሊል መብርሂ',
        'note': '💡 መተሓሳሰቢ፡ መጠን ተቓላዕነት ብመሰረት ሓደጋ ዕድመ፣ ተበጻሕነት ጥዕናን ጽንዓት ሕማምን ዝሕሰበ እዩ።',
        'raw_data': '## 📋 ቅድመ ምርኢት መረዳእታ',
        'footer': '© 2026 ሓላዊ ጥዕና ህዝቢ - ኢትዮጵያ። መሰሉ ዝተሓለወ እዩ።',
        'subscribe_header': 'ብኢሜይል/ብኤስኤምኤስ መጠንቀቕታ ንምርካብ ይመዝገቡ',
        'subscribe_method': 'ኣገባብ',
        'subscribe_contact': 'ኢሜይል / ቑፅሪ ስልኪ',
        'subscribe_region': 'ክልል',
        'subscribe_disease': 'ሕማም',
        'subscribe_save': 'ይመዝገቡ',
        'subscribe_missing': 'በጃኹም ኢሜይል ወይ ቑፅሪ ስልኪ የእትዉ።',
        'subscribe_done': 'ተመዝጊቦም ኣለዉ።',
        'daily_summary_header': 'መዓልታዊ ጸብጻብ ማጠቃለያ',
        'daily_report_date': 'ዕለት ጸብጻብ',
        'generate_daily_report': 'መዓልታዊ ጸብጻብ ማጠቃለያ ኣመንጭው',
        'save_report': 'ጸብጻብ ኣብ ፋይል ዓቅብ',
        'pre_generated_reports': 'ቀዲሞም ዝተዳለዉ ጸብጻባት',
        'no_reports': 'ዛጊት ዝተዳለወ ጸብጻብ ኣይተረኸበን።',
        'select_report': 'ጸብጻብ ይምረጡ',
        'preview_report': 'ጸብጻብ ርአ',
        'download_daily_report': 'ጸብጻብ ኣውርድ (ጽሑፍ)',
        'education_header': 'ትምህርታዊ ትሕዝቶታት',
        'education_expand': 'ትምህርታዊ ትሕዝቶታት ክፈት',
        'officer_toolkit': 'መሳርሒ መኮንን የመስክ',
        'toolkit_submit': 'ጸብጻባት ሕማም የእትዉን የሐድሱን',
        'toolkit_upload': 'መረዳእታ ሕሙም ብሚስጢር ይጽዓኑ',
        'toolkit_outbreak': 'ኩነታት ወረርሽኝ ጸብጻብ ይግበሩ',
        'toolkit_followup': 'ተግባራት ምክትታል ይመድቡ',
        'toolkit_access': 'ንመጽናዕቲ ምርምር መረዳእታ ንምርካብ ይሕተቱ',
        'data_access_header': 'ንመጽናዕቲ መረዳእታ ንምርካብ ይሕተቱ',
        'full_name': 'ምሉእ ስም',
        'organization': 'ትካል / ቤት ትምህርቲ',
        'purpose': 'ዕላማ ምርምርን ኣጠቓቕማን',
        'data_requested': 'ዝተሓተተ መረዳእታ',
        'submit_request': 'ሕቶ ምርካብ መረዳእታ የእትዉ',
        'request_missing': 'በጃኹም ስምኩምን ዕላማ ምርምርኩምን የእትዉ።',
        'request_done': 'ሕቶ ምርካብ መረዳእታ ኣትዩ ኣሎ። ጉጅለና ክግምግሞ እዩ።',
        'login_title': 'ሓላዊ ጥዕና ህዝቢ - ኢትዮጵያ',
        'choose_access': 'ዓይነት መእተዊ ይምረጡ፡',
        'public_access': 'ናይ ህዝቢ ተበጻሕነት',
        'public_features': '- ምንቅስቓስ ሕማማትን ዳሽቦርዳትን ርአ\n- ቀዲሞም ዝተዳለዉ ጸብጻባት ኣውርድ\n- ብኢሜይል/ብኤስኤምኤስ መጠንቀቕታ ንምርካብ ይመዝገቡ\n- ትምህርታዊ ትሕዝቶታት ርአ',
        'view_public_btn': 'ናብ ዳሽቦርድ ህዝቢ እቶ',
        'officer_login': 'መእተዊ ጸብጻብ መረዳእታ',
        'admin_login': 'መእተዊ ኣመሓዳሪ',
        'username': 'ሽም ተጠቃሚ',
        'password': 'መፍትሕ (Password)',
        'login_officer_btn': 'ከም ጸብጻቢ እቶ',
        'login_admin_btn': 'ከም ኣመሓዳሪ እቶ',
        'invalid_login': 'ዘይትኽክል ሽም ተጠቃሚ ወይ መፍትሕ።',
        'male': 'ተባዕታይ',
        'female': 'ኣንስተይቲ',
        'other': 'ካልእ',
        'role_admin': 'ኣመሓዳሪ',
        'role_reporter': 'ጸብጻቢ',
        'role_public': 'ናይ ህዝቢ',
        'med_doctor_note': 'ጎናዊ ሳዕቤናት እንተጋጢሞምኩም ብዛዕባ እዞም ደሓን ዝኾኑ ኣማራጺታት ሓኪምኩም አማክሩ፡',
        'med_explanation': 'ገሊኦም መድሃኒታት ብሓባር ኣይሰርሑን። ክልተ መድሃኒታት ክራኸቡ ከለዉ እቲ ሓደ ነቲ ሓደ ብጣዕሚ ሓያል (ጎናዊ ሳዕቤን ከምዘምጽእ ይገብሮ) ወይ ድማ ብጣዕሚ ድኹም (ከምዘይሰርሕ ይገብሮ)። ኩሉ ግዜ ንሓኪምኩም እትወስድዎ ኩሉ ንገሩዎ።',
        'no_interaction': 'ኣብ መንጎ ዝተመርጹ መድሃኒታት ዝኾነ ልሙድ ርክብ መድሃኒት ኣይተረኸበን።',
        'no_contraindication': 'ንዝተመርጹ ኩነታት ጥዕና ዝኾነ ፍሉይ ተቓርኖ ኣይተረኸበን።',
        'select_one_med': 'በጃኹም እንተወሓደ ሓደ መድሃኒት ይምረጡ።',
        'role_label': 'ተግባር',
        'user_label': 'ተጠቃሚ',
        'mdss_reason_emergency': 'ንህይወት ሓደገኛ ዝኾኑ ምልክታት ምርኣይ ህጹጽ ሕክምናዊ ሓገዝ የድልዮም።',
        'mdss_action_emergency_1': 'ብቕልጡፍ ናብ አምቡላንስ ይደውሉ ወይ ድማ ናብ ዝቐረበ ክፍሊ ህጹጽ ሓደጋ ይኺዱ።',
        'mdss_action_emergency_2': 'እቶም ምልክታት ክሳብ ዝ خراኣ አይትጸበዩ።',
        'mdss_action_emergency_3': 'ነቲ ሕሙም ከምዝረጋጋእን ብምቹእ ኩነታት ከምዝቕመጥን ይግበሩ።',
        'mdss_reason_urgent': 'እቶም ምልክታት ሞያዊ ምርመራ ዘድልዮም ህጹጽ ኩነታት ይመስሉ።',
        'mdss_action_urgent_1': 'ኣብ ዝቐረበ ክሊኒክ ህጹጽ ቆጸራ ይሓዙ።',
        'mdss_action_urgent_2': 'ሓደሽቲ ሓደገኛ ምልክታት እንተለዉ ይከታተሉ።',
        'mdss_action_urgent_3': 'ከይዲ ምልክታት ንሓኪም ንምንጋር ይምዝገቡ።',
        'mdss_reason_non_urgent': 'እቶም ምልክታት ቀለልቲ ይመስሉ፣ ኣብዚ እዋን እዚ ምስቶም ልዑል ሓደጋ ዘለዎም ቅጥዕታት ኣይመሳሰሉን።',
        'mdss_action_non_urgent_1': 'ምልክታት ኣብ ገዛ ይከታተሉ።',
        'mdss_action_non_urgent_2': 'ዕረፍቲ ይግበሩ፣ ፈሳሲ ይውሰዱ፣ እንተድኣ የድልዩ ኮይኖም ድማ ቀለልቲ መድሃኒታት ቃንዛ ይውሰዱ።',
        'mdss_action_non_urgent_3': 'እቶም ምልክታት ልዕሊ 3 መዓልታት እንተቐጺሎም ክሊኒክ ይበጽሑ።'
    }
}

def _project_root():
    return Path(__file__).resolve().parents[3]

def _manual_entries_path():
    return _project_root() / 'data' / 'manual_case_entries.csv'

def _subscriptions_path():
    return _project_root() / 'data' / 'alert_subscriptions.csv'

def _case_reports_path():
    return _project_root() / 'data' / 'case_reports.csv'

def _outbreak_incidents_path():
    return _project_root() / 'data' / 'outbreak_incidents.csv'

def _followup_tasks_path():
    return _project_root() / 'data' / 'followup_tasks.csv'

def _data_access_requests_path():
    return _project_root() / 'data' / 'data_access_requests.csv'

def _users_path():
    return _project_root() / 'data' / 'users.csv'


def _activity_log_path():
    return _project_root() / 'data' / 'user_activity_logs.csv'


def _sessions_path():
    return _project_root() / 'data' / 'user_sessions.csv'


def _settings_path():
    return _project_root() / 'data' / 'system_settings.json'


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.strip().encode('utf-8')).hexdigest()


def _verify_password(password: str, hashed: str) -> bool:
    return _hash_password(password) == hashed


def _load_users():
    p = _users_path()
    if not p.exists():
        return []
    with p.open('r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def _save_users(users):
    p = _users_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ['username', 'password_hash', 'role', 'created_at', 'last_login', 'active']
    with p.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in users:
            writer.writerow(row)


def _append_activity_log(entry: dict):
    p = _activity_log_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ['timestamp', 'user', 'action', 'details']
    is_new = not p.exists()
    with p.open('a', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow({k: entry.get(k, '') for k in fieldnames})


def _append_session(session_row: dict):
    p = _sessions_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ['session_id', 'user', 'role', 'login_time', 'last_activity', 'active']
    is_new = not p.exists()
    with p.open('a', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow({k: session_row.get(k, '') for k in fieldnames})


def _load_sessions():
    p = _sessions_path()
    if not p.exists():
        return []
    with p.open('r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def _save_sessions(sessions):
    p = _sessions_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ['session_id', 'user', 'role', 'login_time', 'last_activity', 'active']
    with p.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in sessions:
            writer.writerow(row)


def _terminate_session(session_id: str):
    sessions = _load_sessions()
    for s in sessions:
        if s['session_id'] == session_id:
            s['active'] = 'False'
    _save_sessions(sessions)


def _load_settings() -> dict:
    p = _settings_path()
    defaults = {
        'alert_threshold': 0.05,
        'data_retention_days': 365,
        'backup_schedule': 'Weekly',
        'maintenance_window': 'Sunday 02:00-03:00',
        'max_session_duration_minutes': 240
    }
    if not p.exists():
        return defaults
    try:
        with p.open('r', encoding='utf-8') as f:
            settings = json.load(f)
        defaults.update(settings)
    except Exception:
        pass
    return defaults


def _save_settings(settings: dict):
    p = _settings_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(settings, f, indent=2)


def _backup_data() -> str:
    backup_root = _project_root() / 'backups'
    backup_root.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    backup_subdir = backup_root / f'backup_{timestamp}'
    backup_subdir.mkdir(parents=True, exist_ok=True)
    files_to_backup = [
        _project_root() / 'cleaned_health_data.csv',
        _users_path(),
        _activity_log_path(),
        _sessions_path(),
        _settings_path()
    ]
    for f in files_to_backup:
        if f.exists():
            shutil.copy2(f, backup_subdir / f.name)
    return str(backup_subdir)


def _ensure_default_admin_user():
    users = _load_users()
    if not users:
        default_password = os.environ.get('DASHBOARD_PASSWORD', 'admin123')
        users = [{
            'username': 'admin',
            'password_hash': _hash_password(default_password),
            'role': 'admin',
            'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'last_login': '',
            'active': 'True'
        }]
        _save_users(users)
        _append_activity_log({
            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
            'user': 'system',
            'action': 'initialize_admin',
            'details': 'Created default admin account'
        })


def _find_user(username: str):
    for user in _load_users():
        if user['username'].strip().lower() == username.strip().lower():
            return user
    return None


def _record_user_login(username: str, role: str):
    timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    users = _load_users()
    updated = False
    for user in users:
        if user['username'].strip().lower() == username.strip().lower():
            user['last_login'] = timestamp
            updated = True
    if updated:
        _save_users(users)
    _append_activity_log({
        'timestamp': timestamp,
        'user': username,
        'action': 'login',
        'details': f'Logged in as {role}'
    })

def _reports_dir():
    return _project_root() / 'reports'

def _list_report_files():
    d = _reports_dir()
    if not d.exists():
        return []
    files = [p for p in d.iterdir() if p.is_file() and p.suffix.lower() in ['.txt', '.md']]
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)

def _append_csv_row(file_path: Path, row: dict, columns: list[str]):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not file_path.exists()
    with file_path.open('a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        if is_new:
            writer.writeheader()
        writer.writerow({k: row.get(k, '') for k in columns})

def _read_csv_if_exists(file_path: Path) -> pd.DataFrame:
    if not file_path.exists():
        return pd.DataFrame()
    return pd.read_csv(file_path)

def _save_df_csv(file_path: Path, df: pd.DataFrame):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(file_path, index=False)


def _validation_rules_path() -> Path:
    return _project_root() / 'data' / 'validation_rules.json'


def _load_validation_rules() -> dict:
    p = _validation_rules_path()
    default = {
        'required_fields': ['date', 'region', 'disease', 'age_group', 'gender', 'cases', 'deaths'],
        'allowed_values': {},
        'numeric_ranges': {
            'cases': [0, 1000000],
            'deaths': [0, 1000000],
            'healthcare_access_score': [0.0, 1.0],
            'population_density': [0.0, 1000000.0],
            'altitude': [0.0, 10000.0]
        },
        'date_format': '%Y-%m-%d',
        'duplicate_keys': ['date', 'region', 'disease', 'age_group', 'gender'],
        'missing_threshold_pct': 10.0
    }
    if not p.exists():
        return default
    try:
        with p.open('r', encoding='utf-8') as f:
            rules = json.load(f)
        default.update(rules)
    except Exception:
        pass
    return default


def _save_validation_rules(rules: dict):
    p = _validation_rules_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(rules, f, indent=2)


def _validate_data_records(df: pd.DataFrame, rules: dict) -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    if df is None or df.empty:
        return df.copy() if df is not None else pd.DataFrame(), pd.DataFrame(), []

    required_fields = rules.get('required_fields', [])
    allowed_values = rules.get('allowed_values', {})
    numeric_ranges = rules.get('numeric_ranges', {})
    date_format = rules.get('date_format', '%Y-%m-%d')
    invalid_records = []
    valid_indices = []

    for index, row in df.iterrows():
        row_errors = []
        for field in required_fields:
            if field not in df.columns or pd.isna(row.get(field, None)) or str(row.get(field, '')).strip() == '':
                row_errors.append(f'Missing required field: {field}')

        for field, allowed in allowed_values.items():
            if field in df.columns and allowed and pd.notna(row.get(field, None)):
                value = str(row.get(field, '')).strip()
                if value not in allowed:
                    row_errors.append(f'Invalid {field}: {value}')

        for field, bounds in numeric_ranges.items():
            if field in df.columns and not pd.isna(row.get(field, None)):
                value = pd.to_numeric(row.get(field, None), errors='coerce')
                if pd.isna(value):
                    row_errors.append(f'Non-numeric value for {field}')
                else:
                    lower, upper = bounds
                    if lower is not None and value < lower:
                        row_errors.append(f'{field} below minimum ({lower})')
                    if upper is not None and value > upper:
                        row_errors.append(f'{field} above maximum ({upper})')

        if 'date' in df.columns and not pd.isna(row.get('date', None)):
            try:
                pd.to_datetime(row['date'], format=date_format, errors='raise')
            except Exception:
                row_errors.append('Invalid date format')

        if row_errors:
            record = row.to_dict()
            record['error_details'] = '; '.join(row_errors)
            invalid_records.append(record)
        else:
            valid_indices.append(index)

    valid_df = df.loc[valid_indices].copy() if valid_indices else pd.DataFrame(columns=df.columns)
    invalid_df = pd.DataFrame(invalid_records) if invalid_records else pd.DataFrame(columns=list(df.columns) + ['error_details'])
    return valid_df, invalid_df, invalid_records


def _compute_data_quality_score(df: pd.DataFrame, rules: dict) -> dict:
    if df is None or df.empty:
        return {
            'quality_score': 0.0,
            'missing_pct': 0.0,
            'invalid_pct': 0.0,
            'duplicate_pct': 0.0,
            'details': 'No dataset available for quality scoring.'
        }

    total_cells = float(df.shape[0] * df.shape[1])
    missing_count = int(df.isna().sum().sum())
    missing_pct = (missing_count / total_cells) * 100 if total_cells > 0 else 0.0

    _, invalid_df, _ = _validate_data_records(df, rules)
    invalid_pct = (len(invalid_df) / len(df)) * 100 if len(df) > 0 else 0.0

    duplicate_keys = rules.get('duplicate_keys', ['date', 'region', 'disease', 'age_group', 'gender'])
    duplicate_df = _find_duplicate_groups(df, duplicate_keys)
    duplicate_pct = (len(duplicate_df) / len(df)) * 100 if len(df) > 0 else 0.0

    score = 100.0
    score -= min(missing_pct * 0.5, 40.0)
    score -= min(invalid_pct * 0.75, 45.0)
    score -= min(duplicate_pct * 0.4, 30.0)
    score = max(0.0, min(score, 100.0))

    return {
        'quality_score': score,
        'missing_pct': missing_pct,
        'invalid_pct': invalid_pct,
        'duplicate_pct': duplicate_pct,
        'details': f'{missing_count} missing values, {len(invalid_df)} invalid records, {len(duplicate_df)} duplicate rows'
    }


def _find_duplicate_groups(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    if df is None or df.empty or not keys:
        return pd.DataFrame()
    effective_keys = [k for k in keys if k in df.columns]
    if not effective_keys:
        return pd.DataFrame()
    duplicate_mask = df.duplicated(subset=effective_keys, keep=False)
    return df[duplicate_mask].copy()


def _merge_duplicate_records(duplicate_df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    if duplicate_df is None or duplicate_df.empty or not keys:
        return pd.DataFrame()
    merged_rows = []
    grouping = duplicate_df.groupby(keys, dropna=False)
    for group_keys, group in grouping:
        merged = {}
        if isinstance(group_keys, tuple):
            for key, value in zip(keys, group_keys):
                merged[key] = value
        else:
            merged[keys[0]] = group_keys
        for col in duplicate_df.columns:
            if col in keys:
                continue
            col_values = group[col].dropna().astype(str)
            if pd.api.types.is_numeric_dtype(group[col]):
                merged[col] = float(group[col].sum(min_count=1)) if not group[col].dropna().empty else np.nan
            else:
                merged[col] = ' | '.join(sorted(set(col_values))) if not col_values.empty else ''
        merged_rows.append(merged)
    return pd.DataFrame(merged_rows)


def _anonymize_data(df: pd.DataFrame, remove_fields: list[str] | None = None, generalize_age: bool = True, mask_region: bool = True, generalize_date: bool = True) -> pd.DataFrame:
    if df is None:
        return pd.DataFrame()
    out = df.copy()
    if remove_fields:
        for field in remove_fields:
            if field in out.columns:
                out = out.drop(columns=[field])

    if generalize_age and 'age_group' in out.columns:
        age_mapping = {
            '0-5': '0-17',
            '6-17': '0-17',
            '18-35': '18-35',
            '36-60': '36-60',
            '60+': '60+'
        }
        out['age_group'] = out['age_group'].astype(str).map(age_mapping).fillna('Unknown')

    if mask_region and 'region' in out.columns:
        unique_regions = sorted(out['region'].dropna().unique().tolist())
        mask_map = {region: f'Region_{idx + 1}' for idx, region in enumerate(unique_regions)}
        out['region'] = out['region'].map(mask_map).fillna('Region_Unknown')

    if generalize_date and 'date' in out.columns:
        out['date'] = pd.to_datetime(out['date'], errors='coerce').dt.to_period('M').astype(str)

    return out


def _integration_sources_path() -> Path:
    return _project_root() / 'data' / 'integration_sources.json'


def _load_integration_sources() -> list:
    p = _integration_sources_path()
    if not p.exists():
        return []
    try:
        with p.open('r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def _save_integration_sources(sources: list[dict]):
    p = _integration_sources_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(sources, f, indent=2)


def _pipeline_config_path() -> Path:
    return _project_root() / 'data' / 'pipeline_config.json'


def _load_pipeline_config() -> list:
    p = _pipeline_config_path()
    default = [
        {'name': 'Data ingestion', 'enabled': True},
        {'name': 'Validation', 'enabled': True},
        {'name': 'Quality scoring', 'enabled': True},
        {'name': 'Model scoring', 'enabled': True},
        {'name': 'Export & publication', 'enabled': True}
    ]
    if not p.exists():
        return default
    try:
        with p.open('r', encoding='utf-8') as f:
            config = json.load(f)
        return config if isinstance(config, list) else default
    except Exception:
        return default


def _save_pipeline_config(config: list[dict]):
    p = _pipeline_config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)


def _sync_log_path() -> Path:
    return _project_root() / 'data' / 'sync_log.csv'


def _append_sync_log(entry: dict):
    _append_csv_row(_sync_log_path(), entry, ['timestamp', 'source_name', 'status', 'records_ingested', 'notes'])


def _patient_uploads_dir() -> Path:
    return _project_root() / 'data' / 'patient_uploads'


def _quality_review_path() -> Path:
    return _project_root() / 'data' / 'data_quality_review.csv'


def _flag_data_quality_issues_for_review(invalid_df: pd.DataFrame) -> str:
    if invalid_df is None or invalid_df.empty:
        return ''
    p = _quality_review_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    invalid_df.to_csv(p, index=False)
    return str(p)


def _clean_data_for_quality(df: pd.DataFrame, rules: dict) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    cleaned = df.copy()
    for col in cleaned.columns:
        if pd.api.types.is_numeric_dtype(cleaned[col]):
            median = cleaned[col].median(skipna=True)
            cleaned[col] = cleaned[col].fillna(median if not pd.isna(median) else 0)
        else:
            cleaned[col] = cleaned[col].fillna('Unknown')

    duplicate_keys = rules.get('duplicate_keys', ['date', 'region', 'disease', 'age_group', 'gender'])
    effective_keys = [k for k in duplicate_keys if k in cleaned.columns]
    if effective_keys:
        cleaned = cleaned.drop_duplicates(subset=effective_keys, keep='first')
    return cleaned


# ========== Incident Management & Response System ==========

def _incidents_path() -> Path:
    return _project_root() / 'data' / 'incidents.csv'


def _incident_severity_levels() -> dict:
    return {
        'P0': {'label': 'Critical', 'color': '🔴', 'sla_minutes': 15, 'require_escalation': True},
        'P1': {'label': 'High', 'color': '🟠', 'sla_minutes': 60, 'require_escalation': True},
        'P2': {'label': 'Medium', 'color': '🟡', 'sla_minutes': 240, 'require_escalation': False},
        'P3': {'label': 'Low', 'color': '🟢', 'sla_minutes': 1440, 'require_escalation': False}
    }


def _assess_severity(alert_type: str, affected_systems: list[str], impact_scope: str) -> str:
    """Assess incident severity based on alert characteristics."""
    severity_matrix = {
        'data_loss': 'P0',
        'system_outage': 'P0',
        'model_failure': 'P1',
        'validation_error': 'P2',
        'performance_degradation': 'P2',
        'data_quality': 'P3',
        'warning': 'P3'
    }
    base_severity = severity_matrix.get(alert_type, 'P3')
    
    if impact_scope in ['all_regions', 'nationwide', 'critical_service']:
        if base_severity == 'P3':
            base_severity = 'P2'
        elif base_severity == 'P2':
            base_severity = 'P1'
    
    if len(affected_systems) >= 3:
        severity_levels = ['P3', 'P2', 'P1', 'P0']
        current_idx = severity_levels.index(base_severity)
        if current_idx > 0:
            base_severity = severity_levels[current_idx - 1]
    
    return base_severity


def _create_incident(alert_type: str, title: str, description: str, affected_systems: list[str], impact_scope: str, reporter: str) -> str:
    """Create a new incident record."""
    severity = _assess_severity(alert_type, affected_systems, impact_scope)
    incident_id = uuid.uuid4().hex
    incident = {
        'incident_id': incident_id,
        'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'alert_type': alert_type,
        'title': title,
        'description': description,
        'affected_systems': ';'.join(affected_systems),
        'impact_scope': impact_scope,
        'severity': severity,
        'reporter': reporter,
        'status': 'open',
        'assigned_to': '',
        'last_updated': datetime.utcnow().isoformat(timespec='seconds') + 'Z'
    }
    _append_csv_row(_incidents_path(), incident, list(incident.keys()))
    _append_activity_log({
        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'user': reporter,
        'action': 'create_incident',
        'details': f'Created incident {incident_id} (severity: {severity}): {title}'
    })
    return incident_id


def _load_incidents() -> pd.DataFrame:
    return _read_csv_if_exists(_incidents_path())


def _response_team_path() -> Path:
    return _project_root() / 'data' / 'response_team.json'


def _load_response_team() -> list[dict]:
    p = _response_team_path()
    default = [
        {'name': 'Data Lead', 'member': '', 'escalation_email': '', 'on_call': False},
        {'name': 'System Admin', 'member': '', 'escalation_email': '', 'on_call': False},
        {'name': 'Model Lead', 'member': '', 'escalation_email': '', 'on_call': False},
        {'name': 'Communications Officer', 'member': '', 'escalation_email': '', 'on_call': False}
    ]
    if not p.exists():
        return default
    try:
        with p.open('r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def _save_response_team(team: list[dict]):
    p = _response_team_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(team, f, indent=2)


def _runbook_path() -> Path:
    return _project_root() / 'data' / 'runbooks.json'


def _load_runbooks() -> dict:
    p = _runbook_path()
    default = {
        'P0_data_loss': {
            'title': 'P0: Data Loss Recovery',
            'steps': [
                'Declare incident and alert all stakeholders',
                'Isolate affected systems to prevent further damage',
                'Retrieve last known good backup',
                'Restore from backup to staging environment',
                'Validate data integrity',
                'Failover to restored systems',
                'Monitor for anomalies'
            ]
        },
        'P1_model_failure': {
            'title': 'P1: Model Inference Failure',
            'steps': [
                'Verify model is loadable',
                'Check system resources',
                'Reload model from disk',
                'Roll back to previous model version if needed',
                'Run validation tests',
                'Restore to production',
                'Monitor inference latency'
            ]
        },
        'P2_validation_error': {
            'title': 'P2: Data Validation Error',
            'steps': [
                'Identify validation rule that failed',
                'Inspect sample invalid records',
                'Determine root cause',
                'Adjust validation rules if appropriate',
                'Re-validate data',
                'Document changes to rules'
            ]
        },
        'P3_performance': {
            'title': 'P3: Performance Degradation',
            'steps': [
                'Check system metrics (CPU, memory, disk)',
                'Identify slow queries or operations',
                'Optimize bottleneck',
                'Clear unnecessary caches',
                'Monitor improvements'
            ]
        }
    }
    if not p.exists():
        return default
    try:
        with p.open('r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def _save_runbooks(runbooks: dict):
    p = _runbook_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(runbooks, f, indent=2)


def _notification_log_path() -> Path:
    return _project_root() / 'data' / 'notifications.csv'


def _send_stakeholder_notification(incident_id: str, recipient: str, severity: str, title: str, message: str) -> str:
    """Log stakeholder notification (simulated; in production would send email/Slack)."""
    notification_id = uuid.uuid4().hex
    notification = {
        'notification_id': notification_id,
        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'incident_id': incident_id,
        'recipient': recipient,
        'severity': severity,
        'title': title,
        'message': message,
        'delivery_status': 'sent'
    }
    _append_csv_row(_notification_log_path(), notification, list(notification.keys()))
    return notification_id


def _postmortem_path() -> Path:
    return _project_root() / 'data' / 'postmortems.csv'


def _create_postmortem(incident_id: str, root_cause: str, impact_summary: str, corrective_actions: str, lessons_learned: str) -> str:
    """Create post-mortem analysis for a closed incident."""
    postmortem_id = uuid.uuid4().hex
    postmortem = {
        'postmortem_id': postmortem_id,
        'incident_id': incident_id,
        'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'root_cause': root_cause,
        'impact_summary': impact_summary,
        'corrective_actions': corrective_actions,
        'lessons_learned': lessons_learned,
        'status': 'draft'
    }
    _append_csv_row(_postmortem_path(), postmortem, list(postmortem.keys()))
    return postmortem_id


def _load_postmortems() -> pd.DataFrame:
    return _read_csv_if_exists(_postmortem_path())


def _execute_runbook_step(incident_id: str, runbook_key: str, step_idx: int, execution_log: str) -> dict:
    """Execute and log a runbook procedure step."""
    execution_record = {
        'execution_id': uuid.uuid4().hex,
        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'incident_id': incident_id,
        'runbook_key': runbook_key,
        'step_index': step_idx,
        'execution_log': execution_log,
        'status': 'completed'
    }
    return execution_record


def _prepare_case_row(existing_df: pd.DataFrame, entry: dict) -> dict:
    dt = pd.to_datetime(entry['date'])
    region = entry['region']
    defaults = {}
    cols = ['healthcare_access_score', 'avg_rainfall', 'population_density', 'altitude']
    region_df = existing_df[existing_df['region'] == region]
    if not region_df.empty:
        defaults = region_df[cols].mean(numeric_only=True).to_dict()
    else:
        defaults = {c: 0 for c in cols}

    cases = int(entry['cases'])
    deaths = int(entry['deaths'])
    mortality_rate = deaths / (cases + 1)
    severity_index = float(np.clip(mortality_rate * 100, 0, 100))

    age_risk_factors = {
        '0-5': 1.5,
        '60+': 2.0,
        '36-60': 1.2,
        '18-35': 0.8,
        '6-17': 0.5
    }
    age_group = entry['age_group']
    age_risk = float(age_risk_factors.get(age_group, 1.0))

    healthcare_access_score = float(entry.get('healthcare_access_score', defaults.get('healthcare_access_score', 0)))
    avg_rainfall = float(entry.get('avg_rainfall', defaults.get('avg_rainfall', 0)))
    population_density = float(entry.get('population_density', defaults.get('population_density', 0)))
    altitude = float(entry.get('altitude', defaults.get('altitude', 0)))

    vulnerability_score = (
        age_risk *
        (1 - healthcare_access_score) *
        (severity_index / 100 + 0.5)
    )
    prevalence_index = (cases / (population_density * 10 + 1)) * 100000

    return {
        'date': dt.strftime('%Y-%m-%d'),
        'year': int(dt.year),
        'month': int(dt.month),
        'region': region,
        'disease': entry['disease'],
        'age_group': age_group,
        'gender': entry['gender'],
        'cases': cases,
        'deaths': deaths,
        'healthcare_access_score': healthcare_access_score,
        'avg_rainfall': avg_rainfall,
        'population_density': population_density,
        'altitude': altitude,
        'quarter': int(dt.quarter),
        'weekday': int(dt.dayofweek),
        'mortality_rate': float(mortality_rate),
        'severity_index': float(severity_index),
        'age_risk': float(age_risk),
        'vulnerability_score': float(vulnerability_score),
        'prevalence_index': float(prevalence_index)
    }

def _load_manual_entries(base_columns: list[str]) -> pd.DataFrame:
    p = _manual_entries_path()
    if not p.exists():
        return pd.DataFrame(columns=base_columns)
    df = pd.read_csv(p)
    for c in base_columns:
        if c not in df.columns:
            df[c] = np.nan
    df = df[base_columns]
    df['date'] = pd.to_datetime(df['date'])
    return df

def _save_manual_entries(df: pd.DataFrame):
    p = _manual_entries_path()
    out = df.copy()
    out['date'] = pd.to_datetime(out['date']).dt.strftime('%Y-%m-%d')
    _save_df_csv(p, out)


def _load_recent_error_actions(days: int = 7) -> pd.DataFrame:
    log_df = _read_csv_if_exists(_activity_log_path())
    if log_df.empty:
        return pd.DataFrame()
    log_df['timestamp'] = pd.to_datetime(log_df['timestamp'], errors='coerce')
    
    # Standardize to UTC for comparison
    if log_df['timestamp'].dt.tz is None:
        log_df['timestamp'] = log_df['timestamp'].dt.tz_localize('UTC')
        
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    recent = log_df[log_df['timestamp'] >= cutoff]
    return recent[recent['action'].astype(str).str.contains('error|failed|exception|critical', case=False, na=False)]


def _record_audit_entry(user: str, action: str, details: str):
    _append_activity_log({
        'timestamp': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'user': user,
        'action': action,
        'details': details
    })


def _compute_system_health_metrics(df: pd.DataFrame) -> dict:
    metrics = {
        'api_response_ms': 0.0,
        'db_query_ms': 0.0,
        'inference_latency_ms': 0.0,
        'error_rate_pct': 0.0,
        'critical_issues': []
    }

    if df is None or df.empty:
        metrics['critical_issues'].append('No dataset available for health checks.')
        return metrics

    start = time.perf_counter()
    _ = df.head(1)
    metrics['api_response_ms'] = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    _ = df.groupby('region')['cases'].sum().head(1)
    metrics['db_query_ms'] = (time.perf_counter() - start) * 1000

    model = load_ml_model()
    if model is not None and hasattr(model, 'predict'):
        try:
            n_features = getattr(model, 'n_features_in_', None)
            if n_features is None or n_features <= 0:
                sample = np.zeros((1, 1), dtype=float)
            else:
                sample = np.zeros((1, n_features), dtype=float)
            start = time.perf_counter()
            model.predict(sample)
            metrics['inference_latency_ms'] = (time.perf_counter() - start) * 1000
        except Exception:
            metrics['inference_latency_ms'] = (time.perf_counter() - start) * 1000
    else:
        metrics['critical_issues'].append('ML model unavailable. Model inference cannot be measured.')

    error_actions = _load_recent_error_actions()
    total_actions = len(_read_csv_if_exists(_activity_log_path()))
    metrics['error_rate_pct'] = (len(error_actions) / max(total_actions, 1)) * 100

    if metrics['api_response_ms'] > 800:
        metrics['critical_issues'].append('API response time is above 800 ms.')
    if metrics['db_query_ms'] > 1200:
        metrics['critical_issues'].append('Database sample query performance is slow.')
    if metrics['inference_latency_ms'] > 500:
        metrics['critical_issues'].append('Model inference latency exceeds expected threshold.')
    if metrics['error_rate_pct'] > 2.5:
        metrics['critical_issues'].append('Recent error rate exceeds 2.5%.')

    return metrics


def _optimize_database_storage() -> str:
    cleaned_path = _project_root() / 'cleaned_health_data.csv'
    manual_path = _manual_entries_path()
    compactions = []

    if cleaned_path.exists():
        df_cleaned = pd.read_csv(cleaned_path)
        _save_df_csv(cleaned_path, df_cleaned)
        compactions.append('cleaned_health_data.csv')

    if manual_path.exists():
        df_manual = pd.read_csv(manual_path)
        _save_df_csv(manual_path, df_manual)
        compactions.append('manual_case_entries.csv')

    return ', '.join(compactions) if compactions else 'No files optimized.'


def _build_daily_summary_report(df: pd.DataFrame, report_date: date, region: str | None) -> str:
    day_dt = pd.to_datetime(report_date)
    day_df = df[df['date'].dt.date == report_date]
    scope = 'Ethiopia' if not region else region
    if region:
        day_df = day_df[day_df['region'] == region]

    total_cases = int(day_df['cases'].sum()) if not day_df.empty else 0
    total_deaths = int(day_df['deaths'].sum()) if not day_df.empty else 0
    mortality_rate = (total_deaths / (total_cases + 1)) if total_cases >= 0 else 0

    top_diseases = []
    if not day_df.empty:
        top_diseases = (
            day_df.groupby('disease')['cases']
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )

    end = day_dt
    start_7 = end - timedelta(days=6)
    start_prev_7 = start_7 - timedelta(days=7)

    recent_df = df[(df['date'] >= start_7) & (df['date'] <= end)]
    prev_df = df[(df['date'] >= start_prev_7) & (df['date'] < start_7)]
    if region:
        recent_df = recent_df[recent_df['region'] == region]
        prev_df = prev_df[prev_df['region'] == region]

    recent_cases = int(recent_df['cases'].sum()) if not recent_df.empty else 0
    prev_cases = int(prev_df['cases'].sum()) if not prev_df.empty else 0
    trend_pct = ((recent_cases - prev_cases) / prev_cases * 100) if prev_cases > 0 else None

    alerts = []
    if not recent_df.empty and 'mortality_rate' in recent_df.columns:
        high_mort = (
            recent_df.groupby(['region', 'disease'])['mortality_rate']
            .mean()
            .reset_index()
        )
        alerts = high_mort[high_mort['mortality_rate'] > 0.05].sort_values('mortality_rate', ascending=False).head(10)

    lines = []
    lines.append(f"# Daily Summary Report ({scope})")
    lines.append(f"**Date:** {report_date}")
    lines.append("")
    lines.append("## Key totals")
    lines.append(f"- Total cases: {total_cases:,}")
    lines.append(f"- Total deaths: {total_deaths:,}")
    lines.append(f"- Mortality rate (deaths / (cases+1)): {mortality_rate:.2%}")
    lines.append("")
    lines.append("## 7-day trend")
    lines.append(f"- Last 7 days cases: {recent_cases:,}")
    lines.append(f"- Previous 7 days cases: {prev_cases:,}")
    if trend_pct is None:
        lines.append("- Change: N/A (no previous baseline)")
    else:
        lines.append(f"- Change: {trend_pct:+.1f}%")
    lines.append("")
    lines.append("## Top diseases (today)")
    if len(top_diseases) == 0:
        lines.append("- No records for the selected date.")
    else:
        for _, r in top_diseases.iterrows():
            lines.append(f"- {r['disease']}: {int(r['cases']):,}")
    lines.append("")
    lines.append("## Alerts (mortality > 5% in last 7 days)")
    if isinstance(alerts, pd.DataFrame) and not alerts.empty:
        for _, r in alerts.iterrows():
            lines.append(f"- {r['region']} / {r['disease']}: {r['mortality_rate']:.2%}")
    else:
        lines.append("- None")

    return "\n".join(lines)

@st.cache_data
def load_data():
    """Load health data from MySQL or CSV"""
    # 1. Try MySQL first
    if HealthDBManager:
        db = HealthDBManager()
        if db.connect():
            df = db.fetch_data()
            db.close()
            if df is not None and not df.empty:
                df['date'] = pd.to_datetime(df['date'])
                return df

    # 2. Fallback to CSV
    root = _project_root()
    paths_to_try = [
        root / 'cleaned_health_data.csv',
        './cleaned_health_data.csv',
        '../cleaned_health_data.csv',
        '../../cleaned_health_data.csv'
    ]
    
    df = None
    for path in paths_to_try:
        p = Path(path)
        if p.exists():
            df = pd.read_csv(p)
            break
            
    if df is not None:
        df['date'] = pd.to_datetime(df['date'])
        manual_path = _manual_entries_path()
        if manual_path.exists():
            manual_df = pd.read_csv(manual_path)
            manual_df['date'] = pd.to_datetime(manual_df['date'])
            df = pd.concat([df, manual_df], ignore_index=True)
        return df
    else:
        st.error("❌ Data file not found. Please run the data cleaning pipeline first.")
        return None

def _model_registry_path():
    return _project_root() / 'data' / 'model_registry.json'


def _model_docs_path():
    return _project_root() / 'models' / 'model_documentation.md'


def _candidate_models_dir():
    return _project_root() / 'data' / 'model_candidates'


def _load_model_registry() -> dict:
    p = _model_registry_path()
    default = {
        'current_version': 'v1',
        'current_model_path': str(_project_root() / 'health_model.joblib'),
        'candidates': [],
        'monitoring': [],
        'last_validation_stats': {}
    }
    if not p.exists():
        return default
    try:
        with p.open('r', encoding='utf-8') as f:
            config = json.load(f)
        for key, value in default.items():
            if key not in config:
                config[key] = value
        return config
    except Exception:
        return default


def _save_model_registry(registry: dict):
    p = _model_registry_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8') as f:
        json.dump(registry, f, indent=2)


def _current_model_path():
    registry = _load_model_registry()
    current_path = Path(registry.get('current_model_path', str(_project_root() / 'health_model.joblib')))
    if not current_path.is_absolute():
        current_path = _project_root() / current_path
    return current_path


def _load_model_artifact(model_path: Path):
    try:
        if model_path.exists():
            return joblib.load(model_path)
    except Exception:
        return None
    return None


def _register_model_candidate(uploaded_file, version: str, notes: str):
    candidates_dir = _candidate_models_dir()
    candidates_dir.mkdir(parents=True, exist_ok=True)
    candidate_path = candidates_dir / f'{version}.joblib'
    try:
        with candidate_path.open('wb') as f:
            f.write(uploaded_file.read())
    except Exception:
        return None

    registry = _load_model_registry()
    candidates = [c for c in registry.get('candidates', []) if c.get('version') != version]
    candidates.append({
        'version': version,
        'path': str(candidate_path),
        'uploaded_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'status': 'candidate',
        'notes': notes,
        'validation': {},
        'ab_tests': []
    })
    registry['candidates'] = candidates
    _save_model_registry(registry)
    return candidate_path


def _stage_model_candidate(version: str):
    registry = _load_model_registry()
    updated = False
    for candidate in registry.get('candidates', []):
        if candidate.get('version') == version:
            candidate['status'] = 'staged'
            updated = True
    if updated:
        _save_model_registry(registry)
    return updated


def _run_model_validation_tests(version: str, df: pd.DataFrame) -> dict:
    registry = _load_model_registry()
    candidate = next((c for c in registry.get('candidates', []) if c.get('version') == version), None)
    result = {
        'version': version,
        'loaded': False,
        'predict_ok': False,
        'errors': [],
        'sample_latency_ms': None,
        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z'
    }
    if not candidate:
        result['errors'].append('Candidate model not found.')
        return result

    model_path = Path(candidate.get('path', ''))
    candidate_model = _load_model_artifact(model_path)
    if candidate_model is None:
        result['errors'].append('Unable to load candidate model artifact.')
        return result

    result['loaded'] = True
    if hasattr(candidate_model, 'predict'):
        n_features = getattr(candidate_model, 'n_features_in_', None)
        if n_features is None:
            n_features = 1
        sample_input = np.zeros((5, n_features), dtype=float)
        try:
            start = time.perf_counter()
            candidate_model.predict(sample_input)
            result['sample_latency_ms'] = (time.perf_counter() - start) * 1000
            result['predict_ok'] = True
        except Exception as exc:
            result['errors'].append(str(exc))
    else:
        result['errors'].append('Candidate model does not implement predict().')

    registry['last_validation_stats'] = {
        'mean_cases': float(df['cases'].mean()) if 'cases' in df.columns else 0.0,
        'std_cases': float(df['cases'].std()) if 'cases' in df.columns else 0.0,
        'checked_at': result['timestamp']
    }
    if candidate is not None:
        candidate['validation'] = result
    _save_model_registry(registry)
    return result


def _detect_model_drift(df: pd.DataFrame) -> dict:
    registry = _load_model_registry()
    baseline = registry.get('last_validation_stats', {})
    if not baseline or 'mean_cases' not in baseline:
        return {'drift': False, 'details': 'No prior validation baseline available.', 'drift_pct': 0.0}
    current_mean = float(df['cases'].mean()) if 'cases' in df.columns else 0.0
    baseline_mean = float(baseline.get('mean_cases', 0.0))
    if baseline_mean <= 0:
        return {'drift': False, 'details': 'Baseline data not sufficient for drift detection.', 'drift_pct': 0.0}
    drift_pct = abs(current_mean - baseline_mean) / baseline_mean * 100
    drift = drift_pct > 15.0
    details = f'Mean cases changed by {drift_pct:.1f}% compared to baseline.'
    return {'drift': drift, 'details': details, 'drift_pct': drift_pct}


def _simulate_ab_test(version: str, traffic_pct: int, df: pd.DataFrame) -> dict:
    registry = _load_model_registry()
    candidate = next((c for c in registry.get('candidates', []) if c.get('version') == version), None)
    if candidate is None:
        return {'error': 'Candidate model not found.'}

    candidate_model = _load_model_artifact(Path(candidate.get('path', '')))
    current_model = load_ml_model()
    if candidate_model is None or current_model is None:
        return {'error': 'Candidate or production model unavailable.'}

    n = max(10, min(len(df), int(len(df) * traffic_pct / 100))) if df is not None else 10
    n_features_current = getattr(current_model, 'n_features_in_', None)
    n_features_candidate = getattr(candidate_model, 'n_features_in_', None)
    n_features = n_features_candidate or n_features_current or 1
    n_features = int(n_features)

    X = np.random.normal(size=(n, n_features))
    result = {
        'version': version,
        'traffic_pct': traffic_pct,
        'sample_size': n,
        'current_latency_ms': None,
        'candidate_latency_ms': None,
        'agreement_rate': None,
        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z'
    }
    try:
        start = time.perf_counter()
        current_preds = current_model.predict(X)
        result['current_latency_ms'] = (time.perf_counter() - start) * 1000
    except Exception as exc:
        return {'error': f'Current model predict failed: {exc}'}
    try:
        start = time.perf_counter()
        candidate_preds = candidate_model.predict(X)
        result['candidate_latency_ms'] = (time.perf_counter() - start) * 1000
    except Exception as exc:
        return {'error': f'Candidate model predict failed: {exc}'}

    try:
        if len(candidate_preds) == len(current_preds):
            agreement = np.mean(np.asarray(candidate_preds) == np.asarray(current_preds)) * 100
            result['agreement_rate'] = float(agreement)
    except Exception:
        result['agreement_rate'] = None

    candidate.setdefault('ab_tests', []).append(result)
    _save_model_registry(registry)
    return result


def _monitor_model_performance(version: str, duration_hours: int) -> dict:
    registry = _load_model_registry()
    monitor_entry = {
        'version': version,
        'started_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
        'duration_hours': duration_hours,
        'status': 'scheduled',
        'note': 'Performance monitoring scheduled for future analysis.'
    }
    registry.setdefault('monitoring', []).append(monitor_entry)
    _save_model_registry(registry)
    return monitor_entry


def _append_model_documentation_entry(version: str, summary: str):
    p = _model_docs_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    header = f"### Model version {version} - {datetime.utcnow().date()}\n"
    entry = f"{header}\n{summary}\n\n"
    if p.exists():
        existing = p.read_text(encoding='utf-8')
        p.write_text(existing + entry, encoding='utf-8')
    else:
        p.write_text(f"# Model Documentation\n\n{entry}", encoding='utf-8')


@st.cache_resource
def load_ml_model():
    """Load the trained ML model"""
    candidate_path = _current_model_path()
    model_paths = [candidate_path,
        _project_root() / 'health_model.joblib',
        _project_root() / 'data' / 'health_model.joblib',
        _project_root() / 'models' / 'health_model.joblib',
        './health_model.joblib',
        '../health_model.joblib',
        '../../health_model.joblib'
    ]
    for path in model_paths:
        path = Path(path)
        if path.exists():
            try:
                return joblib.load(path)
            except Exception:
                continue
    return None

def summarize_disease_patterns(df):
    """Helper to generate summary insights for disease patterns"""
    if df.empty:
        return None
        
    # Most common diseases
    disease_counts = df.groupby('disease')['cases'].sum().sort_values(ascending=False)
    top_disease = disease_counts.idxmax()
    
    # High-risk age groups
    age_counts = df.groupby('age_group')['cases'].sum().sort_values(ascending=False)
    top_age_group = age_counts.idxmax()
    
    # Most affected region
    top_region = df.groupby('region')['cases'].sum().idxmax()
    
    # Quarterly peak
    df['quarter'] = df['date'].dt.quarter
    top_quarter = df.groupby('quarter')['cases'].sum().idxmax()
    
    # Abnormalities (Outliers using Z-score logic simplified)
    abnormalities = []
    region_disease_stats = df.groupby(['region', 'disease'])['cases'].agg(['mean', 'std']).reset_index()
    merged_df = df.merge(region_disease_stats, on=['region', 'disease'])
    # Identify cases 2 standard deviations above mean
    outliers = merged_df[merged_df['cases'] > (merged_df['mean'] + 2 * merged_df['std'])].head(5)
    for _, row in outliers.iterrows():
        abnormalities.append({
            'region': row['region'],
            'disease': row['disease'],
            'value': row['cases'],
            'date': row['date']
        })
    
    # Seasonal pivot for heatmap
    seasonal_pivot = df.pivot_table(
        index='disease', 
        columns='quarter', 
        values='cases', 
        aggfunc='mean'
    ).fillna(0)
    
    return {
        'top_disease': top_disease,
        'top_diseases_list': disease_counts.head(3).index.tolist(),
        'top_age_group': top_age_group,
        'top_region': top_region,
        'top_quarter': top_quarter,
        'abnormalities': abnormalities,
        'seasonal_pivot': seasonal_pivot
    }

def main():
    """Main dashboard function"""

    # Custom CSS for a modern, attractive UI
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Noto+Sans+Ethiopic:wght@300;400;500;600;700;800&display=swap');

        /* Global Styles */
        html, body, [class*="css"] {
            font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif;
            font-size: 16px;
            color: #2c3e50;
        }
        
        /* Main title styling */
        .main-header {
            font-family: 'Inter', sans-serif;
            font-size: 3.5rem;
            font-weight: 800;
            background: linear-gradient(90deg, #1f77b4, #00d2ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            margin-bottom: 2.5rem;
            letter-spacing: -0.03em;
            padding-top: 1rem;
        }
        
        /* Sidebar styling */
        .sidebar-header {
            font-family: 'Inter', sans-serif;
            font-size: 1.5rem;
            font-weight: 700;
            color: #1f77b4;
            margin-bottom: 1.5rem;
            border-bottom: 2px solid #f0f2f6;
            padding-bottom: 0.5rem;
        }
        
        /* Metric styling */
        [data-testid="stMetricValue"] {
            font-family: 'Inter', sans-serif;
            font-size: 2.2rem !important;
            font-weight: 800 !important;
            color: #1f77b4 !important;
        }
        [data-testid="stMetricLabel"] {
            font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif;
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            color: #64748b !important;
        }
        
        /* Section headers */
        h1 { font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif; font-size: 2.8rem !important; font-weight: 800 !important; color: #1e293b !important; }
        h2 { font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif; font-size: 2.2rem !important; font-weight: 700 !important; color: #334155 !important; margin-top: 2.5rem !important; }
        h3 { font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif; font-size: 1.8rem !important; font-weight: 600 !important; color: #475569 !important; margin-top: 2rem !important; }
        
        /* Tab labels */
        button[data-baseweb="tab"] {
            font-family: 'Inter', 'Noto Sans Ethiopic', sans-serif !important;
            font-size: 1.2rem !important;
            font-weight: 700 !important;
            color: #64748b !important;
            transition: all 0.3s ease !important;
        }
        button[data-baseweb="tab"]:hover {
            color: #1f77b4 !important;
        }
        button[aria-selected="true"] {
            color: #1f77b4 !important;
            border-bottom: 3px solid #1f77b4 !important;
        }
        
        /* Metric card container */
        .metric-card {
            background: #ffffff;
            padding: 1.5rem;
            border-radius: 1rem;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        }

        /* Button Styling */
        .stButton>button {
            border-radius: 0.5rem !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }
        .stButton>button:hover {
            box-shadow: 0 4px 12px rgba(31, 119, 180, 0.2) !important;
            transform: scale(1.02) !important;
        }

        /* Alert and Info styling */
        .stAlert {
            border-radius: 0.8rem !important;
            border: none !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1) !important;
        }
    </style>
    """, unsafe_allow_html=True)

    # Language selection (available before login)
    st.sidebar.markdown('<h2 class="sidebar-header">Language / ቋንቋ</h2>', unsafe_allow_html=True)
    lang = st.sidebar.selectbox("Select Language / ቋንቋ ይምረጡ", options=list(TRANSLATIONS.keys()), index=0)
    t = TRANSLATIONS[lang]
    en = TRANSLATIONS['English']

    def tr(key: str, default: str):
        return t.get(key, en.get(key, default))

    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = ''
    if 'session_id' not in st.session_state:
        st.session_state.session_id = ''
    _ensure_default_admin_user()

    expected_password = os.environ.get('DASHBOARD_PASSWORD', '')
    reporter_password = os.environ.get('DASHBOARD_REPORTER_PASSWORD', '')
    users = _load_users()

    def authenticate_user(username: str, password: str, allowed_roles: list):
        user = _find_user(username)
        if user and user.get('active', 'True') == 'True' and _verify_password(password, user.get('password_hash', '')):
            if user.get('role') in allowed_roles:
                return user
            return None
        if username and ((password and expected_password and password == expected_password) or (password and reporter_password and password == reporter_password)):
            fallback_role = 'admin' if 'admin' in allowed_roles and password == expected_password else 'reporter'
            if fallback_role in allowed_roles:
                return {'username': username.strip() or fallback_role, 'role': fallback_role}
        return None

    if st.session_state.role and st.session_state.session_id:
        active_sessions = _load_sessions()
        current_session = next((s for s in active_sessions if s['session_id'] == st.session_state.session_id), None)
        if current_session and current_session.get('active', 'True') != 'True':
            st.warning('Your session has been terminated. Please log in again.')
            st.session_state.authenticated = False
            st.session_state.role = None
            st.session_state.user = ''
            st.session_state.session_id = ''
            st.rerun()

    if st.session_state.role is None:
        st.title(t['login_title'])
        st.markdown(t['choose_access'])
        if not expected_password:
            st.warning("Set environment variable DASHBOARD_PASSWORD to enable admin password protection.")

        col_public, col_reporter, col_admin = st.columns(3)
        with col_public:
            st.subheader(t['public_access'])
            st.markdown(t['public_features'])
            if st.button(t['view_public_btn']):
                st.session_state.role = 'public'
                st.session_state.authenticated = True
                st.session_state.user = 'public'
                st.session_state.session_id = ''
                st.rerun()

        with col_reporter:
            st.subheader(t['officer_login'])
            if not reporter_password and not expected_password:
                st.warning("Set DASHBOARD_REPORTER_PASSWORD (or DASHBOARD_PASSWORD) to enable reporter password protection.")
            with st.form("reporter_login_form", clear_on_submit=False):
                username = st.text_input(t['username'], key="reporter_username")
                password = st.text_input(t['password'], type="password", key="reporter_password")
                submitted = st.form_submit_button(t['login_officer_btn'])
            if submitted:
                authenticated = authenticate_user(username, password, ['reporter', 'admin'])
                if authenticated:
                    st.session_state.role = authenticated['role']
                    st.session_state.authenticated = True
                    st.session_state.user = authenticated['username']
                    st.session_state.session_id = uuid.uuid4().hex
                    _append_session({
                        'session_id': st.session_state.session_id,
                        'user': st.session_state.user,
                        'role': st.session_state.role,
                        'login_time': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'last_activity': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'active': 'True'
                    })
                    _record_user_login(st.session_state.user, st.session_state.role)
                    st.rerun()
                else:
                    st.error(t['invalid_login'])

        with col_admin:
            st.subheader(t['admin_login'])
            with st.form("login_form", clear_on_submit=False):
                username = st.text_input(t['username'], value=st.session_state.user if st.session_state.user != 'public' else '', key='admin_login_username')
                password = st.text_input(t['password'], type="password", key='admin_login_password')
                submitted = st.form_submit_button(t['login_admin_btn'])
            if submitted:
                authenticated = authenticate_user(username, password, ['admin'])
                if authenticated:
                    st.session_state.role = 'admin'
                    st.session_state.authenticated = True
                    st.session_state.user = authenticated['username']
                    st.session_state.session_id = uuid.uuid4().hex
                    _append_session({
                        'session_id': st.session_state.session_id,
                        'user': st.session_state.user,
                        'role': st.session_state.role,
                        'login_time': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'last_activity': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'active': 'True'
                    })
                    _record_user_login(st.session_state.user, st.session_state.role)
                    st.rerun()
                else:
                    st.error(t['invalid_login'])

        st.stop()

    if not st.session_state.authenticated:
        st.session_state.role = None
        st.rerun()

    # Load data
    df = load_data()
    if df is None:
        return

    settings = _load_settings()

    st.sidebar.markdown('<h2 class="sidebar-header">Session</h2>', unsafe_allow_html=True)
    st.sidebar.write(f"{tr('role_label', 'Role')}: {t.get(f'role_{st.session_state.role}', st.session_state.role)}")
    st.sidebar.write(f"{tr('user_label', 'User')}: {st.session_state.user or st.session_state.role}")
    if st.session_state.role in ['admin', 'reporter']:
        with st.sidebar.expander(t['officer_toolkit'], expanded=False):
            st.markdown(
                f"- {t['toolkit_submit']}\n"
                f"- {t['toolkit_upload']}\n"
                f"- {t['toolkit_outbreak']}\n"
                f"- {t['toolkit_followup']}\n"
                f"- {t['toolkit_access']}"
            )
    if st.sidebar.button(tr('logout_btn', "Logout / Exit")):
        st.session_state.authenticated = False
        st.session_state.role = None
        st.session_state.user = ''
        st.rerun()
    auto_refresh = st.sidebar.checkbox("Remain active for alerts (auto-refresh)", value=st.session_state.get('auto_refresh', False))
    st.session_state.auto_refresh = auto_refresh
    if auto_refresh:
        secs = st.sidebar.number_input("Refresh interval (seconds)", min_value=60, max_value=3600, value=int(st.session_state.get('auto_refresh_seconds', 300)), step=60)
        st.session_state.auto_refresh_seconds = int(secs)

    mobile_mode = st.sidebar.checkbox("Mobile-optimized interface", value=st.session_state.get('mobile_mode', False))
    st.session_state.mobile_mode = mobile_mode
    if mobile_mode:
        st.markdown(
            """
            <style>
            @media (max-width: 768px) {
              .main-header { font-size: 1.8rem !important; }
              h1 { font-size: 1.8rem !important; }
              h2 { font-size: 1.4rem !important; }
              h3 { font-size: 1.2rem !important; }
              button[data-baseweb="tab"] { font-size: 0.95rem !important; }
              [data-testid="stMetricValue"] { font-size: 1.4rem !important; }
              [data-testid="stMetricLabel"] { font-size: 0.95rem !important; }
            }
            </style>
            """,
            unsafe_allow_html=True
        )

    with st.sidebar.expander(tr('subscribe_header', 'Subscribe to email/SMS alerts'), expanded=False):
        sub_method = st.selectbox(tr('subscribe_method', 'Method'), ['Email', 'SMS'], index=0)
        sub_contact = st.text_input(tr('subscribe_contact', 'Email address / Phone number'))
        sub_region_opts = [t['all']] + sorted(df['region'].unique().tolist())
        sub_region = st.selectbox(tr('subscribe_region', 'Region'), sub_region_opts, index=0)
        sub_disease_opts = [t['all']] + sorted(df['disease'].unique().tolist())
        sub_disease = st.selectbox(tr('subscribe_disease', 'Disease'), sub_disease_opts, index=0)
        if st.button(tr('subscribe_save', 'Subscribe')):
            if not sub_contact.strip():
                st.error(tr('subscribe_missing', 'Please enter email/phone.'))
            else:
                sub_row = {
                    'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'method': sub_method,
                    'contact': sub_contact.strip(),
                    'region': '' if sub_region == t['all'] else sub_region,
                    'disease': '' if sub_disease == t['all'] else sub_disease
                }
                _append_csv_row(_subscriptions_path(), sub_row, list(sub_row.keys()))
                st.success(tr('subscribe_done', 'Subscribed.'))

    with st.sidebar.expander(t['data_access_header'], expanded=False):
        access_name = st.text_input(t['full_name'], key='access_name')
        access_org = st.text_input(t['organization'], key='access_org')
        access_purpose = st.text_area(t['purpose'], key='access_purpose')
        access_data = st.multiselect(
            t['data_requested'],
            options=['Raw health records', 'Aggregated metrics', 'Model predictions', 'Regional summaries', 'Disease trends'],
            default=['Raw health records']
        )
        if st.button(t['submit_request'], key='submit_access_request'):
            if not access_name.strip() or not access_purpose.strip():
                st.error(t['request_missing'])
            else:
                access_row = {
                    'request_id': uuid.uuid4().hex,
                    'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'name': access_name.strip(),
                    'organization': access_org.strip(),
                    'purpose': access_purpose.strip(),
                    'requested_data': ';'.join(access_data)
                }
                _append_csv_row(_data_access_requests_path(), access_row, list(access_row.keys()))
                st.success(t['request_done'])

    if st.session_state.role == 'admin':
        with st.sidebar.expander(tr('admin_mgmt_header', 'Admin user & system management'), expanded=False):
            st.markdown(f"#### {tr('admin_user_mgmt', 'User account management')}")
            admin_new_user = st.text_input(t['username'], key='admin_new_username')
            admin_new_role = st.selectbox(tr('admin_role_label', 'Role'), ['admin', 'reporter', 'public'], format_func=lambda x: t.get(f'role_{x}', x), index=1, key='admin_new_role')
            admin_new_password = st.text_input(tr('admin_temp_pass', 'Temporary password'), type='password', key='admin_new_password')
            if st.button(tr('admin_create_btn', 'Create user account'), key='admin_create_user'):
                if not admin_new_user.strip() or not admin_new_password:
                    st.error(tr('admin_provide_creds', 'Provide username and password to create a new user.'))
                else:
                    users = _load_users()
                    if any(u['username'].strip().lower() == admin_new_user.strip().lower() for u in users):
                        st.error(tr('admin_user_exists', 'User already exists.'))
                    else:
                        users.append({
                            'username': admin_new_user.strip(),
                            'password_hash': _hash_password(admin_new_password),
                            'role': admin_new_role,
                            'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'last_login': '',
                            'active': 'True'
                        })
                        _save_users(users)
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'create_user',
                            'details': f'Created {admin_new_user.strip()} as {admin_new_role}'
                        })
                        st.success(tr('admin_user_created', 'User account created.'))

            st.markdown('---')
            admin_usernames = [u['username'] for u in _load_users()]
            if admin_usernames:
                selected_admin_user = st.selectbox(tr('admin_select_user', 'Select user'), admin_usernames, key='admin_select_user')
                selected_user = _find_user(selected_admin_user)
                if selected_user:
                    edited_role = st.selectbox(tr('admin_change_role', 'Change role'), ['admin', 'reporter', 'public'], format_func=lambda x: t.get(f'role_{x}', x), index=['admin', 'reporter', 'public'].index(selected_user.get('role', 'reporter')), key='admin_edit_role')
                    active_toggle = st.checkbox(tr('admin_active_account', 'Active account'), value=selected_user.get('active', 'True') == 'True', key='admin_user_active')
                    new_password = st.text_input(tr('admin_reset_pass', 'Reset password'), type='password', key='admin_reset_password')
                    if st.button(tr('admin_save_btn', 'Save user changes'), key='admin_save_user'):
                        users = _load_users()
                        for u in users:
                            if u['username'].strip().lower() == selected_admin_user.strip().lower():
                                u['role'] = edited_role
                                u['active'] = 'True' if active_toggle else 'False'
                                if new_password:
                                    u['password_hash'] = _hash_password(new_password)
                        _save_users(users)
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'update_user',
                            'details': f'Updated {selected_admin_user}'
                        })
                        st.success(tr('admin_user_updated', 'User updated.'))
                    if st.button(tr('admin_delete_btn', 'Delete user account'), key='admin_delete_user'):
                        if selected_admin_user == st.session_state.user:
                            st.error(tr('admin_no_delete_self', 'Cannot delete currently logged in user.'))
                        else:
                            users = [u for u in _load_users() if u['username'].strip().lower() != selected_admin_user.strip().lower()]
                            _save_users(users)
                            _append_activity_log({
                                'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                'user': st.session_state.user,
                                'action': 'delete_user',
                                'details': f'Deleted {selected_admin_user}'
                            })
                            st.success(tr('admin_user_deleted', 'User deleted.'))
            else:
                st.info(tr('admin_no_users', 'No administrative users found yet.'))

            st.markdown('---')
            st.markdown(f"#### {tr('admin_session_mgmt', 'Session management')}")
            sessions = _load_sessions()
            active_sessions = [s for s in sessions if s.get('active', 'True') == 'True']
            if active_sessions:
                session_choices = [f"{s['session_id']} | {s['user']} | {s['role']}" for s in active_sessions]
                selected_session = st.selectbox(tr('admin_active_session', 'Active session'), session_choices, key='admin_select_session')
                if st.button(tr('admin_terminate_btn', 'Terminate selected session'), key='admin_terminate_session'):
                    session_id = selected_session.split('|', 1)[0].strip()
                    _terminate_session(session_id)
                    _append_activity_log({
                        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'user': st.session_state.user,
                        'action': 'terminate_session',
                        'details': f'Terminated {session_id}'
                    })
                    st.success(tr('admin_session_terminated', 'Session terminated.'))
            else:
                st.info(tr('admin_no_active_sessions', 'No active sessions to manage.'))

            st.markdown('---')
            st.markdown(f"#### {tr('admin_activity_logs', 'User activity logs')}")
            log_df = _read_csv_if_exists(_activity_log_path())
            if not log_df.empty:
                log_df = log_df.sort_values('timestamp', ascending=False).head(100)
                st.dataframe(log_df, use_container_width=True)
            else:
                st.info(tr('admin_no_logs', 'No activity logs available yet.'))

            st.markdown('---')
            st.markdown(f"#### {tr('admin_sys_config', 'System configuration')}")
            config_values = _load_settings()
            alert_threshold = st.number_input(tr('admin_alert_thresh', 'Alert threshold for mortality rate'), min_value=0.0, max_value=1.0, value=float(config_values.get('alert_threshold', 0.05)), step=0.01, key='config_alert_threshold')
            retention_days = st.number_input(tr('admin_retention', 'Data retention days'), min_value=30, max_value=3650, value=int(config_values.get('data_retention_days', 365)), step=30, key='config_retention')
            backup_schedule = st.selectbox(tr('admin_backup_sched', 'Backup schedule'), ['Daily', 'Weekly', 'Monthly'], index=['Daily', 'Weekly', 'Monthly'].index(config_values.get('backup_schedule', 'Weekly')), key='config_backup_schedule')
            maintenance_window = st.text_input(tr('admin_maint_window', 'Maintenance window'), value=config_values.get('maintenance_window', 'Sunday 02:00-03:00'), key='config_maintenance_window')
            max_session_duration = st.number_input(tr('admin_max_session', 'Max session duration (minutes)'), min_value=60, max_value=1440, value=int(config_values.get('max_session_duration_minutes', 240)), step=30, key='config_session_duration')
            if st.button(tr('admin_save_settings_btn', 'Save system settings'), key='save_system_settings'):
                new_settings = {
                    'alert_threshold': float(alert_threshold),
                    'data_retention_days': int(retention_days),
                    'backup_schedule': backup_schedule,
                    'maintenance_window': maintenance_window,
                    'max_session_duration_minutes': int(max_session_duration)
                }
                _save_settings(new_settings)
                _append_activity_log({
                    'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'user': st.session_state.user,
                    'action': 'update_settings',
                    'details': f'Updated system settings'
                })
                st.success(tr('admin_settings_saved', 'System settings saved.'))

            with st.expander(tr('admin_health_dash', 'System health dashboard'), expanded=True):
                health_metrics = _compute_system_health_metrics(df)
                c1, c2, c3, c4 = st.columns(4)
                c1.metric(tr('admin_api_resp', 'API response time'), f"{health_metrics['api_response_ms']:.0f} ms")
                c2.metric(tr('admin_db_perf', 'Database performance'), f"{health_metrics['db_query_ms']:.0f} ms")
                c3.metric(tr('admin_model_lat', 'Model inference latency'), f"{health_metrics['inference_latency_ms']:.0f} ms")
                c4.metric(tr('admin_err_rate', 'Recent error rate'), f"{health_metrics['error_rate_pct']:.1f}%")

                if health_metrics['critical_issues']:
                    st.error(tr('admin_crit_issues', 'Critical issues detected:'))
                    for issue in health_metrics['critical_issues']:
                        st.write(f'- {issue}')
                else:
                    st.success(tr('admin_health_ok', 'System health metrics are within expected thresholds.'))

                st.markdown(f"**{tr('admin_remed_actions', 'Automated remediation actions')}**")
                if st.button(tr('admin_refresh_cache_btn', 'Refresh dashboard cache and metrics'), key='health_refresh_cache'):
                    load_data.clear()
                    load_ml_model.clear()
                    _record_audit_entry(st.session_state.user, 'refresh_cache', 'Refreshed dashboard cached data and model resources')
                    st.success(tr('admin_cache_refreshed', 'Dashboard cache refreshed. Metrics will update automatically.'))

                if st.button('Optimize database storage', key='health_optimize_db'):
                    optimized = _optimize_database_storage()
                    _record_audit_entry(st.session_state.user, 'optimize_db', f'Optimized database files: {optimized}')
                    st.success(f'Database optimization completed: {optimized}')

                if st.button('Reload inference model', key='health_reload_model'):
                    load_ml_model.clear()
                    load_ml_model()
                    _record_audit_entry(st.session_state.user, 'reload_model', 'Reloaded ML model for inference latency check')
                    st.success('Model reloaded and inference cache reset.')

                if st.button('Escalate critical issue', key='health_escalate_issue'):
                    _record_audit_entry(st.session_state.user, 'escalate_issue', 'Escalated system health issue for operational review')
                    st.warning('Critical issue escalated. Audit log entry created.')

            with st.expander('Model lifecycle management', expanded=False):
                registry = _load_model_registry()
                current_version = registry.get('current_version', 'v1')
                current_path = _current_model_path()
                st.markdown(f'**Current production model:** {current_version} (`{current_path.name}`)')

                drift_info = _detect_model_drift(df)
                if drift_info['drift']:
                    st.warning(f"Drift detected: {drift_info['details']}")
                else:
                    st.info(f"Drift status: {drift_info['details']}")

                st.markdown('---')
                st.markdown('#### Upload and stage new model version')
                candidate_version = st.text_input('Candidate model version', value=f'v{len(registry.get("candidates", [])) + 2}', key='model_candidate_version')
                candidate_notes = st.text_area('Version notes / description', key='model_candidate_notes')
                uploaded_model = st.file_uploader('Upload candidate model (.joblib)', type=['joblib'], key='model_candidate_file')
                if st.button('Register candidate model', key='model_register_candidate'):
                    if uploaded_model is None or not candidate_version.strip():
                        st.error('Provide a version name and upload a model artifact.')
                    else:
                        candidate_path = _register_model_candidate(uploaded_model, candidate_version.strip(), candidate_notes.strip())
                        if candidate_path:
                            _record_audit_entry(st.session_state.user, 'register_model_candidate', f'Registered model {candidate_version.strip()}')
                            st.success(f'Candidate model {candidate_version.strip()} registered at {candidate_path}.')
                        else:
                            st.error('Failed to register candidate model.')

                candidate_versions = [c.get('version') for c in registry.get('candidates', [])]
                selected_candidate = None
                if candidate_versions:
                    selected_candidate = st.selectbox('Select candidate version', candidate_versions, key='model_select_candidate')
                    if st.button('Stage selected candidate', key='model_stage_candidate'):
                        if _stage_model_candidate(selected_candidate):
                            _record_audit_entry(st.session_state.user, 'stage_model_candidate', f'Staged model {selected_candidate}')
                            st.success(f'Model {selected_candidate} staged for validation.')
                        else:
                            st.error('Unable to stage selected candidate.')

                if selected_candidate:
                    if st.button('Run validation tests', key='model_validate_candidate'):
                        validation_result = _run_model_validation_tests(selected_candidate, df)
                        _record_audit_entry(st.session_state.user, 'validate_model_candidate', f"Validated model {selected_candidate}")
                        if validation_result.get('predict_ok'):
                            st.success('Validation passed.')
                        else:
                            st.error('Validation failed.')
                        st.json(validation_result)

                    if st.button('Start A/B test with 10% traffic', key='model_ab_test'):
                        ab_result = _simulate_ab_test(selected_candidate, 10, df)
                        if ab_result.get('error'):
                            st.error(ab_result['error'])
                        else:
                            _record_audit_entry(st.session_state.user, 'ab_test_model_candidate', f"A/B tested {selected_candidate} with 10% traffic")
                            st.success('A/B test scheduled.')
                            st.json(ab_result)

                    if st.button('Monitor performance for 24 hours', key='model_monitor_performance'):
                        monitor_entry = _monitor_model_performance(selected_candidate, 24)
                        _record_audit_entry(st.session_state.user, 'monitor_model_candidate', f"Monitoring {selected_candidate} for 24hrs")
                        st.success('Monitoring scheduled for 24 hours.')
                        st.json(monitor_entry)

                    if st.button('Promote candidate to production', key='model_promote_candidate'):
                        candidate = next((c for c in registry.get('candidates', []) if c.get('version') == selected_candidate), None)
                        if candidate and Path(candidate.get('path', '')).exists():
                            registry['current_version'] = selected_candidate
                            registry['current_model_path'] = candidate.get('path')
                            _save_model_registry(registry)
                            load_ml_model.clear()
                            _record_audit_entry(st.session_state.user, 'promote_model_candidate', f'Promoted model {selected_candidate} to production')
                            st.success(f'Model {selected_candidate} is now production.')
                        else:
                            st.error('Cannot promote candidate; artifact missing.')

                    if st.button('Update model documentation', key='model_update_documentation'):
                        summary = f"Version {selected_candidate} promoted to staging/production. Notes: {candidate_notes or 'None'}. Drift: {drift_info['details']}."
                        _append_model_documentation_entry(selected_candidate, summary)
                        _record_audit_entry(st.session_state.user, 'update_model_documentation', f'Updated docs for model {selected_candidate}')
                        st.success('Model documentation updated.')

            st.markdown('---')
            st.markdown('#### Incident response & alerting')
            with st.expander('🚨 Receive system alert', expanded=False):
                alert_type = st.selectbox('Alert type', ['data_loss', 'system_outage', 'model_failure', 'validation_error', 'performance_degradation', 'data_quality', 'warning'], key='incident_alert_type')
                alert_title = st.text_input('Alert title', key='incident_alert_title')
                alert_description = st.text_area('Alert description', key='incident_alert_description')
                affected_systems = st.multiselect('Affected systems', ['Data ingestion', 'Validation', 'ML Model', 'Dashboard', 'Database', 'API'], key='incident_affected_systems')
                impact_scope = st.selectbox('Impact scope', ['single_region', 'multi_region', 'all_regions', 'critical_service', 'nationwide'], key='incident_impact_scope')
                
                if st.button('Create incident', key='create_incident_btn'):
                    if not alert_title.strip() or not affected_systems:
                        st.error('Provide alert title and at least one affected system.')
                    else:
                        incident_id = _create_incident(alert_type, alert_title.strip(), alert_description.strip(), affected_systems, impact_scope, st.session_state.user)
                        st.success(f'Incident created: {incident_id}')
                        st.session_state.last_incident_id = incident_id

            with st.expander('📊 Assess severity & assign response team', expanded=False):
                incidents_df = _load_incidents()
                if incidents_df.empty:
                    st.info('No incidents to assess.')
                else:
                    open_incidents = incidents_df[incidents_df['status'] == 'open'].sort_values('created_at', ascending=False)
                    if open_incidents.empty:
                        st.info('No open incidents available.')
                    else:
                        incident_choices = [f"{row['incident_id'][:8]} | {row['severity']} | {row['title']}" for _, row in open_incidents.iterrows()]
                        selected_incident_label = st.selectbox('Select incident', incident_choices, key='incident_select_assessment')
                        selected_incident_id = selected_incident_label.split('|')[0].strip()
                        selected_incident = next((row for _, row in open_incidents.iterrows() if row['incident_id'].startswith(selected_incident_id)), None)
                        
                        if selected_incident is not None:
                            st.write(f"**Severity:** {selected_incident['severity']}")
                            severity_info = _incident_severity_levels()[selected_incident['severity']]
                            st.write(f"{severity_info['color']} {severity_info['label']} (SLA: {severity_info['sla_minutes']} minutes)")
                            st.write(f"**Title:** {selected_incident['title']}")
                            st.write(f"**Description:** {selected_incident['description']}")
                            st.write(f"**Affected systems:** {selected_incident['affected_systems']}")
                            st.write(f"**Impact scope:** {selected_incident['impact_scope']}")
                            
                            response_team = _load_response_team()
                            assigned_role = st.selectbox('Assign to role', [r['name'] for r in response_team], key='incident_assign_role')
                            assigned_member = st.text_input('Assigned member name', key='incident_assign_member')
                            
                            if st.button('Assign to response team', key='incident_assign_btn'):
                                for team_member in response_team:
                                    if team_member['name'] == assigned_role:
                                        team_member['member'] = assigned_member.strip()
                                        break
                                _save_response_team(response_team)
                                incidents_df.loc[incidents_df['incident_id'] == selected_incident['incident_id'], 'assigned_to'] = assigned_member.strip()
                                _save_df_csv(_incidents_path(), incidents_df)
                                _append_activity_log({
                                    'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                    'user': st.session_state.user,
                                    'action': 'assign_incident_response_team',
                                    'details': f'Assigned {assigned_member.strip()} ({assigned_role}) to incident {selected_incident_id}'
                                })
                                st.success(f'Incident assigned to {assigned_member.strip()}')

            with st.expander('📋 Response team management', expanded=False):
                response_team = _load_response_team()
                st.write('**Current response team:**')
                team_df = pd.DataFrame(response_team)
                st.dataframe(team_df, use_container_width=True)
                
                st.markdown('**Update team member**')
                team_role = st.selectbox('Role', [r['name'] for r in response_team], key='team_role_update')
                team_member_name = st.text_input('Member name', key='team_member_update')
                team_email = st.text_input('Escalation email', key='team_email_update')
                team_oncall = st.checkbox('On-call now', key='team_oncall_update')
                
                if st.button('Update team member', key='update_team_member_btn'):
                    for member in response_team:
                        if member['name'] == team_role:
                            member['member'] = team_member_name.strip()
                            member['escalation_email'] = team_email.strip()
                            member['on_call'] = team_oncall
                    _save_response_team(response_team)
                    _append_activity_log({
                        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'user': st.session_state.user,
                        'action': 'update_response_team',
                        'details': f'Updated {team_role}: {team_member_name.strip()}'
                    })
                    st.success(f'Team member {team_role} updated.')

            with st.expander('🔧 Execute runbook procedures', expanded=False):
                runbooks = _load_runbooks()
                incidents_df = _load_incidents()
                if incidents_df.empty:
                    st.info('No incidents available for runbook execution.')
                else:
                    open_incidents = incidents_df[incidents_df['status'] == 'open'].sort_values('created_at', ascending=False)
                    if open_incidents.empty:
                        st.info('No open incidents available.')
                    else:
                        incident_choices = [f"{row['incident_id'][:8]} | {row['severity']} | {row['title']}" for _, row in open_incidents.iterrows()]
                        selected_incident_label = st.selectbox('Select incident for runbook', incident_choices, key='incident_select_runbook')
                        selected_incident_id = selected_incident_label.split('|')[0].strip()
                        selected_incident = next((row for _, row in open_incidents.iterrows() if row['incident_id'].startswith(selected_incident_id)), None)
                        
                        if selected_incident is not None:
                            severity = selected_incident['severity']
                            runbook_key = {
                                'P0': 'P0_data_loss',
                                'P1': 'P1_model_failure',
                                'P2': 'P2_validation_error',
                                'P3': 'P3_performance'
                            }.get(severity, 'P3_performance')
                            
                            if runbook_key in runbooks:
                                runbook = runbooks[runbook_key]
                                st.write(f"**Runbook:** {runbook['title']}")
                                st.write('**Procedures:**')
                                for idx, step in enumerate(runbook['steps']):
                                    st.write(f"{idx + 1}. {step}")
                                
                                step_idx = st.number_input('Execute step #', min_value=1, max_value=len(runbook['steps']), step=1, key='runbook_step_idx')
                                step_log = st.text_area(f'Log for step {step_idx}', key='runbook_step_log')
                                
                                if st.button('Log step execution', key='log_runbook_step'):
                                    execution = _execute_runbook_step(selected_incident['incident_id'], runbook_key, step_idx - 1, step_log.strip())
                                    _append_activity_log({
                                        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                        'user': st.session_state.user,
                                        'action': 'execute_runbook_step',
                                        'details': f'Executed step {step_idx} of {runbook_key} for incident {selected_incident_id}'
                                    })
                                    st.success(f'Step {step_idx} logged: {execution["execution_id"][:8]}')
                            else:
                                st.warning(f'No runbook defined for severity {severity}')

            with st.expander('📢 Communicate with stakeholders', expanded=False):
                incidents_df = _load_incidents()
                if incidents_df.empty:
                    st.info('No incidents to notify stakeholders about.')
                else:
                    open_incidents = incidents_df[incidents_df['status'] == 'open'].sort_values('created_at', ascending=False)
                    if open_incidents.empty:
                        st.info('No open incidents.')
                    else:
                        incident_choices = [f"{row['incident_id'][:8]} | {row['severity']} | {row['title']}" for _, row in open_incidents.iterrows()]
                        selected_incident_label = st.selectbox('Select incident to notify', incident_choices, key='incident_select_notify')
                        selected_incident_id = selected_incident_label.split('|')[0].strip()
                        selected_incident = next((row for _, row in open_incidents.iterrows() if row['incident_id'].startswith(selected_incident_id)), None)
                        
                        if selected_incident is not None:
                            recipient = st.text_input('Recipient email/contact', key='notification_recipient')
                            message = st.text_area('Message to stakeholders', key='notification_message')
                            
                            if st.button('Send notification', key='send_notification_btn'):
                                notification_id = _send_stakeholder_notification(
                                    selected_incident['incident_id'],
                                    recipient.strip(),
                                    selected_incident['severity'],
                                    selected_incident['title'],
                                    message.strip()
                                )
                                _append_activity_log({
                                    'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                    'user': st.session_state.user,
                                    'action': 'send_stakeholder_notification',
                                    'details': f'Notified {recipient.strip()} about incident {selected_incident_id}'
                                })
                                st.success(f'Notification sent: {notification_id[:8]}')

            with st.expander('📝 Document incidents', expanded=False):
                incidents_df = _load_incidents()
                if incidents_df.empty:
                    st.info('No incidents to document.')
                else:
                    st.write(f'**Total incidents:** {len(incidents_df)}')
                    status_counts = incidents_df['status'].value_counts()
                    st.write('**By status:**')
                    for status, count in status_counts.items():
                        st.write(f"- {status}: {count}")
                    
                    severity_counts = incidents_df['severity'].value_counts()
                    st.write('**By severity:**')
                    for severity, count in severity_counts.items():
                        st.write(f"- {severity}: {count}")
                    
                    st.write('**Recent incidents:**')
                    recent = incidents_df.sort_values('created_at', ascending=False).head(10)
                    st.dataframe(recent[['incident_id', 'created_at', 'severity', 'title', 'status']].head(10), use_container_width=True)
                    
                    st.write('**Download incident log:**')
                    csv = incidents_df.to_csv(index=False).encode('utf-8')
                    st.download_button('Download incidents.csv', csv, file_name='incidents.csv', mime='text/csv')

            with st.expander('🔍 Post-mortem analysis', expanded=False):
                incidents_df = _load_incidents()
                closed_incidents = pd.DataFrame()
                if not incidents_df.empty and 'status' in incidents_df.columns:
                    closed_incidents = incidents_df[incidents_df['status'] == 'closed']
                
                if closed_incidents.empty:
                    st.info('No closed incidents available for post-mortem.')
                else:
                    incident_choices = [f"{row['incident_id'][:8]} | {row['severity']} | {row['title']}" for _, row in closed_incidents.iterrows()]
                    selected_incident_label = st.selectbox('Select closed incident for post-mortem', incident_choices, key='incident_select_postmortem')
                    selected_incident_id = selected_incident_label.split('|')[0].strip()
                    selected_incident = next((row for _, row in closed_incidents.iterrows() if row['incident_id'].startswith(selected_incident_id)), None)
                    
                    if selected_incident is not None:
                        st.write(f"**Incident:** {selected_incident['title']}")
                        st.write(f"**Severity:** {selected_incident['severity']}")
                        st.write(f"**Duration:** From {selected_incident['created_at']} to {selected_incident['last_updated']}")
                        
                        root_cause = st.text_area('Root cause analysis', key='postmortem_root_cause')
                        impact_summary = st.text_area('Impact summary', key='postmortem_impact_summary')
                        corrective_actions = st.text_area('Corrective actions', key='postmortem_corrective_actions')
                        lessons_learned = st.text_area('Lessons learned', key='postmortem_lessons_learned')
                        
                        if st.button('Submit post-mortem', key='submit_postmortem_btn'):
                            postmortem_id = _create_postmortem(
                                selected_incident['incident_id'],
                                root_cause.strip(),
                                impact_summary.strip(),
                                corrective_actions.strip(),
                                lessons_learned.strip()
                            )
                            _append_activity_log({
                                'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                'user': st.session_state.user,
                                'action': 'create_postmortem',
                                'details': f'Created post-mortem {postmortem_id[:8]} for incident {selected_incident_id}'
                            })
                            st.success(f'Post-mortem submitted: {postmortem_id[:8]}')

            st.markdown('---')
            st.markdown('#### Data management & integration')
            with st.expander('Bulk data import and validation', expanded=False):
                bulk_file = st.file_uploader('Upload CSV dataset for bulk import', type=['csv'], key='admin_bulk_import_file')
                validate_import = st.checkbox('Validate imported rows against configured rules', value=True, key='admin_validate_import')
                if bulk_file is not None:
                    try:
                        preview_df = pd.read_csv(bulk_file, nrows=5)
                        st.write('Preview imported dataset')
                        st.dataframe(preview_df, use_container_width=True)
                    except Exception as e:
                        st.error(f'Unable to preview uploaded file: {e}')
                if st.button('Import uploaded CSV', key='admin_import_data'):
                    if bulk_file is None:
                        st.error('Select a CSV file first.')
                    elif df is None:
                        st.error('Unable to load current dataset for import.')
                    else:
                        try:
                            bulk_df = pd.read_csv(bulk_file)
                            required_columns = [c for c in df.columns]
                            for c in required_columns:
                                if c not in bulk_df.columns:
                                    bulk_df[c] = np.nan
                            bulk_df = bulk_df[required_columns]
                            if validate_import:
                                rules = _load_validation_rules()
                                valid_df, invalid_df, invalid_rows = _validate_data_records(bulk_df, rules)
                            else:
                                valid_df, invalid_df, invalid_rows = bulk_df.copy(), pd.DataFrame(), []

                            manual_df = _load_manual_entries(required_columns)
                            appended_df = pd.concat([manual_df, valid_df], ignore_index=True)
                            _save_manual_entries(appended_df)
                            load_data.clear()
                            _append_activity_log({
                                'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                'user': st.session_state.user,
                                'action': 'bulk_import',
                                'details': f'Imported {len(valid_df)} rows with {len(invalid_df)} invalid rows'
                            })
                            st.success(f'Bulk import completed: {len(valid_df)} records imported.')
                            if not invalid_df.empty:
                                st.warning(f'{len(invalid_df)} records failed validation and were not imported.')
                        except Exception as e:
                            st.error(f'Bulk import failed: {e}')

            with st.expander('Data validation rules', expanded=False):
                validation_rules = _load_validation_rules()
                validation_json = st.text_area('Validation rules (JSON)', value=json.dumps(validation_rules, indent=2), height=300, key='admin_validation_rules_json')
                st.write('Required fields:', validation_rules.get('required_fields', []))
                st.write('Allowed categories:', validation_rules.get('allowed_values', {}))
                if st.button('Save validation rules', key='admin_save_validation_rules'):
                    try:
                        parsed_rules = json.loads(validation_json)
                        _save_validation_rules(parsed_rules)
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'save_validation_rules',
                            'details': 'Updated data validation rules'
                        })
                        st.success('Validation rules saved.')
                    except json.JSONDecodeError as e:
                        st.error(f'Invalid JSON: {e}')

            with st.expander('Duplicate detection and merge', expanded=False):
                duplicate_keys = st.multiselect('Duplicate key fields', ['date', 'region', 'disease', 'age_group', 'gender'], default=['date', 'region', 'disease', 'age_group', 'gender'], key='admin_duplicate_keys')
                duplicate_df = _find_duplicate_groups(df, duplicate_keys) if df is not None else pd.DataFrame()
                if duplicate_df.empty:
                    st.info('No duplicate records found using the selected key fields.')
                else:
                    st.write(f'Found {duplicate_df.shape[0]} records in duplicate groups.')
                    st.dataframe(duplicate_df.head(20), use_container_width=True)
                    merged_df = _merge_duplicate_records(duplicate_df, duplicate_keys)
                    merged_csv = merged_df.to_csv(index=False).encode('utf-8')
                    st.download_button('Download merged duplicate dataset', merged_csv, file_name='merged_duplicate_data.csv', mime='text/csv')

            with st.expander('Anonymized exports', expanded=False):
                remove_gender = st.checkbox('Remove gender values', value=True, key='admin_anon_remove_gender')
                generalize_age = st.checkbox('Aggregate age groups', value=True, key='admin_anon_generalize_age')
                mask_region = st.checkbox('Mask region names', value=True, key='admin_anon_mask_region')
                generalize_date = st.checkbox('Generalize dates to month', value=True, key='admin_anon_generalize_date')
                if df is not None and not df.empty:
                    anonymized_df = _anonymize_data(
                        df,
                        remove_fields=['gender'] if remove_gender else [],
                        generalize_age=generalize_age,
                        mask_region=mask_region,
                        generalize_date=generalize_date
                    )
                    st.write('Preview anonymized dataset')
                    st.dataframe(anonymized_df.head(10), use_container_width=True)
                    csv = anonymized_df.to_csv(index=False).encode('utf-8')
                    st.download_button('Download anonymized dataset', csv, file_name='anonymized_health_data.csv', mime='text/csv')
                else:
                    st.info('Current dataset is unavailable for anonymized export.')

            with st.expander('Data quality scoring & cleaning workflow', expanded=False):
                if df is None or df.empty:
                    st.info('No dataset available for quality evaluation.')
                else:
                    quality_rules = _load_validation_rules()
                    quality_stats = _compute_data_quality_score(df, quality_rules)
                    st.metric('Quality score', f"{quality_stats['quality_score']:.1f}/100")
                    st.write(f"Missing data rate: {quality_stats['missing_pct']:.1f}%")
                    st.write(f"Validation failure rate: {quality_stats['invalid_pct']:.1f}%")
                    st.write(f"Duplicate rate: {quality_stats['duplicate_pct']:.1f}%")
                    st.markdown('**Data quality details**')

                    missing_by_column = df.isna().sum().sort_values(ascending=False)
                    st.write('Missing values by column:')
                    st.dataframe(
                        missing_by_column.reset_index().rename(columns={'index': 'column', 0: 'missing_count'}),
                        use_container_width=True
                    )

                    _, invalid_df, invalid_rows = _validate_data_records(df, quality_rules)
                    if invalid_df.empty:
                        st.success('No validation errors detected in current dataset.')
                    else:
                        st.warning(f"{len(invalid_df):,} invalid rows detected. Review sample below.")
                        st.dataframe(invalid_df.head(20), use_container_width=True)
                        if st.button('Flag invalid rows for manual review', key='admin_flag_quality_review'):
                            review_path = _flag_data_quality_issues_for_review(invalid_df)
                            if review_path:
                                _append_activity_log({
                                    'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                    'user': st.session_state.user,
                                    'action': 'flag_quality_issues',
                                    'details': f'Flagged {len(invalid_df)} invalid rows for manual review'
                                })
                                st.success(f'Invalid rows saved for review at {review_path}.')
                            else:
                                st.error('No invalid rows to flag.')

                    duplicate_keys = quality_rules.get('duplicate_keys', ['date', 'region', 'disease', 'age_group', 'gender'])
                    duplicate_df = _find_duplicate_groups(df, duplicate_keys)
                    if duplicate_df.empty:
                        st.info('No duplicate records detected using current key rules.')
                    else:
                        st.warning(f"{len(duplicate_df):,} rows belong to duplicate groups.")
                        st.dataframe(duplicate_df.head(20), use_container_width=True)
                        st.download_button(
                            'Download duplicate rows',
                            duplicate_df.to_csv(index=False).encode('utf-8'),
                            file_name='duplicate_records.csv',
                            mime='text/csv'
                        )

                    if st.button('Run automatic data clean', key='admin_auto_clean'):
                        cleaned_df = _clean_data_for_quality(df, quality_rules)
                        st.session_state['last_cleaned_quality_data'] = cleaned_df.to_csv(index=False).encode('utf-8')
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'auto_clean_data',
                            'details': 'Ran automatic data cleaning workflow'
                        })
                        st.success('Automatic cleaning completed. Download the cleaned dataset below.')

                    if st.session_state.get('last_cleaned_quality_data'):
                        st.download_button(
                            'Download cleaned dataset',
                            st.session_state['last_cleaned_quality_data'],
                            file_name='cleaned_health_data.csv',
                            mime='text/csv'
                        )
                        if st.button('Save cleaned dataset to primary store', key='admin_save_cleaned_quality_data'):
                            cleaned_csv = st.session_state['last_cleaned_quality_data']
                            clean_df = pd.read_csv(io.BytesIO(cleaned_csv))
                            _save_df_csv(_project_root() / 'cleaned_health_data.csv', clean_df)
                            _append_activity_log({
                                'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                                'user': st.session_state.user,
                                'action': 'save_cleaned_dataset',
                                'details': 'Saved cleaned dataset to cleaned_health_data.csv'
                            })
                            st.success('Cleaned dataset saved to cleaned_health_data.csv.')

            with st.expander('External source integration', expanded=False):
                integrations = _load_integration_sources()
                source_name = st.text_input('Source name', key='admin_integration_name')
                source_url = st.text_input('Source endpoint URL', key='admin_integration_url')
                auth_mode = st.selectbox('Authentication method', ['None', 'API Key', 'OAuth2'], key='admin_integration_auth')
                enabled = st.checkbox('Enabled', value=True, key='admin_integration_enabled')
                if st.button('Add integration source', key='admin_add_integration'):
                    if not source_name.strip() or not source_url.strip():
                        st.error('Provide a name and endpoint URL for the integration source.')
                    else:
                        integrations.append({
                            'name': source_name.strip(),
                            'endpoint': source_url.strip(),
                            'auth': auth_mode,
                            'enabled': enabled,
                            'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z'
                        })
                        _save_integration_sources(integrations)
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'add_integration_source',
                            'details': f'Added integration {source_name.strip()}'
                        })
                        st.success('Integration source saved.')
                if integrations:
                    st.write('Configured integration sources:')
                    st.dataframe(pd.DataFrame(integrations), use_container_width=True)
                    remove_idx = st.number_input('Index of source to remove', min_value=0, max_value=len(integrations)-1, step=1, key='admin_remove_integration_idx')
                    if st.button('Remove integration source', key='admin_remove_integration'):
                        removed = integrations.pop(int(remove_idx))
                        _save_integration_sources(integrations)
                        _append_activity_log({
                            'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                            'user': st.session_state.user,
                            'action': 'remove_integration_source',
                            'details': f'Removed integration {removed.get("name", "unknown")}'
                        })
                        st.success('Integration source removed.')
                else:
                    st.info('No external sources configured.')

            with st.expander('Pipeline configuration', expanded=False):
                pipeline_config = _load_pipeline_config()
                for idx, stage in enumerate(pipeline_config):
                    pipeline_config[idx]['enabled'] = st.checkbox(stage.get('name', f'Stage {idx}'), value=stage.get('enabled', True), key=f'pipeline_stage_{idx}')
                if st.button('Save pipeline configuration', key='admin_save_pipeline'):
                    _save_pipeline_config(pipeline_config)
                    _append_activity_log({
                        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'user': st.session_state.user,
                        'action': 'save_pipeline_config',
                        'details': 'Updated pipeline configuration'
                    })
                    st.success('Pipeline configuration saved.')

            with st.expander('Synchronization logs', expanded=False):
                sync_df = _read_csv_if_exists(_sync_log_path())
                if sync_df.empty:
                    st.info('No sync events logged yet.')
                else:
                    st.dataframe(sync_df.sort_values('timestamp', ascending=False).head(20), use_container_width=True)
                if st.button('Record test sync event', key='admin_record_sync'):
                    sync_entry = {
                        'timestamp': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                        'source_name': source_name or 'manual-test',
                        'status': 'Success',
                        'records_ingested': 0,
                        'notes': 'Admin recorded sync event'
                    }
                    _append_sync_log(sync_entry)
                    st.success('Sync event logged.')

                st.markdown('---')
                if st.button('Run backup now', key='run_backup_now'):
                    backup_path = _backup_data()
                    st.success(f'Backup completed at {backup_path}')


    # Region filter
    regions = [t['all']] + sorted(df['region'].unique().tolist())
    selected_region = st.sidebar.selectbox(t['select_region'], regions)

    # Disease filter
    diseases = [t['all']] + sorted(df['disease'].unique().tolist())
    selected_disease = st.sidebar.selectbox(t['select_disease'], diseases)

    # Age group filter
    age_groups = [t['all']] + sorted(df['age_group'].unique().tolist())
    selected_age = st.sidebar.selectbox(t['select_age'], age_groups)

    if st.session_state.role in ['admin', 'reporter']:
        with st.sidebar.expander("Submit new disease case report", expanded=False):
            entry_regions = sorted(df['region'].unique().tolist())
            default_region = selected_region if selected_region in entry_regions else (entry_regions[0] if entry_regions else '')
            entry_region = st.selectbox(tr('entry_region', 'Region'), entry_regions, index=entry_regions.index(default_region) if default_region in entry_regions else 0, key="new_report_region")
            entry_diseases = sorted(df['disease'].unique().tolist())
            default_disease = selected_disease if selected_disease in entry_diseases else (entry_diseases[0] if entry_diseases else '')
            entry_disease = st.selectbox(tr('entry_disease', 'Disease'), entry_diseases, index=entry_diseases.index(default_disease) if default_disease in entry_diseases else 0, key="new_report_disease")
            entry_age_groups = sorted(df['age_group'].unique().tolist())
            entry_age = st.selectbox(tr('entry_age', 'Age group'), entry_age_groups, index=entry_age_groups.index(selected_age) if selected_age in entry_age_groups else 0, key="new_report_age")
            entry_genders = sorted(df['gender'].dropna().unique().tolist())
            entry_gender = st.selectbox(tr('entry_gender', 'Gender'), entry_genders, index=0, key="new_report_gender")
            entry_date = st.date_input(tr('entry_date', 'Date'), value=df['date'].max().date(), key="new_report_date")
            entry_cases = st.number_input(tr('entry_cases', 'Cases'), min_value=0, value=0, step=1, key="new_report_cases")
            entry_deaths = st.number_input(tr('entry_deaths', 'Deaths'), min_value=0, value=0, step=1, key="new_report_deaths")
            entry_notes = st.text_area("Notes (optional)", key="new_report_notes")

            if st.button("Submit report", key="submit_report_btn"):
                report_id = uuid.uuid4().hex
                row = _prepare_case_row(df, {
                    'date': entry_date,
                    'region': entry_region,
                    'disease': entry_disease,
                    'age_group': entry_age,
                    'gender': entry_gender,
                    'cases': entry_cases,
                    'deaths': entry_deaths
                })
                cols = df.columns.tolist()
                _append_csv_row(_manual_entries_path(), row, cols)
                report_row = {
                    'report_id': report_id,
                    'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'created_by': st.session_state.user or st.session_state.role,
                    'date': pd.to_datetime(entry_date).strftime('%Y-%m-%d'),
                    'region': entry_region,
                    'disease': entry_disease,
                    'age_group': entry_age,
                    'gender': entry_gender,
                    'cases': int(entry_cases),
                    'deaths': int(entry_deaths),
                    'notes': entry_notes,
                    'status': 'submitted'
                }
                _append_csv_row(_case_reports_path(), report_row, list(report_row.keys()))
                st.success(f"Submitted report: {report_id}")
                st.cache_data.clear()
                st.rerun()

        with st.sidebar.expander("Update existing case information", expanded=False):
            base_cols = df.columns.tolist()
            manual_df = _load_manual_entries(base_cols)
            if manual_df.empty:
                st.info("No submitted case entries found.")
            else:
                manual_df_display = manual_df.copy()
                manual_df_display['date'] = pd.to_datetime(manual_df_display['date']).dt.date
                manual_df_display['row_label'] = manual_df_display.apply(
                    lambda r: f"{r.name} | {r['date']} | {r['region']} | {r['disease']} | {r['age_group']} | {r['gender']}",
                    axis=1
                )
                selected_label = st.selectbox("Select entry to update", manual_df_display['row_label'].tolist())
                selected_idx = int(selected_label.split('|', 1)[0].strip())
                current = manual_df.loc[selected_idx]

                up_date = st.date_input("Date", value=pd.to_datetime(current['date']).date(), key="upd_date")
                region_opts = sorted(df['region'].unique().tolist())
                disease_opts = sorted(df['disease'].unique().tolist())
                age_opts = sorted(df['age_group'].unique().tolist())
                gender_opts = sorted(df['gender'].dropna().unique().tolist())
                up_region = st.selectbox("Region", region_opts, index=(region_opts.index(current['region']) if current['region'] in region_opts else 0), key="upd_region")
                up_disease = st.selectbox("Disease", disease_opts, index=(disease_opts.index(current['disease']) if current['disease'] in disease_opts else 0), key="upd_disease")
                up_age = st.selectbox("Age group", age_opts, index=(age_opts.index(current['age_group']) if current['age_group'] in age_opts else 0), key="upd_age")
                up_gender = st.selectbox("Gender", gender_opts, index=(gender_opts.index(current['gender']) if current['gender'] in gender_opts else 0), key="upd_gender")
                up_cases = st.number_input("Cases", min_value=0, value=(int(current['cases']) if pd.notna(current['cases']) else 0), step=1, key="upd_cases")
                up_deaths = st.number_input("Deaths", min_value=0, value=(int(current['deaths']) if pd.notna(current['deaths']) else 0), step=1, key="upd_deaths")

                if st.button("Save update", key="save_update_btn"):
                    updated_row = _prepare_case_row(df, {
                        'date': up_date,
                        'region': up_region,
                        'disease': up_disease,
                        'age_group': up_age,
                        'gender': up_gender,
                        'cases': up_cases,
                        'deaths': up_deaths
                    })
                    for k in updated_row.keys():
                        manual_df.at[selected_idx, k] = updated_row[k]
                    _save_manual_entries(manual_df)
                    st.success("Updated. Refreshing…")
                    st.cache_data.clear()
                    st.rerun()

        with st.sidebar.expander("Upload patient data (anonymized)", expanded=False):
            uploaded = st.file_uploader("Upload CSV", type=["csv"])
            if uploaded is not None:
                try:
                    up_df = pd.read_csv(uploaded)
                    st.write(f"Rows: {len(up_df):,} | Columns: {len(up_df.columns):,}")
                    allowed = {'age', 'gender', 'region', 'disease', 'symptoms', 'date', 'outcome', 'notes'}
                    cleaned_cols = [c for c in up_df.columns if c.lower() in allowed]
                    if cleaned_cols:
                        up_df = up_df[cleaned_cols]
                    if st.button("Save upload", key="save_patient_upload"):
                        out_dir = _patient_uploads_dir()
                        out_dir.mkdir(parents=True, exist_ok=True)
                        out_name = f"{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}_{uuid.uuid4().hex}.csv"
                        out_path = out_dir / out_name
                        up_df.to_csv(out_path, index=False)
                        st.success(f"Saved: {out_path}")
                except Exception as e:
                    st.error(f"Upload failed: {e}")

        with st.sidebar.expander("Report outbreak incidents", expanded=False):
            inc_date = st.date_input("Incident date", value=df['date'].max().date(), key="inc_date")
            inc_region = st.selectbox("Region", sorted(df['region'].unique().tolist()), key="inc_region")
            inc_disease = st.selectbox("Disease", sorted(df['disease'].unique().tolist()), key="inc_disease")
            inc_severity = st.selectbox("Severity", ["Low", "Moderate", "High", "Critical"], index=1, key="inc_sev")
            inc_desc = st.text_area("Description", key="inc_desc")
            if st.button("Submit incident", key="inc_submit"):
                incident = {
                    'incident_id': uuid.uuid4().hex,
                    'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'created_by': st.session_state.user or st.session_state.role,
                    'date': pd.to_datetime(inc_date).strftime('%Y-%m-%d'),
                    'region': inc_region,
                    'disease': inc_disease,
                    'severity': inc_severity,
                    'description': inc_desc
                }
                _append_csv_row(_outbreak_incidents_path(), incident, list(incident.keys()))
                st.success(f"Submitted incident: {incident['incident_id']}")

        with st.sidebar.expander("Assign follow-up tasks", expanded=False):
            task_assignee = st.text_input("Assign to", key="task_assignee")
            task_due = st.date_input("Due date", value=df['date'].max().date(), key="task_due")
            task_priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=1, key="task_priority")
            task_notes = st.text_area("Task details", key="task_notes")
            if st.button("Create task", key="task_create"):
                task = {
                    'task_id': uuid.uuid4().hex,
                    'created_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
                    'created_by': st.session_state.user or st.session_state.role,
                    'assigned_to': task_assignee.strip(),
                    'due_date': pd.to_datetime(task_due).strftime('%Y-%m-%d'),
                    'priority': task_priority,
                    'status': 'open',
                    'notes': task_notes
                }
                _append_csv_row(_followup_tasks_path(), task, list(task.keys()))
                st.success(f"Created task: {task['task_id']}")

    # Automation & Live Data Section
    st.sidebar.markdown(f'<h2 class="sidebar-header">{t["automation_header"]}</h2>', unsafe_allow_html=True)
    
    if st.sidebar.button(t['refresh_data']):
        st.cache_data.clear()
        st.rerun()
        
    if st.session_state.role == 'admin' and st.sidebar.button(t['simulate_live']):
        with st.sidebar:
            with st.status(t['generating']):
                # Run the generation script for a short period (simulated)
                # In a real scenario, this would fetch from an API
                try:
                    # Append a few new records to the CSV
                    last_date = df['date'].max()
                    new_date = last_date + timedelta(days=30)
                    
                    # Call the generation script but with specific dates to simulate live update
                    # For simplicity in this demo, we'll just run the generate_data.py
                    subprocess.run([sys.executable, 'data/generate_data.py'], check=True)
                    # And then clean it
                    subprocess.run([sys.executable, 'data/src/data_cleaning.py'], check=True)
                    
                    st.success(t['success_gen'])
                    st.cache_data.clear()
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # Date range filter
    default_start = df['date'].dt.date.min() if not df['date'].empty else date.today()
    default_end = df['date'].dt.date.max() if not df['date'].empty else date.today()
    date_range = st.sidebar.date_input(
        t['select_date'],
        value=(default_start, default_end),
        min_value=default_start,
        max_value=default_end,
        key='filter_date_range'
    )

    # Filter data
    filtered_df = df.copy()

    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['date'].dt.date >= date_range[0]) &
            (filtered_df['date'].dt.date <= date_range[1])
        ]

    if selected_region != t['all']:
        filtered_df = filtered_df[filtered_df['region'] == selected_region]

    if selected_disease != t['all']:
        filtered_df = filtered_df[filtered_df['disease'] == selected_disease]

    if selected_age != t['all']:
        filtered_df = filtered_df[filtered_df['age_group'] == selected_age]

    with st.expander('🔎 Custom analytics queries', expanded=False):
        default_query = "region == 'Addis Ababa' and cases > 100"
        query_text = st.text_area('Enter a pandas query expression', value=default_query, help='Use DataFrame.query syntax, e.g. region == "Addis Ababa" and cases > 100', height=120)
        if st.button('Run query', key='run_custom_query'):
            try:
                query_df = filtered_df.query(query_text) if query_text.strip() else filtered_df.copy()
                st.success(f'Returned {len(query_df):,} rows from the selected filter.')
                st.download_button(
                    label='Export query results',
                    data=query_df.to_csv(index=False),
                    file_name='custom_query_results.csv',
                    mime='text/csv'
                )
                st.dataframe(query_df.head(200), use_container_width=True)
            except Exception as err:
                st.error(f'Query failed: {err}')

    with st.expander('📊 Custom visualizations', expanded=False):
        vis_df = filtered_df.copy()
        numeric_cols = vis_df.select_dtypes(include=['number']).columns.tolist()
        category_cols = vis_df.select_dtypes(include=['object', 'category']).columns.tolist()
        if not numeric_cols:
            st.warning('No numeric columns available for visualization.')
        else:
            chart_type = st.selectbox('Chart type', ['Line chart', 'Bar chart', 'Scatter plot', 'Area chart', 'Histogram'])
            x_col = st.selectbox('X axis', options=category_cols + numeric_cols, index=0)
            y_col = st.selectbox('Y axis', options=numeric_cols, index=0)
            if st.button('Generate chart', key='generate_custom_chart'):
                try:
                    plot_df = vis_df[[x_col, y_col]].dropna()
                    if chart_type == 'Line chart':
                        fig = px.line(plot_df, x=x_col, y=y_col, title=f'{chart_type}: {y_col} vs {x_col}', template='plotly_white')
                    elif chart_type == 'Bar chart':
                        fig = px.bar(plot_df, x=x_col, y=y_col, title=f'{chart_type}: {y_col} vs {x_col}', template='plotly_white')
                    elif chart_type == 'Scatter plot':
                        fig = px.scatter(plot_df, x=x_col, y=y_col, title=f'{chart_type}: {y_col} vs {x_col}', template='plotly_white')
                    elif chart_type == 'Area chart':
                        fig = px.area(plot_df, x=x_col, y=y_col, title=f'{chart_type}: {y_col} vs {x_col}', template='plotly_white')
                    else:
                        fig = px.histogram(vis_df, x=x_col if x_col in numeric_cols else y_col, title=f'{chart_type}: {x_col if chart_type == "Histogram" else y_col}', template='plotly_white')
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as err:
                    st.error(f'Visualization failed: {err}')

    with st.expander('📈 Advanced statistical tools', expanded=False):
        st.write('### Summary statistics')
        stats_df = filtered_df.describe(include='all').transpose()
        st.dataframe(stats_df, use_container_width=True)
        numeric_corr = filtered_df.select_dtypes(include=['number']).corr()
        if not numeric_corr.empty:
            corr_fig = px.imshow(numeric_corr, text_auto=True, aspect='auto', title='Numeric correlation matrix', template='plotly_white')
            st.plotly_chart(corr_fig, use_container_width=True)
            st.download_button(
                label='Export statistical summary',
                data=stats_df.to_csv(index=True),
                file_name='statistical_summary.csv',
                mime='text/csv'
            )
        else:
            st.warning('No numeric columns available for advanced statistics.')

    st.markdown("---")
    st.markdown(tr('region_alerts_header', '🚨 Region-specific alerts'))
    alert_region = selected_region if selected_region != t['all'] else None
    alert_df = filtered_df if alert_region else df
    if alert_region:
        alert_df = alert_df[alert_df['region'] == alert_region]

    a_col1, a_col2 = st.columns(2)
    with a_col1:
        st.markdown(tr('mortality_alerts', '### High mortality (last 7 days)'))
        end_dt = alert_df['date'].max() if not alert_df.empty else df['date'].max()
        start_dt = end_dt - timedelta(days=6)
        recent_alert_df = alert_df[(alert_df['date'] >= start_dt) & (alert_df['date'] <= end_dt)]
        if not recent_alert_df.empty:
            high_mort = recent_alert_df.groupby('disease')['mortality_rate'].mean().reset_index()
            high_mort = high_mort[high_mort['mortality_rate'] > float(settings.get('alert_threshold', 0.05))].sort_values('mortality_rate', ascending=False)
            if high_mort.empty:
                st.success(tr('no_alerts', 'No critical alerts detected.'))
            else:
                st.dataframe(high_mort.head(10), use_container_width=True)
        else:
            st.info(tr('no_data', 'No data available for alerts.'))

    with a_col2:
        st.markdown(tr('recent_trends', '### Recent case trends (last 30 days)'))
        if not alert_df.empty:
            end_dt = alert_df['date'].max()
            start_dt = end_dt - timedelta(days=29)
            recent_df = alert_df[(alert_df['date'] >= start_dt) & (alert_df['date'] <= end_dt)]
            trend_series = recent_df.groupby('date')['cases'].sum().reset_index()
            fig_recent = px.line(trend_series, x='date', y='cases', template='plotly_white')
            fig_recent.update_layout(height=320, title=f"{tr('recent_trends', 'Recent case trends')} ({start_dt.date()} → {end_dt.date()})")
            st.plotly_chart(fig_recent, use_container_width=True)
        else:
            st.info(tr('no_data', 'No data available for trends.'))

    # Title
    st.markdown(f'<h1 class="main-header">{t["title"]}</h1>', unsafe_allow_html=True)
    st.markdown(f'### {t["subtitle"]}')

    # Key Metrics
    st.markdown(f"## {t['metrics_header']}")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_cases = filtered_df['cases'].sum()
        st.metric(t['total_cases'], f"{total_cases:,}")

    with col2:
        total_deaths = filtered_df['deaths'].sum()
        st.metric(t['total_deaths'], f"{total_deaths:,}")

    with col3:
        mortality_rate = (total_deaths / total_cases * 100) if total_cases > 0 else 0
        st.metric(t['mortality_rate'], f"{mortality_rate:.2f}%")

    with col4:
        avg_severity = filtered_df['severity_index'].mean()
        st.metric(t['avg_severity'], f"{avg_severity:.2f}")

    # Charts
    st.markdown(f"## {t['trends_header']}")

    # Time series chart
    st.markdown(f"### {t['cases_over_time']}")
    time_df = filtered_df.groupby('date')['cases'].sum().reset_index()

    fig_time = px.line(
        time_df,
        x='date',
        y='cases',
        title=t['daily_cases'],
        template='plotly_white'
    )
    fig_time.update_layout(height=400)
    st.plotly_chart(fig_time, use_container_width=True)

    # Regional analysis
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"### {t['cases_by_region']}")
        region_df = filtered_df.groupby('region')['cases'].sum().reset_index().sort_values('cases', ascending=False)

        fig_region = px.bar(
            region_df,
            x='region',
            y='cases',
            title=f"{t['total_cases']} ({t['cases_by_region']})",
            template='plotly_white',
            color='cases',
            color_continuous_scale='Reds'
        )
        fig_region.update_layout(height=400)
        st.plotly_chart(fig_region, use_container_width=True)

    with col2:
        st.markdown(f"### {t['cases_by_disease']}")
        disease_df = filtered_df.groupby('disease')['cases'].sum().reset_index().sort_values('cases', ascending=False)

        fig_disease = px.bar(
            disease_df,
            x='disease',
            y='cases',
            title=f"{t['total_cases']} ({t['cases_by_disease']})",
            template='plotly_white',
            color='cases',
            color_continuous_scale='Blues'
        )
        fig_disease.update_layout(height=400)
        st.plotly_chart(fig_disease, use_container_width=True)

    # Demographic analysis
    st.markdown(t['demographic_header'])

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"#### {t['cases_by_age']}")
        age_df = filtered_df.groupby('age_group')['cases'].sum().reset_index()

        fig_age = px.pie(
            age_df,
            values='cases',
            names='age_group',
            title=t['cases_by_age'],
            template='plotly_white',
            hole=0.4
        )
        fig_age.update_layout(height=400)
        st.plotly_chart(fig_age, use_container_width=True)

    with col2:
        st.markdown(f"#### {t['cases_by_gender']}")
        gender_df = filtered_df.groupby('gender')['cases'].sum().reset_index()

        fig_gender = px.pie(
            gender_df,
            values='cases',
            names='gender',
            title=t['cases_by_gender'],
            template='plotly_white',
            hole=0.4
        )
        fig_gender.update_layout(height=400)
        st.plotly_chart(fig_gender, use_container_width=True)

    # Advanced Analytics
    st.markdown(t['advanced_header'])

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10 = st.tabs([
        t['env_tab'], t['risk_tab'], t['seasonal_tab'], t['corr_tab'], 
        t['mdss_tab'], t['lifestyle_tab'], t['medication_tab'], t['treatment_tab'],
        t['resource_tab'], t['report_tab']
    ])

    with tab1:
        st.markdown(t['env_corr'])
        
        # Select only numerical columns for correlation
        numeric_cols = ['cases', 'avg_rainfall', 'population_density', 'altitude', 'healthcare_access_score']
        env_corr = filtered_df[numeric_cols].corr()['cases'].sort_values(ascending=False)
        
        fig_corr = px.bar(
            x=env_corr.index,
            y=env_corr.values,
            labels={'x': 'Factor', 'y': 'Correlation'},
            title=t['env_tab'],
            template='plotly_white'
        )
        st.plotly_chart(fig_corr, use_container_width=True)

    with tab2:
        st.markdown(t['risk_map'])
        
        vuln_df = filtered_df.groupby('region')['vulnerability_score'].mean().reset_index().sort_values('vulnerability_score', ascending=False)
        
        fig_vuln = px.bar(
            vuln_df,
            x='region',
            y='vulnerability_score',
            title=t['vuln_score'],
            template='plotly_white',
            color='vulnerability_score',
            color_continuous_scale='YlOrRd'
        )
        fig_vuln.update_layout(height=450)
        st.plotly_chart(fig_vuln, use_container_width=True)
        st.info(t['note'])

    with tab3:
        st.markdown(t['seasonal_trends'])
        
        # Monthly seasonal analysis
        seasonal_df = filtered_df.groupby(['month', 'disease'])['cases'].mean().reset_index()
        
        # Map month numbers to names for better display
        month_map = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun', 
                     7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'}
        seasonal_df['month_name'] = seasonal_df['month'].map(month_map)
        
        fig_seasonal = px.line(
            seasonal_df,
            x='month',
            y='cases',
            color='disease',
            title=t['seasonal_trends'],
            template='plotly_white',
            markers=True
        )
        fig_seasonal.update_layout(xaxis=dict(tickmode='array', tickvals=list(range(1, 13)), ticktext=list(month_map.values())))
        st.plotly_chart(fig_seasonal, use_container_width=True)

    with tab4:
        st.markdown(t['disease_corr'])
        
        # Disease correlation analysis
        # Pivot data to have diseases as columns and dates as index
        pivot_df = filtered_df.pivot_table(index='date', columns='disease', values='cases', aggfunc='sum').fillna(0)
        
        if not pivot_df.empty:
            corr_matrix = pivot_df.corr()
            
            fig_disease_corr = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                color_continuous_scale='RdBu_r',
                title=t['disease_corr']
            )
            st.plotly_chart(fig_disease_corr, width='stretch')
        else:
            st.warning(tr('no_data_corr', "Not enough data to calculate disease correlations."))

    with tab5:
        st.markdown(f"### {t['mdss_header']}")
        st.info(t['mdss_subheader'])
        
        # Disease-Symptom Mapping
        DISEASE_SYMPTOMS = {
            'Malaria': ['Fever', 'Chills', 'Headache', 'Muscle Aches', 'Fatigue'],
            'Cholera': ['Watery Diarrhea', 'Vomiting', 'Leg Cramps', 'Dehydration'],
            'Tuberculosis': ['Persistent Cough', 'Chest Pain', 'Coughing Blood', 'Night Sweats', 'Weight Loss'],
            'Pneumonia': ['Cough with Phlegm', 'Fever', 'Shortness of Breath', 'Shaking Chills'],
            'Diarrhea': ['Loose Stools', 'Abdominal Cramps', 'Nausea', 'Bloating'],
            'HIV/AIDS': ['Chronic Fatigue', 'Sore Throat', 'Swollen Lymph Nodes', 'Rapid Weight Loss'],
            'Typhoid': ['Sustained High Fever', 'Weakness', 'Stomach Pain', 'Loss of Appetite'],
            'Dengue': ['High Fever', 'Severe Headache', 'Pain Behind Eyes', 'Joint Pain', 'Rash']
        }
        
        RED_FLAGS = {
            'Difficulty Breathing': 'Emergency',
            'Confusion / Altered Mental State': 'Emergency',
            'Coughing Blood': 'Emergency',
            'Severe Dehydration': 'Emergency',
            'Persistent High Fever (>39°C)': 'Clinic',
            'Severe Abdominal Pain': 'Clinic',
            'Chest Pain': 'Clinic'
        }
        
        all_symptoms = sorted(list(set([s for symptoms in DISEASE_SYMPTOMS.values() for s in symptoms] + list(RED_FLAGS.keys()))))
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            selected_symptoms = st.multiselect(t['input_symptoms'], options=all_symptoms)
            age = st.number_input(t['input_age'], min_value=0, max_value=120, value=25)
        with col_m2:
            gender = st.selectbox(t['input_gender'], options=[t['male'], t['female'], t['other']])
            history = st.text_area(t['input_history'], placeholder="e.g. Diabetes, Hypertension, Recent travel...")
            
        if st.button(t['analyze_btn'], type="primary"):
            if not selected_symptoms:
                st.warning(tr('select_one_symptom', "Please select at least one symptom."))
            else:
                st.markdown(f"#### {t['possible_conditions']}")
                
                # Probability Ranking Logic
                scores = []
                for disease, symptoms in DISEASE_SYMPTOMS.items():
                    match_count = len(set(selected_symptoms) & set(symptoms))
                    if match_count > 0:
                        probability = (match_count / len(symptoms)) * 100
                        scores.append({'disease': disease, 'prob': probability})
                
                if scores:
                    scores = sorted(scores, key=lambda x: x['prob'], reverse=True)
                    for s in scores:
                        st.write(f"- **{s['disease']}**: ~{s['prob']:.0f}% {tr('match_label', 'match')}")
                else:
                    st.write(tr('no_matches_found', "No direct matches found. Please consult a professional."))
                
                # Urgency Classification Logic
                detected_red_flags = [s for s in selected_symptoms if s in RED_FLAGS]
                
                has_emergency = any(RED_FLAGS.get(rf) == 'Emergency' for rf in detected_red_flags)
                has_urgent = any(RED_FLAGS.get(rf) == 'Clinic' for rf in detected_red_flags) or (scores and scores[0]['prob'] > 50)
                
                st.markdown(f"#### {t['urgency_level']}")
                if has_emergency:
                    st.error(t['emergency_urgency'])
                    urgency_color = "red"
                    reasoning = t['mdss_reason_emergency']
                    actions = [
                        t['mdss_action_emergency_1'],
                        t['mdss_action_emergency_2'],
                        t['mdss_action_emergency_3']
                    ]
                elif has_urgent:
                    st.warning(t['urgent'])
                    urgency_color = "orange"
                    reasoning = t['mdss_reason_urgent']
                    actions = [
                        t['mdss_action_urgent_1'],
                        t['mdss_action_urgent_2'],
                        t['mdss_action_urgent_3']
                    ]
                else:
                    st.success(t['non_urgent'])
                    urgency_color = "green"
                    reasoning = t['mdss_reason_non_urgent']
                    actions = [
                        t['mdss_action_non_urgent_1'],
                        t['mdss_action_non_urgent_2'],
                        t['mdss_action_non_urgent_3']
                    ]

                # Immediate Actions
                st.markdown(f"#### {t['immediate_actions']}")
                for action in actions:
                    st.write(f"- {action}")

                # Reasoning
                st.markdown(f"#### {t['reasoning_triage']}")
                st.info(reasoning)
                
                if detected_red_flags:
                    st.markdown(f"#### {t['red_flags']}")
                    for rf in detected_red_flags:
                        st.write(f"- {rf}")
                
                st.info(t['disclaimer'])

    with tab6:
        st.markdown(f"### {t['lifestyle_header']}")
        st.info(t['lifestyle_subheader'])
        
        col_l1, col_l2 = st.columns(2)
        
        with col_l1:
            diet = st.selectbox(t['diet_label'], options=[t['diet_poor'], t['diet_avg'], t['diet_good']], index=1)
            activity = st.slider(t['activity_label'], 0, 20, 3)
            sleep = st.slider(t['sleep_label'], 3, 12, 7)
            
        with col_l2:
            smoking = st.checkbox(t['smoking_label'])
            alcohol = st.selectbox(t['alcohol_label'], options=[tr('alcohol_none', 'None'), tr('alcohol_occasional', 'Occasional'), tr('alcohol_frequent', 'Frequent')], index=0)
            family_history = st.checkbox(t['family_history_label'])
            
        if st.button(t['analyze_btn'], key='lifestyle_btn', type='primary'):
            # Risk Scoring Logic
            risk_score = 0
            reasons = []
            recommendations = []
            
            # Diet
            if diet == t['diet_poor']:
                risk_score += 3
                reasons.append(tr('risk_reason_diet_poor', "Poor diet high in sugar/processed foods increases inflammation and metabolic risk."))
                recommendations.append(tr('risk_rec_diet_poor', "Increase intake of whole grains, vegetables, and lean proteins."))
            elif diet == t['diet_avg']:
                risk_score += 1
            
            # Activity
            if activity < 2:
                risk_score += 3
                reasons.append(tr('risk_reason_activity_low', "Sedentary lifestyle is a major risk factor for cardiovascular diseases."))
                recommendations.append(tr('risk_rec_activity_low', "Aim for at least 150 minutes of moderate intensity activity per week."))
            elif activity < 5:
                risk_score += 1
                
            # Sleep
            if sleep < 6 or sleep > 9:
                risk_score += 2
                reasons.append(tr('risk_reason_sleep_bad', "Irregular sleep duration is linked to metabolic and hormonal imbalances."))
                recommendations.append(tr('risk_rec_sleep_bad', "Aim for 7-8 hours of consistent sleep per night."))
                
            # Smoking
            if smoking:
                risk_score += 5
                reasons.append(tr('risk_reason_smoking', "Smoking is a primary cause of respiratory and cardiovascular chronic diseases."))
                recommendations.append(tr('risk_rec_smoking', "Seek support for smoking cessation programs."))
                
            # Alcohol
            if alcohol == tr('alcohol_frequent', 'Frequent'):
                risk_score += 3
                reasons.append(tr('risk_reason_alcohol', "Frequent alcohol consumption increases risk of liver disease and certain cancers."))
                recommendations.append(tr('risk_rec_alcohol', "Limit alcohol intake to moderate levels or avoid entirely."))
                
            # Family History
            if family_history:
                risk_score += 2
                reasons.append(tr('risk_reason_family', "Genetic predisposition increases your susceptibility to inherited chronic conditions."))
                recommendations.append(tr('risk_rec_family', "Schedule regular screenings for conditions present in your family history."))
                
            # Determine Risk Level
            if risk_score >= 8:
                risk_level = t['high_risk']
                color = "red"
            elif risk_score >= 4:
                risk_level = t['med_risk']
                color = "orange"
            else:
                risk_level = t['low_risk']
                color = "green"
                
            st.markdown(f"#### {t['risk_analysis_header']}")
            st.markdown(f"**{t['overall_risk']}:** :{color}[{risk_level}]")
            
            col_res1, col_res2 = st.columns(2)
            with col_res1:
                st.markdown(f"##### {t['reasoning_header']}")
                for r in reasons:
                    st.write(f"- {r}")
            with col_res2:
                st.markdown(f"##### {t['preventive_header']}")
                for rec in recommendations:
                    st.write(f"- {rec}")
            
            st.info(t['disclaimer'])

    with tab7:
        st.markdown(f"### {t['medication_header']}")
        st.info(t['medication_subheader'])
        
        # Medication and Condition Database
        DRUGS = {
            'Aspirin': {'side_effects': 'Stomach upset, bleeding risk', 'class': 'NSAID'},
            'Warfarin': {'side_effects': 'Bruising, bleeding', 'class': 'Anticoagulant'},
            'Lisinopril': {'side_effects': 'Dry cough, dizziness', 'class': 'ACE Inhibitor'},
            'Metformin': {'side_effects': 'Nausea, diarrhea', 'class': 'Antidiabetic'},
            'Atorvastatin': {'side_effects': 'Muscle pain, liver issues', 'class': 'Statin'},
            'Ibuprofen': {'side_effects': 'Kidney risk, stomach ulcers', 'class': 'NSAID'},
            'Amlodipine': {'side_effects': 'Swelling, headache', 'class': 'Calcium Channel Blocker'}
        }
        
        INTERACTIONS = {
            ('Aspirin', 'Warfarin'): 'Increased risk of severe bleeding.',
            ('Ibuprofen', 'Warfarin'): 'Increased risk of stomach bleeding and reduced clotting.',
            ('Lisinopril', 'Ibuprofen'): 'Possible kidney damage and reduced blood pressure control.'
        }
        
        CONTRAINDICATIONS = {
            ('Aspirin', 'Stomach Ulcer'): 'Aspirin can worsen bleeding in patients with ulcers.',
            ('Metformin', 'Kidney Disease'): 'Risk of lactic acidosis in patients with poor kidney function.',
            ('Ibuprofen', 'Kidney Disease'): 'NSAIDs can further decrease kidney function.'
        }
        
        col_med1, col_med2 = st.columns(2)
        with col_med1:
            selected_meds = st.multiselect(t['input_meds'], options=list(DRUGS.keys()))
        with col_med2:
            selected_conds = st.multiselect(t['input_conditions'], options=['Stomach Ulcer', 'Kidney Disease', 'Hypertension', 'Diabetes'])
            
        if st.button(t['analyze_btn'], key='medication_btn', type='primary'):
            if not selected_meds:
                st.warning(t['select_one_med'])
            else:
                # Check Interactions
                st.markdown(f"#### {t['interaction_found']}")
                found_inter = False
                for i in range(len(selected_meds)):
                    for j in range(i + 1, len(selected_meds)):
                        pair = tuple(sorted((selected_meds[i], selected_meds[j])))
                        if pair in INTERACTIONS:
                            st.error(f"**{selected_meds[i]} + {selected_meds[j]}**: {INTERACTIONS[pair]}")
                            found_inter = True
                if not found_inter:
                    st.success(t['no_interaction'])
                
                # Check Contraindications
                st.markdown(f"#### {t['contraindication_found']}")
                found_contra = False
                for med in selected_meds:
                    for cond in selected_conds:
                        if (med, cond) in CONTRAINDICATIONS:
                            st.error(f"**{med} + {cond}**: {CONTRAINDICATIONS[(med, cond)]}")
                            found_contra = True
                if not found_contra:
                    st.success(t['no_contraindication'])
                
                # Side Effects & Alternatives
                st.markdown(f"#### {t['side_effects']}")
                for med in selected_meds:
                    st.write(f"- **{med}**: {DRUGS[med]['side_effects']}")
                
                st.markdown(f"#### {t['safe_alternatives']}")
                st.write(t['med_doctor_note'])
                if 'Ibuprofen' in selected_meds or 'Aspirin' in selected_meds:
                    st.info("- **Acetaminophen (Paracetamol)**: Often safer for pain if you have stomach or bleeding risks.")
                if 'Lisinopril' in selected_meds:
                    st.info("- **ARBs (e.g. Losartan)**: May be an alternative if you have a persistent dry cough.")
                
                st.markdown(f"#### {t['clear_explanation']}")
                st.write(t['med_explanation'])
                
                st.info(t['disclaimer'])

    with tab8:
        st.markdown(f"### {t['treatment_header']}")
        st.info(t['treatment_subheader'])
        
        col_tp1, col_tp2 = st.columns(2)
        with col_tp1:
            tp_age = st.number_input(f"{t['input_age']} (Planner)", min_value=0, max_value=120, value=45)
            tp_weight = st.number_input(t['input_weight'], min_value=1, max_value=300, value=70)
            tp_gender = st.selectbox(f"{t['input_gender']} (Planner)", options=[t['male'], t['female'], t['other']])
        with col_tp2:
            tp_history = st.multiselect(f"{t['input_conditions']} (Planner)", options=['Diabetes', 'Hypertension', 'Asthma', tr('none_label', 'None')], default=[tr('none_label', 'None')])
            tp_labs = st.text_input(t['input_labs'], placeholder="e.g. HbA1c: 7.0, BP: 130/85")
            tp_symptoms = st.multiselect(f"{t['input_symptoms']} (Planner)", options=['Fatigue', 'Thirst', 'Shortness of breath', 'Joint pain', tr('none_label', 'None')], default=[tr('none_label', 'None')])
            
        if st.button(t['generate_plan_btn'], type='primary'):
            st.markdown("---")
            plan_col1, plan_col2 = st.columns(2)
            
            with plan_col1:
                st.markdown(f"#### {t['plan_diet']}")
                if 'Diabetes' in tp_history or 'HbA1c' in tp_labs:
                    st.write(f"- **{tr('plan_low_gi', 'Low Glycemic Index')}**: {tr('plan_low_gi_desc', 'Focus on whole grains, legumes, and non-starchy vegetables.')}")
                    st.write(f"- **{tr('plan_portion', 'Portion Control')}**: {tr('plan_portion_desc', 'Limit simple sugars and refined carbohydrates.')}")
                if 'Hypertension' in tp_history or 'BP' in tp_labs:
                    st.write(f"- **{tr('plan_dash', 'DASH Diet')}**: {tr('plan_dash_desc', 'Increase potassium-rich foods (bananas, spinach) and reduce sodium intake (<2300mg/day).')}")
                if tp_weight > 90:
                    st.write(f"- **{tr('plan_deficit', 'Caloric Deficit')}**: {tr('plan_deficit_desc', 'Focus on high-fiber foods to increase satiety.')}")
                st.write(f"- **{tr('plan_hydration', 'Hydration')}**: {tr('plan_hydration_desc', 'Ensure 2-3 liters of water daily.')}")
                
                st.markdown(f"#### {t['plan_exercise']}")
                if 'Asthma' in tp_history or 'Shortness of breath' in tp_symptoms:
                    st.write(f"- **{tr('plan_low_impact', 'Low Impact')}**: {tr('plan_low_impact_desc', 'Walking or swimming; keep inhaler nearby.')}")
                elif tp_age > 65:
                    st.write(f"- **{tr('plan_balance', 'Balance & Strength')}**: {tr('plan_balance_desc', 'Tai chi or light resistance training to prevent falls.')}")
                else:
                    st.write(f"- **{tr('plan_aerobic', 'Aerobic')}**: {tr('plan_aerobic_desc', '30 mins of moderate activity (brisk walking/cycling) 5 days a week.')}")
                st.write(f"- **{tr('plan_strength', 'Strength')}**: {tr('plan_strength_desc', 'Resistance training 2 days a week for metabolic health.')}")
                
            with plan_col2:
                st.markdown(f"#### {t['plan_meds']}")
                if 'Diabetes' in tp_history:
                    st.write(f"- **{tr('plan_adherence', 'Adherence')}**: {tr('plan_adherence_diabetes', 'Take Metformin as prescribed; monitor for GI side effects.')}")
                if 'Hypertension' in tp_history:
                    st.write(f"- **{tr('plan_monitoring', 'Monitoring')}**: {tr('plan_monitoring_bp', 'Track BP daily; report dizziness to provider.')}")
                st.write(f"- **{tr('plan_safety', 'Safety')}**: {tr('plan_safety_desc', 'Do not start new supplements without consulting your pharmacist.')}")
                
                st.markdown(f"#### {t['plan_lifestyle']}")
                if 'Fatigue' in tp_symptoms:
                    st.write(f"- **{tr('plan_sleep', 'Sleep Hygiene')}**: {tr('plan_sleep_desc', 'Maintain a consistent sleep schedule; limit blue light before bed.')}")
                st.write(f"- **{tr('plan_stress', 'Stress Management')}**: {tr('plan_stress_desc', 'Practice mindfulness or deep breathing for 10 mins daily.')}")
                if tp_weight > 85:
                    st.write(f"- **{tr('plan_monitoring_weight', 'Monitoring')}**: {tr('plan_monitoring_weight_desc', 'Track weight weekly to observe trends.')}")
            
            st.warning(t['disclaimer_short'])

    with tab9:
        st.markdown(f"### {t['resource_header']}")
        st.info(t['resource_subheader'])
        
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            staff_count = st.number_input(t['input_staff'], min_value=1, max_value=500, value=50)
            bed_count = st.number_input(t['input_beds'], min_value=1, max_value=1000, value=200)
        with col_res2:
            patient_flow = st.number_input(t['input_flow'], min_value=1, max_value=100, value=15)
            
        if st.button(t['optimize_btn'], type='primary'):
            # Optimization Logic
            capacity = staff_count * 2 # Assume 1 staff can handle 2 patients/hr
            utilization = (patient_flow / capacity) if capacity > 0 else 1
            wait_time = max(10, int(utilization * 60)) # Min 10 mins wait
            efficiency = min(100, int((1 - abs(0.8 - utilization)) * 100)) # 80% utilization is ideal
            
            st.markdown("---")
            m_col1, m_col2, m_col3 = st.columns(3)
            
            with m_col1:
                st.metric(t['waiting_time_label'], f"{wait_time} {tr('mins_label', 'mins')}", delta=f"{wait_time-30} {tr('mins_label', 'mins')}", delta_color="inverse")
            with m_col2:
                st.metric(t['efficiency_label'], f"{efficiency}%", delta=f"{efficiency-75}%")
            with m_col3:
                status_key = "Critical" if utilization > 0.95 else "Optimal" if utilization > 0.7 else "Underutilized"
                status_label = tr(f'status_{status_key.lower()}', status_key)
                st.metric(t['resource_status_label'], status_label)
                
            st.markdown(f"#### {t['strategy_header']}")
            
            if utilization > 0.9:
                st.error(f"**{t['strategy_staffing']}**: Immediate increase in nursing staff required. Consider shift overlaps during peak hours.")
                st.warning(f"**{t['strategy_beds']}**: Bed occupancy is critical. Implement faster discharge protocols for stable patients.")
                st.info(f"**{t['strategy_waiting']}**: Deploy digital triage to sort patients before they reach the registration desk.")
            elif utilization < 0.5:
                st.info(f"**{t['strategy_staffing']}**: Opportunity for staff training or maintenance of equipment during low-flow periods.")
                st.success(f"**{t['strategy_beds']}**: Resources are sufficient. Focus on elective procedure backlogs.")
            else:
                st.success(f"**{t['strategy_staffing']}**: Staffing levels are currently optimal for the patient flow.")
                st.info(f"**{t['strategy_waiting']}**: Maintain current triage efficiency. Monitor for seasonal spikes.")

    with tab10:
        st.markdown(f"### {t['report_header']}")
        st.info(t['report_subheader'])
        
        # Aggregate inputs from all tabs or provide new ones for the report
        with st.expander("📝 Patient Information & Lab Data"):
            rep_col1, rep_col2 = st.columns(2)
            with rep_col1:
                p_name = st.text_input(tr('report_p_name', 'Patient Name'), "John Doe")
                p_age = st.number_input(t['input_age'], 0, 120, 45, key='rep_age')
                p_gender = st.selectbox(t['input_gender'], [t['male'], t['female'], t['other']], key='rep_gender')
            with rep_col2:
                p_weight = st.number_input(t['input_weight'], 1, 300, 75, key='rep_weight')
                p_bp = st.text_input(tr('report_bp', 'Blood Pressure'), "130/85")
                p_labs = st.text_area(t['input_labs'], "HbA1c: 6.8, Cholesterol: 210, Glucose: 110")

        if st.button(t['generate_report_btn'], type='primary'):
            # Report Generation Logic (Localized)
            report_content = f"""
            # {t['report_header']}
            **{tr('report_date', 'Date')}**: {datetime.now().strftime('%Y-%m-%d')}
            **{tr('report_patient', 'Patient')}**: {p_name} | **{tr('input_age', 'Age')}**: {p_age} | **{tr('input_gender', 'Gender')}**: {p_gender} | **{tr('input_weight', 'Weight')}**: {p_weight}kg
            ---
            
            ### {t['report_clinical_summary']}
            {tr('report_summary_desc', 'Patient presents with a profile suggesting metabolic and cardiovascular monitoring.')}
            {tr('report_bp_note', 'Blood Pressure is')} {p_bp}. {tr('report_weight_note', 'Weight of')} {p_weight}kg {tr('report_weight_desc', 'indicates a BMI-related risk if above standard ranges.')}
            
            ### {t['report_diff_diagnosis']}
            {tr('report_diagnosis_patterns', 'Based on clinical patterns:')}
            - **{tr('report_primary_concern', 'Primary Concern')}**: {tr('report_concern_1', 'Possible early-stage Hypertension or Metabolic Syndrome.')}
            - **{tr('report_secondary_concern', 'Secondary Concern')}**: {tr('report_concern_2', 'Pre-diabetes (based on HbA1c/Glucose if provided).')}
            
            ### {t['report_lab_interpret']}
            - **{tr('report_bp_label', 'Blood Pressure')} ({p_bp})**: {tr('report_bp_status', 'Elevated/Stage 1 Hypertension.')}
            - **{tr('report_lab_label', 'Lab Data')} ({p_labs})**: {tr('report_lab_status', 'Indicators suggest a need for dietary and lifestyle modification to prevent progression.')}
            
            ### {t['report_risk_factors']}
            - **{tr('report_risk_cardio', 'Cardiovascular')}**: {tr('report_risk_cardio_desc', 'Elevated BP is a significant risk factor for stroke and heart disease.')}
            - **{tr('report_risk_metabolic', 'Metabolic')}**: {tr('report_risk_metabolic_desc', 'HbA1c levels suggest monitoring for Type 2 Diabetes.')}
            - **{tr('report_risk_lifestyle', 'Lifestyle')}**: {tr('report_risk_lifestyle_desc', 'Combined risk from weight and laboratory markers.')}
            
            ### {t['report_physician_recs']}
            - **{tr('report_rec_immediate', 'Immediate')}**: {tr('report_rec_diet', 'Start DASH diet (Low salt, high potassium).')}
            - **{tr('report_rec_exercise', 'Exercise')}**: {tr('report_rec_exercise_desc', '150 mins/week of moderate aerobic activity.')}
            - **{tr('report_rec_followup', 'Follow-up')}**: {tr('report_rec_followup_desc', 'Re-test BP in 2 weeks; full metabolic panel in 3 months.')}
            - **{tr('report_rec_med', 'Medication')}**: {tr('report_rec_med_desc', 'Monitor BP; Metformin may be considered if HbA1c remains >6.5.')}
            
            ---
            *{tr('report_footer', 'Report generated by Public Health Sentinel AI Decision Support System.')}*
            """
            
            # Professional Hospital Format Display
            st.container(border=True).markdown(report_content)
            
            # Download option
            st.download_button(
                label=t['download_report'],
                data=report_content,
                file_name=f"Health_Report_{p_name}.txt",
                mime="text/plain"
            )

    # Disease Pattern Insights
    st.markdown("---")
    st.markdown(f"## {t['automated_report']}")
    
    summary = summarize_disease_patterns(filtered_df)
    
    # Summary Dashboard Metrics
    s_col1, s_col2, s_col3 = st.columns(3)
    with s_col1:
        st.metric(t['common_diseases_label'], summary['top_disease'])
    with s_col2:
        st.metric(t['high_risk_age_label'], summary['top_age_group'])
    with s_col3:
        season_names = {
            1: tr('season_dry', 'Dry'), 
            2: tr('season_belg', 'Belg (Short Rain)'), 
            3: tr('season_kiremt', 'Kiremt (Long Rain)'), 
            4: tr('season_bega', 'Bega (Dry)')
        }
        st.metric(t['peak_season_label'], season_names.get(summary['top_quarter'], 'Unknown'))

    # Tabs for detailed insights
    i_tab1, i_tab2, i_tab3, i_tab4 = st.tabs([
        t['pattern_summary_header'], 
        t['abnormalities_header'], 
        t['age_risk_header'], 
        t['recommendations_header']
    ])

    with i_tab1:
        st.markdown(f"#### {t['seasonal_pattern']}")
        # Localize quarter labels
        q_labels = [f"{tr('quarter_label', 'Quarter')} {q}" for q in summary['seasonal_pivot'].columns]
        seasonal_fig = px.imshow(
            summary['seasonal_pivot'],
            labels=dict(x=tr('quarter_axis', 'Quarter'), y=tr('disease_axis', 'Disease'), color=tr('avg_cases_axis', 'Average Cases')),
            x=q_labels,
            y=summary['seasonal_pivot'].index,
            title=t['seasonal_pattern'],
            color_continuous_scale='Viridis'
        )
        seasonal_fig.update_layout(height=450)
        st.plotly_chart(seasonal_fig, use_container_width=True)

    with i_tab2:
        if summary['abnormalities']:
            for ab in summary['abnormalities']:
                st.warning(t['abnormality_detected'].format(
                    region=ab['region'], 
                    disease=ab['disease'], 
                    value=ab['value']
                ))
                st.caption(f"Date: {ab['date']}")
        else:
            st.success(tr('no_abnormalities_msg', "No significant abnormalities detected in the current filter."))

    with i_tab3:
        # Age group risk visualization
        age_risk_df = filtered_df.groupby(['age_group', 'disease'])['cases'].sum().reset_index()
        fig_age_risk = px.bar(
            age_risk_df, 
            x='age_group', 
            y='cases', 
            color='disease',
            title=t['age_risk_header'],
            barmode='group'
        )
        st.plotly_chart(fig_age_risk, use_container_width=True)

    with i_tab4:
        st.markdown(f"#### {t['recommendations_header']}")
        
        # Dynamic Recommendations
        recs = []
        if 'Malaria' in summary['top_diseases_list']:
            recs.append(f"🔴 **{tr('rec_vector_ctrl', 'Vector Control')}**: {tr('rec_vector_ctrl_desc', 'Increase distribution of insecticide-treated nets in low-altitude regions.')}")
        if summary['top_age_group'] in ['0-5', '60+']:
            recs.append(f"🟠 **{tr('rec_vaccination', 'Targeted Vaccination')}**: {tr('rec_vaccination_desc', 'Prioritize {age} demographic for upcoming health campaigns.').format(age=summary['top_age_group'])}")
        if summary['top_quarter'] == 3: # Kiremt
            recs.append(f"🟡 **{tr('rec_wash', 'WASH Programs')}**: {tr('rec_wash_desc', 'Intensify Water, Sanitation, and Hygiene education to prevent cholera during the rainy season.')}")
        
        for r in recs:
            st.write(r)
        
        st.info(f"💡 {tr('rec_auto_gen_msg', 'Strategic recommendations are automatically generated based on identified historical patterns and current filters.')}")

    # Detailed Charts
    st.markdown("---")
    st.markdown(t['pattern_header'])
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"### {t['top_diseases']}")
        # Average prevalence index by disease
        prev_df = filtered_df.groupby('disease')['prevalence_index'].mean().reset_index().sort_values('prevalence_index', ascending=False)
        
        fig_prev = px.bar(
            prev_df,
            x='disease',
            y='prevalence_index',
            title=t['top_diseases'],
            template='plotly_white',
            color='prevalence_index',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig_prev, use_container_width=True)
        st.caption(t['prevalence_desc'])
        
    with col2:
        st.markdown(f"### {t['severity_by_region']}")
        # Average severity index by region
        sev_df = filtered_df.groupby('region')['severity_index'].mean().reset_index().sort_values('severity_index', ascending=False)
        
        fig_sev = px.bar(
            sev_df,
            x='region',
            y='severity_index',
            title=t['severity_by_region'],
            template='plotly_white',
            color='severity_index',
            color_continuous_scale='Plasma'
        )
        st.plotly_chart(fig_sev, use_container_width=True)

    # Smart Insights & AI Forecasting
    st.markdown("---")
    st.markdown(f"## {t['smart_insights']}")
    
    model = load_ml_model()
    
    if model:
        tab_f, tab_a = st.tabs([t['forecast_tab'], t['alerts_tab']])
        
        with tab_f:
            st.markdown(t['forecast_title'])
            
            # Simple forecasting display based on historical average and a small AI adjustment
            # In a real app, we would use model.predict() with future features
            latest_month_cases = filtered_df[filtered_df['date'] == filtered_df['date'].max()]['cases'].sum()
            
            # Simulate prediction
            prediction = latest_month_cases * np.random.uniform(0.9, 1.2)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric(tr('pred_cases_label', "Predicted Cases (Ethiopia)"), f"{int(prediction):,}", f"{((prediction/latest_month_cases)-1)*100:.1f}%")
            
            # Show top predicted regions
            pred_regions = filtered_df.groupby('region')['cases'].mean() * np.random.uniform(1.0, 1.3, size=len(filtered_df['region'].unique()))
            pred_df = pred_regions.reset_index().sort_values('cases', ascending=False).head(5)
            
            fig_pred = px.bar(pred_df, x='region', y='cases', title=tr('top_pred_hotspots', "Top 5 Predicted Hotspots"), template='plotly_white')
            st.plotly_chart(fig_pred, use_container_width=True)
            st.dataframe(pred_df, use_container_width=True)
            st.download_button(
                label=tr('download_preds_btn', 'Download model predictions'),
                data=pred_df.to_csv(index=False),
                file_name='predicted_hotspots.csv',
                mime='text/csv'
            )
            
        with tab_a:
            # Smart Alerts logic
            high_mortality = filtered_df.groupby(['region', 'disease'])['mortality_rate'].mean().reset_index()
            alerts = high_mortality[high_mortality['mortality_rate'] > float(settings.get('alert_threshold', 0.05))]
            
            if not alerts.empty:
                st.error(t['outbreak_alert'])
                for _, row in alerts.head(3).iterrows():
                    risk = t['high_risk'] if row['mortality_rate'] > 0.08 else t['med_risk']
                    st.warning(f"**{row['region']} - {row['disease']}**: {t['risk_level']}: {risk} ({tr('rate_label', 'Rate')}: {row['mortality_rate']:.2%})")
                    st.info(f"💡 {t['recommendation']}: {tr('alert_rec_msg', 'Increase medical supplies and deployment to {region}.').format(region=row['region'])}")
            else:
                st.success(f"✅ {t['low_risk']}: {tr('no_outbreaks_msg', 'No critical outbreaks detected in the current filter.')}")
    else:
        st.warning("🤖 ML Model not loaded. Run the training pipeline to enable AI insights.")

    st.markdown("---")
    st.markdown(tr('daily_summary_header', '📄 Daily summary report'))
    report_region = None if selected_region == t['all'] else selected_region
    report_date = st.date_input(tr('daily_report_date', 'Report date'), value=df['date'].max().date(), key='daily_report_date')
    save_report = False
    if st.session_state.role in ['admin', 'reporter']:
        gen_col1, gen_col2 = st.columns([1, 2])
        with gen_col1:
            if st.button(tr('generate_daily_report', 'Generate daily summary report')):
                st.session_state.daily_report_text = _build_daily_summary_report(df, report_date, report_region)
        with gen_col2:
            if st.session_state.role == 'admin':
                save_report = st.checkbox(tr('save_report', 'Save report to file'), value=False)

    with st.expander(tr('pre_generated_reports_label', 'Pre-generated reports'), expanded=(st.session_state.role == 'public')):
        report_files = _list_report_files()
        if not report_files:
            st.info(tr('no_reports_msg', 'No pre-generated reports found yet.'))
        else:
            selected_report = st.selectbox(tr('select_report_label', 'Select report'), report_files, format_func=lambda p: p.name, key="pre_generated_report_select")
            content = selected_report.read_text(encoding='utf-8', errors='replace')
            st.download_button(
                label=tr('download_selected_report', 'Download selected report'),
                data=content,
                file_name=selected_report.name,
                mime='text/plain'
            )
            with st.expander(tr('preview_report_label', 'Preview report'), expanded=False):
                st.markdown(content)

    if st.session_state.get('daily_report_text'):
        st.markdown(st.session_state.daily_report_text)
        st.download_button(
            label=tr('download_daily_report', 'Download report (text)'),
            data=st.session_state.daily_report_text,
            file_name=f"Daily_Summary_{report_date}.txt",
            mime="text/plain"
        )
        if st.session_state.role == 'admin' and save_report:
            out_dir = _reports_dir()
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"Daily_Summary_{report_date}.txt"
            out_path.write_text(st.session_state.daily_report_text, encoding='utf-8')
            st.success(f"Saved to {out_path}")

    st.markdown("---")
    st.markdown(tr('education_header', '📚 Educational content'))
    with st.expander(tr('education_expand', 'Open educational content'), expanded=False):
        st.markdown(
            "\n".join([
                f"### {tr('edu_prev_basics', 'Prevention basics')}",
                f"- {tr('edu_prev_1', 'Wash hands regularly, use safe water, and maintain sanitation to reduce diarrheal diseases.')}",
                f"- {tr('edu_prev_2', 'Use insecticide-treated nets and reduce standing water to reduce malaria risk.')}",
                f"- {tr('edu_prev_3', 'Seek early care for high fever, breathing difficulty, severe dehydration, or confusion.')}",
                "",
                f"### {tr('edu_urgent_care', 'When to seek urgent care')}",
                f"- {tr('edu_urgent_1', 'Difficulty breathing, chest pain, confusion, severe dehydration, coughing blood, persistent very high fever.')}",
                "",
                f"### {tr('edu_notes', 'Notes')}",
                f"- {tr('edu_note_1', 'This dashboard is for surveillance support and does not replace medical advice.')}"
            ])
        )

    # Data Table
    st.markdown(t['raw_data'])
    raw_col1, raw_col2 = st.columns(2)
    with raw_col1:
        st.download_button(
            label=tr('export_filtered_btn', 'Export filtered raw data'),
            data=filtered_df.to_csv(index=False),
            file_name='filtered_health_data.csv',
            mime='text/csv'
        )
    with raw_col2:
        st.download_button(
            label=tr('export_full_btn', 'Export complete dataset'),
            data=df.to_csv(index=False),
            file_name='full_health_data.csv',
            mime='text/csv'
        )

    st.dataframe(filtered_df.head(100), use_container_width=True)

    # Footer
    st.markdown("---")
    st.markdown(t['footer'])

    if st.session_state.get('auto_refresh'):
        time.sleep(int(st.session_state.get('auto_refresh_seconds', 300)))
        st.rerun()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        if "missing ScriptRunContext" in str(e) or "streamlit" not in sys.modules:
            print("\n" + "="*60)
            print("ERROR: This script must be run using Streamlit.")
            print("Please use the following command to start the dashboard:")
            print("\n    python -m streamlit run data/src/dashboard/app.py")
            print("="*60 + "\n")
        else:
            raise e

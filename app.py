from database import (
    init_db,
    get_user,
    add_student,
    add_issue,
    get_issues,
    mark_issue_resolved,
    forward_issue
)

from ai_utils import generate_ai_summary
import matplotlib.pyplot as plt
import streamlit as st
import pandas as pd
import os, base64, re


# ================= BASE DIR (fixes image path issues) =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ================= INIT =================
init_db()

# ================= SESSION =================
if "page" not in st.session_state:
    # Check if a page is specified in the URL query parameters
    qp = st.query_params
    if "page" in qp:
        st.session_state.page = qp["page"]
    else:
        st.session_state.page = "home"

if "current_user" not in st.session_state:
    st.session_state.current_user = None


# ================= SIDEBAR NAVIGATION =============
with st.sidebar:
    st.title(" Navigation")
    
    if st.button(" Home"):
        st.session_state.page = "home"
        st.query_params["page"] = "home"
        st.rerun()

    st.divider()
    st.subheader(" Direct Access")
    
    st.markdown("""
    - [Student Login](?page=student_login)
    - [HOD Login](?page=hod_login)
    - [Faculty Login](?page=faculty_login)
    - [Principal Login](?page=principal_login)
    """)
    
    if st.session_state.current_user:
        st.divider()
        st.write(f"Logged in as: **{st.session_state.current_user.get('role', 'User').capitalize()}**")
        if st.button(" Logout", key="sidebar_logout"):
            st.session_state.clear()
            st.query_params.clear()
            st.session_state.page = "home"
            st.rerun()


# ================= BACKGROUND =============
def set_background(image_file):
    import base64, os

    # Resolve to absolute path so it works regardless of working directory
    if not os.path.isabs(image_file):
        image_file = os.path.join(BASE_DIR, image_file)

    if os.path.exists(image_file):
        with open(image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        st.markdown(
            f"""
            <style>
            .stApp {{
                background:
                    linear-gradient(rgba(0,0,0,0.45), rgba(0,0,0,0.45)),
                    url("data:image/jpg;base64,{encoded}");
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
# ================= ACCOUNTS =================
HOD_ACCOUNTS = {
    "CSE": ("hodcse@gmail.com", "Cse@123"),
    "DS": ("hodds@gmail.com", "Ds@123"),
    "CS": ("hodcs@gmail.com", "Cs@123"),
    "AIML": ("hodaiml@gmail.com", "Aiml@123")
}


FACULTY_ACCOUNTS = {
    "CSE": {
        "Jhansirani": ("jhansirani@college.com", "Cse@123"),
        "Shai Saidabi": ("shaisaidabi@college.com", "Cse@123"),
        "Srilatha": ("srilatha@college.com", "Cse@123"),
        "Sreenivas": ("sreenivas@college.com", "Cse@123"),
        "Ramesh": ("ramesh.cse@college.com", "Cse@123"),
        "Kiran": ("kiran@college.com", "Cse@123"),
        "Mamatha": ("mamatha.cse@college.com", "Cse@123"),
        "Venkateshwarulu Surya": ("surya@college.com", "Cse@123"),
        "Madhuri": ("madhuri@college.com", "Cse@123"),
    },
    "DS": {
        "Yadhiya": ("yadhiya@college.com", "Ds@123"),
        "Sushma": ("sushma@college.com", "Ds@123"),
        "Ail Miskeen": ("ailmiskeen@college.com", "Ds@123"),
        "Priya": ("priya.ds@college.com", "Ds@123"),
        "Sneha": ("sneha@college.com", "Ds@123"),
    },
    "CS": {
        "Sandhya": ("sandhya@college.com", "Cs@123"),
        "Mamatha": ("mamatha.cs@college.com", "Cs@123"),
        "Nagesh": ("nagesh@college.com", "Cs@123"),
    },
    "AIML": {
        "Faizal": ("faizal@college.com", "Aiml@123"),
        "Suresh": ("suresh.aiml@college.com", "Aiml@123"),
        "Ramesh": ("ramesh.aiml@college.com", "Aiml@123"),
    }
}

PRINCIPAL = ("principal@gmail.com", "Principal@123")


# ================= HOME =================
def home():
    st.title("Student Authority Communication Portal")
    

    col1, col2, col3, col4 = st.columns(4)

    if col1.button("Student"):
        st.session_state.page = "student_login"
        st.query_params["page"] = "student_login"
        st.rerun()

    if col2.button("HOD"):
        st.session_state.page = "hod_login"
        st.query_params["page"] = "hod_login"
        st.rerun()

    if col3.button("Faculty"):
        st.session_state.page = "faculty_login"
        st.query_params["page"] = "faculty_login"
        st.rerun()

    if col4.button("Principal"):
        st.session_state.page = "principal_login"
        st.query_params["page"] = "principal_login"
        st.rerun()


# ================= STUDENT SIGNUP =================
def student_signup():
    st.subheader("Student Signup")

    roll = st.text_input("Roll Number").upper()
    year = st.selectbox("Year", ["1","2","3","4"])
    dept = st.selectbox("Department", ["CSE","AIML","DS","CS"])
    password = st.text_input("Password", type="password")

    email = roll.lower() + "@gmail.com" if roll else ""
    st.text_input("Generated Email", value=email, disabled=True)

    if st.button("Create Account"):

        pattern = r"^\d{2}N\d{2}[A-Z]\d{4}$"
        if not re.match(pattern, roll):
            st.warning("Invalid Roll Format")
            return

        success = add_student(roll, email, year, dept, password)

        st.session_state.page = "student_login"
        st.query_params["page"] = "student_login"
        st.rerun()


# ================= STUDENT LOGIN =================
def student_login():
    st.subheader("Student Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = get_user(email, password)
        if user:
            st.session_state.current_user = {
                "role":"student",
                "email":user[2],
                "department":user[3],
                "id":user[4]
            }
            st.session_state.page = "student_dashboard"
            st.query_params["page"] = "student_dashboard"
            st.rerun()
        else:
            st.error("Invalid Credentials")

    if st.button("Signup"):
        st.session_state.page = "student_signup"
        st.query_params["page"] = "student_signup"
        st.rerun()

    if st.button("Back"):
        st.session_state.page = "home"
        st.query_params["page"] = "home"
        st.rerun()


# ================= STUDENT DASHBOARD =================
def student_dashboard():
    if not st.session_state.current_user or st.session_state.current_user.get("role") != "student":
        st.warning("Please login first")
        st.session_state.page = "student_login"
        st.query_params["page"] = "student_login"
        st.rerun()
        return

    st.title("Student Dashboard")

    rows = get_issues("student", email=st.session_state.current_user["email"])

    # ================= NO COMPLAINTS =================
    if not rows:
        st.info("You have not raised any complaints yet.")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Raise Issue"):
                st.session_state.page = "raise_issue"
                st.query_params["page"] = "raise_issue"
                st.rerun()

        with col2:
            if st.button("Back"):
                st.session_state.page = "home"
                st.query_params["page"] = "home"
                st.rerun()

        return

    # ================= DATAFRAME =================
    df = pd.DataFrame(
        rows,
        columns=["ID","Category","Description","Status","Attachment","Created At"]
    )

    df.index = df.index + 1

    # ================= METRICS =================
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Complaints", len(df))
    col2.metric("Pending", len(df[df["Status"] == "Pending"]))
    col3.metric("Resolved", len(df[df["Status"] == "Resolved"]))

    st.divider()

    # ================= PIE CHART =================
    st.subheader("Category Distribution (Pie Chart)")
    fig1, ax1 = plt.subplots()
    df["Category"].value_counts().plot.pie(
        autopct="%1.1f%%",
        ax=ax1
    )
    ax1.set_ylabel("")
    st.pyplot(fig1)

    # ================= DONUT CHART =================
    st.subheader("Status Distribution (Donut Chart)")
    fig2, ax2 = plt.subplots()
    df["Status"].value_counts().plot.pie(
        autopct="%1.1f%%",
        wedgeprops=dict(width=0.4),
        ax=ax2
    )
    ax2.set_ylabel("")
    st.pyplot(fig2)

    st.divider()

    # ================= COMPLAINT HISTORY =================
    st.subheader("Complaint History")
    st.dataframe(df)

    st.divider()

    # ================= ACTION BUTTONS =================
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Raise Issue"):
            st.session_state.page = "raise_issue"
            st.rerun()

    with col2:
        if st.button("Back"):
            st.session_state.page = "home"
            st.rerun()
   
    with col3:
        if st.button("Logout"):
            st.session_state.clear()
            st.query_params.clear()
            st.session_state.page = "home"
            st.rerun()
# ================= RAISE ISSUE =================
def raise_issue():
    if not st.session_state.current_user or st.session_state.current_user.get("role") != "student":
        st.warning("Please login as a student first")
        st.session_state.page = "student_login"
        st.query_params["page"] = "student_login"
        st.rerun()
        return

    st.subheader("Raise Complaint")

    category = st.selectbox("Category", ["General","Academic","Sports","Placements"])
    text = st.text_area("Describe Issue")

    # 📎 File Upload
    uploaded_file = st.file_uploader("Upload Attachment", type=["png","jpg","jpeg","pdf"])

    if st.button("Submit"):

        if text.strip() == "":
            st.warning("Describe issue")
            return

        # 🔴 Attachment mandatory for General & Sports
        if category in ["General", "Sports"] and uploaded_file is None:
            st.warning("Attachment is required for this category")
            return

        # Convert file to binary
        file_data = None
        if uploaded_file is not None:
            file_data = uploaded_file.read()

        add_issue(
            category,
            text.strip(),  # 🔥 Save raw text for the student dashboard
            st.session_state.current_user["department"],
            st.session_state.current_user["email"],
            file_data   # 🔥 store file
        )

        st.success("Submitted Successfully")
        st.session_state.page = "student_dashboard"
        st.rerun()


# ================= HOD LOGIN =================
def hod_login():
    st.subheader("HOD Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        for dept,(e,p) in HOD_ACCOUNTS.items():
            if email==e and password==p:
                st.session_state.current_user = {"role":"hod","department":dept}
                st.session_state.page="hod_dashboard"
                st.query_params["page"] = "hod_dashboard"
                st.rerun()
                return
        st.error("Invalid Credentials")


def hod_dashboard():
    if not st.session_state.current_user or st.session_state.current_user.get("role") != "hod":
        st.warning("Please login first")
        st.session_state.page = "hod_login"
        st.query_params["page"] = "hod_login"
        st.rerun()
        return

    dept = st.session_state.current_user["department"]
    # ✅ KEEP COLLEGE BG ONLY
    st.title("HOD Dashboard")
    rows = get_issues("hod", department=dept)

    if not rows:
        st.info("No complaints available.")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Back"):
                st.session_state.page = "home"
                st.query_params["page"] = "home"
                st.rerun()

        with col2:
            if st.button("Logout"):
                st.session_state.clear()
                st.query_params.clear()
                st.session_state.page = "home"
                st.rerun()
        return

    df = pd.DataFrame(
        rows,
        columns=[
            "ID","Category","Description",
            "Status","Student ID",
            "Attachment","Created At",
            "Assigned Email", "Forwarded To"
        ]
    )
    
    df.index = df.index + 1

    # ================= METRICS =================
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Complaints", len(df))
    col2.metric("Pending", len(df[df["Status"] == "Pending"]))
    col3.metric("Resolved", len(df[df["Status"] == "Resolved"]))

    st.divider()

    # ================= CHARTS =================
    st.subheader("📊 Complaint Analysis")

    col1, col2 = st.columns(2)

    #  Pie Chart (Category)
    with col1:
        st.subheader("Category Distribution")
        fig1, ax1 = plt.subplots()
        df["Category"].value_counts().plot.pie(
            autopct="%1.1f%%",
            ax=ax1
        )
        ax1.set_ylabel("")
        st.pyplot(fig1)

    #  Donut Chart (Status)
    with col2:
        st.subheader("Status Distribution")
        fig2, ax2 = plt.subplots()
        df["Status"].value_counts().plot.pie(
            autopct="%1.1f%%",
            wedgeprops=dict(width=0.4),
            ax=ax2
        )
        ax2.set_ylabel("")
        st.pyplot(fig2)

    st.divider()

    # 🔷 Bar Chart
    st.subheader("Complaints by Category")
    st.bar_chart(df["Category"].value_counts())

    st.divider()

    # ================= TABLE =================
    st.subheader("Department Complaint History")
    st.dataframe(df.drop(columns=["Assigned Email"]))

    st.divider()

    # ================= ISSUE SELECTION =================
    pending_df = df[df["Status"] == "Pending"]
    
    if not pending_df.empty:
        issue_id = st.selectbox("Select Issue ID", pending_df["ID"])
        selected_row = pending_df[pending_df["ID"] == issue_id].iloc[0]
        
        already_assigned_faculty = pd.notna(selected_row["Assigned Email"])
        already_forwarded_principal = selected_row["Forwarded To"] == "principal"

        # ✅ ATTACHMENT
        attachment = selected_row["Attachment"]

        if attachment:
            st.download_button(
                "Download Attachment",
                data=attachment,
                file_name=f"issue_{issue_id}.pdf"
            )

        # ================= FORWARD SECTION =================
        col1, col2 = st.columns(2)

        with col1:
            if not already_assigned_faculty:
                faculty_list = FACULTY_ACCOUNTS.get(dept, {})
                faculty_name = st.selectbox(
                    f"Select Faculty for Issue {issue_id}",
                    list(faculty_list.keys()),
                    key=f"fac_sel_{issue_id}"
                )
                faculty_email = faculty_list[faculty_name][0]
                if st.button(f"Assign to Faculty - {issue_id}"):
                    forward_issue(issue_id, faculty_email, "faculty")
                    st.success("Assigned to Faculty")
                    st.rerun()
            else:
                st.info("Already assigned to Faculty.")

        with col2:
            if not already_forwarded_principal:
                if st.button(f"Forward to Principal - {issue_id}"):
                    forward_issue(issue_id, "principal@gmail.com", "principal")
                    st.success("Forwarded to Principal")
                    st.rerun()
            else:
                st.info("Already forwarded to Principal.")

        # ================= RESOLVE =================
        if st.button("Mark as Resolved"):
            mark_issue_resolved(issue_id)
            st.success("Issue marked as resolved")
            st.rerun()
    else:
        st.success("All department complaints are currently resolved! 🎉")

    st.divider()

    # ================= NAVIGATION =================
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Back"):
            st.session_state.page = "home"
            st.query_params["page"] = "home"
            st.rerun()

    with col2:
        if st.button("Logout"):
            st.session_state.clear()
            st.query_params.clear()
            st.session_state.page = "home"
            st.rerun()

def faculty_login():
    st.title("Faculty Login")

    email = st.text_input("Faculty Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        for dept in FACULTY_ACCOUNTS:
            for name, (fac_email, fac_password) in FACULTY_ACCOUNTS[dept].items():

                if email == fac_email and password == fac_password:
                    st.session_state.current_user = {
                        "role": "faculty",
                        "email": email,
                        "name": name,
                        "department": dept
                    }
                    st.session_state.page = "faculty_dashboard"
                    st.query_params["page"] = "faculty_dashboard"
                    st.rerun()
                    return

        st.error("Invalid Faculty Credentials")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Back"):
            st.session_state.page = "home"
            st.rerun()

    with col2:
        if st.button("Clear"):
            st.rerun()
# ================= FACULTY DASHBOARD =================
def faculty_dashboard():
    if not st.session_state.current_user or st.session_state.current_user.get("role") != "faculty":
        st.warning("Please login first")
        st.session_state.page = "faculty_login"
        st.query_params["page"] = "faculty_login"
        st.rerun()
        return

    st.title(f"Faculty Dashboard - {st.session_state.current_user['name']}")

    email = st.session_state.current_user["email"]
    rows = get_issues("faculty", email=email)

    if not rows:
        st.info("No complaints available.")
        if st.button("Back"):
            st.session_state.page = "home"
            st.rerun()
        return

    df = pd.DataFrame(
        rows,
        columns=["ID","Category","Description",
                 "Status","Student ID","Attachment","Created At"]
    )
    
    df.index = df.index + 1

    # ===== METRICS =====
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Assigned", len(df))
    col2.metric("Pending", len(df[df["Status"] == "Pending"]))
    col3.metric("Resolved", len(df[df["Status"] == "Resolved"]))

    st.divider()

    # ===== CHARTS =====
    st.subheader("Category Distribution")
    st.bar_chart(df["Category"].value_counts())

    # ✅ ADDED STATUS CHART
    st.subheader("Status Distribution")
    st.bar_chart(df["Status"].value_counts())

    st.divider()

    st.subheader("Complaint History")
    st.dataframe(df)

    # ===== SELECT ISSUE =====
    pending_df = df[df["Status"] == "Pending"]
    if not pending_df.empty:
        issue_id = st.selectbox("Select Issue to Resolve", pending_df["ID"])

        # ✅ GET ATTACHMENT
        selected_row = pending_df[pending_df["ID"] == issue_id].iloc[0]
        attachment = selected_row["Attachment"]

        # ✅ SHOW ATTACHMENT
        if attachment:
            st.download_button(
                "Download Attachment",
                data=attachment,
                file_name=f"issue_{issue_id}.pdf"
            )

        # ===== ACTIONS =====
        if st.button("Mark as Resolved"):
            mark_issue_resolved(issue_id)
            st.success("Issue resolved successfully")
            st.rerun()
    else:
        st.success("You have resolved all your assigned complaints! Great job! 🌟")

    if st.button("Logout"):
        st.session_state.clear()
        st.query_params.clear()
        st.session_state.page = "home"
        st.rerun()


# ================= PRINCIPAL LOGIN =================
def principal_login():
    st.title("Principal Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if email == PRINCIPAL[0] and password == PRINCIPAL[1]:
            st.session_state.current_user = {"role": "principal"}
            st.session_state.page = "principal_dashboard"
            st.query_params["page"] = "principal_dashboard"
            st.rerun()
        else:
            st.error("Invalid Credentials")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Back"):
            st.session_state.page = "home"
            st.rerun()

    with col2:
        if st.button("Clear"):
            st.rerun()


# ================= PRINCIPAL DASHBOARD =================
def principal_dashboard():
    if not st.session_state.current_user or st.session_state.current_user.get("role") != "principal":
        st.warning("Please login first")
        st.session_state.page = "principal_login"
        st.query_params["page"] = "principal_login"
        st.rerun()
        return

    st.title("Principal Dashboard")

    rows = get_issues("principal")
    if not rows:
        st.info("No complaints available.")
        if st.button("Back"):
            st.session_state.page = "home"
            st.rerun()
        return

    df = pd.DataFrame(
        rows,
        columns=["ID","Department","Category",
                 "Description","Status",
                 "Student ID","Attachment","Created At"]
    )
    
    df.index = df.index + 1

    # ===== METRICS =====
    col1, col2 = st.columns(2)
    col1.metric("Total Forwarded Issues", len(df))
    col2.metric("Pending", len(df[df["Status"]=="Pending"]))

    st.divider()

    # ===== CHARTS =====
    st.subheader("Complaints by Department")
    st.bar_chart(df["Department"].value_counts())

    st.subheader("Complaints by Category")
    st.bar_chart(df["Category"].value_counts())

    st.subheader("Status Distribution")
    st.bar_chart(df["Status"].value_counts())

    # ✅ ADDED PIE CHART (for consistency)
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    df["Category"].value_counts().plot.pie(autopct="%1.1f%%", ax=ax)
    ax.set_ylabel("")
    st.pyplot(fig)

    st.divider()

    # ===== AI TEXT SUMMARIZATION =====
    st.subheader("AI Complaint Summary")

    descriptions = df["Description"].tolist()

    if descriptions:
        summary = generate_ai_summary(descriptions)
        st.success(summary)
    else:
        st.info("No descriptions available for summary.")

    st.divider()

    # ===== FULL TABLE =====
    st.subheader("Forwarded Complaints")
    st.dataframe(df)

    # ===== SELECT ISSUE =====
    pending_df = df[df["Status"] == "Pending"]
    if not pending_df.empty:
        issue_id = st.selectbox("Select Issue ID to Resolve", pending_df["ID"])

        # ✅ GET ATTACHMENT
        selected_row = pending_df[pending_df["ID"] == issue_id].iloc[0]
        attachment = selected_row["Attachment"]

        # ✅ SHOW ATTACHMENT
        if attachment:
            st.download_button(
                "Download Attachment",
                data=attachment,
                file_name=f"issue_{issue_id}.pdf"
            )

        # ===== ACTIONS =====
        if st.button("Mark as Resolved"):
            mark_issue_resolved(issue_id)
            st.success("Issue marked as resolved")
            st.rerun()
    else:
        st.success("All forwarded complaints are currently resolved! ✨")

    if st.button("Logout"):
        st.session_state.clear()
        st.query_params.clear()
        st.session_state.page = "home"
        st.rerun()

# ================= ROUTER =================
# Call once globally — runs on every Streamlit render regardless of page
set_background("background.jpg")

page_map = {
    "home": home,
    "student_login": student_login,
    "student_signup": student_signup,
    "student_dashboard": student_dashboard,
    "raise_issue": raise_issue,
    "hod_login": hod_login,
    "hod_dashboard": hod_dashboard,
    "faculty_login": faculty_login,
    "faculty_dashboard": faculty_dashboard,
    "principal_login": principal_login,
    "principal_dashboard": principal_dashboard
}
page_map.get(st.session_state.page, home)()
import hashlib
import sqlite3
import pandas as pd
import streamlit as st

from database.manage_db import (
    connect,
    get_students,
    get_subjects,
    add_student,
    update_student,
    save_subject
)

from database.teacher_auth import authenticate_teacher


st.set_page_config(
    page_title="Student Performance AI",
    page_icon="🎓",
    layout="wide"
)
if "teacher" not in st.session_state:

    st.markdown(
        """
        <style>

        .stApp {
            background: linear-gradient(
                135deg,
                #E0E7FF,
                #F8FAFC,
                #DBEAFE
            );
        }

        .block-container {
            max-width: 520px;
            padding-top: 65px;
            padding-bottom: 40px;
        }

        h1 {
            text-align: center;
            color: #172B54 !important;
            font-size: 34px !important;
            font-weight: 750 !important;
        }

        h2 {
            text-align: center;
            color: #253C73 !important;
            font-size: 25px !important;
        }

        div[data-testid="stForm"] {
            background-color: white;
            padding: 30px;
            border-radius: 22px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 15px 40px rgba(30, 58, 138, 0.12);
        }

        div[data-testid="stForm"] label {
            color: #253C73 !important;
            font-weight: 600;
        }

        div[data-baseweb="input"] {
            background-color: #F8FAFC;
            border-radius: 10px;
            border: 1px solid #CBD5E1;
        }

        div[data-baseweb="input"] input {
            color: #172B54 !important;
        }

        div[data-testid="stFormSubmitButton"] button {
            width: 100%;
            background-color: #253C73;
            color: white;
            border-radius: 10px;
            border: none;
            font-weight: 600;
            min-height: 48px;
        }

        div[data-testid="stFormSubmitButton"] button:hover {
            background-color: #1D4ED8;
            color: white;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
if "teacher" in st.session_state:

   st.markdown(
        """
        <style>

        .stApp {
            background-color: #F3F6FC;
        }

        .block-container {
            padding-top: 3rem;
            padding-bottom: 3rem;
            max-width: 1350px;
        }

        h1 {
            color: #172B54 !important;
            font-size: 36px !important;
            font-weight: 750 !important;
        }

        h2, h3 {
            color: #253C73 !important;
        }

        /* Sidebar */

        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #172B54,
                #253C73
            );
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span {
            color: #FFFFFF !important;
        }

        section[data-testid="stSidebar"]
        label:has(input:checked) {
            background-color: #3B5285;
            border-radius: 8px;
            padding: 8px;
        }

        section[data-testid="stSidebar"] button {
            background-color: #3B5285;
            color: white;
            border: 1px solid #64748B;
            border-radius: 10px;
        }

        /* Performance Cards */

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            padding: 24px;
            border-radius: 16px;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #3B82F6;
            box-shadow: 0 5px 15px rgba(30, 58, 138, 0.08);
        }

        div[data-testid="stMetricLabel"] {
            color: #64748B !important;
            font-weight: 600;
        }

        div[data-testid="stMetricValue"] {
            color: #172B54 !important;
            font-weight: 700;
        }

        /* Tables */

        div[data-testid="stDataFrame"] {
            background-color: white;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(30, 58, 138, 0.06);
        }

        /* Buttons */

        div[data-testid="stMain"] button[kind="primary"] {
            background-color: #253C73;
            color: #FFFFFF;
            border-radius: 10px;
            border: none;
            font-weight: 600;
        }

        /* Forms */

        div[data-testid="stForm"] {
            background-color: #FFFFFF;
            padding: 24px;
            border-radius: 16px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 5px 15px rgba(30, 58, 138, 0.06);
        }

        </style>
        """,
        unsafe_allow_html=True
    )

st.title("🎓 Student Performance AI")


# =========================
# TEACHER LOGIN
# =========================

if "teacher" not in st.session_state:

    st.header("Teacher Login")
    st.write("Sign in to manage your assigned section.")

    with st.form("teacher_login", clear_on_submit=True):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        login = st.form_submit_button(
            "Login",
            type="primary"
        )

    if login:

        try:

            teacher = authenticate_teacher(
                username,
                password
            )

            if teacher:

                st.session_state.clear()
                st.session_state["teacher"] = teacher
                st.rerun()

            else:

                st.error("Invalid username or password.")

        except sqlite3.Error:

            st.error(
                "Unable to sign in. Please contact the administrator."
            )

    st.stop()


# =========================
# VERIFY TEACHER ACCOUNT
# =========================

logged_in_teacher = st.session_state["teacher"]

try:

    with connect() as conn:

        account = conn.execute(
            """
            SELECT t.username, t.display_name, t.section_id
            FROM teachers t
            JOIN sections s ON t.section_id = s.section_id
            WHERE t.username = ?
            """,
            (logged_in_teacher["username"],)
        ).fetchone()

except sqlite3.Error:

    st.error("Unable to verify your account.")
    st.stop()


if (
    account is None
    or account["section_id"] != logged_in_teacher["section_id"]
):

    st.session_state.clear()
    st.rerun()


teacher = dict(account)

section_id = teacher["section_id"]


# =========================
# SIDEBAR AND LOGOUT
# =========================

st.sidebar.header(teacher["display_name"])

st.sidebar.caption(f"Section: {section_id}")

if st.sidebar.button("Logout"):

    st.session_state.clear()
    st.rerun()


st.sidebar.divider()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Page",
    [
        "Dashboard",
        "Add Student",
        "Update Student",
        "Add / Update Subject",
        "Bulk Upload"
    ]
)


# =========================
# SELECT STUDENT
# =========================

def select_student(key):

    students = get_students(section_id)

    if not students:

        st.info(
            f"No students in Section {section_id} yet. "
            "Use Bulk Upload or Add Student to add records."
        )

        st.stop()

    lookup = {
        s["student_id"]: s for s in students
    }

    selected_id = st.selectbox(
        "Select Student",
        options=list(lookup.keys()),
        format_func=lambda sid: (
            f"{sid} - {lookup[sid]['name']}"
        ),
        key=key
    )

    return lookup[selected_id]


# =========================
# DASHBOARD
# =========================

if page == "Dashboard":

    student = select_student("dashboard_student")

    student_id = student["student_id"]

    st.header(student["name"])

    st.caption(
        f"Student ID: {student_id} | "
        f"Semester: {student['semester']} | "
        f"Section: {section_id}"
    )

    records = get_subjects(student_id, section_id)

    if not records:

        st.info(
            "No subjects added. Please add subjects first."
        )

        st.stop()

    df = pd.DataFrame(records)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Marks",
        f"{df['marks'].mean():.2f}"
    )

    col2.metric(
        "Average Attendance",
        f"{df['attendance'].mean():.2f}%"
    )

    col3.metric(
        "Total Subjects",
        len(df)
    )

    st.subheader("Subject-wise Performance")

    display_df = df[
        ["subject", "marks", "attendance"]
    ].copy()

    display_df["Status"] = display_df.apply(
        lambda row: "Needs Improvement"
        if row["marks"] < 60 or row["attendance"] < 75
        else "Meets Criteria",
        axis=1
    )

    display_df = display_df.rename(columns={
        "subject": "Subject",
        "marks": "Marks",
        "attendance": "Attendance (%)"
    })

    st.dataframe(
        display_df,
        hide_index=True
    )

    st.bar_chart(
        display_df,
        x="Subject",
        y=["Marks", "Attendance (%)"],
        stack=False
    )

    if st.button(
        "Generate AI Report",
        type="primary"
    ):

        st.session_state.pop(
            "analysis_result",
            None
        )

        with st.spinner(
            "Three AI agents are working..."
        ):

            try:

                from agents.workflow import analyze_student

                result = analyze_student(
                    student_id,
                    section_id
                )

                if "error" in result:

                    st.error(result["error"])

                else:

                    st.session_state["analysis_result"] = result

            except Exception as error:

                st.error(str(error))

    result = st.session_state.get("analysis_result")

    if result:

        report_student = result["data"]["student"]

        if (
            report_student["student_id"] == student_id
            and report_student.get("section_id") == section_id
        ):

            tab1, tab2, tab3 = st.tabs([
                "Performance Analysis",
                "Study Recommendations",
                "Final Report"
            ])

            with tab1:

                st.markdown(result["analysis"])

            with tab2:

                st.markdown(result["recommendations"])

            with tab3:

                st.markdown(result["report"])

                st.download_button(
                    "Download Report",
                    data=result["report"],
                    file_name=(
                        f"section_{section_id}_student_"
                        f"{student_id}_report.md"
                    ),
                    mime="text/markdown"
                )


# =========================
# ADD STUDENT
# =========================

elif page == "Add Student":

    st.header("Add New Student")

    with st.form("add_student_form"):

        student_id = st.number_input(
            "Student ID",
            min_value=1,
            step=1
        )

        name = st.text_input("Full Name")

        semester = st.number_input(
            "Semester",
            min_value=1,
            step=1
        )

        submitted = st.form_submit_button(
            "Save Student"
        )

        if submitted:

            try:

                add_student(
                    int(student_id),
                    name,
                    int(semester),
                    section_id
                )

                st.session_state.pop(
                    "analysis_result",
                    None
                )

                st.success(
                    "Student added successfully!"
                )

            except sqlite3.IntegrityError:

                st.error(
                    "Unable to add student. Use a unique student ID."
                )

            except Exception as error:

                st.error(str(error))

    st.subheader(
        f"Section {section_id} Students"
    )

    st.dataframe(
        pd.DataFrame(
            get_students(section_id)
        ),
        hide_index=True
    )


# =========================
# UPDATE STUDENT
# =========================

elif page == "Update Student":

    st.header("Update Student Details")

    student = select_student("update_student")

    with st.form(f"update_{student['student_id']}"):

        name = st.text_input(
            "Full Name",
            value=student["name"]
        )

        semester = st.number_input(
            "Semester",
            min_value=1,
            value=int(student["semester"]),
            step=1
        )

        submitted = st.form_submit_button(
            "Update Student"
        )

        if submitted:

            try:

                update_student(
                    student["student_id"],
                    name,
                    int(semester),
                    section_id
                )

                st.session_state.pop(
                    "analysis_result",
                    None
                )

                st.success(
                    "Student updated successfully!"
                )

            except Exception as error:

                st.error(str(error))


# =========================
# ADD / UPDATE SUBJECT
# =========================

elif page == "Add / Update Subject":

    st.header("Manage Student Subjects")

    student = select_student("subject_student")

    student_id = student["student_id"]

    records = get_subjects(
        student_id,
        section_id
    )

    subject_lookup = {
        r["subject"]: r for r in records
    }

    action = st.radio(
        "Choose Action",
        [
            "Add New Subject",
            "Update Existing Subject"
        ],
        horizontal=True
    )

    if action == "Add New Subject":

        subject = st.text_input(
            "New Subject Name"
        )

        marks_value = 0.0

        attendance_value = 0.0

    else:

        if not records:

            st.info("No existing subjects.")
            st.stop()

        subject = st.selectbox(
            "Select Subject",
            list(subject_lookup.keys())
        )

        marks_value = float(
            subject_lookup[subject]["marks"]
        )

        attendance_value = float(
            subject_lookup[subject]["attendance"]
        )

    with st.form(
        f"subject_form_{student_id}_{action}_{subject}"
    ):

        marks = st.number_input(
            "Marks out of 100",
            min_value=0.0,
            max_value=100.0,
            value=marks_value
        )

        attendance = st.number_input(
            "Attendance %",
            min_value=0.0,
            max_value=100.0,
            value=attendance_value
        )

        submitted = st.form_submit_button(
            "Save Subject"
        )

        if submitted:

            try:

                existing_names = [
                    " ".join(r["subject"].split()).casefold()
                    for r in records
                ]

                if (
                    action == "Add New Subject"
                    and " ".join(subject.split()).casefold()
                    in existing_names
                ):

                    raise ValueError(
                        "Subject already exists. "
                        "Select Update Existing Subject."
                    )

                message = save_subject(
                    student_id,
                    subject,
                    marks,
                    attendance,
                    section_id
                )

                st.session_state.pop(
                    "analysis_result",
                    None
                )

                st.success(message)

            except Exception as error:

                st.error(str(error))

    st.subheader("Student Records")

    st.dataframe(
        pd.DataFrame(
            get_subjects(student_id, section_id)
        ),
        hide_index=True
    )


# =========================
# BULK STUDENT RECORD IMPORT
# =========================

elif page == "Bulk Upload":

    from database.bulk_import import (
        read_uploaded_file,
        validate_records,
        import_records
    )

    st.header("Import Student Records")

    st.write(
        f"Upload an Excel or CSV file for Section {section_id}."
    )

    uploaded_file = st.file_uploader(
        "Upload Excel or CSV File",
        type=["xlsx", "csv"]
    )

    if uploaded_file is not None:

        try:

            uploaded_file.seek(0)

            df = read_uploaded_file(uploaded_file)

            records = validate_records(df)

            st.subheader("Data Preview")

            st.dataframe(
                pd.DataFrame(records),
                hide_index=True
            )

            student_ids = {
                r["student_id"] for r in records
            }

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Students",
                len(student_ids)
            )

            col2.metric(
                "Total Records",
                len(records)
            )

            existing_ids = {
                s["student_id"]
                for s in get_students(section_id)
            }

            matching_ids = student_ids & existing_ids

            if matching_ids:

                st.warning(
                    f"{len(matching_ids)} existing student(s) "
                    "may have their records updated."
                )

            file_hash = hashlib.sha256(
                uploaded_file.getvalue()
            ).hexdigest()

            confirmed = st.checkbox(
                "I have reviewed the records and confirm the import.",
                key=f"confirm_{section_id}_{file_hash}"
            )

            if st.button(
                "Import Records",
                type="primary",
                disabled=not confirmed
            ):

                count = import_records(
                    records,
                    section_id
                )

                st.session_state.pop(
                    "analysis_result",
                    None
                )

                st.success(
                    f"{count} records imported successfully "
                    f"into Section {section_id}!"
                )

        except Exception as error:

            st.error(str(error))

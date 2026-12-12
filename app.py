import streamlit as st
import pandas as pd
import re
from pathlib import Path
from datetime import datetime, time
from io import BytesIO


# ==========================================
# ARROW COMPATIBILITY FIX
# ==========================================

# Preserve Streamlit's original dataframe display function.
_original_st_dataframe = st.dataframe


def arrow_safe_dataframe(data=None, *args, **kwargs):
    """
    Display a copy of the dataframe that is compatible
    with Streamlit's Arrow conversion.

    Mixed object columns, such as Level, are converted
    to pandas string dtype for display only.

    The original dataframe remains unchanged.
    """

    if isinstance(data, pd.DataFrame):

        display_data = data.copy()

        for column in display_data.columns:

            if pd.api.types.is_object_dtype(
                display_data[column].dtype
            ):

                display_data[column] = (
                    display_data[column].astype("string")
                )

        data = display_data

    return _original_st_dataframe(
        data,
        *args,
        **kwargs
    )


# Apply the compatibility fix to all dataframe displays.
st.dataframe = arrow_safe_dataframe


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).parent
LOGO_PATH = BASE_DIR / "assets" / "cbs_logo.png"

page_icon = str(LOGO_PATH) if LOGO_PATH.exists() else "📅"

st.set_page_config(
    page_title="CBS Timetable Validator",
    page_icon=page_icon,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CBS BRANDING AND CUSTOM CSS
# ==========================================

st.markdown("""
<style>

:root {
    --navy: #142B50;
    --red: #C62835;
    --white: #FFFFFF;
    --background: #F5F7FA;
    --grey: #68768A;
    --border: #E4E9F0;
}

.stApp {
    background-color: var(--background);
}

header[data-testid="stHeader"] {
    height: 3.5rem !important;
    min-height: 3.5rem !important;
    background-color: #FFFFFF !important;
    position: relative !important;
    z-index: 100 !important;
}

div[data-testid="stAppViewBlockContainer"] {
    padding-top: 3rem !important;
    padding-bottom: 2rem !important;
    max-width: 1500px;
}

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 2rem !important;
    max-width: 1500px;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background-color: var(--navy) !important;
    min-width: 270px !important;
}

section[data-testid="stSidebar"] > div {
    background-color: var(--navy) !important;
}

section[data-testid="stSidebar"] * {
    color: var(--white);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4 {
    color: var(--white) !important;
}

section[data-testid="stSidebar"] p {
    color: #E0E7F0;
}

section[data-testid="stSidebar"] hr {
    border-color: #52647D;
}

/* SIDEBAR NAVIGATION LINKS */

.sidebar-navigation {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 8px;
}

.sidebar-navigation a {
    display: block;
    color: #FFFFFF !important;
    text-decoration: none !important;
    padding: 11px 12px;
    border-radius: 7px;
    font-size: 14px;
    font-weight: 500;
    border-left: 3px solid transparent;
    transition: background-color 0.2s ease;
}

.sidebar-navigation a:hover {
    background-color: #29436A;
    border-left: 3px solid #C62835;
    color: #FFFFFF !important;
}

/* MAIN HEADINGS */

h1, h2, h3 {
    color: var(--navy) !important;
}

p, label {
    color: #374151;
}

/* CBS HEADER */

.brand-title {
    display: block !important;
    position: relative !important;
    z-index: 10 !important;
    color: var(--navy) !important;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.7px;
    line-height: 1.5 !important;
    margin-top: 10px;
    padding-top: 8px;
    padding-bottom: 4px;
    overflow: visible !important;
}

.brand-subtitle {
    color: var(--grey) !important;
    font-size: 14px;
    margin-top: 2px;
    line-height: 1.6;
}

.brand-line {
    height: 5px;
    width: 85px;
    background-color: var(--red);
    border-radius: 5px;
    margin-top: 15px;
    margin-bottom: 25px;
}

/* KPI CARDS */

div[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid var(--border);
    border-left: 4px solid var(--red);
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 3px 10px rgba(20,43,80,0.05);
}

div[data-testid="stMetricLabel"] {
    color: var(--grey) !important;
}

div[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-weight: 750;
}

/* CLICKABLE CLASH SUMMARY CARDS */

.clash-card-link {
    display: block;
    text-decoration: none !important;
    color: inherit !important;
    height: 100%;
}

.clash-card {
    background: #FFFFFF;
    border: 1px solid #E4E9F0;
    border-left: 5px solid #C62835;
    border-radius: 12px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 3px 10px rgba(20,43,80,0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.clash-card-link:hover .clash-card {
    transform: translateY(-3px);
    box-shadow: 0 6px 16px rgba(20,43,80,0.12);
    border-left-color: #142B50;
}

.clash-card-title {
    color: #68768A;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 9px;
}

.clash-card-value {
    color: #142B50;
    font-size: 30px;
    font-weight: 800;
    line-height: 1.2;
}

.clash-card-hint {
    color: #68768A;
    font-size: 11px;
    margin-top: 8px;
}

/* SECTION ANCHORS */

.section-anchor {
    display: block;
    position: relative;
    top: -80px;
    visibility: hidden;
    scroll-margin-top: 90px;
}

/* BUTTONS */

.stButton > button {
    background-color: var(--red);
    color: var(--white);
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton > button:hover {
    background-color: #A91F2B;
    color: var(--white);
}

/* FILE UPLOADER */

div[data-testid="stFileUploader"] {
    background: var(--white);
    border: 1px dashed var(--red);
    border-radius: 12px;
    padding: 18px;
}

/* DATA TABLE */

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
}

/* SECTION HEADINGS */

.section-label {
    color: var(--navy);
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 12px;
    margin-top: 10px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: var(--grey);
    font-size: 12px;
    padding: 25px;
    border-top: 1px solid var(--border);
    margin-top: 40px;
    line-height: 2;
}

.footer strong {
    color: var(--navy);
    font-size: 14px;
}

.footer .developer {
    color: var(--red);
    font-weight: 600;
}

/* RESPONSIVE HEADER */

@media (max-width: 768px) {

    .brand-title {
        font-size: 23px;
    }

    .brand-subtitle {
        font-size: 12px;
    }

    .clash-card {
        min-height: 110px;
        padding: 14px;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SIDEBAR
# ==========================================

with st.sidebar:

    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=170)

    else:
        st.markdown(
            """
            <div style="
                background:white;
                color:#142B50;
                padding:18px;
                border-radius:10px;
                text-align:center;
                font-size:30px;
                font-weight:800;
                letter-spacing:2px;">
                CBS
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### TIMETABLE VALIDATOR")
    st.caption("ACADEMIC SCHEDULING MANAGEMENT")
    st.divider()
    st.markdown("#### NAVIGATION")

    st.html("""
        <div class="sidebar-navigation">

            <a href="#dashboard">Dashboard</a>

            <a href="#upload-timetable">Upload Timetable</a>

            <a href="#room-clashes">Room Clashes</a>

            <a href="#lecturer-clashes">Lecturer Clashes</a>

            <a href="#student-group-clashes">
                Student Group Clashes
            </a>

            <a href="#data-quality">Data Quality</a>

            <a href="#programme-timetables">
                Programme Timetables
            </a>

            <a href="#reports">Reports</a>

        </div>
    """)

    st.divider()
    st.markdown("**SYSTEM INFORMATION**")
    st.caption("CBS Timetable Validator")
    st.caption("Under Development")
    st.caption("Version 1.0")


# ==========================================
# 4. MAIN HEADER
# ==========================================

st.html(
    '<div id="dashboard" class="section-anchor"></div>'
)

header_col1, header_col2 = st.columns(
    [5, 1],
    vertical_alignment="center"
)

with header_col1:

    st.markdown(
        '<div class="brand-title">'
        'CBS TIMETABLE VALIDATOR'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-subtitle">'
        'Timetable Management & Scheduling Intelligence'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-line"></div>',
        unsafe_allow_html=True
    )

with header_col2:

    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=125)

    else:
        st.markdown(
            """
            <div style="
                text-align:right;
                font-size:28px;
                font-weight:800;
                color:#142B50;">
                CBS
            </div>
            """,
            unsafe_allow_html=True
        )


st.markdown(
    "Welcome to the CBS scheduling validation dashboard. "
    "Upload your timetable to begin identifying potential scheduling issues."
)

st.divider()


# ==========================================
# 5. EXCEL UPLOAD
# ==========================================

st.html(
    '<div id="upload-timetable" class="section-anchor"></div>'
)

st.markdown(
    '<div class="section-label">'
    '01 | Upload Timetable'
    '</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Select your Excel timetable workbook",
    type=["xlsx"],
    help="Upload a CBS timetable in Excel format."
)


# ==========================================
# 6. REQUIRED EXCEL COLUMNS
# ==========================================

required_columns = [
    "Room",
    "Day",
    "Start",
    "End",
    "Programme",
    "Level",
    "Module",
    "Status",
    "Lecturer"
]


# ==========================================
# 7. TIME CONVERSION FUNCTIONS
# ==========================================

def convert_to_minutes(value):

    if pd.isna(value):
        return None

    if isinstance(value, (datetime, time, pd.Timestamp)):
        return value.hour * 60 + value.minute

    if isinstance(value, (int, float)):

        if 0 <= value < 1:
            return round(value * 1440)

        return None

    try:

        parsed = pd.to_datetime(str(value).strip())

        return parsed.hour * 60 + parsed.minute

    except (ValueError, TypeError):

        return None


def format_time(minutes):

    return (
        f"{minutes // 60:02d}:"
        f"{minutes % 60:02d}"
    )


def normalise_text(value):

    if pd.isna(value):
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value).strip()
    ).upper()


# ==========================================
# 8. ROOM CLASH DETECTION
# ==========================================

def detect_room_clashes(data):

    sessions = {}

    for index, row in data.iterrows():

        status = normalise_text(row["Status"])

        if status != "BOOKED":
            continue

        room = normalise_text(row["Room"])
        day = normalise_text(row["Day"])

        start = convert_to_minutes(row["Start"])
        end = convert_to_minutes(row["End"])

        module = normalise_text(row["Module"])
        lecturer = normalise_text(row["Lecturer"])

        if (
            not room
            or not day
            or start is None
            or end is None
            or start >= end
        ):
            continue

        session_key = (
            room,
            day,
            start,
            end,
            module,
            lecturer
        )

        if session_key not in sessions:

            sessions[session_key] = {

                "Room": row["Room"],
                "Day": row["Day"],
                "Start": start,
                "End": end,
                "Programme": row["Programme"],
                "Level": row["Level"],
                "Module": row["Module"],
                "Lecturer": row["Lecturer"],
                "Excel Row": index + 2

            }

    room_groups = {}

    for session in sessions.values():

        key = (
            normalise_text(session["Room"]),
            normalise_text(session["Day"])
        )

        room_groups.setdefault(key, []).append(session)

    clashes = []

    for (room, day), room_sessions in room_groups.items():

        room_sessions.sort(key=lambda x: x["Start"])

        for i in range(len(room_sessions)):

            for j in range(i + 1, len(room_sessions)):

                first = room_sessions[i]
                second = room_sessions[j]

                if (
                    first["Start"] < second["End"]
                    and second["Start"] < first["End"]
                ):

                    clashes.append({

                        "Room": first["Room"],
                        "Day": first["Day"],

                        "Session 1": (
                            f'{format_time(first["Start"])} - '
                            f'{format_time(first["End"])}'
                        ),

                        "Programme 1": first["Programme"],
                        "Level 1": first["Level"],
                        "Module 1": first["Module"],
                        "Lecturer 1": first["Lecturer"],
                        "Excel Row 1": first["Excel Row"],

                        "Session 2": (
                            f'{format_time(second["Start"])} - '
                            f'{format_time(second["End"])}'
                        ),

                        "Programme 2": second["Programme"],
                        "Level 2": second["Level"],
                        "Module 2": second["Module"],
                        "Lecturer 2": second["Lecturer"],
                        "Excel Row 2": second["Excel Row"]

                    })

    return pd.DataFrame(clashes)


# ==========================================
# 9. LECTURER CLASH DETECTION
# ==========================================

def detect_lecturer_clashes(data):

    sessions = {}

    for index, row in data.iterrows():

        status = normalise_text(row["Status"])

        if status != "BOOKED":
            continue

        lecturer = normalise_text(row["Lecturer"])
        day = normalise_text(row["Day"])

        room = normalise_text(row["Room"])
        module = normalise_text(row["Module"])

        start = convert_to_minutes(row["Start"])
        end = convert_to_minutes(row["End"])

        if (
            not lecturer
            or not day
            or start is None
            or end is None
            or start >= end
        ):
            continue

        session_key = (
            lecturer,
            day,
            room,
            start,
            end,
            module
        )

        if session_key not in sessions:

            sessions[session_key] = {

                "Lecturer": row["Lecturer"],
                "Day": row["Day"],
                "Room": row["Room"],
                "Start": start,
                "End": end,
                "Programme": row["Programme"],
                "Level": row["Level"],
                "Module": row["Module"],
                "Excel Row": index + 2

            }

    lecturer_groups = {}

    for session in sessions.values():

        key = (
            normalise_text(session["Lecturer"]),
            normalise_text(session["Day"])
        )

        lecturer_groups.setdefault(key, []).append(session)

    clashes = []

    for (lecturer, day), lecturer_sessions in lecturer_groups.items():

        lecturer_sessions.sort(key=lambda x: x["Start"])

        for i in range(len(lecturer_sessions)):

            for j in range(i + 1, len(lecturer_sessions)):

                first = lecturer_sessions[i]
                second = lecturer_sessions[j]

                if (
                    first["Start"] < second["End"]
                    and second["Start"] < first["End"]
                ):

                    clashes.append({

                        "Lecturer": first["Lecturer"],
                        "Day": first["Day"],

                        "Session 1": (
                            f'{format_time(first["Start"])} - '
                            f'{format_time(first["End"])}'
                        ),

                        "Room 1": first["Room"],
                        "Programme 1": first["Programme"],
                        "Level 1": first["Level"],
                        "Module 1": first["Module"],
                        "Excel Row 1": first["Excel Row"],

                        "Session 2": (
                            f'{format_time(second["Start"])} - '
                            f'{format_time(second["End"])}'
                        ),

                        "Room 2": second["Room"],
                        "Programme 2": second["Programme"],
                        "Level 2": second["Level"],
                        "Module 2": second["Module"],
                        "Excel Row 2": second["Excel Row"]

                    })

    return pd.DataFrame(clashes)


# ==========================================
# 10. STUDENT GROUP IDENTIFICATION
# ==========================================

def identify_student_groups(programme, level):

    programme_text = normalise_text(programme)
    level_text = normalise_text(level)

    groups = set()

    if not programme_text or not level_text:
        return groups

    is_buse_diploma = (
        "BUSE" in programme_text
        and "DIP" in programme_text
    )

    if is_buse_diploma:

        if re.search(r"ALL\s*4", programme_text):

            diploma_codes = {
                "L&S",
                "MM",
                "A&F",
                "BM"
            }

        else:

            diploma_codes = set()

            if re.search(r"L\s*&\s*S", programme_text):
                diploma_codes.add("L&S")

            if re.search(r"A\s*&\s*F", programme_text):
                diploma_codes.add("A&F")

            if re.search(
                r"(?<![A-Z0-9])MM(?![A-Z0-9])",
                programme_text
            ):
                diploma_codes.add("MM")

            if re.search(
                r"(?<![A-Z0-9])BM(?![A-Z0-9])",
                programme_text
            ):
                diploma_codes.add("BM")

        for code in diploma_codes:
            groups.add(("BUSE", code, level_text))

        if not diploma_codes:
            groups.add(
                ("BUSE_OTHER", programme_text, level_text)
            )

    else:

        groups.add(
            ("OTHER", programme_text, level_text)
        )

    return groups


def describe_student_group(group):

    group_type = group[0]

    if group_type == "BUSE":
        return f"BUSE {group[1]} | Level {group[2]}"

    if group_type == "BUSE_OTHER":
        return f"{group[1]} | Level {group[2]}"

    return f"{group[1]} | Level {group[2]}"


# ==========================================
# 11. STUDENT GROUP CLASH DETECTION
# ==========================================

def detect_student_group_clashes(data):

    sessions = {}

    for index, row in data.iterrows():

        status = normalise_text(row["Status"])

        if status != "BOOKED":
            continue

        room = normalise_text(row["Room"])
        day = normalise_text(row["Day"])
        module = normalise_text(row["Module"])

        start = convert_to_minutes(row["Start"])
        end = convert_to_minutes(row["End"])

        programme = row["Programme"]
        level = row["Level"]

        if (
            not day
            or start is None
            or end is None
            or start >= end
            or pd.isna(level)
            or not normalise_text(level)
        ):
            continue

        row_groups = identify_student_groups(
            programme,
            level
        )

        if not row_groups:
            continue

        session_key = (
            room,
            day,
            start,
            end,
            module
        )

        if session_key not in sessions:

            sessions[session_key] = {

                "Room": row["Room"],
                "Day": row["Day"],
                "Start": start,
                "End": end,
                "Module": row["Module"],
                "Programmes": set(),
                "Levels": set(),
                "Groups": set(),
                "Excel Rows": []

            }

        session = sessions[session_key]

        session["Groups"].update(row_groups)

        session["Programmes"].add(
            normalise_text(programme)
        )

        session["Levels"].add(
            normalise_text(level)
        )

        session["Excel Rows"].append(index + 2)

    day_groups = {}

    for session in sessions.values():

        day = normalise_text(session["Day"])

        day_groups.setdefault(day, []).append(session)

    clashes = []

    for day, day_sessions in day_groups.items():

        day_sessions.sort(key=lambda x: x["Start"])

        for i in range(len(day_sessions)):

            for j in range(i + 1, len(day_sessions)):

                first = day_sessions[i]
                second = day_sessions[j]

                time_overlap = (
                    first["Start"] < second["End"]
                    and second["Start"] < first["End"]
                )

                if not time_overlap:
                    continue

                overlapping_groups = (
                    first["Groups"].intersection(second["Groups"])
                )

                if not overlapping_groups:
                    continue

                group_labels = sorted(
                    describe_student_group(group)
                    for group in overlapping_groups
                )

                clashes.append({

                    "Day": first["Day"],

                    "Session 1": (
                        f'{format_time(first["Start"])} - '
                        f'{format_time(first["End"])}'
                    ),

                    "Room 1": first["Room"],

                    "Programme 1": ", ".join(
                        sorted(first["Programmes"])
                    ),

                    "Level 1": ", ".join(
                        sorted(first["Levels"])
                    ),

                    "Module 1": first["Module"],

                    "Excel Rows 1": ", ".join(
                        map(str, first["Excel Rows"])
                    ),

                    "Session 2": (
                        f'{format_time(second["Start"])} - '
                        f'{format_time(second["End"])}'
                    ),

                    "Room 2": second["Room"],

                    "Programme 2": ", ".join(
                        sorted(second["Programmes"])
                    ),

                    "Level 2": ", ".join(
                        sorted(second["Levels"])
                    ),

                    "Module 2": second["Module"],

                    "Excel Rows 2": ", ".join(
                        map(str, second["Excel Rows"])
                    ),

                    "Overlapping Student Groups": ", ".join(
                        group_labels
                    )

                })

    return pd.DataFrame(clashes)


# ==========================================
# 12. DATA QUALITY VALIDATION FUNCTIONS
# ==========================================

def is_missing(value):

    if pd.isna(value):
        return True

    return str(value).strip().lower() in [
        "",
        "nan",
        "none",
        "nat"
    ]


def detect_data_quality_issues(data):

    issues = []

    valid_days = {
        "MONDAY",
        "TUESDAY",
        "WEDNESDAY",
        "THURSDAY",
        "FRIDAY",
        "SATURDAY",
        "SUNDAY"
    }

    valid_statuses = {
        "BOOKED",
        "FREE"
    }

    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:

        return pd.DataFrame([{

            "Severity": "ERROR",
            "Issue": "Missing column",
            "Excel Row": "-",
            "Programme": "",
            "Level": "",
            "Module": "",
            "Room": "",
            "Day": "",
            "Start": "",
            "End": "",
            "Lecturer": "",
            "Details": (
                "The worksheet is missing the following "
                "required columns: "
                + ", ".join(missing_columns)
            )

        }])

    def add_issue(row, row_number, severity, issue, details):

        issues.append({

            "Severity": severity,
            "Issue": issue,
            "Excel Row": row_number,
            "Programme": row["Programme"],
            "Level": row["Level"],
            "Module": row["Module"],
            "Room": row["Room"],
            "Day": row["Day"],
            "Start": row["Start"],
            "End": row["End"],
            "Lecturer": row["Lecturer"],
            "Details": details

        })

    for index, row in data.iterrows():

        row_number = index + 2

        status = (
            normalise_text(row["Status"])
            if not is_missing(row["Status"])
            else ""
        )

        if not status:

            add_issue(
                row,
                row_number,
                "ERROR",
                "Missing status",
                "The timetable record has no status."
            )

        elif status not in valid_statuses:

            add_issue(
                row,
                row_number,
                "ERROR",
                "Invalid status",
                f"'{row['Status']}' is not BOOKED or FREE."
            )

        if status == "BOOKED":

            fields_to_check = [
                "Room",
                "Lecturer",
                "Programme",
                "Level",
                "Module"
            ]

            for field in fields_to_check:

                if is_missing(row[field]):

                    add_issue(
                        row,
                        row_number,
                        "ERROR",
                        f"Missing {field.lower()}",
                        (
                            f"A booked session must have "
                            f"a {field.lower()}."
                        )
                    )

        if is_missing(row["Day"]):

            if status == "BOOKED":

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Missing day",
                    "A booked session must have a day."
                )

        else:

            day = normalise_text(row["Day"])

            if day not in valid_days:

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Invalid day",
                    (
                        f"'{row['Day']}' is not a recognised "
                        "day of the week."
                    )
                )

        if status == "BOOKED":

            start = convert_to_minutes(row["Start"])
            end = convert_to_minutes(row["End"])

            if start is None:

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Invalid start time",
                    (
                        "The start time is missing or "
                        "cannot be interpreted."
                    )
                )

            elif not 0 <= start < 1440:

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Invalid start time",
                    "The start time is outside the valid daily time range."
                )

            if end is None:

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Invalid end time",
                    (
                        "The end time is missing or "
                        "cannot be interpreted."
                    )
                )

            elif not 0 <= end < 1440:

                add_issue(
                    row,
                    row_number,
                    "ERROR",
                    "Invalid end time",
                    "The end time is outside the valid daily time range."
                )

            if (
                start is not None
                and end is not None
                and 0 <= start < 1440
                and 0 <= end < 1440
            ):

                if start >= end:

                    add_issue(
                        row,
                        row_number,
                        "ERROR",
                        "Invalid time range",
                        (
                            "The end time must be later "
                            "than the start time."
                        )
                    )

    duplicate_data = data[required_columns].copy()

    for column in required_columns:

        if column in ["Start", "End"]:

            def normalise_time_for_duplicate(value):

                minutes = convert_to_minutes(value)

                if minutes is not None:
                    return str(minutes)

                return normalise_text(value)

            duplicate_data[column] = (
                duplicate_data[column].apply(
                    normalise_time_for_duplicate
                )
            )

        else:

            duplicate_data[column] = (
                duplicate_data[column].apply(
                    lambda value: (
                        ""
                        if is_missing(value)
                        else normalise_text(value)
                    )
                )
            )

    duplicate_mask = duplicate_data.duplicated(
        subset=required_columns,
        keep=False
    )

    duplicate_indices = duplicate_data.index[
        duplicate_mask
    ]

    for index in duplicate_indices:

        row = data.loc[index]

        matching_indices = duplicate_data.index[
            (
                duplicate_data
                == duplicate_data.loc[index]
            ).all(axis=1)
        ]

        row_numbers = [
            matching_index + 2
            for matching_index in matching_indices
        ]

        add_issue(
            row,
            index + 2,
            "WARNING",
            "Duplicate record",
            (
                "This exact timetable entry is repeated "
                "on Excel rows: "
                + ", ".join(map(str, row_numbers))
            )
        )

    return pd.DataFrame(issues)


# ==========================================
# 13. PROGRAMME TIMETABLE FILTERING
# ==========================================

PROGRAMME_CATEGORIES = [
    "ACCA",
    "CIMA",
    "CTH",
    "CIPS",
    "SFAAZ"
]


def get_programme_category(programme):

    programme_text = normalise_text(programme)

    if not programme_text:
        return None

    if "BUSE" in programme_text and "DIP" in programme_text:
        return "BUSE DIPLOMAS"

    for category in PROGRAMME_CATEGORIES:

        if re.search(
            rf"(?<![A-Z0-9]){category}(?![A-Z0-9])",
            programme_text
        ):
            return category

    return None


def get_buse_diploma_codes(programme):

    groups = identify_student_groups(programme, "TEMP")

    return {
        group[1]
        for group in groups
        if group[0] == "BUSE"
    }


def filter_programme_timetable(data, programme_category):

    """
    Return all timetable rows belonging to the selected
    programme category.

    Both BOOKED and FREE rows are retained.
    """

    mask = data["Programme"].apply(
        lambda value: (
            get_programme_category(value)
            == programme_category
        )
    )

    return data.loc[mask].copy()


def filter_buse_diploma_timetable(data, diploma_code, level):

    """
    Filter BUSE rows by individual diploma group and level.

    An All 4 entry is included for every diploma group
    because it applies to all four BUSE diploma programmes.
    """

    selected_level = normalise_text(level)

    matching_indices = []

    for index, row in data.iterrows():

        if get_programme_category(row["Programme"]) != "BUSE DIPLOMAS":
            continue

        row_level = normalise_text(row["Level"])

        if row_level != selected_level:
            continue

        diploma_codes = get_buse_diploma_codes(
            row["Programme"]
        )

        if diploma_code in diploma_codes:
            matching_indices.append(index)

    return data.loc[matching_indices].copy()


def create_programme_excel(data, sheet_name="Timetable"):

    """
    Create an Excel workbook for an individual programme.
    """

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        data.to_excel(
            writer,
            sheet_name=sheet_name[:31],
            index=False
        )

        worksheet = writer.sheets[sheet_name[:31]]

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column_cells in worksheet.columns:

            max_length = 0
            column_letter = column_cells[0].column_letter

            for cell in column_cells:

                cell_length = len(
                    str(cell.value)
                    if cell.value is not None
                    else ""
                )

                max_length = max(
                    max_length,
                    cell_length
                )

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max(max_length + 2, 12),
                45
            )

    output.seek(0)

    return output.getvalue()


# ==========================================
# 14. COMPREHENSIVE REPORT GENERATION
# ==========================================

def create_combined_report(
    room_clashes,
    lecturer_clashes,
    student_clashes,
    quality_results
):

    report_frames = []

    if not room_clashes.empty:

        room_report = room_clashes.copy()

        room_report.insert(0, "Issue Category", "Room Clash")
        room_report.insert(1, "Severity", "CONFLICT")
        room_report.insert(
            2,
            "Issue Description",
            "Overlapping booked sessions assigned to the same room."
        )

        report_frames.append(room_report)

    if not lecturer_clashes.empty:

        lecturer_report = lecturer_clashes.copy()

        lecturer_report.insert(0, "Issue Category", "Lecturer Clash")
        lecturer_report.insert(1, "Severity", "CONFLICT")
        lecturer_report.insert(
            2,
            "Issue Description",
            "A lecturer has overlapping booked sessions."
        )

        report_frames.append(lecturer_report)

    if not student_clashes.empty:

        student_report = student_clashes.copy()

        student_report.insert(
            0,
            "Issue Category",
            "Student Group Clash"
        )

        student_report.insert(1, "Severity", "CONFLICT")

        student_report.insert(
            2,
            "Issue Description",
            "The same student group has overlapping sessions."
        )

        report_frames.append(student_report)

    if not quality_results.empty:

        quality_report = quality_results.copy()

        quality_report.insert(
            0,
            "Issue Category",
            "Data Quality"
        )

        quality_report.insert(
            2,
            "Issue Description",
            quality_report["Issue"]
        )

        report_frames.append(quality_report)

    if report_frames:

        combined_report = pd.concat(
            report_frames,
            ignore_index=True,
            sort=False
        )

    else:

        combined_report = pd.DataFrame(
            columns=[
                "Issue Category",
                "Severity",
                "Issue Description"
            ]
        )

    return combined_report


def create_excel_report(
    room_clashes,
    lecturer_clashes,
    student_clashes,
    quality_results,
    df,
    workbook_name,
    selected_sheet
):

    room_count = len(room_clashes)
    lecturer_count = len(lecturer_clashes)
    student_count = len(student_clashes)

    if quality_results.empty:

        error_count = 0
        warning_count = 0

    else:

        error_count = int(
            (quality_results["Severity"] == "ERROR").sum()
        )

        warning_count = int(
            (quality_results["Severity"] == "WARNING").sum()
        )

    total_issues = (
        room_count
        + lecturer_count
        + student_count
        + error_count
        + warning_count
    )

    if (
        room_count
        + lecturer_count
        + student_count
        + error_count
    ) > 0:

        validation_status = "ISSUES DETECTED"

    elif warning_count > 0:

        validation_status = "REVIEW WARNINGS"

    else:

        validation_status = "PASSED"

    generated_at = datetime.now().strftime(
        "%d %B %Y, %H:%M"
    )

    summary_data = [

        {"Metric": "Validation Status", "Result": validation_status},
        {"Metric": "Source Workbook", "Result": workbook_name},
        {"Metric": "Worksheet", "Result": selected_sheet},
        {"Metric": "Report Generated", "Result": generated_at},
        {"Metric": "Total Timetable Records", "Result": len(df)},

        {
            "Metric": "Booked Sessions",
            "Result": int(
                (
                    df["Status"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                    .str.upper()
                    == "BOOKED"
                ).sum()
            )
        },

        {
            "Metric": "Free Slots",
            "Result": int(
                (
                    df["Status"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                    .str.upper()
                    == "FREE"
                ).sum()
            )
        },

        {"Metric": "Room Clashes", "Result": room_count},
        {"Metric": "Lecturer Clashes", "Result": lecturer_count},
        {"Metric": "Student Group Clashes", "Result": student_count},
        {"Metric": "Data Quality Errors", "Result": error_count},
        {"Metric": "Data Quality Warnings", "Result": warning_count},
        {"Metric": "Total Detected Issues", "Result": total_issues}

    ]

    summary_df = pd.DataFrame(summary_data)

    room_columns = [
        "Room", "Day", "Session 1",
        "Programme 1", "Level 1", "Module 1",
        "Lecturer 1", "Excel Row 1", "Session 2",
        "Programme 2", "Level 2", "Module 2",
        "Lecturer 2", "Excel Row 2"
    ]

    lecturer_columns = [
        "Lecturer", "Day", "Session 1",
        "Room 1", "Programme 1", "Level 1",
        "Module 1", "Excel Row 1", "Session 2",
        "Room 2", "Programme 2", "Level 2",
        "Module 2", "Excel Row 2"
    ]

    student_columns = [
        "Day", "Session 1", "Room 1",
        "Programme 1", "Level 1", "Module 1",
        "Excel Rows 1", "Session 2", "Room 2",
        "Programme 2", "Level 2", "Module 2",
        "Excel Rows 2", "Overlapping Student Groups"
    ]

    quality_columns = [
        "Severity", "Issue", "Excel Row",
        "Programme", "Level", "Module",
        "Room", "Day", "Start", "End",
        "Lecturer", "Details"
    ]

    room_export = room_clashes.reindex(columns=room_columns)
    lecturer_export = lecturer_clashes.reindex(columns=lecturer_columns)
    student_export = student_clashes.reindex(columns=student_columns)
    quality_export = quality_results.reindex(columns=quality_columns)

    combined_report = create_combined_report(
        room_clashes,
        lecturer_clashes,
        student_clashes,
        quality_results
    )

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary_df.to_excel(
            writer,
            sheet_name="Executive Summary",
            index=False
        )

        room_export.to_excel(
            writer,
            sheet_name="Room Clashes",
            index=False
        )

        lecturer_export.to_excel(
            writer,
            sheet_name="Lecturer Clashes",
            index=False
        )

        student_export.to_excel(
            writer,
            sheet_name="Student Group Clashes",
            index=False
        )

        quality_export.to_excel(
            writer,
            sheet_name="Data Quality",
            index=False
        )

        combined_report.to_excel(
            writer,
            sheet_name="All Issues",
            index=False
        )

        for worksheet in writer.sheets.values():

            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions

            for column_cells in worksheet.columns:

                max_length = 0
                column_letter = column_cells[0].column_letter

                for cell in column_cells:

                    try:

                        cell_length = len(
                            str(cell.value)
                            if cell.value is not None
                            else ""
                        )

                        max_length = max(
                            max_length,
                            cell_length
                        )

                    except Exception:
                        pass

                worksheet.column_dimensions[
                    column_letter
                ].width = min(
                    max(max_length + 2, 12),
                    45
                )

    output.seek(0)

    return output.getvalue(), combined_report


# ==========================================
# 15. PROCESS UPLOADED WORKBOOK
# ==========================================

if uploaded_file is not None:

    try:

        excel_file = pd.ExcelFile(uploaded_file)

        selected_sheet = st.selectbox(
            "Select worksheet",
            excel_file.sheet_names
        )

        df = pd.read_excel(
            uploaded_file,
            sheet_name=selected_sheet
        )

        df.columns = (
            df.columns.astype(str)
            .str.strip()
        )

        st.success(
            "Timetable successfully uploaded."
        )

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:

            st.error(
                f"Missing required columns: {missing_columns}"
            )

            st.info(
                "Please correct the Excel column headings "
                "before continuing."
            )

        else:

            # ==================================
            # CALCULATE VALIDATION RESULTS ONCE
            # ==================================

            room_clashes = detect_room_clashes(df)
            lecturer_clashes = detect_lecturer_clashes(df)
            student_clashes = detect_student_group_clashes(df)
            quality_results = detect_data_quality_issues(df)

            # ==================================
            # TIMETABLE OVERVIEW
            # ==================================

            st.markdown(
                '<div class="section-label">'
                '02 | Timetable Overview'
                '</div>',
                unsafe_allow_html=True
            )

            status = (
                df["Status"]
                .fillna("")
                .astype(str)
                .str.strip()
                .str.upper()
            )

            total_records = len(df)
            booked = int((status == "BOOKED").sum())
            free = int((status == "FREE").sum())
            other = total_records - booked - free

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Records", total_records)
            col2.metric("Booked Sessions", booked)
            col3.metric("Free Slots", free)
            col4.metric("Other Statuses", other)

            # ==================================
            # CLICKABLE CLASH SUMMARY CARDS
            # ==================================

            st.markdown(
                """
                <div style="
                    margin-top: 25px;
                    margin-bottom: 12px;
                    color: #142B50;
                    font-size: 16px;
                    font-weight: 700;">
                    Clash Detection Summary
                </div>
                """,
                unsafe_allow_html=True
            )

            card1, card2, card3 = st.columns(3)

            with card1:

                st.html(
                    f"""
                    <a class="clash-card-link" href="#room-clashes">
                        <div class="clash-card">
                            <div class="clash-card-title">
                                ROOM CLASHES
                            </div>
                            <div class="clash-card-value">
                                {len(room_clashes)}
                            </div>
                            <div class="clash-card-hint">
                                Click to view detected room conflicts
                            </div>
                        </div>
                    </a>
                    """
                )

            with card2:

                st.html(
                    f"""
                    <a class="clash-card-link" href="#lecturer-clashes">
                        <div class="clash-card">
                            <div class="clash-card-title">
                                LECTURER CLASHES
                            </div>
                            <div class="clash-card-value">
                                {len(lecturer_clashes)}
                            </div>
                            <div class="clash-card-hint">
                                Click to view detected lecturer conflicts
                            </div>
                        </div>
                    </a>
                    """
                )

            with card3:

                st.html(
                    f"""
                    <a class="clash-card-link" href="#student-group-clashes">
                        <div class="clash-card">
                            <div class="clash-card-title">
                                STUDENT GROUP CLASHES
                            </div>
                            <div class="clash-card-value">
                                {len(student_clashes)}
                            </div>
                            <div class="clash-card-hint">
                                Click to view detected student group conflicts
                            </div>
                        </div>
                    </a>
                    """
                )

            st.caption(
                "Select a clash card to jump to its detailed validation results."
            )

            # ==================================
            # DATA VALIDATION
            # ==================================

            st.markdown(
                '<div class="section-label">'
                '03 | Data Validation'
                '</div>',
                unsafe_allow_html=True
            )

            st.success(
                "All nine required timetable columns are available."
            )

            # ==================================
            # ROOM CLASH DETECTION
            # ==================================

            st.html(
                '<div id="room-clashes" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '04 | Room Clash Detection'
                '</div>',
                unsafe_allow_html=True
            )

            if room_clashes.empty:

                st.success(
                    "No room clashes detected. "
                    "All valid booked sessions have been checked."
                )

                st.metric("Room Clashes Detected", 0)

            else:

                st.error(
                    f"{len(room_clashes)} potential room "
                    f"clash(es) detected."
                )

                clash_col1, clash_col2 = st.columns(2)

                clash_col1.metric(
                    "Room Clashes Detected",
                    len(room_clashes)
                )

                clash_col2.metric(
                    "Affected Rooms",
                    room_clashes["Room"].nunique()
                )

                st.markdown("**Detected Room Conflicts**")

                st.dataframe(
                    room_clashes,
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = room_clashes.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Room Clash Report",
                    data=csv_data,
                    file_name="CBS_Room_Clash_Report.csv",
                    mime="text/csv"
                )

            st.caption(
                "Only booked sessions with valid room, day and "
                "time information are checked. Sessions that "
                "end exactly when another begins are not "
                "considered overlapping."
            )

            # ==================================
            # LECTURER CLASH DETECTION
            # ==================================

            st.html(
                '<div id="lecturer-clashes" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '05 | Lecturer Clash Detection'
                '</div>',
                unsafe_allow_html=True
            )

            if lecturer_clashes.empty:

                st.success(
                    "No lecturer clashes detected. "
                    "All valid booked sessions have been checked."
                )

                st.metric("Lecturer Clashes Detected", 0)

            else:

                st.error(
                    f"{len(lecturer_clashes)} potential lecturer "
                    f"clash(es) detected."
                )

                lecturer_col1, lecturer_col2 = st.columns(2)

                lecturer_col1.metric(
                    "Lecturer Clashes Detected",
                    len(lecturer_clashes)
                )

                lecturer_col2.metric(
                    "Affected Lecturers",
                    lecturer_clashes["Lecturer"].nunique()
                )

                st.markdown("**Detected Lecturer Conflicts**")

                st.dataframe(
                    lecturer_clashes,
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = lecturer_clashes.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Lecturer Clash Report",
                    data=csv_data,
                    file_name="CBS_Lecturer_Clash_Report.csv",
                    mime="text/csv"
                )

            st.caption(
                "Lecturer clashes are identified when the same "
                "lecturer is assigned to overlapping booked "
                "sessions on the same day, regardless of room. "
                "Repeated rows describing the same physical "
                "session are counted only once."
            )

            # ==================================
            # STUDENT GROUP CLASH DETECTION
            # ==================================

            st.html(
                '<div id="student-group-clashes" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '06 | Student Group Clash Detection'
                '</div>',
                unsafe_allow_html=True
            )

            if student_clashes.empty:

                st.success(
                    "No student group clashes detected. "
                    "No overlapping sessions were found "
                    "for the identified student groups."
                )

                st.metric("Student Group Clashes Detected", 0)

            else:

                st.error(
                    f"{len(student_clashes)} potential student "
                    f"group clash(es) detected."
                )

                student_col1, student_col2 = st.columns(2)

                student_col1.metric(
                    "Student Group Clashes Detected",
                    len(student_clashes)
                )

                student_col2.metric(
                    "Affected Days",
                    student_clashes["Day"].nunique()
                )

                st.markdown("**Detected Student Group Conflicts**")

                st.dataframe(
                    student_clashes,
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = student_clashes.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Student Group Clash Report",
                    data=csv_data,
                    file_name="CBS_Student_Group_Clash_Report.csv",
                    mime="text/csv"
                )

            st.caption(
                "Student group clashes are identified when "
                "overlapping booked sessions share at least "
                "one student group at the same level. BUSE "
                "diploma combinations are expanded into their "
                "individual diploma groups. Other programmes "
                "are identified using Programme and Level."
            )

            # ==================================
            # DATA QUALITY VALIDATION
            # ==================================

            st.html(
                '<div id="data-quality" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '07 | Data Quality Validation'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                "This stage checks the completeness, validity "
                "and consistency of the uploaded timetable."
            )

            if quality_results.empty:

                st.success(
                    "No data quality issues identified. "
                    "The timetable passed all current data quality checks."
                )

                quality_col1, quality_col2, quality_col3, quality_col4 = (
                    st.columns(4)
                )

                quality_col1.metric("Total Issues", 0)
                quality_col2.metric("Errors", 0)
                quality_col3.metric("Warnings", 0)
                quality_col4.metric("Affected Rows", 0)

            else:

                errors = quality_results[
                    quality_results["Severity"] == "ERROR"
                ]

                warnings = quality_results[
                    quality_results["Severity"] == "WARNING"
                ]

                affected_rows = quality_results["Excel Row"].nunique()

                quality_col1, quality_col2, quality_col3, quality_col4 = (
                    st.columns(4)
                )

                quality_col1.metric("Total Issues", len(quality_results))
                quality_col2.metric("Errors", len(errors))
                quality_col3.metric("Warnings", len(warnings))
                quality_col4.metric("Affected Rows", affected_rows)

                st.markdown("**Data Quality Results**")

                if not errors.empty:

                    st.error(
                        f"{len(errors)} data quality error(s) identified."
                    )

                    st.dataframe(
                        errors,
                        use_container_width=True,
                        hide_index=True
                    )

                if not warnings.empty:

                    st.warning(
                        f"{len(warnings)} data quality warning(s) identified."
                    )

                    st.dataframe(
                        warnings,
                        use_container_width=True,
                        hide_index=True
                    )

                csv_data = quality_results.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Data Quality Report",
                    data=csv_data,
                    file_name="CBS_Data_Quality_Report.csv",
                    mime="text/csv"
                )

            st.caption(
                "Missing room, lecturer, programme, level and module "
                "information is checked for booked sessions. "
                "Exact duplicates are identified by comparing all "
                "nine required columns. Different programme or "
                "student-group records are not treated as duplicates."
            )

            # ==================================
            # 08. INDIVIDUAL PROGRAMME TIMETABLES
            # ==================================

            st.html(
                '<div id="programme-timetables" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '08 | Individual Programme Timetables'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                "Download a separate timetable for an individual "
                "programme. BUSE diploma timetables can be filtered "
                "by both diploma programme and level."
            )

            st.divider()

            programme_options = [
                "ACCA",
                "CIMA",
                "CTH",
                "CIPS",
                "SFAAZ",
                "BUSE DIPLOMAS"
            ]

            available_categories = set(
                df["Programme"].apply(get_programme_category).dropna()
            )

            available_programmes = [
                programme
                for programme in programme_options
                if programme in available_categories
            ]

            if not available_programmes:

                st.warning(
                    "No recognised programme entries were found "
                    "in the uploaded worksheet."
                )

            else:

                programme_col1, programme_col2 = st.columns(2)

                with programme_col1:

                    selected_programme = st.selectbox(
                        "Select Programme",
                        available_programmes,
                        key="individual_timetable_programme"
                    )

                selected_timetable = pd.DataFrame()

                download_filename = ""
                download_label = ""

                # ----------------------------------
                # NORMAL PROGRAMME TIMETABLES
                # ----------------------------------

                if selected_programme != "BUSE DIPLOMAS":

                    selected_timetable = filter_programme_timetable(
                        df,
                        selected_programme
                    )

                    download_filename = (
                        f"CBS_{selected_programme}_Timetable.xlsx"
                    )

                    download_label = (
                        f"Download {selected_programme} Timetable"
                    )

                    st.markdown(
                        f"**{selected_programme} Timetable**"
                    )

                # ----------------------------------
                # BUSE DIPLOMA TIMETABLES
                # ----------------------------------

                else:

                    buse_codes = {
                        "L&S": "BUSE Diploma_L&S",
                        "MM": "BUSE Diploma_MM",
                        "A&F": "BUSE Diploma_A&F",
                        "BM": "BUSE Diploma_BM"
                    }

                    buse_col1, buse_col2 = st.columns(2)

                    with buse_col1:

                        selected_buse_code = st.selectbox(
                            "Select BUSE Diploma Programme",
                            list(buse_codes.keys()),
                            format_func=lambda code: buse_codes[code],
                            key="individual_buse_diploma"
                        )

                    # Determine levels available for this diploma.
                    available_buse_levels = set()

                    for _, row in df.iterrows():

                        if get_programme_category(
                            row["Programme"]
                        ) != "BUSE DIPLOMAS":
                            continue

                        row_groups = get_buse_diploma_codes(
                            row["Programme"]
                        )

                        if (
                            selected_buse_code in row_groups
                            and not is_missing(row["Level"])
                        ):

                            available_buse_levels.add(
                                str(row["Level"]).strip()
                            )

                    # Sort levels numerically where possible.
                    def level_sort_key(value):

                        numbers = re.findall(
                            r"\d+",
                            str(value)
                        )

                        if numbers:
                            return (
                                0,
                                tuple(int(number) for number in numbers)
                            )

                        return (1, str(value).upper())

                    sorted_buse_levels = sorted(
                        available_buse_levels,
                        key=level_sort_key
                    )

                    with buse_col2:

                        if sorted_buse_levels:

                            selected_buse_level = st.selectbox(
                                "Select Level",
                                sorted_buse_levels,
                                key="individual_buse_level"
                            )

                        else:

                            selected_buse_level = None

                    if selected_buse_level is not None:

                        selected_timetable = (
                            filter_buse_diploma_timetable(
                                df,
                                selected_buse_code,
                                selected_buse_level
                            )
                        )

                        download_filename = (
                            f"CBS_BUSE_Dip_{selected_buse_code}_"
                            f"Level_{selected_buse_level}.xlsx"
                        )

                        download_label = (
                            f"Download BUSE {selected_buse_code} "
                            f"Level {selected_buse_level} Timetable"
                        )

                        st.markdown(
                            f"**BUSE {selected_buse_code} | "
                            f"Level {selected_buse_level} Timetable**"
                        )

                    else:

                        st.warning(
                            "No levels were found for this BUSE diploma "
                            "programme in the uploaded worksheet."
                        )

                # ----------------------------------
                # DISPLAY AND DOWNLOAD SELECTED
                # TIMETABLE
                # ----------------------------------

                if not selected_timetable.empty:

                    # Sort timetable by day and start time.
                    day_order = {
                        "MONDAY": 1,
                        "TUESDAY": 2,
                        "WEDNESDAY": 3,
                        "THURSDAY": 4,
                        "FRIDAY": 5,
                        "SATURDAY": 6,
                        "SUNDAY": 7
                    }

                    selected_timetable = selected_timetable.copy()

                    selected_timetable["_Day Order"] = (
                        selected_timetable["Day"]
                        .apply(
                            lambda value: day_order.get(
                                normalise_text(value),
                                99
                            )
                        )
                    )

                    selected_timetable["_Start Order"] = (
                        selected_timetable["Start"]
                        .apply(convert_to_minutes)
                    )

                    selected_timetable = (
                        selected_timetable.sort_values(
                            by=[
                                "_Day Order",
                                "_Start Order",
                                "Room"
                            ],
                            na_position="last"
                        )
                        .drop(
                            columns=[
                                "_Day Order",
                                "_Start Order"
                            ]
                        )
                    )

                    st.success(
                        f"{len(selected_timetable)} timetable "
                        "record(s) found for this selection."
                    )

                    timetable_col1, timetable_col2, timetable_col3 = (
                        st.columns(3)
                    )

                    timetable_status = (
                        selected_timetable["Status"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                        .str.upper()
                    )

                    timetable_col1.metric(
                        "Total Records",
                        len(selected_timetable)
                    )

                    timetable_col2.metric(
                        "Booked Sessions",
                        int((timetable_status == "BOOKED").sum())
                    )

                    timetable_col3.metric(
                        "Free Slots",
                        int((timetable_status == "FREE").sum())
                    )

                    st.dataframe(
                        selected_timetable,
                        use_container_width=True,
                        hide_index=True
                    )

                    programme_excel = create_programme_excel(
                        selected_timetable,
                        sheet_name="Programme Timetable"
                    )

                    st.download_button(
                        label=download_label,
                        data=programme_excel,
                        file_name=download_filename,
                        mime=(
                            "application/vnd.openxmlformats-officedocument."
                            "spreadsheetml.sheet"
                        ),
                        use_container_width=True,
                        key="download_individual_programme_timetable"
                    )

                    st.caption(
                        "The downloaded Excel file contains the "
                        "selected programme's timetable records, "
                        "including both booked sessions and free slots. "
                        "The uploaded source workbook is not modified."
                    )

                elif (
                    selected_programme != "BUSE DIPLOMAS"
                    or selected_buse_level is not None
                ):

                    st.warning(
                        "No timetable records were found for this selection."
                    )

            # ==================================
            # 09. COMPREHENSIVE REPORTING
            # ==================================

            st.html(
                '<div id="reports" class="section-anchor"></div>'
            )

            st.markdown(
                '<div class="section-label">'
                '09 | Comprehensive Validation Reports'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                "Generate a consolidated report containing the "
                "results from all four validation stages."
            )

            excel_report, combined_report = create_excel_report(
                room_clashes,
                lecturer_clashes,
                student_clashes,
                quality_results,
                df,
                uploaded_file.name,
                selected_sheet
            )

            room_count = len(room_clashes)
            lecturer_count = len(lecturer_clashes)
            student_count = len(student_clashes)

            if quality_results.empty:

                error_count = 0
                warning_count = 0

            else:

                error_count = int(
                    (
                        quality_results["Severity"] == "ERROR"
                    ).sum()
                )

                warning_count = int(
                    (
                        quality_results["Severity"] == "WARNING"
                    ).sum()
                )

            total_detected_issues = (
                room_count
                + lecturer_count
                + student_count
                + error_count
                + warning_count
            )

            if (
                room_count
                + lecturer_count
                + student_count
                + error_count
            ) > 0:

                overall_status = "ISSUES DETECTED"

                st.error(
                    "Validation completed: issues were identified "
                    "that require review."
                )

            elif warning_count > 0:

                overall_status = "REVIEW WARNINGS"

                st.warning(
                    "Validation completed: no conflicts or errors "
                    "were identified, but warnings require review."
                )

            else:

                overall_status = "PASSED"

                st.success(
                    "Validation completed successfully. "
                    "No issues were identified by the current checks."
                )

            report_col1, report_col2, report_col3 = st.columns(3)

            report_col1.metric(
                "Overall Status",
                overall_status
            )

            report_col2.metric(
                "Total Detected Issues",
                total_detected_issues
            )

            report_col3.metric(
                "Data Quality Errors",
                error_count
            )

            report_summary = pd.DataFrame({

                "Validation Category": [
                    "Room Clashes",
                    "Lecturer Clashes",
                    "Student Group Clashes",
                    "Data Quality Errors",
                    "Data Quality Warnings"
                ],

                "Issues Detected": [
                    room_count,
                    lecturer_count,
                    student_count,
                    error_count,
                    warning_count
                ]

            })

            st.markdown("**Validation Summary**")

            st.dataframe(
                report_summary,
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "**Download Comprehensive Excel Report**"
            )

            st.download_button(
                label="Download CBS Timetable Validation Report (.xlsx)",
                data=excel_report,
                file_name="CBS_Timetable_Validation_Report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                use_container_width=True
            )

            combined_csv = combined_report.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="Download Consolidated Issues Report (.csv)",
                data=combined_csv,
                file_name="CBS_Consolidated_Timetable_Issues.csv",
                mime="text/csv",
                use_container_width=True
            )

            st.caption(
                "The Excel report contains an Executive Summary, "
                "Room Clashes, Lecturer Clashes, Student Group Clashes, "
                "Data Quality and All Issues worksheets. "
                "The consolidated CSV combines all detected issues "
                "into one table. Conflict counts refer to detected "
                "conflict records, not necessarily unique affected sessions."
            )

            # ==================================
            # 10. TIMETABLE PREVIEW
            # ==================================

            st.markdown(
                '<div class="section-label">'
                '10 | Timetable Records'
                '</div>',
                unsafe_allow_html=True
            )

            search = st.text_input(
                "Search timetable records",
                placeholder=(
                    "Search room, programme, "
                    "lecturer or module..."
                )
            )

            display_df = df.copy()

            if search:

                mask = display_df.astype(str).apply(
                    lambda col: col.str.contains(
                        search,
                        case=False,
                        na=False,
                        regex=False
                    )
                ).any(axis=1)

                display_df = display_df[mask]

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=420
            )

            st.caption(
                f"Displaying {len(display_df)} "
                f"of {total_records} records."
            )

            # ==================================
            # 11. WORKBOOK INFORMATION
            # ==================================

            st.markdown(
                '<div class="section-label">'
                '11 | Workbook Information'
                '</div>',
                unsafe_allow_html=True
            )

            info1, info2 = st.columns(2)

            info1.write(
                f"**Worksheet:** {selected_sheet}"
            )

            info2.write(
                f"**Number of columns:** {len(df.columns)}"
            )

            st.info(
                "Your uploaded workbook remains unchanged. "
                "Additional validation modules are under development."
            )

    except Exception as error:

        st.error(
            f"An error occurred while reading the workbook: {error}"
        )

else:

    st.info(
        "No timetable uploaded yet. "
        "Please select an Excel workbook to begin."
    )


# ==========================================
# 16. APPLICATION FOOTER
# ==========================================

st.divider()

st.markdown(
    "<h4 style='text-align: center; color: #142B50;'>"
    "CBS TIMETABLE VALIDATOR"
    "</h4>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align: center; color: #C62835; font-weight: 700;'>"
    "Developed by Rosemary Mtape"
    "</p>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align: center; color: #68768A;'>"
    "Claremont Business School"
    "</p>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align: center; color: #68768A; font-size: 11px;'>"
    "Under Development | Version 1.0"
    "</p>",
    unsafe_allow_html=True
)

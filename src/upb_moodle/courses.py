"""Cursurile inscrise: facultate, program, an de studiu, semestru si serie.

Numele cursurilor pe curs.upb.ro/2026 au forma:

    fullname:  04-ETTI-L-A1-S1: Analiza matematica (Seria B - 2026)
    shortname: 04-ETTI-L-IETTI-A1-S1-AM-B

- 04      = numarul facultatii (vezi FACULTY_NAMES)
- ETTI    = prescurtarea facultatii
- L / M   = ciclul (licenta / master); unele cursuri nu au ciclu (ex. 04-ETTI: Administrativ)
- IETTI   = programul de studii (doar in shortname)
- A1      = anul de studiu
- S1      = semestrul
- AM / B  = prescurtarea materiei / seria (in shortname)
- (Seria B - 2026) = seria si anul universitar de start, in fullname

Cursurile care nu respecta tiparul (de exemplu cele administrative) ramin utilizabile:
numele este textul din fullname, iar anul universitar se deduce din data de start.
"""

from __future__ import annotations

import datetime as _dt
import re
from dataclasses import asdict, dataclass
from typing import Iterable

from .client import MoodleClient
from .text import html_to_text

# Numarul facultatii -> numele din categoria Moodle. Sursa: core_course_get_categories (2026-11-28).
FACULTY_NAMES: dict[str, str] = {
    "01": "Inginerie Electrică",
    "02": "Energetică",
    "03": "Automatică şi Calculatoare",
    "04": "Electronică, Telecomunicaţii şi Tehnologia Informaţiei",
    "05": "Inginerie Mecanică şi Mecatronică",
    "06": "Inginerie Industrială şi Robotică",
    "07": "Ingineria Sistemelor Biotehnice",
    "08": "Transporturi",
    "09": "Inginerie Aerospaţială",
    "10": "Ştiinţa şi Ingineria Materialelor",
    "11": "Inginerie Chimică și Biotehnologii",
    "12": "Inginerie în Limbi Străine",
    "13": "Ştiinţe Aplicate",
    "14": "Inginerie Medicală",
    "15": "Antreprenoriat, Ingineria şi Managementul Afacerilor",
    "16": "Departamentul pentru Formare pentru Cariera Didactică şi Ştiinţe Socio-Umane",
    "33": "Ingineria și Aplicațiile Laserilor și Acceleratorilor",
    "37": "Științe, Educație Fizică și Informatică",
    "38": "Mecanică și Tehnologie",
    "39": "Electronică, Comunicații și Calculatoare",
    "40": "Științe Economice și Drept",
    "41": "Științe ale educației, Științe sociale și Psihologie",
    "42": "Teologie, Litere, Istorie și Arte",
    "45": "Știința sportului și educației fizice",
    "46": "Filologie",
    "47": "Ingineria autovehiculelor",
    "48": "Inginerie industrială",
    "49": "Interdisciplinară",
}

CYCLE_NAMES = {"L": "Licență", "M": "Master", "D": "Doctorat"}

_FULLNAME_RE = re.compile(
    r"^(?P<faculty_no>\d{2})-(?P<faculty>[A-Z]+)"
    r"(?:-(?P<cycle>[LMD])-A(?P<year>\d+)-S(?P<sem>\d+))?"
    r":\s*(?P<rest>.+)$"
)
_SHORTNAME_RE = re.compile(
    r"^(?P<faculty_no>\d{2})-(?P<faculty>[A-Z]+)"
    r"(?:-(?P<cycle>[LMD])-(?P<program>[A-Z0-9]+)-A(?P<year>\d+)-S(?P<sem>\d+)-[A-Za-z0-9]+"
    r"(?:-(?P<series>[A-Za-z0-9]+))?)?$"
)
_PAREN_RE = re.compile(r"\s*\((?P<paren>[^)]*)\)\s*$")
_SERIES_RE = re.compile(r"Seria\s+(?P<series>[A-Za-z0-9]+)", re.IGNORECASE)
_FACULTY_CATEGORY_RE = re.compile(r"^(?P<no>\d{2})\.\s+(?P<name>.+)$")


@dataclass
class Course:
    id: int
    shortname: str
    fullname: str
    name: str  # materia, fara serie si an
    faculty_no: str | None  # "04"
    faculty: str | None  # "ETTI"
    faculty_name: str | None  # "Electronică, Telecomunicaţii şi Tehnologia Informaţiei"
    program: str | None  # "IETTI" (doar in shortname)
    cycle: str | None  # "L" (licenta) sau "M" (master)
    semester: int | None  # 1 sau 2
    academic_year: str | None  # ex. 2026-2027
    study_year: int | None  # anul de studiu (1, 2, 3...)
    series: str | None  # "B", "A", "MC"...
    category: str
    summary: str
    startdate: int
    enddate: int

    def to_dict(self) -> dict:
        return asdict(self)


def _academic_year_from_timestamp(timestamp: int | None) -> str | None:
    """An universitar din data de start: din august incoace incepe anul urmator."""
    if not timestamp:
        return None
    day = _dt.datetime.fromtimestamp(int(timestamp))
    return f"{day.year}-{day.year + 1}" if day.month >= 8 else f"{day.year - 1}-{day.year}"


def _parenthetical(fullname: str) -> tuple[str, str | None]:
    """Scoate ultima paranteza din nume: 'Chimie (Seria B - 2026)' -> ('Chimie', 'Seria B - 2026')."""
    match = _PAREN_RE.search(fullname)
    if not match:
        return fullname.strip(), None
    return fullname[: match.start()].strip(), match.group("paren").strip()


def parse_course(raw: dict) -> Course:
    """Extrage facultatea, programul, anul, semestrul si seria din fullname/shortname."""
    fullname = (raw.get("fullname") or raw.get("displayname") or "").strip()
    shortname = (raw.get("shortname") or "").strip()
    summary = html_to_text(raw.get("summary"))
    startdate = int(raw.get("startdate") or 0)

    faculty_no = faculty = program = cycle = series = None
    study_year = semester = None
    academic_year = None
    name = fullname

    match = _FULLNAME_RE.match(fullname)
    if match:
        faculty_no = match.group("faculty_no")
        faculty = match.group("faculty")
        cycle = match.group("cycle")
        study_year = int(match.group("year")) if match.group("year") else None
        semester = int(match.group("sem")) if match.group("sem") else None
        rest, paren = _parenthetical(match.group("rest").strip())
        name = rest or fullname
        if paren:
            series_match = _SERIES_RE.search(paren)
            if series_match:
                series = series_match.group("series")
            years = re.findall(r"\b(20\d{2})\b", paren)
            if years:
                academic_year = f"{years[0]}-{int(years[0]) + 1}"

    short_match = _SHORTNAME_RE.match(shortname)
    if short_match:
        faculty_no = faculty_no or short_match.group("faculty_no")
        faculty = faculty or short_match.group("faculty")
        cycle = cycle or short_match.group("cycle")
        program = short_match.group("program")
        series = series or short_match.group("series")
        if study_year is None and short_match.group("year"):
            study_year = int(short_match.group("year"))
        if semester is None and short_match.group("sem"):
            semester = int(short_match.group("sem"))

    faculty_name = FACULTY_NAMES.get(faculty_no or "")
    category = raw.get("categoryname", "") or ""
    category_match = _FACULTY_CATEGORY_RE.match(category)
    if category_match:  # categoria facultatii, ex. "04. Electronică, ..."
        faculty_name = category_match.group("name").strip()
        faculty_no = faculty_no or category_match.group("no")

    return Course(
        id=int(raw["id"]),
        shortname=shortname,
        fullname=fullname,
        name=name,
        faculty_no=faculty_no,
        faculty=faculty,
        faculty_name=faculty_name,
        program=program,
        cycle=cycle,
        semester=semester,
        academic_year=academic_year or _academic_year_from_timestamp(startdate),
        study_year=study_year,
        series=series,
        category=category,
        summary=summary,
        startdate=startdate,
        enddate=int(raw.get("enddate") or 0),
    )


def _infer_missing_years(courses: list[Course]) -> None:
    """Cursurile fara A# in nume primesc anul de la alt curs cu aceeasi materie (daca exista)."""
    known: dict[str, int] = {}
    for course in courses:
        if course.study_year:
            known.setdefault(course.name, course.study_year)
    for course in courses:
        if course.study_year is None and course.name in known:
            course.study_year = known[course.name]


def fetch_courses(client: MoodleClient) -> list[Course]:
    """Toate cursurile la care utilizatorul este inscris, sortate dupa an universitar, facultate, an, semestru."""
    enrolled = client.call("core_enrol_get_users_courses", {"userid": client.userid})
    ids = [int(item["id"]) for item in enrolled]
    if not ids:
        return []
    raw_courses = client.call("core_course_get_courses_by_field", {"field": "ids", "value": ",".join(map(str, ids))})
    courses = [parse_course(item) for item in raw_courses.get("courses", [])]
    _infer_missing_years(courses)
    return sorted(
        courses,
        key=lambda c: (c.academic_year or "", c.faculty_no or "", c.study_year or 0, c.semester or 0, c.name),
    )


def filter_courses(
    courses: Iterable[Course],
    study_year: int | None = None,
    semester: int | None = None,
    academic_year: str | None = None,
    faculty: str | None = None,
    program: str | None = None,
    series: str | None = None,
    search: str | None = None,
) -> list[Course]:
    """Filtre: an de studiu, semestru, an universitar, facultate (numar sau prescurtare sau nume),
    program (ex. IETTI), serie (ex. B) si cautare in nume."""
    wanted_faculty = (faculty or "").strip().lower()
    wanted_program = (program or "").strip().lower()
    wanted_series = (series or "").strip().lower()
    result = []
    for course in courses:
        if study_year is not None and course.study_year != study_year:
            continue
        if semester is not None and course.semester != semester:
            continue
        if academic_year and course.academic_year != academic_year:
            continue
        if wanted_faculty:
            haystack = " ".join(x for x in (course.faculty, course.faculty_no, course.faculty_name) if x).lower()
            if wanted_faculty not in haystack:
                continue
        if wanted_program and (course.program or "").lower() != wanted_program:
            continue
        if wanted_series and (course.series or "").lower() != wanted_series:
            continue
        if search and search.lower() not in f"{course.fullname} {course.shortname} {course.name}".lower():
            continue
        result.append(course)
    return result

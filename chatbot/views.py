from django.shortcuts import render

from django.http import JsonResponse

from .models import CollegeDocument, StudentQuestion

import re





def home(request):

    return render(request, 'chatbot/index.html')





# =====================================================

# CATEGORY KEYWORDS

# =====================================================



CATEGORY_KEYWORDS = {



    'admission': [

        'admission', 'enrollment', 'enrolment',

        'apply', 'application', 'registration',

        'merit list', 'eligibility', 'admission process',

        'admission procedure'

    ],



    'timetable': [

        'timetable', 'time table', 'lecture schedule',

        'class schedule', 'lecture', 'period',

        'class timing', 'daily schedule', 'schedule'

    ],



    'notice': [

        'notice', 'notices', 'announcement',

        'notification', 'latest update', 'college update'

    ],



    'curriculum': [

        'syllabus', 'curriculum', 'course structure',

        'subjects', 'subject details', 'study material'

    ],



    'rules': [

        'rules and regulations', 'rules', 'regulations',

        'guidelines', 'discipline', 'attendance rules',

        'uniform', 'conduct', 'college policy',

        'code of conduct'

    ],



    'library': [

        'library', 'library rules', 'library timing',

        'library hours', 'book issue', 'book return',

        'borrow books', 'reading room', 'library membership',

        'library fine'

    ],



    'circular': [

        'circular', 'official circular', 'college circular'

    ],



    'examination': [

        'examination', 'exam', 'internal exam',

        'external exam', 'practical exam', 'hall ticket',

        'exam schedule', 'exam result', 'marks',

        'passing criteria'

    ],



    'scholarship': [

        'scholarship', 'freeship', 'financial aid',

        'financial assistance', 'fee concession',

        'government scheme'

    ],



    'placement': [

        'placement', 'campus placement', 'job',

        'recruitment', 'internship', 'company',

        'campus interview', 'career'

    ]

}





# =====================================================

# ACADEMIC YEAR PATTERNS

# =====================================================



YEAR_PATTERNS = {
    'fy': r'\b(?:fy|f\.y\.|first year|1st year)\b',
    'sy': r'\b(?:sy|s\.y\.|second year|2nd year)\b',
    'ty': r'\b(?:ty|t\.y\.|third year|3rd year)\b'
}





# =====================================================

# CATEGORY DETECTION

# =====================================================



def detect_category(question):



    normalized = re.sub(

        r'[^a-z0-9]+', ' ', question.lower()

    ).strip()



    # Check timetable first to prevent confusion

    # with other document categories.



    if any(word in normalized for word in [

        'timetable', 'time table',

        'lecture schedule', 'class schedule',

        'class timing', 'daily schedule'

    ]):

        return 'timetable'



    if any(word in normalized.split() for word in [

        'lecture', 'period', 'schedule'

    ]):

        return 'timetable'



    # Other categories



    for category, keywords in CATEGORY_KEYWORDS.items():



        if category == 'timetable':

            continue



        for keyword in keywords:



            if keyword in normalized:

                return category



    return None





# =====================================================

# YEAR DETECTION

# =====================================================



def detect_year(text):



    for academic_year, pattern in YEAR_PATTERNS.items():



        if re.search(pattern, text.lower()):



            return academic_year



    return None





# =====================================================

# DIVISION DETECTION

# =====================================================



def detect_division(text):



    patterns = [

        r'\b(?:division|div|class|batch)\s*[-:]?\s*([a-z])\b',

        r'\b([a-z])\s+division\b'

    ]



    for pattern in patterns:



        match = re.search(pattern, text.lower())



        if match:

            return match.group(1)



    return None





# =====================================================

# DOCUMENT CATEGORY DETECTION

# =====================================================



def detect_document_category(document):



    metadata_category = (document.category or '').lower().strip()



    if metadata_category in CATEGORY_KEYWORDS:

        return metadata_category



    title = document.title.lower()



    return detect_category(title)



def extract_timetable_rows(document_text):
    """
    Extract weekday/subject pairs from PDF text.
    Supports both multi-line and single-line PDF extraction, for example:
    MONDAY: MATHS AND ELECTRONICS TUESDAY: ENGLISH AND MARATHI
    """
    if not document_text:
        return []

    normalized = re.sub(r'\s+', ' ', document_text).strip()

    days = (
        'MONDAY|TUESDAY|WEDNESDAY|THURSDAY|'
        'FRIDAY|SATURDAY|SUNDAY'
    )

    pattern = (
        r'\b(' + days + r')\s*[:\-–]\s*(.*?)'
        r'(?=\b(?:' + days + r')\s*[:\-–]|$)'
    )

    matches = re.findall(pattern, normalized, flags=re.IGNORECASE)

    rows = []
    for day, subjects in matches:
        subjects = re.sub(r'\s+', ' ', subjects).strip(' \t:-–,;')

        if subjects:
            rows.append({
                'day': day.capitalize(),
                'subjects': subjects
            })

    return rows




# =====================================================

# MAIN CHATBOT FUNCTION

# =====================================================



def ask_question(request):



    if request.method != 'POST':



        return JsonResponse({

            'answer': 'Invalid request.'

        })



    question = request.POST.get(

        'question', ''

    ).strip().lower()



    if not question:



        return JsonResponse({

            'answer': 'Please enter a question.'

        })



    # =================================================

    # 1. PROCESS QUESTION

    # =================================================



    raw_words = set(

        re.findall(r'\b\w+\b', question)

    )



    stop_words = {

        'what', 'is', 'the', 'a', 'an',

        'of', 'for', 'in', 'on', 'to',

        'how', 'when', 'where', 'can',

        'i', 'do', 'does', 'tell', 'me',

        'about', 'please', 'are', 'and',

        'my', 'show', 'give', 'find',

        'was', 'were', 'which', 'who',

        'will', 'would', 'explain',

        'provide', 'display', 'get'

    }



    question_words = raw_words - stop_words



    # =================================================

    # 2. IDENTIFY YEAR, DIVISION AND CATEGORY

    # =================================================



    year = detect_year(question)



    division = detect_division(question)



    category = detect_category(question)



    print("\nQuestion:", question)

    print("Detected Year:", year)

    print("Detected Division:", division)

    print("Detected Category:", category)



    # =================================================

    # 3. IDENTIFY QUESTION INTENT

    # =================================================



    document_question = bool(

        raw_words.intersection({

            'document', 'documents',

            'certificate', 'certificates',

            'paper', 'papers'

        })

    )



    start_question = bool(

        raw_words.intersection({

            'start', 'starts', 'starting',

            'begin', 'begins'

        })

    )



    end_question = bool(

        raw_words.intersection({

            'end', 'ends', 'ending',

            'deadline', 'last'

        })

    )



    date_question = (

        start_question

        or end_question

        or 'date' in raw_words

        or 'dates' in raw_words

    )



    # =================================================

    # 4. SEARCH DOCUMENTS

    # =================================================



    documents = CollegeDocument.objects.all()



    best_document = None

    best_score = 0

    best_answer_lines = []



    for document in documents:



        text = document.extracted_text or ""



        if not text.strip():

            continue



        print("\nChecking:", document.title)



        lines = [

            line.strip()

            for line in text.splitlines()

            if line.strip()

        ]



        title = (

            document.title.lower()

            .replace('_', ' ')

            .replace('-', ' ')

        )



        title_words = set(

            re.findall(r'\b\w+\b', title)

        )



        document_words = set(

            re.findall(r'\b\w+\b', text.lower())

        )



        # =================================================

        # 5. IDENTIFY DOCUMENT YEAR

        # =================================================



        document_year = detect_year(title)



        if document_year is None:

            document_year = detect_year(text)



        if year:



            if document_year != year:



                print("Rejected: Wrong or missing academic year")

                continue



        # =================================================

        # 6. IDENTIFY DOCUMENT DIVISION

        # =================================================



        document_division = detect_division(title)



        if document_division is None:

            document_division = detect_division(text)



        if division:



            if document_division != division:



                print("Rejected: Wrong or missing division")

                continue



        # =================================================

        # 7. IDENTIFY DOCUMENT CATEGORY

        # =================================================



        document_category = detect_document_category(document)



        print("Document Category:", document_category)



        if category:



            if document_category != category:



                print("Rejected: Wrong category")

                continue



        # =================================================

        # 8. DOCUMENT SCORING

        # =================================================



        title_matches = question_words.intersection(

            title_words

        )



        content_matches = question_words.intersection(

            document_words

        )



        score = (

            len(title_matches) * 10

            + len(content_matches)

        )



        if year and document_year == year:

            score += 40



        if division and document_division == division:

            score += 30



        if category and document_category == category:

            score += 60



        print("Document Score:", score)



        # =================================================

        # 9. SELECT EXTRACTION KEYWORDS

        # =================================================



        if category == 'timetable':



            keywords = [

                'monday', 'tuesday', 'wednesday',

                'thursday', 'friday', 'saturday',

                'sunday', 'lecture', 'period',

                'subject', 'time', 'room',

                'lab', 'practical', 'timetable',

                'schedule'

            ]



        elif document_question:



            keywords = [

                'document', 'required', 'certificate',

                'marksheet', 'photo', 'identity',

                'proof', 'original', 'xerox', 'copy'

            ]



        elif start_question:



            keywords = [

                'start', 'starts', 'starting',

                'begin', 'begins', 'commence',

                'commencement'

            ]



        elif end_question:



            keywords = [

                'end', 'ends', 'ending',

                'deadline', 'last date',

                'closing', 'submission'

            ]



        elif date_question:



            keywords = [

                'date', 'dates', 'deadline',

                'schedule', 'starting',

                'commencement', 'last date'

            ]



        elif category == 'admission':



            keywords = [

                'admission', 'procedure', 'process',

                'eligibility', 'application',

                'registration', 'verification',

                'enrollment', 'merit list',

                'documents', 'required', 'fees',

                'confirmation'

            ]



        elif category == 'rules':



            keywords = [

                'rules', 'regulations', 'guidelines',

                'discipline', 'attendance', 'uniform',

                'conduct', 'policy', 'penalty',

                'prohibited', 'permission', 'compulsory'

            ]



        elif category == 'library':



            keywords = [

                'library', 'book', 'books', 'issue',

                'return', 'borrow', 'fine',

                'membership', 'reading room',

                'timing', 'working hours',

                'reference', 'renewal'

            ]



        elif category == 'notice':



            keywords = [

                'notice', 'announcement',

                'notification', 'important',

                'students', 'date', 'deadline',

                'event', 'instructions', 'information'

            ]



        elif category == 'curriculum':



            keywords = [

                'syllabus', 'curriculum',

                'subject', 'subjects', 'semester',

                'module', 'unit', 'credits',

                'course structure', 'theory', 'practical'

            ]



        elif category == 'circular':



            keywords = [

                'circular', 'instructions',

                'announcement', 'guidelines',

                'department', 'students', 'implementation'

            ]



        elif category == 'examination':



            keywords = [

                'examination', 'exam', 'internal',

                'external', 'practical', 'theory',

                'hall ticket', 'result', 'marks',

                'passing', 'schedule', 'assessment'

            ]



        elif category == 'scholarship':



            keywords = [

                'scholarship', 'freeship',

                'financial assistance',

                'fee concession', 'eligibility',

                'income', 'documents',

                'application', 'government scheme'

            ]



        elif category == 'placement':



            keywords = [

                'placement', 'company',

                'recruitment', 'interview',

                'internship', 'job', 'career',

                'training', 'selection', 'campus'

            ]



        else:



            keywords = list(question_words)



        # =================================================

        # 10. EXTRACT RELEVANT DOCUMENT LINES

        # =================================================



        answer_lines = []



        for i, line in enumerate(lines):



            lower_line = line.lower()



            matched = any(

                keyword in lower_line

                for keyword in keywords

            )



            question_match = any(

                word in lower_line

                for word in question_words

                if len(word) > 2

            )



            if category == 'timetable':



                if matched:



                    start = max(0, i - 1)

                    end = min(len(lines), i + 3)



                    answer_lines.extend(

                        lines[start:end]

                    )



            else:



                if matched or question_match:



                    start = max(0, i - 1)

                    end = min(len(lines), i + 5)



                    answer_lines.extend(

                        lines[start:end]

                    )



        # =================================================

        # 11. REMOVE DUPLICATES

        # =================================================



        answer_lines = list(

            dict.fromkeys(answer_lines)

        )



        answer_lines = answer_lines[:30]



        print("Extracted Lines:", answer_lines[:10])



        # =================================================

        # 12. SELECT BEST DOCUMENT

        # =================================================



        if score > best_score and answer_lines:



            best_score = score



            best_document = document



            best_answer_lines = answer_lines



    # =====================================================

    # 13. GENERATE FINAL ANSWER

    # =====================================================



    timetable_rows = []

    if best_document and category == 'timetable':
        timetable_rows = extract_timetable_rows(
            best_document.extracted_text or ""
        )

    if best_document and category == 'timetable' and timetable_rows:
        answer = "According to " + best_document.title + ": Here is the timetable."

    elif best_document and best_answer_lines:
        answer = (
            "According to "
            + best_document.title
            + ":\n\n\n"
            + "\n\n".join(best_answer_lines)
        )
        answer = answer[:2500]

    else:
        answer = (
            "Sorry, I couldn't find relevant information "
            "in the uploaded college documents. "
            "Please check whether the correct PDF is uploaded "
            "and its category, academic year and division "
            "are correctly selected."
        )

    print("\nSelected Document:", best_document)

    print("Final Answer:", answer)



    # =====================================================

    # 14. SAVE STUDENT QUESTION HISTORY

    # =====================================================



    if request.user.is_authenticated:



        StudentQuestion.objects.create(

            student=request.user,

            question=question,

            answer=answer

        )



    response_data = {
        'answer': answer
    }

    # Structured timetable data lets the frontend display a proper table.
    if timetable_rows:
        response_data['type'] = 'timetable'
        response_data['timetable'] = timetable_rows
        response_data['source'] = best_document.title

    return JsonResponse(response_data)


# DISPLAY UPLOADED DOCUMENTS

# =====================================================



def documents(request):



    all_documents = CollegeDocument.objects.all()



    document_list = []



    for doc in all_documents:



        document_list.append({



            'id': doc.id,

            'name': doc.title,

            'category': doc.category,



            'uploaded_at': doc.uploaded_at.strftime(

                '%d %b %Y'

            ),



            'file_url': (

                doc.pdf_file.url

                if doc.pdf_file else ''

            )



        })



    return JsonResponse({

        'documents': document_list

    })
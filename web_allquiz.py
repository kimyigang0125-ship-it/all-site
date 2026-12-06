from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

import streamlit as st

# 관리자 수신 이메일 및 Formspree 엔드포인트 설정
TARGET_EMAIL = "kimyigang0125@gmail.com"
FORMSPREE_ENDPOINT = "https://formspree.io/f/myejyjvw"

# 다른 퀴즈 사이트로 이동할 링크 URL 설정 (원하는 주소로 수정 가능)
ENGLISH_SITE_URL = "https://kimyistudyenglish.streamlit.app/"
HISTORY_SITE_URL = "https://kimyistudy.streamlit.app/"

# 중2 영어 동아(윤정미) 2과·5과 중심 기말고사 대비 20문항 데이터 (문항당 5점, 총 100점)
QUIZ_DATA: list[dict[str, Any]] = [
    {
        "topic": "2과 · How Teens Talk Now (대화 표현)",
        "question": "다음 대화의 빈칸에 가장 알맞은 말은?\n\nA: What does 'LOL' mean in text messages?\nB: _______________. It means 'laugh out loud.'",
        "options": [
            "I'm not sure what you mean.",
            "It stands for 'laugh out loud.'",
            "You should turn off your phone.",
            "I went to the festival yesterday.",
        ],
        "answer_index": 1,
        "rationale": "'LOL'이 무슨 뜻인지 묻는 질문에 'laugh out loud'의 줄임말이라는 뜻을 설명하는 응답이 자연스럽습니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어법 · 관계대명사)",
        "question": "다음 두 문장을 한 문장으로 바르게 연결한 것은?\n\nI have a smart watch. + It can check my heart rate.",
        "options": [
            "I have a smart watch who can check my heart rate.",
            "I have a smart watch which can check my heart rate.",
            "I have a smart watch where can check my heart rate.",
            "I have a smart watch whom can check my heart rate.",
        ],
        "answer_index": 1,
        "rationale": "선행사가 사물(a smart watch)이고 뒤에서 주어 역할을 하므로 주격 관계대명사 which를 사용합니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어법 · 분사구문/현재분사)",
        "question": "다음 빈칸에 들어갈 말로 가장 알맞은 것은?\n\nLook at the boy _______________ a text message on the bus.",
        "options": [
            "send",
            "sending",
            "sent",
            "is sending",
        ],
        "answer_index": 1,
        "rationale": "명사(the boy)를 뒤에서 수식하며 '문자를 보내고 있는'이라는 능동·진행의 의미를 나타내므로 현재분사 sending이 알맞습니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어휘 · 문자 언어의 특징)",
        "question": "다음 설명이 뜻하는 말로 가장 알맞은 것은?\n\n\"People use short forms or emojis in texts to save time and express feelings quickly.\"",
        "options": [
            "Texting habits and abbreviations",
            "Traditional harvest songs",
            "Museum ticket rules",
            "Cooking recipes",
        ],
        "answer_index": 0,
        "rationale": "시간을 절약하고 감정을 빠르게 표현하기 위해 줄임말이나 이모티콘을 쓰는 문자 언어 습관에 대한 설명입니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어법 · 접속사/부사절)",
        "question": "다음 빈칸에 들어갈 말로 가장 알맞은 것은?\n\n_______________ I read short texts, I sometimes misunderstand the writer's feeling.",
        "options": [
            "When",
            "Because",
            "If",
            "Before",
        ],
        "answer_index": 0,
        "rationale": "'짧은 문자를 읽을 때 때때로 글쓴이의 감정을 오해한다'라는 시간의 의미를 나타내는 접속사 When이 자연스럽습니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (독해 · 소통의 오해)",
        "question": "다음 글의 내용과 일치하는 것은?\n\n\"Short messages do not show facial expressions or tone of voice. Because of this, people can easily misunderstand each other.\"",
        "options": [
            "문자는 표정과 목소리 톤을 잘 보여준다.",
            "짧은 메시지 때문에 오해가 생기기 쉽다.",
            "사람들은 길고 복잡한 문자만 사용한다.",
            "목소리 톤은 오해를 늘리는 원인이다.",
        ],
        "answer_index": 1,
        "rationale": "본문에서 짧은 메시지는 표정이나 목소리 톤을 보여주지 않아 쉽게 오해할 수 있다고 했습니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (대화 표현 · 제안/조언)",
        "question": "다음 대화의 빈칸에 알맞은 것은?\n\nA: I feel bad because my friend misunderstood my text.\nB: Why don't you _______________ and talk to her?",
        "options": [
            "call her",
            "ignore her",
            "delete her number",
            "sleep all day",
        ],
        "answer_index": 0,
        "rationale": "문자로 오해가 생겼을 때 직접 전화해서 이야기해 보라고 조언하는 call her가 적절합니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어법 · 수동태)",
        "question": "다음 문장을 수동태로 바르게 고친 것은?\n\nTeens use many abbreviations every day.",
        "options": [
            "Many abbreviations are used by teens every day.",
            "Many abbreviations is used by teens every day.",
            "Many abbreviations were use by teens every day.",
            "Many abbreviations use teens every day.",
        ],
        "answer_index": 0,
        "rationale": "현재시제이고 주어(Many abbreviations)가 복수이므로 'are + 과거분사(used)' 형태의 수동태가 됩니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (어휘 · 뜻 고르기)",
        "question": "다음 중 문맥상 밑줄 친 단어의 쓰임이 알맞은 것은?\n\nPlease _______________ your meaning clearly so nobody gets confused.",
        "options": [
            "explain",
            "borrow",
            "forget",
            "hide",
        ],
        "answer_index": 0,
        "rationale": "아무도 혼란스럽지 않도록 뜻을 분명히 '설명하다'라는 뜻의 explain이 알맞습니다.",
    },
    {
        "topic": "2과 · How Teens Talk Now (독해 · 올바른 소통 태도)",
        "question": "다음 글의 주제로 가장 알맞은 것은?\n\n\"Using emojis helps show emotions, and clear words can prevent misunderstandings in digital communication.\"",
        "options": [
            "디지털 소통에서 감정을 표현하고 오해를 줄이는 방법",
            "세계 각국의 전통 음식 만드는 법",
            "도서관에서 책을 대출하는 절차",
            "건강을 위해 규칙적으로 운동하는 습관",
        ],
        "answer_index": 0,
        "rationale": "이모티콘 활용과 명확한 표현을 통해 디지털 소통의 오해를 막을 수 있다는 내용입니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (대화 표현 · 관심/기대)",
        "question": "다음 대화의 빈칸에 가장 알맞은 것은?\n\nA: Are you looking forward to the lantern festival?\nB: Yes, I can't wait _______________ it.",
        "options": [
            "see",
            "to see",
            "seeing",
            "saw",
        ],
        "answer_index": 1,
        "rationale": "'can't wait + to부정사'는 '~하기를 손꼽아 기다리다'라는 뜻의 표현입니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (어법 · 관계대명사 생략/주격)",
        "question": "다음 빈칸에 들어갈 말로 가장 알맞은 것은?\n\nThe mud festival _______________ takes place in Boryeong is popular with visitors.",
        "options": [
            "who",
            "which",
            "where",
            "what",
        ],
        "answer_index": 1,
        "rationale": "선행사(The mud festival)가 사물이고 뒤에 동사 takes가 바로 이어지므로 주격 관계대명사 which가 알맞습니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (어법 · 접속사/목적)",
        "question": "다음 문장의 빈칸에 알맞은 것은?\n\nPeople gather in the town square _______________ they can enjoy music and dance together.",
        "options": [
            "so that",
            "although",
            "unless",
            "until",
        ],
        "answer_index": 0,
        "rationale": "'함께 음악과 춤을 즐길 수 있도록'이라는 목적을 나타내는 접속사 so that이 자연스럽습니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (독해 · 축제 정보 파악)",
        "question": "다음 안내문의 내용과 일치하지 않는 것은?\n\n\"The Harvest Festival starts at 10 a.m. on Saturday. Visitors can try traditional games and taste local food. Admission is free for students.\"",
        "options": [
            "축제는 토요일 오전 10시에 시작한다.",
            "방문객들은 전통 놀이를 체험할 수 있다.",
            "지역 음식을 맛볼 수 있다.",
            "학생들도 입장료를 내야 한다.",
        ],
        "answer_index": 3,
        "rationale": "안내문에 '학생에게는 입장이 무료(Admission is free for students)'라고 나와 있으므로 4번이 일치하지 않습니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (어휘 · 축제 관련 표현)",
        "question": "다음 빈칸에 공통으로 들어갈 알맞은 말은?\n\n• The cultural festival _______________ every October.\n• A big parade will _______________ along the main street.",
        "options": [
            "take place",
            "turn down",
            "give up",
            "put off",
        ],
        "answer_index": 0,
        "rationale": "행사나 축제가 '열리다, 개최되다'라는 뜻의 숙어는 take place입니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (어법 · 비교급 강조)",
        "question": "다음 빈칸에 들어갈 수 없는 것은?\n\nThis year's festival is _______________ more exciting than last year's.",
        "options": [
            "much",
            "even",
            "a lot",
            "very",
        ],
        "answer_index": 3,
        "rationale": "비교급(more exciting)을 강조할 때는 much, even, a lot, far, still 등을 쓰며, very는 원급을 꾸밉니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (대화 표현 · 길 묻기와 안내)",
        "question": "다음 대화의 빈칸에 가장 알맞은 것은?\n\nA: Excuse me. How can I get to the festival hall?\nB: Go straight two blocks and turn left. You can't _______________ it.",
        "options": [
            "miss",
            "visit",
            "build",
            "clean",
        ],
        "answer_index": 0,
        "rationale": "길을 안내할 때 '놓칠 리가 없다(쉽게 찾을 수 있다)'라는 뜻으로 You can't miss it을 자주 씁니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (독해 · 축제의 의미)",
        "question": "다음 글에서 필자가 강조하는 축제의 역할로 가장 알맞은 것은?\n\n\"Festivals bring people together, share local traditions, and create happy memories for the whole community.\"",
        "options": [
            "사람들을 하나로 모으고 전통을 나누며 행복한 추억을 만든다.",
            "전통 문화를 없애고 새로운 규칙만 만든다.",
            "지역 주민들 사이의 교류를 줄인다.",
            "공연 시간을 줄여 행사 규모를 축소한다.",
        ],
        "answer_index": 0,
        "rationale": "사람들을 모으고 전통을 공유하며 공동체에 행복한 추억을 남긴다는 내용이 핵심입니다.",
    },
    {
        "topic": "5과 · Let's Enjoy Festivals (어법 · 동명사/전치사)",
        "question": "다음 빈칸에 들어갈 말로 가장 알맞은 것은?\n\nThank you for _______________ us about the traditional dance.",
        "options": [
            "tell",
            "telling",
            "told",
            "to telling",
        ],
        "answer_index": 1,
        "rationale": "전치사 for 뒤에는 동명사(telling)가 와야 합니다.",
    },
    {
        "topic": "2과 & 5과 · 종합 어법/독해 점검",
        "question": "다음 중 어법상 가장 바른 문장은?",
        "options": [
            "The girl wearing a hanbok is my cousin.",
            "I don't know what does he mean.",
            "She enjoys to take photos at festivals.",
            "There is many people at the park today.",
        ],
        "answer_index": 0,
        "rationale": "한복을 입고 있는 소녀(The girl wearing a hanbok)가 자연스럽고 어법상 맞습니다. (enjoy + -ing, there are many people, 간접의문문 어순 주의)",
    },
]

OPTION_LABELS = ["1", "2", "3", "4"]
DEVICE_OPTIONS = ["PC", "태블릿", "휴대폰", "노트북"]


def get_middle_school_grade(percent_score: int) -> dict[str, str]:
    """백분위 점수에 따라 중학교 2학년 성취도(A~E)를 반환합니다."""
    if percent_score >= 90:
        return {
            "grade": "A",
            "title": "중2 성취도 A등급 (90% 이상)",
            "desc": "최상위권 성취 수준입니다. 주요 어법과 독해·대화 표현을 아주 잘 이해하고 있습니다.",
        }
    if percent_score >= 80:
        return {
            "grade": "B",
            "title": "중2 성취도 B등급 (80~89%)",
            "desc": "우수 성취 수준입니다. 틀린 문항을 한 번 더 복습하면 A등급도 충분히 노릴 수 있습니다.",
        }
    if percent_score >= 70:
        return {
            "grade": "C",
            "title": "중2 성취도 C등급 (70~79%)",
            "desc": "보통 성취 수준입니다. 오답만 다시 풀기로 핵심 표현을 한 번 더 정리해 보세요.",
        }
    if percent_score >= 60:
        return {
            "grade": "D",
            "title": "중2 성취도 D등급 (60~69%)",
            "desc": "기초 성취 수준입니다. 단원별 어법 포인트와 해설을 꼼꼼히 다시 읽어 보세요.",
        }
    return {
        "grade": "E",
        "title": "중2 성취도 E등급 (60% 미만)",
        "desc": "기본 개념 복습이 필요한 단계입니다. 오답만 다시 풀기를 활용해 차근차근 익혀 보세요.",
    }


def init_quiz_state(wrong_items: list[dict[str, Any]] | None = None, is_retry: bool = False) -> None:
    """퀴즈 진행 상태를 초기화합니다."""
    if is_retry and wrong_items:
        st.session_state.active_questions = [
            {
                "topic": item["topic"],
                "question": item["question"],
                "options": item["options"],
                "answer_index": item["answer_index"],
                "rationale": item["rationale"],
                "original_number": item["original_number"],
            }
            for item in wrong_items
        ]
        st.session_state.is_wrong_retry_mode = True
    else:
        st.session_state.active_questions = [
            {**q, "original_number": idx + 1} for idx, q in enumerate(QUIZ_DATA)
        ]
        st.session_state.is_wrong_retry_mode = False

    st.session_state.current_index = 0
    st.session_state.correct_count = 0
    st.session_state.selected_option = None
    st.session_state.is_submitted = False
    st.session_state.wrong_questions = []
    st.session_state.finished = False


def send_support_to_formspree(payload: dict[str, Any]) -> tuple[bool, str]:
    """Formspree 엔드포인트로 JSON 데이터를 전송합니다."""
    if not FORMSPREE_ENDPOINT.strip():
        return False, f"전송 주소가 설정되지 않았습니다. 수신 대상: {TARGET_EMAIL}"

    try:
        request_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            FORMSPREE_ENDPOINT.strip(),
            data=request_data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            if 200 <= resp.status < 300:
                return True, "제출이 완료되었습니다. 소중한 의견 감사합니다!"
            return False, f"서버 응답 코드({resp.status})로 인해 전송에 실패했습니다."
    except urllib.error.HTTPError as http_err:
        return False, f"전송 중 HTTP 오류({http_err.code})가 발생했습니다."
    except urllib.error.URLError as url_err:
        return False, f"네트워크 연결 오류로 전송하지 못했습니다: {url_err.reason}"
    except Exception as exc:
        return False, f"전송 중 예기치 않은 오류가 발생했습니다: {exc}"


def ensure_session_defaults() -> None:
    """세션 상태 기본값을 보장합니다."""
    if "active_questions" not in st.session_state:
        init_quiz_state(is_retry=False)
    if "support_open" not in st.session_state:
        st.session_state.support_open = False
    if "inq_consent_detail_open" not in st.session_state:
        st.session_state.inq_consent_detail_open = False
    if "bug_consent_detail_open" not in st.session_state:
        st.session_state.bug_consent_detail_open = False
    if "support_status" not in st.session_state:
        st.session_state.support_status = None


def render_quiz_section() -> None:
    """퀴즈 문항 풀이와 결과 화면을 렌더링합니다."""
    questions = st.session_state.active_questions
    total = len(questions)
    is_retry = st.session_state.is_wrong_retry_mode
    points_per_question = 100 // max(total, 1)

    top_col1, top_col2 = st.columns([2, 1])
    with top_col1:
        if st.session_state.finished:
            progress_val = 1.0
            st.caption(f"완료 ({total} / {total} 문항)")
        else:
            progress_val = st.session_state.current_index / max(total, 1)
            current_q = questions[st.session_state.current_index]
            if is_retry:
                st.caption(
                    f"오답 복습 {st.session_state.current_index + 1} / {total} (원래 {current_q['original_number']}번)"
                )
            else:
                st.caption(f"문항 {st.session_state.current_index + 1} / {total}")
        st.progress(progress_val)

    with top_col2:
        if is_retry:
            st.metric("오답 복습 정답", f"{st.session_state.correct_count} / {total}문항")
        else:
            pct_now = round((st.session_state.correct_count / max(total, 1)) * 100)
            st.metric(
                "현재 점수",
                f"{st.session_state.correct_count * points_per_question} / 100점 ({pct_now}%)",
            )

    st.divider()

    if st.session_state.finished:
        percent_score = round((st.session_state.correct_count / max(total, 1)) * 100)
        raw_score = st.session_state.correct_count * points_per_question
        grade_info = get_middle_school_grade(percent_score)

        st.subheader("퀴즈 완료!")
        m1, m2, m3 = st.columns(3)
        with m1:
            if is_retry:
                st.metric("오답 복습 정답률", f"{percent_score}%")
            else:
                st.metric("최종 점수", f"{raw_score}점 / 100점")
        with m2:
            st.metric("백분위 점수", f"{percent_score}%")
        with m3:
            st.metric("중학교 2학년 성취도", f"{grade_info['grade']}등급")

        st.info(f"**{grade_info['title']}** - {grade_info['desc']}")
        st.caption(f"총 {total}문항 중 {st.session_state.correct_count}문항을 맞혔습니다.")

        with st.expander("중학교 2학년 성취평가 기준 (A ~ E) 보기", expanded=True):
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.success("**A등급**\n\n90% 이상")
            c2.info("**B등급**\n\n80% ~ 89%")
            c3.info("**C등급**\n\n70% ~ 79%")
            c4.warning("**D등급**\n\n60% ~ 69%")
            c5.error("**E등급**\n\n60% 미만")

        st.subheader("오답 다시 보기")
        wrong_list = st.session_state.wrong_questions
        if not wrong_list:
            st.success("틀린 문항이 없습니다! 모든 문항을 완벽하게 맞혔습니다.")
        else:
            for item in wrong_list:
                with st.container(border=True):
                    st.markdown(f"**{item['number']}번 · {item['topic']}**")
                    st.markdown(f"**문제:** {item['question']}")
                    st.markdown(f":red[**내 선택:** {item['user_answer']}]")
                    st.markdown(f":green[**정답:** {item['correct_answer']}]")
                    st.caption(f"해설: {item['rationale']}")

        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if wrong_list:
                if st.button(
                    f"오답만 다시 풀기 ({len(wrong_list)}문항)",
                    type="primary",
                    use_container_width=True,
                ):
                    init_quiz_state(wrong_items=wrong_list, is_retry=True)
                    st.rerun()
        with btn_col2:
            if st.button("처음부터 전체 다시 풀기", use_container_width=True):
                init_quiz_state(is_retry=False)
                st.rerun()
        return

    item = questions[st.session_state.current_index]
    topic_label = (
        f"오답 복습 · 기존 {item['original_number']}번 · {item['topic']}"
        if is_retry
        else f"{item['original_number']}번 · {item['topic']}"
    )
    st.caption(topic_label)
    st.markdown(f"### {item['question']}")

    for idx, opt_text in enumerate(item["options"]):
        label_prefix = f"[{OPTION_LABELS[idx]}] "
        if not st.session_state.is_submitted:
            clicked = st.button(
                f"{label_prefix}{opt_text}",
                key=f"opt_{st.session_state.current_index}_{idx}",
                use_container_width=True,
            )
            if clicked:
                st.session_state.selected_option = idx
                st.session_state.is_submitted = True
                if idx == item["answer_index"]:
                    st.session_state.correct_count += 1
                else:
                    st.session_state.wrong_questions.append(
                        {
                            "topic": item["topic"],
                            "question": item["question"],
                            "options": item["options"],
                            "answer_index": item["answer_index"],
                            "rationale": item["rationale"],
                            "original_number": item["original_number"],
                            "number": item["original_number"],
                            "user_answer": opt_text,
                            "correct_answer": item["options"][item["answer_index"]],
                        }
                    )
                st.rerun()
        else:
            is_right_choice = idx == item["answer_index"]
            is_user_wrong = (idx == st.session_state.selected_option) and (not is_right_choice)
            if is_right_choice:
                st.success(f"정답 선택지 - {label_prefix}{opt_text}")
            elif is_user_wrong:
                st.error(f"선택한 오답 - {label_prefix}{opt_text}")
            else:
                st.button(
                    f"{label_prefix}{opt_text}",
                    key=f"done_opt_{st.session_state.current_index}_{idx}",
                    disabled=True,
                    use_container_width=True,
                )

    if st.session_state.is_submitted:
        if st.session_state.selected_option == item["answer_index"]:
            msg = (
                "정답입니다! 오답을 해결했어요."
                if is_retry
                else f"정답입니다! (+{points_per_question}점)"
            )
            st.success(f"**{msg}**\n\n해설: {item['rationale']}")
        else:
            ans_num = OPTION_LABELS[item["answer_index"]]
            st.error(f"**아쉽습니다! 정답은 {ans_num}번입니다.**\n\n해설: {item['rationale']}")

        is_last = st.session_state.current_index == total - 1
        next_label = "결과 확인하기 ->" if is_last else "다음 문항 ->"
        if st.button(next_label, type="primary", use_container_width=True):
            if is_last:
                st.session_state.finished = True
            else:
                st.session_state.current_index += 1
                st.session_state.selected_option = None
                st.session_state.is_submitted = False
            st.rerun()


def render_footer_and_support() -> None:
    """하단 사이트 이동 버튼, 서명(-by 김이강-)과 눌러서 여는 문의/오류 제보 폼을 렌더링합니다."""
    st.divider()

    # 영어 / 역사 다른 사이트로 연결되는 버튼 두 개
    link_col1, link_col2 = st.columns(2)
    with link_col1:
        st.link_button("영어", ENGLISH_SITE_URL, use_container_width=True)
    with link_col2:
        st.link_button("역사", HISTORY_SITE_URL, use_container_width=True)

    st.markdown(
        "<p style='text-align: center; font-weight: 700; font-size: 1.05rem; margin-top: 0.5rem; margin-bottom: 0.75rem;'>-by 김이강-</p>",
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        toggle_label = (
            "문의 및 오류 제보 닫기" if st.session_state.support_open else "문의 및 오류 제보 열기"
        )
        if st.button(toggle_label, key="toggle_support_btn", use_container_width=True):
            st.session_state.support_open = not st.session_state.support_open
            st.rerun()

    if not st.session_state.support_open:
        return

    with st.container(border=True):
        st.subheader("문의 및 오류 제보")
        st.caption("작성 후 제출 버튼을 누르면 입력한 내용이 전송됩니다.")

        if st.session_state.support_status:
            status_type, status_msg = st.session_state.support_status
            if status_type == "success":
                st.success(status_msg)
            else:
                st.error(status_msg)

        tab_inquiry, tab_bug = st.tabs(["문의하기", "오류 제보"])

        with tab_inquiry:
            with st.form("inquiry_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                inq_name = c1.text_input("이름 *", placeholder="홍길동")
                inq_phone = c2.text_input("전화번호 *", placeholder="010-1234-5678")
                inq_title = st.text_input("제목 *", placeholder="문의 제목을 입력하세요")
                inq_desc = st.text_area("설명 *", placeholder="문의 내용을 자세히 적어주세요", height=120)

                st.markdown("**[필수] 개인정보 수집 및 이용 동의**")
                inq_consent = st.checkbox(
                    "문의 답변 처리를 위해 전화번호 수집 및 개인정보 수집에 동의합니다.",
                    key="inq_consent_checkbox",
                )
                inq_submitted = st.form_submit_button("문의 보내기", type="primary", use_container_width=True)

            if st.button(
                "전화번호 수집 및 개인정보 수집 설명 보기/닫기",
                key="inq_detail_toggle_btn",
            ):
                st.session_state.inq_consent_detail_open = not st.session_state.inq_consent_detail_open
                st.rerun()

            if st.session_state.inq_consent_detail_open:
                st.info(
                    "**전화번호 수집 및 개인정보 수집 안내**\n"
                    "- 수집 항목: 이름, 전화번호, 문의 제목 및 설명 내용\n"
                    "- 이용 목적: 문의 내용 확인, 답변 안내 및 이용자 응대\n"
                    "- 보유 및 이용 기간: 문의 처리 완료 후 관련 법령 및 내부 기준에 따라 보관 후 파기하며, "
                    "동의 거부 시 문의 접수가 제한됩니다."
                )

            if inq_submitted:
                if not inq_name.strip() or not inq_phone.strip() or not inq_title.strip() or not inq_desc.strip():
                    st.session_state.support_status = ("error", "이름, 전화번호, 제목, 설명을 모두 입력해 주세요.")
                elif not inq_consent:
                    st.session_state.support_status = (
                        "error",
                        "[필수] 전화번호 수집 및 개인정보 수집에 동의해 주세요.",
                    )
                else:
                    subject = f"[영어 퀴즈 문의] {inq_title.strip()}"
                    payload = {
                        "formType": "문의하기",
                        "name": inq_name.strip(),
                        "phone": inq_phone.strip(),
                        "title": inq_title.strip(),
                        "description": inq_desc.strip(),
                        "privacyConsent": "전화번호 수집 및 개인정보 수집 동의 완료",
                        "_subject": subject,
                    }
                    ok, msg = send_support_to_formspree(payload)
                    st.session_state.support_status = ("success" if ok else "error", msg)
                st.rerun()

        with tab_bug:
            with st.form("bug_form", clear_on_submit=True):
                bug_device = st.radio(
                    "이용 디바이스 *",
                    options=DEVICE_OPTIONS,
                    horizontal=True,
                )
                c1, c2 = st.columns(2)
                bug_name = c1.text_input("이름 *", placeholder="홍길동", key="bug_name_input")
                bug_phone = c2.text_input("전화번호 *", placeholder="010-1234-5678", key="bug_phone_input")
                bug_title = st.text_input("제목 *", placeholder="예: 5번 문항 선택지 오류 제보", key="bug_title_input")
                bug_desc = st.text_area(
                    "설명 *",
                    placeholder="발생한 오류 상황과 화면 상태를 자세히 적어주세요",
                    height=120,
                    key="bug_desc_input",
                )

                st.markdown("**[필수] 개인정보 및 디바이스 정보 수집 동의**")
                bug_consent = st.checkbox(
                    "오류 확인 및 안내를 위해 전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집에 동의합니다.",
                    key="bug_consent_checkbox",
                )
                bug_submitted = st.form_submit_button("오류 제보 보내기", type="primary", use_container_width=True)

            if st.button(
                "전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 설명 보기/닫기",
                key="bug_detail_toggle_btn",
            ):
                st.session_state.bug_consent_detail_open = not st.session_state.bug_consent_detail_open
                st.rerun()

            if st.session_state.bug_consent_detail_open:
                st.info(
                    "**전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 안내**\n"
                    "- 수집 항목: 이름, 전화번호, 이용 디바이스(PC, 태블릿, 휴대폰, 노트북), 오류 제목 및 설명 내용\n"
                    "- 이용 목적: 제보된 오류 재현 및 원인 파악, 수정 진행 상황 안내\n"
                    "- 보유 및 이용 기간: 오류 확인 및 조치 완료 후 관련 법령 및 내부 기준에 따라 보관 후 파기하며, "
                    "동의 거부 시 오류 제보 접수가 제한됩니다."
                )

            if bug_submitted:
                if not bug_name.strip() or not bug_phone.strip() or not bug_title.strip() or not bug_desc.strip():
                    st.session_state.support_status = ("error", "이름, 전화번호, 제목, 설명을 모두 입력해 주세요.")
                elif not bug_consent:
                    st.session_state.support_status = (
                        "error",
                        "[필수] 전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집에 동의해 주세요.",
                    )
                else:
                    subject = f"[영어 퀴즈 오류 제보 - {bug_device}] {bug_title.strip()}"
                    payload = {
                        "formType": "오류 제보",
                        "device": bug_device,
                        "name": bug_name.strip(),
                        "phone": bug_phone.strip(),
                        "title": bug_title.strip(),
                        "description": bug_desc.strip(),
                        "privacyConsent": "전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 동의 완료",
                        "_subject": subject,
                    }
                    ok, msg = send_support_to_formspree(payload)
                    st.session_state.support_status = ("success" if ok else "error", msg)
                st.rerun()


def main() -> None:
    """Streamlit 앱 진입점입니다."""
    st.set_page_config(
        page_title="중2 영어 기말고사 대비 퀴즈",
        page_icon="📘",
        layout="centered",
    )
    ensure_session_defaults()

    st.caption("중학교 2학년 영어 기말고사 대비 (2과 · 5과 핵심 20문항)")
    st.title("How Teens Talk Now & Festivals 퀴즈")

    render_quiz_section()
    render_footer_and_support()


if __name__ == "__main__":
    main()
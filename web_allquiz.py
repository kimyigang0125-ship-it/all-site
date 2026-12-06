from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

import streamlit as st

# 관리자 수신 이메일 및 Formspree 엔드포인트 설정
TARGET_EMAIL = "kimyigang0125@gmail.com"
FORMSPREE_ENDPOINT = "https://formspree.io/f/myejyjvw"

# 이동할 영어 / 역사 사이트 URL 설정 (원하는 주소로 수정 가능)
ENGLISH_SITE_URL = "https://kimyistudyenglish.streamlit.app/"
HISTORY_SITE_URL = "https://kimyistudyhistory.streamlit.app/"

DEVICE_OPTIONS = ["PC", "태블릿", "휴대폰", "노트북"]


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
    if "support_open" not in st.session_state:
        st.session_state.support_open = False
    if "inq_consent_detail_open" not in st.session_state:
        st.session_state.inq_consent_detail_open = False
    if "bug_consent_detail_open" not in st.session_state:
        st.session_state.bug_consent_detail_open = False
    if "support_status" not in st.session_state:
        st.session_state.support_status = None


def render_site_selector() -> None:
    """영어 및 역사 사이트로 연결되는 선택 버튼 두 개를 렌더링합니다."""
    st.markdown(
        """
        <div style="
            padding: 1.75rem 1.5rem;
            border-radius: 16px;
            border: 1px solid rgba(128, 128, 128, 0.25);
            text-align: center;
            margin-bottom: 1.25rem;
        ">
            <div style="font-size: 0.85rem; font-weight: 700; opacity: 0.75; margin-bottom: 0.4rem;">
                중학교 2학년 학습 포털
            </div>
            <h1 style="margin: 0 0 0.5rem 0; font-size: 2rem; font-weight: 800;">
                사이트 선택
            </h1>
            <p style="margin: 0; font-size: 0.95rem; opacity: 0.8;">
                이동할 과목 사이트를 선택해 주세요.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        st.link_button("📘 영어 사이트 이동", ENGLISH_SITE_URL, use_container_width=True)
    with col2:
        st.link_button("📚 역사 사이트 이동", HISTORY_SITE_URL, use_container_width=True)


def render_footer_and_support() -> None:
    """하단 서명(-by 김이강-)과 눌러서 여는 문의/오류 제보 폼을 렌더링합니다."""
    st.divider()
    st.markdown(
        "<p style='text-align: center; font-weight: 700; font-size: 1.05rem; margin-bottom: 0.75rem;'>-by 김이강-</p>",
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
                    subject = f"[문의] {inq_title.strip()}"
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
                bug_title = st.text_input("제목 *", placeholder="예: 이동 링크 오류 제보", key="bug_title_input")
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
                    subject = f"[오류 제보 - {bug_device}] {bug_title.strip()}"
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
        page_title="사이트 선택",
        page_icon="🔗",
        layout="centered",
    )
    ensure_session_defaults()
    render_site_selector()
    render_footer_and_support()


if __name__ == "__main__":
    main()

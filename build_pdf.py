#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
장홍준 입사지원서 / 상세경력기술서 / 자기소개서 / 통합본 PDF 빌드 스크립트
온라인 이력서 https://janghong-jun.github.io/resume/ 기준 콘텐츠 동기화 및 최종본 구성

사용법
    pip install weasyprint
    python build_pdf.py
    python build_pdf.py --only application
    python build_pdf.py --only career_detail
    python build_pdf.py --only cover_letter
    python build_pdf.py --only integrated
    python build_pdf.py --out ./dist

PDF만 생성하며 HTML 중간 파일은 저장하지 않습니다.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

NAME = "장홍준"
ROLE = "Frontend UI Developer"
TAGLINE = "React · Next.js · TypeScript · Vue · Web Accessibility · AI-Assisted Development"
SITE_URL = "https://janghong-jun.github.io/resume/"
SITE_LABEL = "janghong-jun.github.io/resume"
YEARS_LABEL = "13년 이상"
PRODUCTIVITY = "하루 평균 6~8페이지, 최대 20~30페이지"
FONT_STACK = "'Noto Sans CJK KR','Noto Sans KR','Pretendard','Malgun Gothic','Apple SD Gothic Neo',sans-serif"
SECTORS = {"finance": "금융 · 보험", "public": "공공", "enterprise": "일반 기업 · 기타"}
EXPECTED = {"total": 40, "finance": 12, "public": 8, "enterprise": 24, "react": 3, "vue": 2}


@dataclass(frozen=True)
class Featured:
    role_full: str
    share: str
    stack: tuple[str, ...]
    duties: tuple[str, ...]
    results: tuple[str, ...]
    period_note: str = ""
    a11y100: bool = False


@dataclass(frozen=True)
class Project:
    period: str
    client: str
    title: str
    role: str
    sector: str
    framework: str = ""
    featured: Featured | None = None


F_HANWHA = Featured(
    "React UI 개발 (PA)", "융자모바일 100% (단독 진행) / 관리자 기존 소스 오류 수정",
    ("React", "TypeScript", "Vite", "pnpm", "TanStack Router", "Radix UI", "Tailwind CSS", "SCSS Modules", "Storybook", "ESLint", "Lighthouse"),
    (
        "융자모바일 UI 개발 단독 수행 (프로젝트 초기 세팅부터 실무 UI 개발까지)",
        "React·TypeScript·Vite·pnpm 기반 개발환경 구성",
        "TanStack Router 기반 라우팅 및 Storybook 기반 컴포넌트 관리 환경 구성",
        "디자인 시스템 재구성 및 공통 컴포넌트 37종 설계·구현",
        "검색·분류 선택 등 업무 로직 포함 컴포넌트 7종 구현",
        "외부 데이터 주입만으로 다양한 화면에서 재사용할 수 있도록 UI와 처리 로직 분리",
        "제작한 컴포넌트를 기반으로 ODS(디자인 시스템) 구성",
        "UI 상태 변화에 따른 애니메이션 인터랙션 구현",
        "웹 접근성을 고려한 UI 구현 및 Lighthouse 기반 검수, 점검 결과 문서화",
        "관리자 화면은 AS-IS 소스를 활용하여 오류 수정 및 대응",
    ),
    (
        "반복되는 업무 UI를 분석해 공통 컴포넌트 37종을 설계·구현하고 재사용 가능한 구조 구축",
        "업무 로직을 포함한 컴포넌트 7종의 데이터와 UI 처리 로직을 분리해 확장성과 재사용성 확보",
        "개발환경, 라우팅, Storybook 및 디자인 시스템을 초기 구성해 후속 화면 개발 기반 마련",
        "WBS 기준 개발 일정 약 1개월 반 단축에 기여",
        "프로젝트 전체 파일 기준 Lighthouse Accessibility 100점 달성",
    ),
    a11y100=True,
)
F_GYEONGGI = Featured(
    "UI 개발 (단독 수행)", "UI 개발 100%",
    ("Thymeleaf", "HTML", "CSS", "Lighthouse", "KRDS", "KWCAG 2.2"),
    (
        "UI 개발 전반 단독 수행", "KRDS 적용 및 KWCAG 2.2를 고려한 화면 구현",
        "Thymeleaf 기반 화면 개발 및 반응형 UI 구현", "마크업·레이아웃 오류 개선",
        "Lighthouse 기반 웹 접근성 검수 및 점검 결과 문서화",
    ),
    (
        "UI 개발 전반을 단독 수행하며 화면 구현부터 품질 검수까지 담당",
        "KRDS 및 KWCAG 2.2를 고려한 마크업 기준 적용",
        "웹 접근성 점검 결과 및 UI 개발 가이드 문서화",
        "프로젝트 전체 파일 기준 Lighthouse Accessibility 100점 달성",
    ),
    a11y100=True,
)
F_MIRAE = Featured(
    "React UI 개발 (단독 수행)", "UI 개발 100%", ("React", "Next.js"),
    (
        "ChatGPT 스타일의 생성형 AI 대화 서비스 UI 개발",
        "LLM 입력 상황(대기·스트리밍·오류·입력 중 등)별 인터랙션 UI 구현",
        "React 기반 화면 및 사용자 인터랙션 개발",
        "React 경험이 없는 백엔드 개발자 참여자에게 데이터 바인딩 위치 가이드 제공",
    ),
    (
        "생성형 AI 대화형 서비스의 UI 개발 전반 단독 수행",
        "LLM 동작 상태에 따라 화면과 사용자 인터랙션을 구분해 구현",
        "백엔드 개발자 2명에게 데이터 바인딩 위치와 연동 방식을 안내해 UI·데이터 연동 작업 지원",
    ),
)
F_DONGYANG = Featured(
    "Vue UI 개발 (PA)", "UI 개발 40%", ("Vue", "Vuetify", "Lighthouse"),
    (
        "Vue·Vuetify 기반 컴포넌트 개발", "화면 구현 및 공통 UI 컴포넌트 일부 제작",
        "기존 컴포넌트 개선", "Lighthouse 기반 웹 접근성 검수 및 점검 결과 문서화",
        "담당 업무 외 팀원 개발 지원",
    ),
    (
        "공통 UI 컴포넌트를 제작하고 기존 컴포넌트를 개선해 화면 구현 기준 통일에 기여",
        "담당 업무 외 팀원 개발 지원", "프로젝트 전체 파일 기준 Lighthouse Accessibility 100점 달성",
        "웹 접근성 인증 심사 대응을 거쳐 웹 접근성 품질인증 마크 획득",
    ),
    a11y100=True,
)
F_SHINHAN = Featured(
    "모바일 UI 개발 (PA)", "UI 개발 100%", ("HTML", "SCSS"),
    (
        "모바일 UI 개발 전반 단독 수행",
        "기존 AS-IS 소스를 분석해 신규 구축 환경에 맞게 UI 컴포넌트와 구현 기준 통일",
        "공통 UI 가이드 작성 및 337개 화면 적용", "UI 개발 범위 및 일정 관리",
    ),
    (
        "모바일 UI 영역 전체 단독 담당", "337개 화면에 공통 UI 가이드를 적용해 화면 간 일관성 확보",
        "당초 개발 범위 외 연계 채널 3개를 추가 대응하면서도 계획된 일정 내 완료",
    ),
)
F_HYUNDAI = Featured(
    "UI 개발 (PA)", "UI 개발 60%", ("HTML", "SCSS", "jQuery", "Gulp"),
    ("모바일 UI 개발 및 가이드 제작", "PC UI 가이드 및 레이아웃 제작"),
    (
        "모바일 UI 개발을 함께 수행하고 PC는 UI 가이드와 레이아웃 제작 담당",
        "모바일 UI 가이드를 기반으로 PC 가이드를 확장해 모바일·PC 간 일관성 확보",
        "후속 개발 및 UI 구현 기준 마련을 통해 프로젝트 일정 준수에 기여",
    ),
)
F_HANA = Featured(
    "UI 개발 (PA)", "UI 개발 30%", ("HTML", "SCSS"),
    (
        "계좌조회·입금·이체·자산관리·신규 메뉴 등 주요 서비스 UI 개발",
        "큰글씨 모드 UI 개발", "프로젝트 전체 화면 대상 ARIA 속성 추가 작업",
        "담당 채널의 UI 개발 업무 인수 및 진행", "담당 화면 외 타 화면에 대한 개발 지원 및 수정 병행",
    ),
    (
        "약 2,400페이지 규모의 대형 프로젝트에서 담당 채널의 인력 공백이 발생하자 기존 화면 구조와 개발 히스토리를 파악해 업무 인수",
        "PL의 업무 대응 지원", "인수 채널 250개 화면을 포함해 약 500페이지 직접 개발",
        "담당 채널의 UI 개발을 이어받아 일정 차질 없이 완료",
        "프로젝트 전체 화면에 ARIA 속성을 추가해 웹 접근성 개선",
    ),
)

PROJECTS = (
    Project("2026.05.18 ~ 진행 중", "한화생명", "융자 차세대 시스템 구축", "React UI (PA)", "finance", "react", F_HANWHA),
    Project("2025.12.22 ~ 2026.04.24", "경기도교육청", "하이코칭시스템 구축", "UI (단독 수행)", "public", "", F_GYEONGGI),
    Project("2025.08.13 ~ 2025.10.24", "미래에셋증권", "AI Multi Agent 프레임워크 구축", "React UI (단독 수행)", "finance", "react", F_MIRAE),
    Project("2025.07.01 ~ 2025.07.31", "라이나생명", "라이나ONE 기업 홈페이지 개선", "UI (단독 수행)", "finance"),
    Project("2024.09.02 ~ 2025.03.21", "동양생명", "마이엔젤 서비스 통합 구축", "Vue UI (PA)", "finance", "vue", F_DONGYANG),
    Project("2024.07 ~ 2024.08", "한국교과서협회", "AIDT", "Vue UI (단독 수행)", "enterprise", "vue"),
    Project("2023.11 ~ 2024.05", "신한라이프", "GA 영업지원시스템", "모바일 UI (단독 수행)", "finance", "", F_SHINHAN),
    Project("2023.01 ~ 2023.07", "현대해상", "다이렉트 고도화", "UI (PA)", "finance", "", F_HYUNDAI),
    Project("2022.04 ~ 2022.08", "삼성화재", "다이렉트 리뉴얼", "UI (PA)", "finance"),
    Project("2022.01 ~ 2022.03", "SK텔레콤", "0한동 리뉴얼 구축", "UI (PA)", "enterprise"),
    Project("2021.12 ~ 2021.12", "AIG", "디지털 플랫폼 개선", "UI (PA)", "finance"),
    Project("2021.10 ~ 2021.12", "EBS", "명의 리뉴얼 구축", "UI (단독 수행)", "enterprise"),
    Project("2021.06 ~ 2021.08", "SK텔레콤", "T월드 운영", "UI (PA)", "enterprise"),
    Project("2021.03 ~ 2021.05", "SEMES", "SEMES 리뉴얼 구축", "UI (PA)", "enterprise"),
    Project("2020.12 ~ 2021.01", "LG화학", "ESS 개선 프로젝트", "UI (PA)", "enterprise"),
    Project("2020.11 ~ 2020.12", "조달청", "공유누리 모바일앱 구축", "UI (단독 수행)", "public"),
    Project("2020.07 ~ 2020.11", "행정안전부", "보조금24 구축", "UI (단독 수행)", "public"),
    Project("2020.02 ~ 2020.06", "하나은행", "원큐 리뉴얼 구축", "UI (PA)", "finance", "", F_HANA),
    Project("2019.12 ~ 2020.01", "캐롯손해보험", "신규 구축", "React UI (PA)", "finance", "react"),
    Project("2019.09 ~ 2019.12", "DB손해보험", "리뉴얼 구축", "UI (PA)", "finance"),
    Project("2019.06 ~ 2019.09", "삼성SDS", "Cloud EMM 가이드 컨설팅", "UI (PA)", "enterprise"),
    Project("2019.03 ~ 2019.05", "암웨이", "긴급 개선", "UI (PA)", "enterprise"),
    Project("2018.10 ~ 2019.02", "삼성생명", "경영지원 서비스(MIS) 구축", "UI (단독 수행)", "finance"),
    Project("2018.06 ~ 2018.09", "에어아시아나IDT", "에어부산 리뉴얼 구축", "UI (PA)", "enterprise"),
    Project("2018.01 ~ 2018.03", "애경", "FFlow 구축", "UI (PA)", "enterprise"),
    Project("2017.11 ~ 2018.01", "삼성전자", "삼성 모바일 캠퍼스 리뉴얼", "UI (PA)", "enterprise"),
    Project("2016.07 ~ 2017.06", "넷마블게임즈", "신규 브랜드사이트 구축", "UI (PA)", "enterprise"),
    Project("2016.07 ~ 2017.05", "넷마블게임즈", "넷마블 오피셜 운영", "UI (PA)", "enterprise"),
    Project("2016.04 ~ 2016.07", "넷마블게임즈", "게임운영툴 구축", "UI (PA)", "enterprise"),
    Project("2015.11 ~ 2016.01", "한국무역보험공사", "한국무역보험공사 구축", "UI (PA)", "public"),
    Project("2015.08 ~ 2016.01", "KCC", "KCC Refinish 구축", "UI (PA)", "enterprise"),
    Project("2015.07 ~ 2015.09", "한국창의재단", "메이크올 웹진 구축·운영", "UI (PA)", "enterprise"),
    Project("2015.06 ~ 2015.10", "과학기술정보통신부", "2015 세계과학정상회의 구축", "UI (PA)", "public"),
    Project("2015.06 ~ 2015.06", "동작구시설관리공단", "동작휴양소 구축", "UI (PA)", "public"),
    Project("2015.04 ~ 2015.05", "짙은", "내부 R&D 사업", "UI (PA)", "enterprise"),
    Project("2014.10 ~ 2015.02", "NHN Technology Service", "네이버 카페·지식인·블로그 운영, 포스트 리뉴얼", "UI (PA)", "enterprise"),
    Project("2014.08 ~ 2014.10", "NHN Entertainment", "한게임·TOAST 운영, 프로모션 제작", "UI (PA)", "enterprise"),
    Project("2013.07 ~ 2014.05", "삼성전자", "삼성 N닷컴 운영", "UI (PA)", "enterprise"),
    Project("2013.05 ~ 2013.06", "KT", "KT 미디어허브 구축", "UI (PA)", "enterprise"),
    Project("2013.04 ~ 2013.05", "동화면세점", "모바일웹 구축", "UI (PA)", "enterprise"),
    Project("2013.03 ~ 2013.04", "부천시", "부천시립도서관 리뉴얼", "UI (PA)", "public"),
    Project("2012.12 ~ 2013.02", "삼성생명", "패밀리사이트 리뉴얼", "UI (PA)", "enterprise"),
    Project("2012.10 ~ 2012.10", "한화S&C", "웹 접근성 개선", "UI (PA)", "enterprise"),
    Project("2012.09 ~ 2012.09", "부천시", "오정구청 리뉴얼 구축", "UI (PA)", "public"),
)

INTRO = (
    "금융·보험·공공·기업·게임 등 다양한 산업 분야에서 **40건 이상의 SI 프로젝트**를 수행한 Frontend UI Developer입니다. HTML/CSS 기반 웹 퍼블리싱으로 경력을 시작해 React·TypeScript·Vue 기반 UI 개발까지 업무 영역을 확장했습니다.",
    "프로젝트 초기 개발환경 구성부터 공통 컴포넌트 설계, 복잡한 업무 화면 구현, UI 품질 관리와 웹 접근성 검수까지 UI 개발 전반을 수행해 왔습니다. 반복되는 업무 UI를 재사용 가능한 컴포넌트로 구조화하고, 데이터와 화면 처리 로직을 분리해 확장성과 유지보수성을 높이는 데 강점이 있습니다.",
    "한화생명 공통 컴포넌트 37종 설계·구현 및 WBS 대비 약 1개월 반 일정 단축 기여, 신한라이프 337개 화면 공통 UI 가이드 적용, 하나은행 인력 공백 채널 250개 화면 인수 등 실무 현장 대응 경험을 보유하고 있습니다.",
    "최근에는 **Next.js·React·TypeScript·Turborepo 기반 'Routine Challenger' 웹·Android 앱**을 기획부터 APK 빌드까지 완주하며, **AI를 단순 코드 생성기가 아닌 개발 파트너로 활용해 방향 설계·검증·품질 책임을 주도하는 워크플로**를 실전으로 증명하고 있습니다.",
)

ROUTINE_CHALLENGER = (
    "Routine Challenger – 루틴 관리 웹·Android 하이브리드 앱",
    "핵심 개인 사이드 프로젝트 · 기획·설계·AI 협업 개발·검증·Android APK 빌드 완료",
    "일상 루틴 실천과 성취를 게임화한 서비스로, 13년 이상 실무 UI 개발 경험을 바탕으로 요구사항 정의·아키텍처 설계·품질 검수·Android 네이티브 대응까지 전 과정을 주도했습니다.",
    (
        "루틴 등록, 난이도 및 반복 설정, 일별 실천 관리, 휴식일 규칙, 경험치(EXP) 적립 및 타이틀 성장 시스템 구현",
        "ECharts 기반 실천 통계 시각화 및 라이트·다크 테마 전환(다크 모드) 지원",
        "별도 백엔드 서버 없이 IndexedDB 기반 로컬 데이터 저장 구조 설계 및 JSON 내보내기·가져오기 백업·복원 구현",
        "Redux Toolkit 상태 관리, 기능별 패키지 분리, Turborepo 모노레포 구조 구성 및 Vitest 테스트 환경 적용",
        "모바일 웹 접근성 2.2 및 앱 접근성 2.2 기준을 고려한 시맨틱 UI 구현",
        "Capacitor 기반 Android WebView 하이브리드 앱 구성 및 Android Studio를 이용한 APK 빌드·실행 검증",
        "노치·상태 표시줄 안전 영역(Safe Area), 뒤로 가기 동작, 앱 종료 처리, 스플래시 화면 등 네이티브 환경 대응",
        "AI가 생성한 코드를 그대로 수용하지 않고 직접 실행·검수·테스트하여 오류와 예외 상황을 잡고 UI 세부 인터랙션 보완",
        "개발 일정, 주요 이슈, 원인 및 해결 과정, 기술적 의사결정과 변경 히스토리를 프로젝트 문서로 체계적 기록·관리",
    ),
    ("Next.js", "React", "TypeScript", "Redux Toolkit", "ECharts", "IndexedDB", "JSON Import/Export", "pnpm", "Turborepo", "Vitest", "Capacitor", "Android Studio"),
    (
        ("서비스 웹 배포", "https://janghong-jun.github.io/RoutineChallenger/"),
        ("GitHub 소스 코드", "https://github.com/janghong-jun/RoutineChallenger"),
    ),
)

OTHER_SIDE_PROJECTS = (
    (
        "온라인 이력서 웹사이트 구축",
        "개인 사이드 프로젝트 · Markdown 콘텐츠 구조화 · VitePress · GitHub Actions / Pages",
        "Markdown을 원본 데이터로 분리해 이력서 콘텐츠를 유지보수하고, GitHub Actions를 통해 빌드·배포가 자동 실행되는 정적 웹사이트를 구축했습니다.",
        (
            "Markdown을 원본 콘텐츠로 사용해 이력서 내용을 작성·관리하는 구조 설계",
            "VitePress 기반 정적 웹사이트 구축 및 반응형 페이지 구성",
            "pnpm 기반 패키지 관리 및 Prettier 코드 포맷팅 환경 구성",
            "GitHub Actions와 GitHub Pages를 이용한 CI/CD 빌드·배포 자동화 구성",
            "AI를 활용한 코드 작성, 오류 분석, CI/CD 워크플로 검토 및 개선",
        ),
        ("Markdown", "VitePress", "pnpm", "Prettier", "GitHub Actions", "GitHub Pages"),
        (
            ("온라인 이력서", "https://janghong-jun.github.io/resume/"),
            ("GitHub 소스 코드", "https://github.com/janghong-jun/resume"),
        ),
    ),
    (
        "Python 기반 PDF 이력서 자동 생성 파이프라인",
        "개인 사이드 프로젝트 · Python · HTML/CSS · WeasyPrint 문서 자동화",
        "온라인 이력서 데이터와 동기화된 입사지원서·상세경력기술서·자기소개서·통합본 PDF를 명령행 한 번으로 독립 생성하는 자동화 파이프라인을 구현했습니다.",
        (
            "문서별 콘텐츠와 출력 레이아웃 구조를 분리해 여러 종류의 PDF를 독립적으로 생성하도록 설계",
            "HTML/CSS 기반 인쇄 레이아웃과 WeasyPrint를 이용한 고품질 PDF 출력 환경 구성",
            "명령행 인자(--only)를 활용해 원하는 문서만 선택적으로 생성할 수 있도록 구현",
            "AI를 활용한 코드 작성, 레이아웃 오류 분석, 출력 결과 검수 및 개선",
        ),
        ("Python", "HTML", "CSS", "WeasyPrint"),
        (
            ("GitHub 소스 코드", "https://github.com/janghong-jun/resume"),
        ),
    ),
)

AI_PRINCIPLES = (
    (
        "1. 기획·요구사항·방향 정의 주도",
        "산출물은 AI가 만들 수 있지만 무엇을 왜 만들지는 사람이 정의합니다. 13년 실무 경험을 바탕으로 프로젝트 목적, 사용자 흐름, 데이터 구조, UI 방향을 먼저 명확히 설계합니다.",
    ),
    (
        "2. 결과물 무비판 수용 배제 및 철저한 검증",
        "AI가 생성한 코드와 설정을 그대로 쓰지 않고 직접 실행·테스트합니다. 예외 상황과 엣지 케이스를 찾아내고 UI 동작·표현·세부 인터랙션을 직접 수정·보완합니다.",
    ),
    (
        "3. 전체 개발 프로세스 기반의 품질 책임",
        "요구사항 정의부터 설계·구현·테스트·배포·APK 패키징까지 전체 라이프사이클을 경험한 노하우로 각 단계의 리스크를 예측하고 서비스 품질에 끝까지 책임을 집니다.",
    ),
    (
        "4. 의사결정과 변경 이력의 문서화",
        "AI 협업 과정에서 속도에 매몰되지 않도록 개발 일정, 주요 이슈, 원인 및 해결 과정, 기술적 의사결정과 변경 히스토리를 문서로 남겨 재현 가능한 자산으로 관리합니다.",
    ),
    (
        "5. 메타인지를 통한 역량 확장과 소통 보완",
        "새로운 기술 영역에서는 전체 흐름을 파악한 뒤 AI로 학습·구현 속도를 높이고, 생각이나 의도를 글로 구조화할 때도 AI를 도구로 활용해 팀원과의 커뮤니케이션 정확도를 높입니다.",
    ),
)

COMPETENCIES = (
    ("프론트엔드 UI 개발", (
        "React·Next.js·TypeScript·Vue 기반 UI 개발 및 화면 구현",
        "검색·분류 선택 등 업무 기능을 포함한 공통 컴포넌트 설계 및 개발",
        "데이터와 UI 로직을 분리한 재사용 가능한 컴포넌트 구조 설계",
        "Props 기반 컴포넌트 제어 및 Redux Toolkit 상태 관리",
        "Vite·pnpm·Turborepo·ESLint·Prettier 기반 프로젝트 초기 개발환경 구성",
        "TanStack Router 기반 라우팅 및 Storybook 기반 컴포넌트 문서화 환경 구성",
        "기존 코드 분석 및 리팩토링을 통한 UI 코드 품질 관리",
        "ECharts·rMate Chart 등 차트 솔루션 분석 및 커스텀 구현·가이드 제공",
    )),
    ("공통 컴포넌트 및 개발환경 구성", (
        "프로젝트 초기 UI 개발환경 및 화면 구조 구성",
        "공통 컴포넌트 설계·개발 및 재사용 구조 구현",
        "반복되는 UI 기능을 공통 컴포넌트로 전환해 화면별 중복 구현을 줄이는 구조 설계",
        "UI 개발 가이드 및 공통 구현 기준 작성",
        "Storybook 기반 컴포넌트 관리 및 디자인 시스템(ODS) 구성",
        "GitHub Actions·GitHub Pages 기반 CI/CD 빌드·배포 자동화",
    )),
    ("웹 접근성 및 반응형·하이브리드 UI", (
        "KWCAG 2.2 기반 시맨틱 마크업 및 키보드·스크린리더 대응",
        "모바일 웹 접근성 2.2 및 앱 접근성 2.2 대응 경험",
        "웹 접근성 인증 심사 대응 및 인증 마크 획득 경험 (동양생명)",
        "Lighthouse 기반 웹 접근성 100점 달성 및 점검 결과 문서화",
        "KRDS 적용 공공 서비스 및 반응형·모바일 웹 구현",
        "Capacitor 기반 Android WebView 앱 구성 및 Safe Area·네이티브 동작 대응",
        "다양한 기기·브라우저에서 발생하는 UI 결함 분석 및 호환성 개선",
    )),
    ("AI 협업 개발 및 문제 해결", (
        "실무 도메인 이해를 바탕으로 AI에게 명확한 요구사항과 아키텍처 기준 제시",
        "AI 생성 코드의 실행 테스트, 예외 상황 검증 및 UI 세부 품질 직접 보완",
        "개발 일정·주요 이슈·기술적 의사결정의 체계적 문서화",
        "낯선 기술 스택에서도 전체 시스템 흐름을 파악해 빠르게 프로토타이핑 및 상용화",
        "Python·WeasyPrint 등 자동화 스크립트를 활용한 반복 업무 프로세스 개선",
    )),
    ("다국어·다국가 UI 대응", (
        "i18n 기반 다국어·다국가 서비스 UI 구현",
        "언어 전환 및 다국어 텍스트 처리, 한글·영문 혼합·이모지 대응",
        "언어별 텍스트 길이와 표현 차이를 고려한 UI 레이아웃 최적화",
        "삼성전자 서비스 운영 과정에서 RTL 언어를 포함한 거의 모든 언어권의 UI 대응",
        "언어별 읽기 방향과 정렬 기준 차이를 고려한 레이아웃 및 화면 구조 대응",
    )),
    ("금융·보험 도메인 UI", (
        "은행, 생명·손해보험, 다이렉트 보험, 증권 AI 서비스, 영업지원 시스템 UI 개발",
        "복잡한 업무 규칙과 다양한 화면 상태를 이해하기 쉬운 UI로 구현",
        "금융 서비스 모바일 UI 개발 및 공통 UI 가이드 작성",
        "대규모 금융 프로젝트의 화면 구조 및 개발 히스토리 파악",
        "담당 채널 업무 인수 및 개발 연속성 확보 (하나은행 250개 화면 인수)",
    )),
    ("UI 인터랙션 및 애니메이션", (
        "CSS(transition, animation)와 JavaScript를 활용한 UI 인터랙션 및 애니메이션 구현",
        "마이크로인터랙션을 활용한 UI의 생동감과 사용 경험 향상",
        "게임 브랜드 사이트·프로모션·이벤트 페이지에서 서비스 콘셉트에 맞춘 시각 효과와 모션 개발",
        "재사용 가능한 애니메이션 인터랙션 공통 컴포넌트 구현 (한화생명)",
        "LLM 입력 상황(대기·스트리밍·오류·입력 중)별 인터랙션 UI 구현 (미래에셋증권)",
    )),
    ("UI 파트 단독 수행 및 일정 관리", (
        "UI 파트 단독 수행 및 화면 구현부터 품질 검수까지 독립적 완수",
        "하루 평균 6~8페이지, 집중 작업 시 하루 최대 20~30페이지 개발 생산성",
        "백엔드 개발자 대상 데이터 바인딩 및 UI 연동 가이드 제공",
        "한화생명 프로젝트에서 공통 컴포넌트 및 초기 개발환경 구축으로 WBS 대비 약 1개월 반 일정 단축 기여",
        "신한라이프 337개 화면 공통 가이드 적용 및 연계 채널 3개 추가 대응 완료",
    )),
)

STACK = (
    ("AI 협업·자동화", "AI 기반 요구사항 설계·코드 검수·오류 분석·문서화, GitHub Actions, GitHub Pages, VitePress, Python, WeasyPrint"),
    ("UI 개발", "React, Next.js, TypeScript, JavaScript, Vue, Thymeleaf"),
    ("스타일링", "CSS3, SCSS Modules, Tailwind CSS, 다크 모드 대응"),
    ("UI 라이브러리", "Radix UI, Vuetify"),
    ("컴포넌트·라우팅", "Storybook, TanStack Router"),
    ("상태 관리·데이터", "Redux Toolkit, IndexedDB, JSON Import/Export"),
    ("시각화·차트", "ECharts, rMate Chart"),
    ("모바일 앱", "Capacitor, Android Studio, Safe Area·뒤로 가기/종료·스플래시·APK 빌드"),
    ("표준·접근성", "웹 표준, KWCAG 2.2, 모바일 웹 접근성 2.2, 앱 접근성 2.2, KRDS, 시맨틱 마크업, Lighthouse"),
    ("반응형 UI", "반응형 웹, 모바일 웹, 크로스 브라우징"),
    ("개발 환경·도구", "Vite, Turborepo, Node.js, pnpm, npm, Git, SVN, ESLint, Prettier"),
    ("테스트", "Vitest"),
    ("협업", "Jira, Confluence, Figma, PMS"),
)

CAREER = (
    ("2022.12.01 ~ 현재", "네티브", "React·Vue 기반 UI 개발, 공통 컴포넌트 설계 및 구현, 프로젝트 개발환경 구성"),
    ("2017.11.13 ~ 2022.12.01", "재인컴퍼니 (前 유아이랩)", "금융·공공·기업 분야 웹 UI 개발, 반응형·모바일 화면 구현, 웹 표준 및 웹 접근성 준수"),
    ("2016.02.15 ~ 2017.06.15", "넷마블", "게임 브랜드 웹사이트 및 서비스 운영 화면 개발, 게임 운영 도구 UI 구현"),
    ("2015.03.30 ~ 2016.01.18", "짙은", "웹 UI 개발 및 사내 R&D 프로젝트 수행"),
    ("2014.08.18 ~ 2015.02.18", "하이브랩", "웹 서비스 운영 및 프로모션 페이지 제작·개선"),
    ("2012.09.12 ~ 2014.07.31", "하이웹솔루션", "기업·서비스 웹사이트 구축 및 UI 개발, 웹 표준 및 접근성을 고려한 마크업"),
)

COMPANY_DETAILS = (
    ("네티브(주)", "2022.12 ~ 재직 중 | 정규직 · 선임", (
        "React·TypeScript·Vue 기반 금융·보험·공공 서비스 UI 개발",
        "프로젝트 초기 개발환경 구성 및 공통 컴포넌트·디자인 시스템 설계",
        "업무 기능을 포함한 공통 UI 개발 및 반응형 화면 구현",
        "웹 접근성 검수, UI 품질 관리 및 개발 가이드 제공",
    )),
    ("주식회사 재인컴퍼니 (前 유아이랩)", "2017.11 ~ 2022.12 | 정규직 · 과장", (
        "금융·보험·공공·기업 분야 웹사이트 및 업무 시스템 UI 개발",
        "HTML5·CSS3·SCSS 기반 PC·모바일 UI 구현",
        "금융 업무 화면 및 공통 UI 개발",
        "웹 표준·웹 접근성 개선과 기존 프로젝트 소스 분석",
        "화면 인수인계 및 UI 개발 가이드 작성",
    )),
    ("넷마블 주식회사", "2016.02 ~ 2017.06 | 계약직 · 사원", (
        "게임 브랜드 사이트 및 넷마블 공식 웹사이트 UI 개발·운영",
        "게임 운영툴 및 내부 서비스 관리 화면 구현",
        "게임 프로모션·이벤트 페이지의 시각적 연출 및 애니메이션 개발",
        "기존 서비스 유지보수 및 UI 개선",
    )),
    ("(주)짙은", "2015.03 ~ 2016.01 | 정규직 · 주임", (
        "기업·공공기관 웹사이트 구축 및 리뉴얼 UI 개발",
        "웹 표준·접근성을 고려한 HTML·CSS 기반 마크업",
        "웹진 등 콘텐츠 중심 서비스 화면 구현 및 운영",
        "내부 R&D 프로젝트 참여 및 기존 서비스 UI 개선",
    )),
    ("주식회사 하이브랩", "2014.08 ~ 2015.02 | 정규직 · 전임", (
        "스마일게이트 및 NHN Entertainment 게임 서비스 UI 개발",
        "게임 프로모션·이벤트 페이지의 시각 효과 및 인터랙션 구현",
        "NHN Technology Services 파견 근무를 통한 네이버 서비스 운영 UI 개발",
        "네이버 카페·블로그·지식iN·포스트 서비스 유지보수 및 개선",
    )),
    ("주식회사 하이웹솔루션", "2012.09 ~ 2014.07 | 정규직 · 주임", (
        "기업·공공기관 웹사이트 구축 및 리뉴얼 UI 개발",
        "HTML5·CSS3 기반 웹 표준 및 접근성 마크업",
        "PC·모바일·태블릿 대응 반응형 웹 및 모바일 웹 구현",
        "다국어 웹사이트 구축과 언어별 레이아웃 대응",
        "웹 접근성 개선 및 다양한 브라우저 환경의 UI 품질 관리",
    )),
)

IMPROVEMENTS = (
    ("Routine Challenger (개인 사이드 프로젝트)",
     "별도 백엔드 없이 모바일 웹·Android 앱 동시 지원 및 AI 생성 코드의 품질 확보 필요",
     "IndexedDB 로컬 저장소·JSON 백업, Turborepo 모노레포·Vitest 적용, Capacitor Android 네이티브 대응 및 직접 실행 검증·문서화",
     "웹 배포 및 Android APK 빌드 완주, 모바일 웹·앱 접근성 2.2 및 다크 모드 구현"),
    ("한화생명 융자 차세대 시스템 구축",
     "반복되는 금융 업무 UI의 구현 방식과 화면별 처리 구조 정리 필요",
     "공통 컴포넌트 37종 설계·구현, 업무 로직 포함 7종의 데이터/UI 로직 분리",
     "재사용 가능한 UI 구조 마련, WBS 대비 약 1개월 반 일정 단축에 기여, Lighthouse 접근성 100점"),
    ("신한라이프 GA 영업지원시스템",
     "다수 모바일 화면의 UI 일관성 확보 필요",
     "기존 소스를 분석해 공통 컴포넌트와 UI 가이드 정리",
     "337개 화면에 공통 UI 가이드 적용, 추가 연계 채널 3개 일정 내 대응"),
    ("하나은행 원큐 리뉴얼 구축",
     "채널 담당 인력 공백 발생",
     "기존 개발 히스토리와 화면 구조를 파악하고 250개 화면의 담당 업무 인수",
     "약 500페이지 개발 수행, 담당 채널 업무를 일정 차질 없이 이어서 완료"),
    ("미래에셋증권 AI Multi Agent 프레임워크 구축",
     "생성형 AI 대화 과정의 다양한 응답 상태를 UI에 반영할 필요",
     "대기·스트리밍·오류·입력 중 상태별 UI와 인터랙션 구현",
     "AI 대화 서비스 UI 단독 수행, 백엔드 개발자 2명의 데이터 연동 작업 지원"),
)

EDUCATION = (
    ("덕수정보산업고등학교", "정보처리과 — 2004.03 ~ 2007.02 [졸업]"),
    ("동원대학교", "컴퓨터게임애니메이션학과 전문학사(공학) — 2007.03 ~ 2009.02 [졸업] (3.85 / 4.5)"),
    ("국가평생교육진흥원(학점은행제)", "사회복지학 학사 — 2019.03 ~ 2023.08 [졸업] (3.54 / 4.5)"),
)
CERTIFICATES = (
    ("사회복지사 2급", "한국사회복지사협회", "2020.03.17"),
    ("웹디자인기능사", "한국산업인력공단", "2008.12.29"),
    ("정보처리기능사", "한국산업인력공단", "2008.02.27"),
    ("컴퓨터그래픽스운용기능사", "한국산업인력공단", "2006.07.24"),
    ("워드프로세서 1급", "대한상공회의소", "2006.02.03"),
)
TRAININGS = (
    ("GIS 플랫폼과 HTML5 및 Server Side JavaScript 과정", "대한상공회의소", "2013.05 ~ 2013.06"),
    ("GIS 소프트웨어 UI/UX 및 기획 과정", "대한상공회의소", "2013.06"),
)
AWARDS = (
    ("2013 웹어워드 코리아 미디어·정보서비스 부문 최우수상", "부천시립도서관"),
    ("2013 웹어워드 코리아 일반기업 부문 우수상", "유니온스틸"),
)

SELF_INTRO = (
    ("1. 좋아하는 일을 오래 하기 위해, 익숙한 영역 밖으로 나아가다", (
        "좋아하는 일을 오래 하고 싶었습니다.",
        "돌이켜보면 저는 좋아하는 일을 계속하기 위해 오히려 제가 해오던 업무와 익숙한 영역 안에서만 다음을 찾으려 했던 것 같습니다. 13년 넘게 금융·공공·기업 분야의 웹 UI를 구축하며 안정적인 전문성을 쌓았지만, 변화하는 기술 환경 속에서 한 단계 더 성장하려면 익숙한 틀을 깨고 직접 부딪혀야 한다고 판단했습니다.",
        "처음 접하는 기술이나 익숙하지 않은 코드라고 해서 반드시 처음부터 모든 것을 암기하듯 이해해야 하는 것은 아니었습니다. 오랜 시간 다양한 프로젝트를 경험하며 쌓아온 구조적 감각은 낯선 코드에서도 전체 흐름과 각 모듈의 역할을 유추할 수 있는 든든한 기반이 되었습니다.",
        "세부 문법을 모두 외우지 않더라도 전체 아키텍처와 데이터 흐름을 이해하고 있다면, 필요한 부분을 찾아 학습하고 AI의 도움을 받아 실제 동작하는 서비스로 완성해 나갈 수 있었습니다. 웹 퍼블리싱에서 출발해 React·TypeScript·Turborepo 모노레포와 Capacitor 기반 Android 앱 빌드까지 직접 완주한 'Routine Challenger' 프로젝트는 그 확장 가능성을 확인한 경험이었습니다.",
    )),
    ("2. AI를 바라보는 관점: 도구는 AI가 다루고, 방향과 품질은 사람이 책임진다", (
        "실제로 AI와 협업하여 개인 프로젝트를 기획·구현·배포하면서 개발과 AI 활용에 대한 명확한 기준을 세우게 되었습니다.",
        "**첫째, 산출물은 AI가 만들 수 있지만, 명령과 테스트는 사람이 합니다.** 원하는 결과를 얻으려면 무엇을 왜 만들 것인지 요구사항을 명확히 정의해야 합니다. AI가 생성한 결과물이 의도대로 동작하는지 검증하고, 예외 상황과 오류를 찾아 수정하도록 지시하는 것 역시 사람의 역할입니다. 결국 프로덕트의 방향과 완성도를 결정하는 주체는 사람입니다.",
        "**둘째, 바이브 코딩은 누구나 할 수 있지만, 아무나 책임질 수는 없습니다.** 코드를 빠르게 생성하는 것과 그 코드가 실제 사용자 환경에서 어떤 영향을 미치는지 판단하는 것은 전혀 다른 문제입니다. 잠재적인 결함을 발견하고 서비스의 품질과 유지보수성에 책임을 지려면 실무에서 다져진 경험과 판단력이 반드시 필요합니다.",
        "**셋째, 전체 개발 프로세스를 경험한 사람과 그렇지 않은 사람의 차이는 큽니다.** 요구사항 정의부터 설계, 구현, 테스트, 배포까지 전체 사이클을 경험해 본 사람은 각 단계에서 무엇을 점검해야 하는지 알고 있습니다. 다음 단계에서 발생할 수 있는 병목을 예측하고 문제의 원인을 빠르게 좁혀 나갈 수 있기에, AI를 훨씬 더 정교하게 활용할 수 있습니다.",
        "**넷째, 메타인지를 바탕으로 부족한 부분은 AI로 보완하고 강점은 극대화합니다.** 저는 생각이나 의도를 말과 글로 매끄럽게 풀어내는 데 다소 시간이 걸리는 편입니다. 그래서 제 생각을 더 명확하게 구조화하여 동료들에게 전달하기 위해 AI를 적극 활용합니다. AI에게 생각을 맡기는 것이 아니라, 제가 전달하고자 하는 핵심을 정제하는 도구로 삼아 협업의 정확도를 높이고 있습니다.",
    )),
    ("3. 앞으로의 방향: 검증된 UI 전문성에 유연한 기술 확장성을 더하다", (
        "앞으로도 한 가지 영역에만 안주하지 않고, 제가 가진 13년 이상의 UI 개발·웹 접근성·공통 컴포넌트 설계 역량 위에 새로운 기술과 AI 협업 워크플로를 유연하게 결합해 나가고자 합니다.",
        "잘하는 것은 더 깊이 발전시키고, 부족한 부분은 새로운 도구와 학습으로 빠르게 보완하면서 변화하는 개발 환경에서도 팀과 서비스에 실질적인 가치를 더하는 개발자로 성장하겠습니다.",
    )),
)

COVER_QUOTE = "좋아하는 일을 오래 하기 위해, 익숙한 영역 밖으로 나아가다"
COVER_AI_NOTE = "AI는 구현 속도를 높이는 도구이고, 방향 설정·검증·품질 책임은 13년 실무 경험과 판단력이 완성합니다."

_BOLD = re.compile(r"\*\*(.+?)\*\*")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def rich(value: str) -> str:
    return _BOLD.sub(r"<b>\1</b>", esc(value))


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{rich(x)}</li>" for x in items) + "</ul>"


CSS = r"""
:root {
  --ink: #334155;
  --strong: #1f2937;
  --muted: #64748b;
  --line: #d7e5f2;
  --accent: #2878e5;
  --soft: #eff7ff;
  --teal: #0f766e;
  --teal-bg: #f0fdfa;
  --teal-line: #99f6e4;
}

@page {
  size: A4;
  margin: 10mm 10mm 11.5mm 10mm;
  @bottom-left {
    content: "__FOOTER__";
    font-family: __FONT__;
    font-size: 6.8pt;
    color: #64748b;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: __FONT__;
    font-size: 6.8pt;
    color: #64748b;
  }
}

*, *::before, *::after { box-sizing: border-box; }
html { font-size: 8pt; }

body {
  font-family: __FONT__;
  font-size: 8pt;
  line-height: 1.38;
  color: var(--ink);
  margin: 0;
  word-break: keep-all;
  overflow-wrap: break-word;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

b, strong { font-weight: 700; color: var(--strong); }
a { color: inherit; text-decoration: none; }
p { margin: 0 0 4.5px; orphans: 2; widows: 2; }
ul { margin: 2px 0 3px; padding-left: 12px; }
li { margin: 0 0 1.5px; padding-left: 1px; break-inside: avoid; page-break-inside: avoid; }

section.doc-sec {
  margin-bottom: 14px;
}
section.page-start {
  break-before: page;
  page-break-before: always;
}

h2 {
  font-size: 10.2pt;
  color: var(--strong);
  margin: 14px 0 8px;
  padding: 3.5px 8px;
  background: linear-gradient(90deg, #edf5ff, #fff);
  border-left: 3.5px solid var(--accent);
  break-after: avoid;
  page-break-after: avoid;
}
section.doc-sec > h2:first-child { margin-top: 0; }

h3 {
  font-size: 8.8pt;
  color: var(--strong);
  margin: 0 0 3px;
  break-after: avoid;
  page-break-after: avoid;
}

.muted { color: var(--muted); }
.small { font-size: 7pt; line-height: 1.34; }
.note { font-size: 7pt; margin: 0 0 4px; break-after: avoid; page-break-after: avoid; }

.banner {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 10px;
  background: linear-gradient(110deg, #2878e5, #4567d9 58%, #6657cc);
  color: #fff;
  padding: 9px 13px;
  border-radius: 5px;
  margin-bottom: 9px;
  break-inside: avoid;
  page-break-inside: avoid;
}
.banner .t { font-size: 15pt; font-weight: 700; line-height: 1.15; }
.banner .s { font-size: 8.2pt; font-weight: 700; margin-top: 2px; }
.banner .meta { font-size: 7pt; text-align: right; line-height: 1.38; }

.part-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(95deg, #1e3a8a, #2878e5);
  color: #fff;
  padding: 6px 11px;
  border-radius: 4px;
  margin-bottom: 10px;
  break-inside: avoid;
  page-break-inside: avoid;
  break-after: avoid;
  page-break-after: avoid;
}
.part-banner .part-num {
  font-size: 7.2pt;
  font-weight: 700;
  letter-spacing: 0.06em;
  background: rgba(255, 255, 255, 0.18);
  padding: 2px 7px;
  border-radius: 3px;
}
.part-banner .part-title {
  font-size: 11.5pt;
  font-weight: 700;
}

.summary {
  background: linear-gradient(100deg, #eff7ff, #f6f9ff);
  border-left: 3px solid var(--accent);
  padding: 6px 10px;
  margin-bottom: 7px;
  break-inside: avoid;
  page-break-inside: avoid;
}
.summary p { margin: 0 0 3.5px; }
.summary p:last-child { margin: 0; }

.featured-side {
  border: 1.5px solid #2878e5;
  border-left: 4px solid #2878e5;
  border-radius: 5px;
  padding: 7px 10px;
  margin: 0 0 7px;
  background: linear-gradient(180deg, #f4f9ff 0%, #ffffff 35%);
  break-inside: avoid;
  page-break-inside: avoid;
}
.featured-side .badge-row {
  margin-bottom: 3px;
}
.featured-side .badge {
  display: inline-block;
  background: #2878e5;
  color: #fff;
  font-size: 6.5pt;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 3px;
  margin-right: 4px;
}
.featured-side .badge.sub {
  background: #0f766e;
}
.featured-side .head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 2px;
}
.featured-side .name {
  font-size: 9.4pt;
  font-weight: 700;
  color: #1e3a8a;
}
.featured-side .date {
  font-size: 7pt;
  color: var(--muted);
  white-space: nowrap;
}
.featured-side .desc {
  font-size: 7.5pt;
  color: var(--strong);
  background: #eaf3ff;
  padding: 3.5px 7px;
  border-radius: 3px;
  margin: 3px 0 4px;
}

.ai-philosophy {
  border: 1.2px solid #93c5fd;
  border-left: 3.5px solid #4567d9;
  border-radius: 5px;
  padding: 6px 9px;
  margin: 0 0 7px;
  background: #f8faff;
  break-inside: avoid;
  page-break-inside: avoid;
}
.ai-philosophy .ai-title {
  font-size: 8.2pt;
  font-weight: 700;
  color: #1e3a8a;
  margin-bottom: 4px;
}
.ai-philosophy table {
  width: 100%;
  border-collapse: collapse;
}
.ai-philosophy td {
  padding: 2.5px 4px;
  vertical-align: top;
  font-size: 7.2pt;
  line-height: 1.32;
  border-top: 1px solid #e2e8f0;
}
.ai-philosophy tr:first-child td {
  border-top: none;
}
.ai-philosophy td:first-child {
  width: 28%;
  font-weight: 700;
  color: var(--strong);
}

.card {
  border: 1px solid var(--line);
  border-left: 2.5px solid #8fc1f4;
  border-radius: 4px;
  padding: 6px 9px;
  margin: 0 0 6px;
  background: #fff;
  font-size: 7.7pt;
  line-height: 1.35;
  break-inside: avoid;
  page-break-inside: avoid;
}
.card .head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 2px;
  break-after: avoid;
  page-break-after: avoid;
}
.card .name { font-size: 8.8pt; font-weight: 700; color: #334155; }
.card .date { white-space: nowrap; font-size: 7pt; color: var(--muted); }
.card .role {
  font-size: 7.4pt;
  color: #475569;
  margin-bottom: 3px;
  break-after: avoid;
  page-break-after: avoid;
}
.card .summary-line {
  font-size: 7.5pt;
  color: #1f2937;
  background: #f7fbff;
  border-left: 2px solid #8fc1f4;
  padding: 2px 6px;
  margin: 2px 0 3px;
  break-after: avoid;
  page-break-after: avoid;
}

.lab {
  font-weight: 700;
  font-size: 7.5pt;
  margin: 3px 0 1.5px;
  color: var(--strong);
  break-after: avoid;
  page-break-after: avoid;
}

.chips { margin-bottom: 2px; break-after: avoid; page-break-after: avoid; }
.chips span {
  display: inline-block;
  background: #f3f6fa;
  color: #475569;
  border: 1px solid #dbe3ec;
  border-radius: 3px;
  font-size: 6.5pt;
  padding: 0.5px 4.5px;
  margin: 0 2.5px 1.5px 0;
}

.result {
  background: #effaf7;
  border-left: 2.5px solid #12a594;
  padding: 4px 7px;
  margin-top: 3.5px;
  border-radius: 0 3px 3px 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.result .lab { margin-top: 0; }
.result ul { margin-bottom: 0; }

.stats {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 6px;
  break-inside: avoid;
  page-break-inside: avoid;
}
.stats th {
  background: #eaf3ff;
  font-size: 6.8pt;
  color: #475569;
  font-weight: 600;
  padding: 3px 2px;
  border: 1px solid var(--line);
  text-align: center;
}
.stats td {
  font-size: 8.4pt;
  font-weight: 700;
  color: #334155;
  padding: 3px 2px;
  border: 1px solid var(--line);
  text-align: center;
}
.stats td.wide { font-size: 7.5pt; line-height: 1.3; font-weight: 500; padding: 3px 6px; text-align: left; }

.grid {
  width: 100%;
  border-collapse: separate;
  border-spacing: 4.5px;
  margin: 0 -4.5px;
}
.grid tr { break-inside: avoid; page-break-inside: avoid; }
.grid td {
  width: 50%;
  vertical-align: top;
  border: 1px solid var(--line);
  border-top: 2px solid #8fc1f4;
  border-radius: 4px;
  padding: 5.5px 7.5px;
  font-size: 7.2pt;
  line-height: 1.32;
  background: #fff;
  break-inside: avoid;
  page-break-inside: avoid;
}
.grid td.empty-cell {
  border: none;
  background: transparent;
}
.grid td h3 { font-size: 8.2pt; margin-bottom: 3px; }
.grid ul { margin-bottom: 0; padding-left: 11px; }
.grid li { margin-bottom: 1px; }

table.kv {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 5px;
}
table.kv tr { break-inside: avoid; page-break-inside: avoid; }
table.kv td {
  padding: 3px 6px;
  border-bottom: 1px solid var(--line);
  border-top: 1px solid var(--line);
  vertical-align: top;
  font-size: 7.4pt;
  line-height: 1.32;
}
table.kv td:first-child {
  width: 21%;
  font-weight: 700;
  color: #334155;
  background: #eaf3ff;
}

table.list {
  width: 100%;
  table-layout: fixed;
  border-collapse: collapse;
  font-size: 7.2pt;
  line-height: 1.28;
  margin-bottom: 6px;
}
table.list thead {
  display: table-header-group;
}
table.list thead tr {
  break-inside: avoid;
  page-break-inside: avoid;
  break-after: avoid;
  page-break-after: avoid;
}
table.list th {
  background: #2878e5;
  color: #fff;
  text-align: left;
  padding: 3.5px 5px;
  font-weight: 700;
  border: 1px solid #2878e5;
}
table.list td {
  padding: 2.8px 5px;
  border-bottom: 1px solid var(--line);
  border-left: 1px solid #eef4fa;
  border-right: 1px solid #eef4fa;
  vertical-align: top;
}
table.list tbody tr:nth-child(even) td { background: #f7fbff; }
table.list tbody tr {
  break-inside: avoid;
  page-break-inside: avoid;
}

table.improve-table th:nth-child(1) { width: 17%; }
table.improve-table th:nth-child(2) { width: 23%; }
table.improve-table th:nth-child(3) { width: 31%; }
table.improve-table th:nth-child(4) { width: 29%; }

.qa {
  border: 1px solid var(--line);
  border-radius: 4px;
  padding: 7px 10px;
  margin-bottom: 6px;
  background: #fff;
  break-inside: avoid;
  page-break-inside: avoid;
}
.qa h3 {
  font-size: 8.8pt;
  color: #1e3a8a;
  margin-bottom: 4px;
  padding-bottom: 2px;
  border-bottom: 1px solid #e2e8f0;
  break-after: avoid;
  page-break-after: avoid;
}
.qa p { margin: 0 0 4.5px; text-align: justify; line-height: 1.42; }
.qa p:last-child { margin: 0; }

.quote {
  color: #1f2937;
  font-weight: 700;
  font-size: 9.2pt;
  margin: 0 0 7px;
  padding: 6px 9px;
  background: #f8fbff;
  border-left: 3.5px solid #4567d9;
  break-after: avoid;
  page-break-after: avoid;
}
.quote .sub-q {
  font-size: 7.6pt;
  font-weight: 500;
  color: #475569;
  margin-top: 2px;
}

.side-links {
  margin-top: 5px;
  padding-top: 4px;
  border-top: 1px solid #d7e5f2;
  font-size: 7pt;
  font-weight: 700;
}
.side-links a {
  color: #2878e5;
  text-decoration: underline;
}

@media screen {
  body { max-width: 176mm; margin: 14px auto; padding: 0 8px; background: #fff; }
}
@media print {
  body { width: auto; margin: 0; padding: 0; }
}
"""


def build_css(footer: str) -> str:
    return CSS.replace("__FONT__", FONT_STACK).replace("__FOOTER__", f"{NAME} - {footer}")


def banner(title: str, sub: str, meta: str = "") -> str:
    return (
        f"<div class='banner'><div><div class='t'>{esc(title)}</div>"
        f"<div class='s'>{esc(sub)}</div></div>"
        f"<div class='meta'>{meta}</div></div>"
    )


def part_header(part_label: str, title: str) -> str:
    return (
        f"<div class='part-banner'>"
        f"<span class='part-title'>{esc(title)}</span>"
        f"<span class='part-num'>{esc(part_label)}</span>"
        f"</div>"
    )


def h2(title: str) -> str:
    return f"<h2>{esc(title)}</h2>"


def sec(title: str, body: str, *, page_start: bool = False, extra_cls: str = "") -> str:
    cls_parts = ["doc-sec"]
    if page_start:
        cls_parts.append("page-start")
    if extra_cls:
        cls_parts.append(extra_cls)
    return f"<section class='{' '.join(cls_parts)}'>{h2(title)}{body}</section>"


def compute_stats() -> dict[str, int]:
    sectors = Counter(p.sector for p in PROJECTS)
    frameworks = Counter(p.framework for p in PROJECTS if p.framework)
    return {
        "total": len(PROJECTS),
        "finance": sectors["finance"],
        "public": sectors["public"],
        "enterprise": sectors["enterprise"],
        "react": frameworks["react"],
        "vue": frameworks["vue"],
    }


def count_label() -> str:
    return "40건 이상"


def check_stats(stats: dict[str, int]) -> None:
    for key, expected in EXPECTED.items():
        actual = stats[key]
        valid = actual >= expected if key == "total" else actual == expected
        if not valid:
            baseline = f"{expected}건 이상" if key == "total" else str(expected)
            print(f"[경고] 통계 '{key}': 데이터={actual} / 기준={baseline}", file=sys.stderr)


def intro_box() -> str:
    return "<div class='summary'>" + "".join(f"<p>{rich(x)}</p>" for x in INTRO) + "</div>"


def stats_table() -> str:
    s = compute_stats()
    heads = ["총 경력", "총 프로젝트", SECTORS["finance"], SECTORS["public"], SECTORS["enterprise"], "React", "Vue"]
    vals = [
        YEARS_LABEL, count_label(), f"{s['finance']}건", f"{s['public']}건",
        f"{s['enterprise']}건", f"{s['react']}건", f"{s['vue']}건",
    ]
    out = "<table class='stats'><tr>" + "".join(f"<th>{esc(x)}</th>" for x in heads) + "</tr><tr>"
    out += "".join(f"<td>{esc(x)}</td>" for x in vals) + "</tr>"
    out += "<tr><th colspan='3'>웹 접근성</th><th colspan='2'>화면 개발 생산성</th><th colspan='2'>주요 경험</th></tr>"
    out += (
        "<tr><td class='wide' colspan='3'>한화생명·경기도교육청·동양생명 Lighthouse Accessibility 100점 · "
        "KWCAG 2.2 · 모바일/앱 접근성 2.2 · 동양생명 품질인증 마크 획득</td>"
    )
    out += f"<td class='wide' colspan='2'>{esc(PRODUCTIVITY)}</td>"
    out += "<td class='wide' colspan='2'>Routine Challenger(웹·Android 앱) · AI 협업 개발 · 공통 컴포넌트 37종 · 단독 수행</td></tr></table>"
    return out


def career_summary_table() -> str:
    rows = "".join(
        f"<tr><td>{esc(period)}</td><td><b>{esc(company)}</b></td><td>{esc(summary)}</td></tr>"
        for period, company, summary in CAREER
    )
    return (
        "<table class='list'>"
        "<thead><tr><th style='width:22%'>재직 기간</th><th style='width:24%'>회사명</th><th style='width:54%'>주요 담당 업무</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
    )


def routine_challenger_card(*, compact: bool = False) -> str:
    title, meta, desc, items, stack, links = ROUTINE_CHALLENGER
    shown_items = items[:5] if compact else items
    link_html = " &nbsp;|&nbsp; ".join(
        f"<a href='{esc(url)}'>{esc(label)} ({esc(url.replace('https://', ''))})</a>"
        for label, url in links
    )
    chips_html = "<div class='chips'>" + "".join(f"<span>{esc(x)}</span>" for x in stack) + "</div>"
    return (
        "<article class='featured-side'>"
        "<div class='badge-row'>"
        "<span class='badge'>대표 사이드 프로젝트</span>"
        "<span class='badge sub'>웹 배포 &amp; Android APK 빌드 완료</span>"
        "<span class='badge sub'>모바일 웹·앱 접근성 2.2</span>"
        "</div>"
        "<div class='head'>"
        f"<div class='name'>▶ {esc(title)}</div>"
        f"<div class='date'>{esc(meta)}</div></div>"
        f"<div class='desc'>{esc(desc)}</div>"
        f"{chips_html}"
        f"{ul(shown_items)}"
        f"<div class='side-links'>{link_html}</div>"
        "</article>"
    )


def ai_philosophy_box() -> str:
    rows = "".join(
        f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>"
        for k, v in AI_PRINCIPLES
    )
    return (
        "<div class='ai-philosophy'>"
        "<div class='ai-title'>AI 협업 개발 원칙 — 도구는 AI가 다루고, 방향·검증·품질은 실무 경험이 책임집니다</div>"
        f"<table><tbody>{rows}</tbody></table>"
        "</div>"
    )


def other_side_cards() -> str:
    cards = []
    for proj_title, meta, desc, items, stack, links in OTHER_SIDE_PROJECTS:
        link_html = " &nbsp;|&nbsp; ".join(
            f"<a href='{esc(url)}'>{esc(label)}</a>"
            for label, url in links
        )
        chips_html = "<div class='chips'>" + "".join(f"<span>{esc(x)}</span>" for x in stack) + "</div>"
        cards.append(
            "<article class='card'><div class='head'>"
            f"<div class='name'>▶ {esc(proj_title)}</div>"
            f"<div class='date'>{esc(meta)}</div></div>"
            f"<div class='summary-line'>{esc(desc)}</div>"
            f"{chips_html}"
            f"{ul(items)}"
            f"<div class='side-links'>{link_html}</div>"
            "</article>"
        )
    return "".join(cards)


def competency_grid(start: int = 0, end: int | None = None) -> str:
    items = COMPETENCIES[start:end]
    cells = [f"<td><h3>{esc(title)}</h3>{ul(lines)}</td>" for title, lines in items]
    if len(cells) % 2 == 1:
        cells.append("<td class='empty-cell'></td>")
    rows = ["<tr>" + "".join(cells[i:i + 2]) + "</tr>" for i in range(0, len(cells), 2)]
    return "<table class='grid'><tbody>" + "".join(rows) + "</tbody></table>"


def stack_table() -> str:
    return "<table class='kv'>" + "".join(
        f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in STACK
    ) + "</table>"


def project_card(p: Project) -> str:
    f = p.featured
    if not f:
        return ""
    return (
        "<article class='card'><div class='head'>"
        f"<div class='name'>{esc(p.client)} {esc(p.title)}</div><div class='date'>{esc(p.period)}</div></div>"
        f"<div class='role'>역할: {esc(f.role_full)} &nbsp;|&nbsp; 기여도: {esc(f.share)}</div>"
        "<div class='chips'>" + "".join(f"<span>{esc(x)}</span>" for x in f.stack) + "</div>"
        f"<div class='lab'>주요 업무</div>{ul(f.duties)}"
        f"<div class='result'><div class='lab'>주요 성과</div>{ul(f.results)}</div></article>"
    )


def featured_cards() -> str:
    cards_html = "".join(project_card(p) for p in PROJECTS if p.featured)
    return (
        "<div class='note muted'>※ 기여도는 해당 프로젝트 내 UI 개발 파트 기준입니다.</div>"
        + cards_html
    )


def project_table() -> str:
    rows = "".join(
        f"<tr><td>{esc(p.period)}</td><td>{esc(p.client)}</td><td>{esc(p.title)}</td><td>{esc(p.role)}</td></tr>"
        for p in PROJECTS
    )
    table_head = (
        "<thead><tr><th style='width:20%'>기간</th><th style='width:18%'>고객사</th>"
        "<th style='width:43%'>프로젝트명</th><th style='width:19%'>담당</th></tr></thead>"
    )
    return f"<table class='list'>{table_head}<tbody>{rows}</tbody></table>"


def unified_career_section(title: str = "회사 경력 및 담당 업무 상세") -> str:
    cards = []
    for idx, (company, detail_meta, duties) in enumerate(COMPANY_DETAILS):
        career_period, career_name, career_summary = CAREER[idx] if idx < len(CAREER) else ("", company, "")
        header_meta = detail_meta if detail_meta else career_period
        summary_html = (
            f"<div class='summary-line'><b>주요 업무 요약</b> ({esc(career_period)} · {esc(career_name)}): {esc(career_summary)}</div>"
            if career_summary else ""
        )
        cards.append(
            "<article class='card'><div class='head'>"
            f"<div class='name'>{esc(company)}</div>"
            f"<div class='date'>{esc(header_meta)}</div></div>"
            f"{summary_html}{ul(duties)}</article>"
        )
    return sec(title, "".join(cards))


def improvement_table() -> str:
    rows = "".join(
        "<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>"
        for row in IMPROVEMENTS
    )
    return (
        "<table class='list improve-table'>"
        "<thead><tr><th>프로젝트명</th><th>상황 및 과제</th><th>해결 방법</th><th>확인 가능한 결과</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
        "<p class='small muted'>※ 사용자 이탈률, 전환율, 개발 시간 절감률 등 별도 측정 자료가 없는 지표는 기재하지 않았습니다. "
        "일정 단축 및 화면·컴포넌트 수 등 확인 가능한 사실을 중심으로 성과를 정리했습니다.</p>"
    )


def education_table() -> str:
    rows = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in EDUCATION)
    return "<table class='kv'>" + rows + "</table>"


def credentials_table() -> str:
    certs = "<br>".join(f"{esc(a)} — {esc(b)} ({esc(c)})" for a, b, c in CERTIFICATES)
    trains = "<br>".join(f"{esc(a)} — {esc(b)} ({esc(c)})" for a, b, c in TRAININGS)
    awards = "<br>".join(f"{esc(a)} ({esc(b)})" for a, b in AWARDS)
    return (
        "<table class='kv'>"
        + "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in (("자격증", certs), ("교육 이수", trains), ("수상", awards)))
        + "</table>"
    )


def self_intro_blocks() -> str:
    out = []
    for heading, paragraphs in SELF_INTRO:
        body = f"<h3>{esc(heading)}</h3>" + "".join(f"<p>{rich(p)}</p>" for p in paragraphs)
        out.append(f"<section class='qa'>{body}</section>")
    return "".join(out)


def site_link() -> str:
    return f"<a href='{esc(SITE_URL)}'>{esc(SITE_LABEL)}</a>"


def ai_and_side_section(title: str = "핵심 사이드 프로젝트 (Routine Challenger) 및 AI 협업 개발") -> str:
    return sec(
        title,
        routine_challenger_card(compact=False) + ai_philosophy_box() + other_side_cards(),
    )


def application_body() -> str:
    """입사지원서: 첫 페이지부터 핵심 요약·경력·기술 스택·핵심 역량·학력/자격을 일목요연하게 배치."""
    head = (
        "<section class='doc-sec'>"
        + banner(f"{NAME} 입사지원서", ROLE, f"{site_link()}<br>{esc(TAGLINE)}")
        + h2("지원자 요약 및 핵심 성과")
        + intro_box()
        + stats_table()
        + "</section>"
    )
    return (
        head
        + sec("재직 경력 요약", career_summary_table())
        + sec("기술 스택", stack_table())
        + sec("핵심 역량", competency_grid(), page_start=True)
        + sec("학력 · 자격 · 교육 · 수상", education_table() + credentials_table())
    )


def career_detail_body() -> str:
    """상세경력기술서: Routine Challenger 및 AI 협업 개발을 최상단 핵심 섹션으로 전면 배치."""
    head = (
        "<section class='doc-sec'>"
        + banner(f"{NAME} 상세경력기술서", ROLE, f"{site_link()}<br>{esc(TAGLINE)}")
        + h2("경력 요약")
        + stats_table()
        + "</section>"
    )
    return (
        head
        + ai_and_side_section("핵심 사이드 프로젝트 (Routine Challenger) 및 AI 협업 개발")
        + sec("대표 실무 프로젝트 및 성과", featured_cards(), page_start=True)
        + sec("문제 해결 및 업무 개선 사례", improvement_table(), page_start=True)
        + unified_career_section("회사 경력 및 담당 업무 상세")
        + sec(f"전체 프로젝트 이력 ({count_label()})", project_table(), page_start=True)
    )


def cover_letter_body() -> str:
    """자기소개서: 도전 계기, AI를 바라보는 4가지 핵심 기준, 향후 성장 방향을 명확한 소제목으로 구조화."""
    head = (
        "<section class='doc-sec'>"
        + banner(f"{NAME} 자기소개서", ROLE, f"{site_link()}<br>{esc(TAGLINE)}")
        + f"<div class='quote'>“{esc(COVER_QUOTE)}”<div class='sub-q'>{esc(COVER_AI_NOTE)}</div></div>"
        + "</section>"
    )
    return head + self_intro_blocks()


def integrated_body() -> str:
    """통합본: 입사지원서 + 상세경력기술서 + 자기소개서를 중복 배너·통계 없이 하나의 흐름으로 통합."""
    part1_head = (
        "<section class='doc-sec'>"
        + banner(f"{NAME} 입사지원서 · 경력기술서 · 자기소개서", ROLE, f"{site_link()}<br>{esc(TAGLINE)}")
        + part_header("PART 01 · APPLICATION", "입사지원서")
        + h2("지원자 요약 및 핵심 성과")
        + intro_box()
        + stats_table()
        + "</section>"
    )
    part1 = (
        part1_head
        + sec("재직 경력 요약", career_summary_table())
        + sec("기술 스택", stack_table())
        + sec("핵심 역량", competency_grid(), page_start=True)
        + sec("학력 · 자격 · 교육 · 수상", education_table() + credentials_table())
    )
    part2 = (
        "<section class='doc-sec page-start'>"
        + part_header("PART 02 · CAREER DETAIL", "상세경력기술서")
        + h2("핵심 사이드 프로젝트 (Routine Challenger) 및 AI 협업 개발")
        + routine_challenger_card(compact=False)
        + ai_philosophy_box()
        + other_side_cards()
        + "</section>"
        + sec("대표 실무 프로젝트 및 성과", featured_cards(), page_start=True)
        + sec("문제 해결 및 업무 개선 사례", improvement_table(), page_start=True)
        + unified_career_section("회사 경력 및 담당 업무 상세")
        + sec(f"전체 프로젝트 이력 ({count_label()})", project_table(), page_start=True)
    )
    part3 = (
        "<section class='doc-sec page-start'>"
        + part_header("PART 03 · COVER LETTER", "자기소개서")
        + f"<div class='quote'>“{esc(COVER_QUOTE)}”<div class='sub-q'>{esc(COVER_AI_NOTE)}</div></div>"
        + "</section>"
        + self_intro_blocks()
    )
    return part1 + part2 + part3


DOCUMENTS: dict[str, tuple[str, str, callable]] = {
    "application": ("입사지원서", "입사지원서", application_body),
    "career_detail": ("상세경력기술서", "상세경력기술서", career_detail_body),
    "cover_letter": ("자기소개서", "자기소개서", cover_letter_body),
    "integrated": ("입사지원서_통합본", "입사지원서 · 상세경력기술서 · 자기소개서", integrated_body),
}


def render_html(doc_key: str) -> str:
    _, footer_label, body_fn = DOCUMENTS[doc_key]
    css = build_css(footer_label)
    body = body_fn()
    return (
        "<!DOCTYPE html><html lang='ko'><head><meta charset='utf-8'>"
        f"<title>{esc(NAME)} - {esc(footer_label)}</title>"
        f"<style>{css}</style></head><body>{body}</body></html>"
    )


def build_pdf(doc_key: str, out_dir: Path) -> Path:
    import weasyprint  # type: ignore

    title_ko, _, _ = DOCUMENTS[doc_key]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{NAME}_{title_ko}.pdf"
    html_str = render_html(doc_key)
    weasyprint.HTML(string=html_str).write_pdf(str(out_path))
    return out_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PDF 빌드 스크립트")
    parser.add_argument(
        "--only",
        choices=list(DOCUMENTS.keys()),
        default=None,
        help="특정 문서만 생성",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("./output"),
        help="PDF 출력 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    stats = compute_stats()
    check_stats(stats)
    args = parse_args()
    targets = [args.only] if args.only else list(DOCUMENTS.keys())
    for key in targets:
        pdf_path = build_pdf(key, args.out)
        print(f"생성 완료: {pdf_path}")


if __name__ == "__main__":
    main()

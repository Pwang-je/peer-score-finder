// 2027학년도 편입학 모집요강 29개교 원서접수 · 제출서류 · 기재/파일명/블라인드 가이드 데이터
// 기준: 업로드된 2027학년도 대학별 편입학 모집요강 PDF 29개교 원문 전수 검수 (2027 숭실대 해제본 포함)

export const RECRUIT_GUIDE_META = {
  year: 2027,
  totalCount: 29,
  updatedNote: '2027학년도 편입학 모집요강 PDF 29개교(숭실대 신규 해제본 · 성균관대 포함) 원문 기준',
  excludedNote:
    '※ 업로드된 2027 모집요강 29개교 기준입니다. (가톨릭대·덕성여대·상명대·한국공학대·한성대 등은 2027 PDF 미탑재로 제외 · 일부 대학 일정/제출세부는 추후 입학처 공지 확인 필요)'
};

export const CRITICAL_ALERTS_SUMMARY = [
  {
    id: 'marking',
    level: 'critical',
    title: '서류 여백(우측 상·하단) 기재 필수',
    schools: [
      { univ: '건국대(서울)', detail: '모든 제출서류 상단 오른쪽에 모집단위명 · 수험번호 · 성명 기재 (PDF 업로드)' },
      { univ: '홍익대(서울·세종)', detail: '모든 제출서류 각 장 우측 상단에 수험번호 · 성명 · 모집단위 자필 기재 (등기우편)' },
      { univ: '성균관대', detail: '선택 실적증빙자료 우측 상단에 목록표 연번 기재 (임의 블라인드 금지)' },
      { univ: '경희대', detail: '의·약학 / 서류형 증빙서류 우측 하단에 목록표 순서대로 쪽번호 기재' },
      { univ: '한양대(ERICA)', detail: '외국대 수료·졸업증명서 하단에 대학 주소·전화·팩스·홈피·이메일 기재 / TOEFL은 ETS ID·PW 기재' }
    ]
  },
  {
    id: 'filename',
    level: 'warning',
    title: '파일명 엄격 지정 업로드',
    schools: [
      { univ: '한국외국어대', detail: '전체 서류 1개 PDF 합본 업로드 — 파일명: 수험번호.pdf' },
      { univ: '서울여자대', detail: '전체 서류 1개 PDF 합본 업로드 — 파일명: 수험번호_이름.pdf' },
      { univ: '아주대', detail: '항목별 PDF 스캔 후 ZIP 압축 업로드 — 파일명: 수험번호9자리.zip (예: 710200001.zip)' }
    ]
  },
  {
    id: 'blind',
    level: 'info',
    title: '블라인드 · 임의 가림 금지 · 사진 주의',
    schools: [
      { univ: '임의 가림 금지 (4개교)', detail: '세종대(블라인드·암호·워터마크 금지), 아주대·인천대(성적·자격증명서 원본 임의 가림 금지), 성균관대(실적자료 원본 그대로 스캔)' },
      { univ: '포트폴리오 블라인드 필수', detail: '경희대(예술), 국민대(건축설계·조형·영화), 인천대(조형예술·디자인·도시건축 개인식별정보 삭제)' },
      { univ: '사진 학교마크 금지 (숭실대)', detail: '원서접수 증명사진에 출신학교 마크·교명 노출 금지' },
      { univ: '학계서·서류 친인척 기재 금지', detail: '건국, 경희, 단국, 동덕여, 서강, 서울시립, 서울여, 성균관, 숙명여, 아주, 이화여, 인천, 인하, 중앙, 한양, 한양ERICA' }
    ]
  }
];

export const RECRUIT_GUIDES_2027 = [
  {
    id: 'sogang',
    univ: '서강대학교',
    group: '서성한·이',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 17.(목) 18:00',
    applyNote: '온라인 접수만 진행 (접수 시 제출서류 없음)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-15T10:00:00+09:00', end: '2026-12-17T18:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T09:00:00+09:00', end: '2027-01-18T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-26T18:00:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만',
    docPeriod: '2027. 1. 13.(수) ~ 1. 18.(월) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '1개 PDF 파일 업로드 (30MB 이하, 우편제출 불가 / 2027. 1. 10. 이후 발급본)',
    finalOriginalsDeadline: '2027. 2. 5.(금) ~ 2. 26.(금) 18:00 (등기우편 소인 또는 방문)',
    commonDocs: {
      appForm: '불필요 (온라인 접수로 대체)',
      completionForm: '미발급 시 이수학점·졸업소요학점 규정/학칙 사본 제출',
      transcriptRule: '평점 및 만점기준 필수 · 2개교↑ 시 모든 전적대 제출 (반영은 최종 출신대)',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 PDF (≤30MB)', text: '전체 서류를 1개 PDF 파일(30MB 이하)로 병합 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '친인척 신상 금지', text: '입학원서 및 제출서류에 부모·친인척 성명, 직장명 등 신상 기재 금지' }
  },
  {
    id: 'skku',
    univ: '성균관대학교',
    group: '서성한·이',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 16.(수) 10:00 ~ 12. 18.(금) 17:00',
    applyNote: '정원외 특별전형 지원자는 접수 직후 전원 서류 제출 유의',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-16T10:00:00+09:00', end: '2026-12-18T17:00:00+09:00' },
      { type: 'doc', label: '정원외 서류제출', start: '2026-12-16T10:00:00+09:00', end: '2026-12-19T14:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T10:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T23:59:59+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '일반·학사 1단계 합격자 / 정원외 전원',
    docPeriod: '정원외 전원: 12. 16.(수) ~ 12. 19.(토) 14:00 | 일반·학사 1단계 합격자(1.12 발표): 2027. 1. 13.(수) ~ 1. 15.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '1개 PDF 파일 업로드 (10MB 이하 / 입학원서<서식1> 온라인 입력 후 출력 포함)',
    finalOriginalsDeadline: '2027. 2. 24.(수)까지 등기우편 제출 (입학처 안내 확인)',
    commonDocs: {
      appForm: '필수 (<서식1> 온라인 입력 후 출력하여 서류에 포함)',
      completionForm: '본교 [서식] 수료예정확인서(p.29, 담당자 확인필) + 수강신청내역확인서',
      transcriptRule: '백분위 평점평균 기재 (미기재 시 서류평가로 대체) · 2개교↑ 시 모든 전적대 제출 (반영은 최근 재학대)',
      studyPlan: '선택 실적증빙자료 목록표<서식2> + 증빙자료 5매 이내 (일반 자소서 없음)',
      englishTest: '해당 전형/학과 (요강 확인)'
    },
    markingRule: {
      level: 'partial',
      badge: '실적자료 우측상단 연번',
      text: '선택 제출 실적증빙자료 각 장 우측 상단에 목록표 상의 연번 기재 필수 (미기재 시 평가 미반영)'
    },
    filenameRule: { level: 'free', badge: '1개 PDF (≤10MB)', text: '순서대로 1개 PDF(10MB 이하, 파일명 자유) 병합 업로드' },
    blindRule: {
      level: 'anti_blind',
      badge: '실적자료 블라인드 금지',
      text: '실적증빙자료는 별도 블라인드 처리 없이 원본 스캔 제출 · 목록표/서류에 지원자·출신교·부모 친인척 실명 등 기재 금지'
    }
  },
  {
    id: 'hanyang',
    univ: '한양대학교(서울)',
    group: '서성한·이',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '일반·학사·간호(야)는 1단계 합격자만 2단계 원서접수 및 서류제출 진행',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '새터민·군위탁 서류', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T23:59:59+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T10:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-25T18:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '일반·학사·간호(야) 1단계 / 새터민·군위탁 전원',
    docPeriod: '1단계 합격자(1.13 발표): 2027. 1. 13.(수) ~ 1. 15.(금) 17:00 | 새터민·군위탁: ~ 12. 10.(목) 우편 소인',
    docMethodCategory: 'mixed',
    docMethod: '온라인 PDF (특수전형 우편)',
    docDetail: '일반·학사·간호(야)는 1개 PDF(10MB 이하) 업로드 + 학업계획서 온라인 입력 / 새터민·군위탁은 우편',
    finalOriginalsDeadline: '2027. 2. 5.(금) ~ 2. 25.(목) 도착 등기우편',
    commonDocs: {
      appForm: '일반·학사는 불필요 / 해외대·새터민·군위탁만 입학원서 포함',
      completionForm: '본교 수료예정확인서 양식(p.22) 있음',
      transcriptRule: '평점·이수학점 기재 · 2개교↑ 시 최근 2개 대학까지만 반영 (모두 제출)',
      studyPlan: '온라인 입력 (일반·학사·새터민·군위탁, 1단계 합격 후)',
      englishTest: '자연계열 공인영어 성적표 필수 (ID/PW/URL 입력)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 수기 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '파일명 자유 (≤10MB)', text: '파일명 자유 (다운로드 시 임의 파일명 자동 변환) · 10MB 이하 1개 PDF' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 인적·친인척 금지', text: '학업계획서에 부모·친인척 실명 및 사회·경제적 지위(직종·직장·직위 등) 암시 금지' }
  },
  {
    id: 'cau',
    univ: '중앙대학교',
    group: '중경외시',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 18:00',
    applyNote: '마감일 18:00 전 기본자료 입력 완료 시 18:20까지 결제 가능',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T18:00:00+09:00' },
      { type: 'doc', label: '1단계 서류·학계서', start: '2027-01-15T10:00:00+09:00', end: '2027-01-16T16:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-28T23:59:59+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '일반선발 1단계 합격자(1.15 발표) + 우선선발 전원',
    docPeriod: '2027. 1. 15.(금) ~ 1. 16.(토) 16:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (2파일 구분)',
    docDetail: '필수서류(업로드Ⅰ) / 선택서류(업로드Ⅱ) 구분하여 각 50MB 이하 PDF 업로드 + 학업계획서 입력',
    finalOriginalsDeadline: '2027. 2. 28.(일) 우편발송 접수일까지 (등기우편 필수)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: '100점 만점 환산점수(실기/해당) · 전적대 2개교↑ 시 모두 제출',
      studyPlan: '온라인 입력 (서류제출 기간 내) + (선택)학업능력 입증서류 요약서',
      englishTest: '해당 전형/학과 (우선선발·요강 기준)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '필수/선택 각 ≤50MB', text: '필수서류(업로드Ⅰ)·선택서류(업로드Ⅱ) 구분 업로드 (각 50MB 이하 PDF)' },
    blindRule: { level: 'essay_pii_ban', badge: '친인척 신상 금지', text: '학업계획서 및 제출서류 내 부모·친인척 성명, 직장명 등 신상 기재 금지' }
  },
  {
    id: 'khu',
    univ: '경희대학교',
    group: '중경외시',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '지원자 전원 서류 제출 + 의·약학 1단계 합격자(1.6 발표)는 2단계 서류 추가 제출',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2026-12-08T10:00:00+09:00', end: '2026-12-11T17:00:00+09:00' },
      { type: 'doc', label: '학은제 예정자 서류', start: '2026-12-14T10:00:00+09:00', end: '2026-12-28T17:00:00+09:00' },
      { type: 'doc', label: '의·약학 2단계 서류', start: '2027-01-06T18:00:00+09:00', end: '2027-01-08T15:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-19T09:00:00+09:00', end: '2027-02-23T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원 (의·약학 1단계 합격자 2단계 추가)',
    docPeriod: '지원자 전체: 12. 8.(화) ~ 12. 11.(금) 17:00 | 학은제 예정자: 12. 14.~12. 28. | 의·약학 2단계: 2027. 1. 6.~1. 8. 15:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '유웨이 원서접수 페이지 온라인 업로드 (의·약학/서류형 증빙서류·학업계획서 포함)',
    finalOriginalsDeadline: '2027. 2. 19.(금) ~ 2. 23.(화) 우편발송',
    commonDocs: {
      appForm: '온라인 입력 대체 (출력본 제출 안내 없음)',
      completionForm: '본교 2학년 수료예정확인서 양식(p.33) 있음',
      transcriptRule: '백분위 점수 반영 · 2개교↑ 시 재학한 모든 대학 성적증명서 제출 (반영은 최종 소속대)',
      studyPlan: '의·약학 / 서류형(전자정보·스포츠지도) 지원자 온라인 입력',
      englishTest: '해당 전형/학과 (의·약학 등)'
    },
    markingRule: {
      level: 'partial',
      badge: '증빙서류 우측하단 쪽번호',
      text: '의·약학 및 서류형 증빙서류는 목록표 순서대로 우측 하단에 쪽번호 기재 필수 (문서확인번호 가림 주의)'
    },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '항목별/목록 순서대로 PDF 업로드 (별도 파일명 강제 없음)' },
    blindRule: {
      level: 'blind_required',
      badge: '서류·포트폴리오 블라인드',
      text: '의·약학/서류형 학계서·증빙에 본인 성명·출신대·부모 친인척 기재 금지 · 예술계열 포트폴리오 블라인드 필수'
    }
  },
  {
    id: 'hufs',
    univ: '한국외국어대학교',
    group: '중경외시',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 16.(수) 17:00',
    applyNote: '필기고사 성적순 선발 (지원자 전원 서류 제출)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-16T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2027-01-11T10:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-22T09:00:00+09:00', end: '2027-02-24T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2027. 1. 11.(월) 10:00 ~ 1. 15.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '입학원서 포함 전체 서류를 1개 PDF 파일로 병합해 원서접수 사이트 업로드 (우편·방문 불가)',
    finalOriginalsDeadline: '2027. 2. 22.(월) ~ 2. 24.(수) 등기우편 소인 유효 (방문 불가)',
    commonDocs: {
      appForm: '필수 (입학원서 1부 포함하여 스캔/병합)',
      completionForm: '수료(졸업)예정확인서(필요한 경우, 학적 담당자 확인필)',
      transcriptRule: '전 학년 성적증명서 1부 (정량 반영 없음, 지원자격 확인용)',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: {
      level: 'strict',
      badge: '파일명: 수험번호.pdf',
      text: '전체 제출서류를 순서대로 정렬한 1개 PDF의 파일명을 반드시 「수험번호.pdf」로 저장해 업로드'
    },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 또는 가림 규정 별도 없음 (원본 스캔 제출)' }
  },
  {
    id: 'uos',
    univ: '서울시립대학교',
    group: '중경외시',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '공인영어성적표(음악학과 제외 전원)는 원서접수 기간 내 업로드 필수!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '공인영어 업로드', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '2단계 서류·학계서', start: '2027-01-12T10:00:00+09:00', end: '2027-01-15T18:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '공인영어: 전원 / 학력·성적·학계서: 2단계·실기대상자(1.12 발표)',
    docPeriod: '공인영어: 12. 8.~12. 10. 17:00 | 학력·성적·학계서: 2027. 1. 12.(화) ~ 1. 15.(금) 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (≤5MB)',
    docDetail: '원서접수 사이트 업로드 (5MB 이하 PDF) + 학업계획서 온라인 입력 (마감까지 수정 가능)',
    finalOriginalsDeadline: '최종등록자 등기우편 제출 (합격자 안내문 공지)',
    commonDocs: {
      appForm: '온라인 입력 대체 (출력 제출 안내 없음)',
      completionForm: '입학처 2학년 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: 'GPA 100점 환산 반영 · 2개교↑ 시 모든 전적대 성적증명서 필수 제출',
      studyPlan: '온라인 입력 (2단계 합격자 발표 후 1. 12.~1. 15.)',
      englishTest: '전원 필수 (음악학과 제외, 원서접수 기간 내 업로드)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 수기 기재 규정 없음' },
    filenameRule: { level: 'free', badge: 'PDF (≤5MB)', text: '5MB 이하 PDF 업로드 (별도 파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 신상 금지', text: '학업계획서에 본인 포함 부모·친인척 실명, 직장명 등 사회·경제적 지위 기재 금지' }
  },
  {
    id: 'ewha',
    univ: '이화여자대학교',
    group: '서성한·이',
    portal: '입학처 공고(대행사)',
    applyPeriod: '2026. 12. 1.(화) 13:00 ~ 12. 3.(목) 17:00',
    applyNote: '원서접수처는 입학처 홈페이지 공고 대행 사이트 이용 (수험생 유의사항 확인)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T13:00:00+09:00', end: '2026-12-03T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2026-12-21T13:00:00+09:00', end: '2026-12-23T13:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-22T18:00:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자 (약학은 지원자 전체)',
    docPeriod: '2026. 12. 21.(월) 13:00 ~ 12. 23.(수) 13:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '원서접수 사이트 PDF 업로드 + 성적·학업계획서 입력 (우편·방문 불가)',
    finalOriginalsDeadline: '국내: 2027. 2. 19.(금) 소인 | 해외: 2027. 2. 22.(월) 도착 우편',
    commonDocs: {
      appForm: '온라인 입력 대체 (서류 업로드 ②~⑤ 원본 추후 제출)',
      completionForm: '입학처 홈페이지 수료예정확인서 양식 있음',
      transcriptRule: '만점평점 동일 입력 · 2개교↑ 시 반드시 모든 전적대 성적증명서 입력 및 제출',
      studyPlan: '온라인 입력 (서류제출 기간 12. 21.~12. 23. 13:00)',
      englishTest: '공인어학성적표 제출 대상자 (ID/PW·코드 입력, ~12. 23. 13:00)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '원서접수 사이트 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '부모·친인척 금지', text: '입학원서·제출서류에 부모(친인척 포함) 실명 및 직종·직장·직위 등 사회적·경제적 지위 기재 금지' }
  },
  {
    id: 'konkuk',
    univ: '건국대학교(서울)',
    group: '건동홍',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 1.(화) 09:30 ~ 12. 3.(목) 17:00',
    applyNote: '요강 p.10 우측 상단 기재 필수 학교! 접수 시 제출서류 없음',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T09:30:00+09:00', end: '2026-12-03T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-05T14:00:00+09:00', end: '2027-01-07T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '일반 1단계 합격자(1.5 발표) / 우선선발 2단계 대상자',
    docPeriod: '2027. 1. 5.(화) ~ 1. 7.(목) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 업로드 + 학업계획서 온라인 입력 (마감일 기준 3개월 이내 발급본)',
    finalOriginalsDeadline: '2027. 2. 19.(금)까지 등기우편 제출 (추후 안내)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '미발급 시 별도 안내 확인 (요강 내 수료예정확인서 별도 서식 없음)',
      transcriptRule: '전체 성적 백분위 기재 필수 · 2개교↑ 시 전적대학 + 최종 출신대 성적증명서 모두 제출',
      studyPlan: '온라인 입력 (서류제출 기간 내 원서접수 사이트)',
      englishTest: '전형별/학과별 해당자 확인 (요강 기준)'
    },
    markingRule: {
      level: 'critical',
      badge: '★ 모든 서류 우측 상단 기재',
      text: '【필수·요강 p.10】 모든 제출서류 상단 오른쪽에 「모집단위명, 수험번호, 성명」을 반드시 기재한 뒤 스캔/업로드'
    },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '진학어플라이 PDF 업로드 (파일명 강제 규정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 성명·친인척 금지', text: '학업계획서에 지원자 성명 및 부모·친인척 실명·직장·직위 등 암시 금지 / 제출서류 친인척 신상 금지' }
  },
  {
    id: 'dongguk',
    univ: '동국대학교',
    group: '건동홍',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 21.(월) 10:00 ~ 12. 23.(수) 17:00',
    applyNote: '1단계 합격 시 2단계 전형료 납부(1. 13.~1. 15. 16:00) 후 서류 업로드',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-21T10:00:00+09:00', end: '2026-12-23T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T10:00:00+09:00', end: '2027-01-16T16:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만',
    docPeriod: '2027. 1. 13.(수) 1단계 발표 이후 ~ 1. 16.(토) 16:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '입학원서 출력본 포함 순서대로 1개 PDF(50MB 내외 권장) 병합 업로드 (ZIP·암호 불가)',
    finalOriginalsDeadline: '2027. 2. 24.(수) 우편 소인 유효 (봉투 라벨지 부착 등기우편)',
    commonDocs: {
      appForm: '필수 (1번 순서로 진학어플라이 출력 후 함께 스캔)',
      completionForm: '미발급 시 별도 문의/확인 (요강 별도 확인서 양식 없음)',
      transcriptRule: '100점 만점 환산점수 기재 필수 · 2개교↑ 시 모든 전적대 성적증명서 제출',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 수기 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 PDF (자동변환)', text: '파일명 지정 불필요 (수신 시 수험번호로 자동 변환) · 1개 PDF 합본 업로드' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음 (암호 설정 절대 불가)' }
  },
  {
    id: 'hongik',
    univ: '홍익대학교(서울·세종)',
    group: '건동홍',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 9.(수) 17:00',
    applyNote: '★ 모든 서류 각 장 우측 상단 자필 기재! 방문접수 불가(우편 발송)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-09T17:00:00+09:00' },
      { type: 'doc', label: '세종 공인영어표', start: '2026-12-07T10:00:00+09:00', end: '2026-12-09T18:00:00+09:00' },
      { type: 'doc', label: '본 서류제출(우편)', start: '2027-01-08T09:00:00+09:00', end: '2027-01-12T17:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '인문·자연 1단계(1.7 18시 이후 발표) / 미술 전원 / 세종 공인영어 전원',
    docPeriod: '세종 공인영어표: 12. 7.~12. 9. 18:00(PDF) | 본 서류: 2027. 1. 8.(금) ~ 1. 12.(화) 등기우편(1. 12. 도착/마감 확인)',
    docMethodCategory: 'mail',
    docMethod: '등기우편 (방문 불가)',
    docDetail: '발송용 봉투표지 부착 후 등기·택배 등 조회 가능 우편 제출 (세종캠 어학성적표만 접수 시 ≤10MB PDF)',
    finalOriginalsDeadline: '원서접수/서류제출 시 원본 우편 제출 (예정자 보완서류는 추후 합격자 안내문 참조)',
    commonDocs: {
      appForm: '필수 (편입학원서 1부 원서접수 사이트 출력 후 동봉)',
      completionForm: '수료예정증명서(또는 재학/휴학증명서 등 요강 기준)',
      transcriptRule: '전 학년 성적증명서 1부 (평점 기재)',
      studyPlan: '없음',
      englishTest: '세종캠퍼스 공인영어전형 등 해당자 (접수 시 PDF 업로드)'
    },
    markingRule: {
      level: 'critical',
      badge: '★ 모든 서류 우측 상단 자필',
      text: '【필수·요강 p.10,24】 제출하는 모든 서류 각 장의 우측 상단에 지원자의 「수험번호, 성명, 모집단위」를 반드시 자필 기재'
    },
    filenameRule: { level: 'free', badge: '우편제출 (세종어학 ≤10MB)', text: '본 서류는 우편 제출 · 세종캠 공인영어표만 10MB 이하 PDF 업로드' },
    blindRule: { level: 'none', badge: '원본 우편 제출', text: '별도 블라인드 규정 없음 (우측 상단 인적사항 자필 기재 필수)' }
  },
  {
    id: 'kookmin',
    univ: '국민대학교',
    group: '국숭세단',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 1.(화) 10:00 ~ 12. 3.(목) 18:00',
    applyNote: '건축설계·예체능·정원외는 원서접수 직후 서류·작품집 제출 대상 확인',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T10:00:00+09:00', end: '2026-12-03T18:00:00+09:00' },
      { type: 'doc', label: '서류제출(대상자)', start: '2027-01-08T14:00:00+09:00', end: '2027-01-13T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-23T17:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '인문·자연(건축설계 제외) 1단계(1.8 14시 발표) / 예체능·건축설계·정원외 전원',
    docPeriod: '2027. 1. 8.(금) 14:00 ~ 1. 13.(수) 17:00 (단 예체능 작품집은 원서접수 시 10MB 이하 PDF)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '원본 스캔 PDF 병합 업로드 (2027년 1월 이후 발급분 / 기졸업·기수료자는 이전 발급 가능)',
    finalOriginalsDeadline: '2027. 2. 23.(화) 17:00까지 우편 소인 (수료·학위예정자 등 최종등록자)',
    commonDocs: {
      appForm: '불필요 (본교에서 자체 출력하므로 제출 불필요)',
      completionForm: '본교 <수료예정확인서> 양식(p.28) 있음',
      transcriptRule: '100점 만점 환산점수 필수 (수기 시 직인) · 2개교↑ 시 모든 대학 제출 (인정학점 포함 최종대 반영)',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 PDF 병합', text: '제출서류 순서대로 1개 PDF 병합 업로드 (작품집은 10MB 이하)' },
    blindRule: {
      level: 'blind_required',
      badge: '작품집 블라인드 필수',
      text: '건축설계·조형·영화 작품집 등 실기서류 내 개인식별정보 블라인드 필수'
    }
  },
  {
    id: 'soongsil',
    univ: '숭실대학교',
    group: '국숭세단',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 10.(목) 18:00',
    applyNote: '【신규 해제 2027 요강 반영】 첨단학과 7배수 / 기타 11배수 1단계 선발',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-10T18:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-08T10:00:00+09:00', end: '2027-01-12T18:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만 (1. 8. 10:00 발표)',
    docPeriod: '2027. 1. 8.(금) 10:00 ~ 1. 12.(화) 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: 'A4 스캔 PDF 온라인 업로드 (우편·방문 불가 / 2026. 12. 9. 이후 발급본만 인정)',
    finalOriginalsDeadline: '2027. 2. 24.(수) 우편 소인 유효 (발송용 봉투표지 부착 등기우편)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '미발급 시 본교 [별표4] 수료예정확인서 양식 (학점은행제 70학점↑은 학력증명서 불필요)',
      transcriptRule: '백분위 환산점수 기재 필수 · 2개교↑ 시 최종 전적대학만 제출 (0학기 이수 시 직전 대학)',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 수기 기재 규정 없음' },
    filenameRule: { level: 'free', badge: 'PDF 업로드 (암호금지)', text: '파일명 지정 없음 (암호화·편집제한 PDF 업로드 불가)' },
    blindRule: {
      level: 'blind_required',
      badge: '접수사진 학교마크 금지',
      text: '원서접수 증명사진에 출신학교를 알 수 있는 사진(학교마크·교명 노출) 업로드 금지 (p.12)'
    },
    isUpdated: true
  },
  {
    id: 'sejong',
    univ: '세종대학교',
    group: '국숭세단',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 17.(목) 17:00',
    applyNote: '창의소프트·예체능·특성화고/재직자는 전원 등기우편, 인문·자연은 6배수 온라인',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '서류제출(대상자)', start: '2027-01-07T10:00:00+09:00', end: '2027-01-08T20:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-19T09:00:00+09:00', end: '2027-02-23T23:59:59+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '일반·학사(창의소프트 제외)·농어촌 필답 6배수(1.6 15시 발표) / 예체능·창의소프트·특성화 전원',
    docPeriod: '온라인(6배수): 2027. 1. 7.(목) 10:00 ~ 1. 8.(금) 20:00 | 등기우편(전원 대상): 1. 7.~1. 8. 소인 유효',
    docMethodCategory: 'mixed',
    docMethod: '혼합 (온라인 PDF / 등기우편)',
    docDetail: '온라인 대상자는 1개 PDF(페이지당 1장 스캔, 2027. 1. 1. 이후 발급) · 우편 대상자는 봉투표지 부착 등기',
    finalOriginalsDeadline: '2027. 2. 19.(금) ~ 2. 23.(화) 등기우편 (예정자 최종증명서·성적표)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 [수료(졸업)예정 확인서](p.27) 양식 또는 재학증명서 담당자 수기 기재·직인',
      transcriptRule: '창의소프트·예체능 백분율 표기 필수 · 2개교↑ 시 재학한 모든 대학(학점은행 포함) 성적증명서 제출',
      studyPlan: '없음 (창의소프트·예체능 요강 확인)',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 PDF (장당 1면)', text: '온라인 대상자는 전체 서류를 페이지당 1장씩 1개 PDF로 업로드' },
    blindRule: {
      level: 'anti_blind',
      badge: '블라인드·가림 절대 금지',
      text: '【주의·p.24】 제출 서류에 임의 블라인드, 비밀번호, 워터마크 설정 금지 (열람용 제출 불가)'
    }
  },
  {
    id: 'dankook',
    univ: '단국대학교(죽전·천안)',
    group: '국숭세단',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '죽전(일괄/단계별) vs 천안(공인영어 먼저, 공통서류 연말) 일정 상이 유의!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '죽전일괄·천안영어', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T18:00:00+09:00' },
      { type: 'doc', label: '천안 공통서류', start: '2026-12-31T10:00:00+09:00', end: '2027-01-04T18:00:00+09:00' },
      { type: 'doc', label: '죽전 1단계 서류', start: '2027-01-11T10:00:00+09:00', end: '2027-01-12T18:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '죽전 일괄 전원 / 죽전 단계별 1단계(1.8 발표) / 천안 공인영어·공통서류',
    docPeriod: '죽전 일괄·천안 공인영어: 12. 7.~12. 11. 18:00 | 천안 공통서류: 12. 31.~1. 4. 18:00 | 죽전 단계별(1단계): 2027. 1. 11.~1. 12. 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 파일 업로드 (우편·방문 불가 / 천안 의·약학 1단계 불합격자는 공통서류 제외)',
    finalOriginalsDeadline: '최종등록자 추후 합격자 안내문 공지 (2027. 2. 28. 전적대 제적 기준)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '입학안내 홈페이지 [수료(예정)확인서] 다운로드 (천안/죽전)',
      transcriptRule: '누적 백분위 성적 반영 · 2개교↑ 시 지원자격 충족 1개 대학 입력 (2학기↑ 이수 대학 반영)',
      studyPlan: '해당 전형(실적/면접 등) 자기소개서 (원서사이트)',
      englishTest: '천안 보건·의약학 전원 필수 (12. 7.~12. 11. PDF 업로드)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '진학어플라이 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '자소서 친인척 금지', text: '자기소개서 작성 시 부모·친인척 성명, 직장명 등 신상 기재 금지' }
  },
  {
    id: 'kwangwoon',
    univ: '광운대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 17.(목) 17:00',
    applyNote: '입학홈페이지(iphak.kw.ac.kr) 안내 · 서류대상자(15배수) 등기우편만 허용',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '서류제출(15배수)', start: '2027-01-18T15:00:00+09:00', end: '2027-01-21T23:59:59+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '서류제출 대상자 (모집인원 15배수, 1. 18. 15:00 발표)',
    docPeriod: '2027. 1. 18.(월) ~ 1. 21.(목) (1. 21. 등기우편 소인 유효)',
    docMethodCategory: 'mail',
    docMethod: '등기우편 (방문 불가)',
    docDetail: '본교 입학처(화도관 109호) 등기우편 제출 (방문 제출 불가 · 입학원서 출력본 포함)',
    finalOriginalsDeadline: '2027. 2. 19.(금) 등기우편 소인 유효 (예정자 추가 최종서류)',
    commonDocs: {
      appForm: '필수 (원서접수 사이트에서 입학원서 출력 후 동봉)',
      completionForm: '본교 수료예정확인서 양식(p.34) 있음',
      transcriptRule: '100점 만점 환산 백분율 기재 · 2개교↑ 시 이수한 모든 전적대학 성적증명서 제출',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 수기 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '등기우편 제출', text: '온라인 파일 제출 없음 (등기우편으로 원본 직접 송부)' },
    blindRule: { level: 'none', badge: '원본 우편 제출', text: '별도 블라인드 규정 없음' }
  },
  {
    id: 'myongji',
    univ: '명지대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 17.(목) 17:00',
    applyNote: '17:00 이전 접속 시 작성된 원서는 최대 17:20까지 결제 가능',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출(ZIP)', start: '2027-01-14T09:00:00+09:00', end: '2027-01-18T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2027. 1. 14.(목) ~ 1. 18.(월)',
    docMethodCategory: 'online_zip',
    docMethod: '온라인 ZIP',
    docDetail: '제출서류 순서대로 1개 ZIP 파일 압축 업로드 (입학원서 출력 스캔 포함)',
    finalOriginalsDeadline: '2027. 2. 19.(금) 우체국 소인 유효 (입학원서 동봉 등기우편)',
    commonDocs: {
      appForm: '필수 (입학원서 출력 후 스캔 포함, 최종 원본에도 동봉)',
      completionForm: '미발급 시 재학·휴학·제적증명서 등 안내 참조',
      transcriptRule: '100점 만점 백분위 점수 반영 · 전적대학 성적증명서 제출',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 ZIP (파일명 자유)', text: '제출서류 순서대로 1개 ZIP 파일 압축 (파일명은 본인 지정, 다운로드 시 자동 변경)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '학생 서류 블라인드 규정 없음 (대학 내부 평가 시 블라인드 처리)' }
  },
  {
    id: 'gachon',
    univ: '가천대학교',
    group: '광명·경기·인천',
    portal: '입학처(대행기관)',
    applyPeriod: '2026. 12. 2.(수) 09:00 ~ 12. 4.(금) 18:00',
    applyNote: '가천대 입학처 홈페이지 접속 → 원서접수 대행기관 이동',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-02T09:00:00+09:00', end: '2026-12-04T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2026-12-02T09:00:00+09:00', end: '2027-01-22T13:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-22T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 2.(수) ~ 2027. 1. 22.(금) 13:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '저용량 1개 PDF 합본 업로드 (우편·방문 제출 불가 / 암호 해제 필수)',
    finalOriginalsDeadline: '2027. 2. 22.(월) 도착분 (예정자 최종서류 방문 또는 우편)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '입학홈피 자료실 <서식3> 수료예정확인서(기관장 직인/담당자 확인필)',
      transcriptRule: '전체 평점평균 및 100점 만점 백분위 성적 필수 (수기 시 직인) · 2개교↑ 시 전체 대학 제출',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '1개 PDF (파일명 자유)', text: '여러 문서는 1개 PDF 합본 (파일명 자유, 암호 해제 필수)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음' }
  },
  {
    id: 'inha',
    univ: '인하대학교',
    group: '광명·경기·인천',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 11.(금) 18:00',
    applyNote: '계약학과만 접수 12. 10.~12. 16. · 일반/학사 10배수(의학 3배수) 1. 15. 발표',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T18:00:00+09:00' },
      { type: 'doc', label: '정원외 서류제출', start: '2026-12-07T10:00:00+09:00', end: '2026-12-15T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-15T14:00:00+09:00', end: '2027-01-19T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T18:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '정원외 전원 / 일반·학사 10배수(의학 3배수)',
    docPeriod: '정원외 전원: 12. 7.~12. 15. 17:00 | 일반·학사: 2027. 1. 15.(금) 14:00 ~ 1. 19.(화) 17:00 (의학·계약 학계서 ~1. 18. 12:00)',
    docMethodCategory: 'mixed',
    docMethod: '온라인 PDF (계약학과 우편)',
    docDetail: '온라인 업로드 (입학원서 출력 스캔 포함 / 2개월 이내 2026. 10. 7. 이후 발급분) · 계약학과는 1. 19. 소인 등기',
    finalOriginalsDeadline: '2027. 2. 24.(수)까지 (최종 등록 시 업로드 서류 원본 제출)',
    commonDocs: {
      appForm: '필수 (온라인 접수 후 입학원서 출력하여 제출서류에 포함)',
      completionForm: '미발급 시 이수·수료 안내 기준 확인',
      transcriptRule: '백분위 점수 반영 · 2개교↑ 시 모든 전적대 성적증명서 제출 권장',
      studyPlan: '의학과·계약학과 온라인 입력 (~2027. 1. 18. 12:00) 등',
      englishTest: '해당 모집단위 (의학과 등)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '유웨이 원서접수 사이트 업로드 (계약학과는 봉투표지 부착 등기우편)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 블라인드 금지어', text: '학업계획서·활동보고서 등 블라인드 평가 자료에 성명·출신교·가족·부모·친인척 실명·직위 기재 금지' }
  },
  {
    id: 'ajou',
    univ: '아주대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 9.(수) 09:00 ~ 12. 12.(토) 18:00',
    applyNote: '★ 항목별 PDF 스캔 후 「수험번호9자리.zip」 압축 업로드! (1개월 이내 11. 9. 이후 발급분)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-09T09:00:00+09:00', end: '2026-12-12T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류(ZIP)', start: '2026-12-09T09:00:00+09:00', end: '2026-12-15T18:00:00+09:00' },
      { type: 'doc', label: '1단계 학계서', start: '2027-01-20T09:00:00+09:00', end: '2027-01-22T18:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-26T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원 (단 학업계획서는 1단계 합격자만)',
    docPeriod: '서류 업로드(전원): ~ 12. 15.(화) 18:00 | 학계서 입력(1단계 1. 20. 발표): 2027. 1. 20.~1. 22.',
    docMethodCategory: 'online_zip',
    docMethod: '온라인 ZIP',
    docDetail: '서류 1개 항목당 1개 PDF로 스캔 후 전체를 수험번호9자리.zip으로 압축 업로드',
    finalOriginalsDeadline: '2027. 2. 26.(금)까지 원본 우편 제출',
    commonDocs: {
      appForm: '필수 (항목 01. 입학원서.pdf 등 포함하여 압축)',
      completionForm: '미발급 시 입학처 안내 양식/사유 확인',
      transcriptRule: '4.5/4.3/4.0/100점 기준 순 · 2개교↑ 시 인정받고자 하는 대학 서류 제출 (Q4)',
      studyPlan: '1단계 합격자 온라인 입력 (2027. 1. 20.~1. 22.)',
      englishTest: '해당 전형/학과 (요강 기준)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 기재 규정 없음' },
    filenameRule: {
      level: 'strict',
      badge: '파일명: 수험번호9자리.zip',
      text: '【엄격 지정】 서류별 PDF를 「수험번호9자리.zip」 (예: 710200001.zip)으로 압축하여 업로드'
    },
    blindRule: {
      level: 'anti_blind',
      badge: '자격서류 원본 가림 금지',
      text: '성적·자격증빙 등 원본 서류 임의 삭제·블라인드 금지 · 학업계획서에만 본인/친인척 신상 기재 금지'
    }
  },
  {
    id: 'kyonggi',
    univ: '경기대학교',
    group: '광명·경기·인천',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 1.(화) 09:00 ~ 12. 4.(금) 17:00',
    applyNote: '온라인 업로드가 아닌 원본 [방문 및 우편] 제출 대학',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T09:00:00+09:00', end: '2026-12-04T17:00:00+09:00' },
      { type: 'doc', label: '서류제출(우편·방문)', start: '2026-12-01T09:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2027. 1. 15.(금) 17:00까지 도착',
    docMethodCategory: 'mail',
    docMethod: '등기우편·방문 제출',
    docDetail: '원본 서류 방문 또는 등기우편 제출 (입학원서 출력본 포함, 마감 시한까지 지원자격 충족)',
    finalOriginalsDeadline: '2027. 2. 19.(금) (수료/졸업 예정자 최종서류)',
    commonDocs: {
      appForm: '필수 (원서접수 사이트 입학원서 출력 후 함께 제출)',
      completionForm: '미발급 시 대학 입학안내 홈피 <수료(예정)확인서> 대체 가능',
      transcriptRule: '전적대 성적 백분위 점수 반영 · 2개교↑ 시 지원자격 충족 1개 출신대학 입력 (모든 서류 원본 원칙)',
      studyPlan: '없음',
      englishTest: '해당 전형(요강 기준)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '우편·방문 원본 제출', text: '온라인 업로드 없음 (원본 우편·방문 직접 제출)' },
    blindRule: { level: 'none', badge: '원본 제출', text: '별도 블라인드 규정 없음' }
  },
  {
    id: 'incheon',
    univ: '인천대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 9.(수) 17:00',
    applyNote: '최종합격자 최종서류도 우편이 아닌 온라인 업로드로 제출!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-09T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T17:00:00+09:00' },
      { type: 'final', label: '최종성적 온라인', start: '2027-02-12T09:00:00+09:00', end: '2027-02-19T17:00:00+09:00' },
      { type: 'final', label: '최종졸업·수료', start: '2027-02-12T09:00:00+09:00', end: '2027-02-22T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 11.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (탭별)',
    docDetail: '원서접수 대행사 사이트 내 서류 항목(탭)별 PDF 업로드 (기한 내 수정 가능)',
    finalOriginalsDeadline: '2027. 2. 12.(금)~2. 19.(금) 최종성적 / ~2. 22.(월) 수료·졸업증명서 온라인 업로드',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체 / 개명 시 불일치 확인서+초본)',
      completionForm: '입학홈피 양식 <수료(졸업)예정확인서> + 재학/휴학증명서 함께 제출',
      transcriptRule: '평점 백분율 반영 · 전적대 성적증명서 제출',
      studyPlan: '없음 (창업가산점 등 해당자만 증빙)',
      englishTest: '해당 모집단위 (요강 확인)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '항목별 PDF 업로드', text: '항목(탭)별 PDF 업로드 (파일명 지정 없음)' },
    blindRule: {
      level: 'anti_blind',
      badge: '원본 가림금지 / 포폴 삭제',
      text: '성적·학력 원본서류는 블라인드 없이 업로드 · 조형예술·디자인·도시건축 포트폴리오는 수험번호·이름·얼굴 등 개인식별정보 삭제 필수'
    }
  },
  {
    id: 'kau',
    univ: '한국항공대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 1.(화) 09:00 ~ 12. 4.(금) 18:00',
    applyNote: '단과대 통합모집 운영 (원서접수 시작일 이후 발급분만 인정)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T09:00:00+09:00', end: '2026-12-04T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2027-01-08T09:00:00+09:00', end: '2027-01-19T16:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2027. 1. 8.(금) ~ 1. 19.(화) 16:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '원서접수 시스템 온라인 PDF 업로드 (우편·방문 불가 / 미제출 시 불합격)',
    finalOriginalsDeadline: '최종 합격 후 입학 전까지 원본 제출 (합격자 안내문 공지)',
    commonDocs: {
      appForm: '온라인 입력 대체 (출력본 별도 제출 안내 없음)',
      completionForm: '미발급 시 본교 수료예정확인서 양식 확인',
      transcriptRule: '총 취득학점·전체 평점평균 백분위 기재 필수 · 2개교↑ 시 최종 소속 대학 성적증명서만 제출',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '진학어플라이 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음' }
  },
  {
    id: 'hyu_erica',
    univ: '한양대학교(ERICA)',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 17.(목) 17:00',
    applyNote: '서울캠과 중복지원 가능 · 2027학년도부터 전원 온라인 PDF 제출로 변경',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-15T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류·자소서', start: '2026-12-15T10:00:00+09:00', end: '2026-12-18T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-22T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 18.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 업로드 + 자기소개·학업계획서 온라인 입력 (우편·방문 불가)',
    finalOriginalsDeadline: '2027. 2. 22.(월) 우편 소인 유효 (최종등록자 등기우편 재제출)',
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 [양식1] 수료예정확인서(p.26) 또는 재학·휴학증명서 담당자 수기 기재+직인',
      transcriptRule: '전체 학년 평점평균 기재 · 2개교↑ 시 최근 2개 대학까지만 반영 (최종+직전대 제출)',
      studyPlan: '온라인 입력 ([양식2] 자기소개 및 학업계획서, 12. 15.~12. 18. 17:00)',
      englishTest: '공인영어 전형/기회균형 해당자 (TOEFL은 성적표에 ETS ID/PW 기재)'
    },
    markingRule: {
      level: 'partial',
      badge: '외국대 하단 · 토플 ID/PW',
      text: '외국대 출신자 수료/졸업증명서 하단에 대학 주소·전화·팩스·홈피·이메일 기재 / TOEFL iBT는 성적표에 ETS ID·PW 기재'
    },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '진학어플라이 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '자소·학계서 신상 금지', text: '자기소개·학업계획서 및 제출서류에 부모·친인척 성명, 직장명 등 신상 기재 금지' }
  },
  {
    id: 'sookmyung',
    univ: '숙명여자대학교',
    group: '여대',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 1.(화) 10:00 ~ 12. 3.(목) 17:00',
    applyNote: '1단계 합격자(1. 5. 17시 발표)는 2단계 전형료 납부(1. 5.~1. 7. 16시) 필수',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T10:00:00+09:00', end: '2026-12-03T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류·학계서', start: '2027-01-05T17:00:00+09:00', end: '2027-01-11T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '학사·일반 1단계 합격자만 (1. 5. 17시 발표)',
    docPeriod: '2027. 1. 5.(화) 17:00 ~ 1. 11.(월) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 업로드 + 지원동기·학업계획서 온라인 입력 (학력 12. 13. 이후 / 성적 12. 27. 이후 발급본)',
    finalOriginalsDeadline: '2027. 2. 19.(금) 소인 (단, 해외대/특수 최종서류 ~2. 22. 도착, 방문 불가 등기우편)',
    commonDocs: {
      appForm: '온라인 입력 대체 (수험표 필답시험 지참)',
      completionForm: '본교 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: '백분율 환산점수 기준 반영 · 2개교↑ 시 모든 전적대 성적증명서 제출 필수 (반영은 최종대)',
      studyPlan: '온라인 입력 (지원동기 및 학업계획서, 1. 5.~1. 11. 17:00)',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '진학어플라이 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 인적·친인척 금지', text: '지원동기 및 학업계획서에 본인·부모·친인척 성명 및 직종·직장·직위 등 사회·경제적 지위 암시 금지' }
  },
  {
    id: 'dongduk',
    univ: '동덕여자대학교',
    group: '여대',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 14.(월) 11:00 ~ 12. 18.(금) 18:00',
    applyNote: '지원자 전원 서류 업로드 (원서접수 시작일 이후 발급본 원칙)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T11:00:00+09:00', end: '2026-12-18T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류·학계서', start: '2026-12-14T11:00:00+09:00', end: '2026-12-22T18:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 14.(월) 11:00 ~ 12. 22.(화) 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '유웨이 원서접수 사이트 온라인 업로드만 실시 (학업계획서 온라인 입력 포함)',
    finalOriginalsDeadline: '2027. 2. 24.(수) 18:00 도착분 (등기우편 또는 방문 제출)',
    commonDocs: {
      appForm: '불필요 (유웨이어플라이 온라인 접수로 대체)',
      completionForm: '본교 [양식4] 수료예정확인서 제출 (미발급 시 재학/휴학증명서+양식4)',
      transcriptRule: '2개교↑ 시 최종학교 성적증명서 기준 반영',
      studyPlan: '온라인 입력 (학업계획서, 서류제출 기간 내)',
      englishTest: '공인영어전형 등 해당자 (12. 22. 18:00까지 업로드)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '유웨이어플라이 온라인 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 친인척 금지', text: '학업계획서에 부모·친인척 성명 포함 사회·경제적 지위(직종·직장·직위 등) 기재 금지' }
  },
  {
    id: 'swu',
    univ: '서울여자대학교',
    group: '여대',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '★ 파일명 「수험번호_이름.pdf」 엄수! 동계계절학기 추가서류 ~1. 18.',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2026-12-28T10:00:00+09:00', end: '2027-01-04T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-23T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 28.(월) ~ 2027. 1. 4.(월) 17:00 (동계계절 추가 ~1. 18.)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '진학어플라이 1개 PDF 온라인 업로드 (3개월 이내 발급분, 우편/방문 불가)',
    finalOriginalsDeadline: '2027. 2. 23.(화) 도착분 등기우편',
    commonDocs: {
      appForm: '온라인 접수 시 작성 (출력 제출 여부 요강 p.15 확인, 재외국민 종합기록표는 접수기간 내)',
      completionForm: '본교 <수료예정확인서>(p.29 서식) 양식 있음',
      transcriptRule: '2개교↑ 시(편입 1회↑) 최종대학의 서류만 제출 (원서 마감 3개월 이내 발급)',
      studyPlan: '없음',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: {
      level: 'strict',
      badge: '파일명: 수험번호_이름',
      text: '【엄격 지정】 모든 제출서류를 스캔하여 1개 PDF 업로드 시 파일이름을 반드시 「수험번호_이름」으로 저장'
    },
    blindRule: { level: 'essay_pii_ban', badge: '제출서류 친인척 금지', text: '입학원서 및 제출서류에 부모·친인척 성명, 직장명·직위 등 신상 기재 불가' }
  },
  {
    id: 'sahmyook',
    univ: '삼육대학교',
    group: '기타 수도권',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 17.(목) 18:00',
    applyNote: '온라인 업로드가 아닌 등기우편 제출! (봉투 표지 출력 부착)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-17T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류(우편)', start: '2026-12-14T10:00:00+09:00', end: '2027-01-04T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-26T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 14.(월) 10:00 ~ 2027. 1. 4.(월) 17:00 (1. 4. 소인 유효)',
    docMethodCategory: 'mail',
    docMethod: '등기우편 제출',
    docDetail: '원서접수 사이트에서 「제출서류 봉투 표지」 출력·부착 후 등기우편 송부 (3개월 이내 발급분)',
    finalOriginalsDeadline: '2027. 2. 26.(금) (국외대/예정자 최종 졸업·수료서류)',
    commonDocs: {
      appForm: '온라인 입력 대체 (입학원서 출력 동봉 안내 없음, 봉투표지 필수 부착)',
      completionForm: '미발급 시 입학처 안내 확인 (요강 내 별도 양식 없음)',
      transcriptRule: '100점 만점 환산점수(최종학기 포함) 필수 반영',
      studyPlan: '없음',
      englishTest: '해당 전형(영어우수자 등, 마감일 기준 2년 이내)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '등기우편 (봉투표지)', text: '온라인 업로드 없음 (봉투표지 부착 등기우편 송부)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음' }
  },
  {
    id: 'suwon',
    univ: '수원대학교',
    group: '기타 수도권',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 1.(화) 10:00 ~ 12. 4.(금) 18:00',
    applyNote: 'ipsi.suwon.ac.kr 안내 · 원서접수 후 입학원서 출력물 포함 서류 우편/방문 제출',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T10:00:00+09:00', end: '2026-12-04T18:00:00+09:00' },
      { type: 'doc', label: '서류제출(우편·방문)', start: '2026-12-01T10:00:00+09:00', end: '2027-01-08T17:00:00+09:00' },
      { type: 'final', label: '최종등록 마감', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T16:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2027. 1. 8.(금) 도착 마감',
    docMethodCategory: 'mail',
    docMethod: '등기우편·방문 제출',
    docDetail: '입학원서 출력본 포함 원본 서류를 발송용 봉투표지 부착해 등기우편 또는 방문 제출',
    finalOriginalsDeadline: '2027. 2. 19.(금) 최종등록 마감 (예정자 최종서류 추후 안내)',
    commonDocs: {
      appForm: '필수 (원서접수 후 입학원서 출력물 포함하여 서류 제출)',
      completionForm: '미발급 시 학적서류/성적증명서 안내 참조',
      transcriptRule: '100점 만점 백분위 성적 기재 (미표기 시 본교 규정 환산)',
      studyPlan: '해당 전형/모집단위 (간호/실기 등 요강 확인)',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '우편·방문 원본 제출', text: '온라인 업로드 없음 (봉투표지 출력 부착 등기우편 또는 방문)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음' }
  }
];

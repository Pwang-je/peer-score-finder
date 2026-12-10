// 2027학년도 편입학 모집요강 34개교 원서접수 · 제출서류 · 학점은행제(일반/학사) · 공인영어 가이드 데이터
// 기준: 업로드된 2027학년도 대학별 편입학 모집요강 PDF 34개교 원문 전수 검수 (2027 숭실대 해제본 포함)
// 범위: 일반편입 · 학사편입 기준 (의학·치의·한의·수의·약학·간호 및 정원외 특수전형 제외)

export const RECRUIT_GUIDE_META = {
  year: 2027,
  totalCount: 34,
  updatedNote: '2027학년도 편입학 모집요강 PDF 34개교 — 일반·학사편입 기준 (학점은행제 제출서류 · 공인영어 반영 포함)',
  excludedNote:
    '※ 업로드된 2027 모집요강 34개교의 일반·학사편입 기준입니다. 의·치·한·수·약학·간호 및 정원외(농어촌·군위탁·새터민·계약학과 등) 전용 안내·일정은 제외했습니다.'
};

export const CRITICAL_ALERTS_SUMMARY = [
  {
    id: 'marking',
    level: 'critical',
    title: '서류 여백(우측 상·하단) 기재 필수',
    schools: [
      { univ: '건국대(서울)', detail: '모든 제출서류 상단 오른쪽에 모집단위명 · 수험번호 · 성명 기재 (PDF 업로드)' },
      { univ: '홍익대(서울·세종)', detail: '모든 제출서류 각 장 우측 상단에 수험번호 · 성명 · 모집단위 자필 기재 (등기우편)' },
      { univ: '한성대', detail: '모든 제출서류 하단 여백에 전형명 · 모집단위 · 수험번호 · 이름 기재 (등기·방문)' },
      { univ: '성균관대', detail: '선택 실적증빙자료 우측 상단에 목록표 연번 기재 (임의 블라인드 금지)' },
      { univ: '경희대', detail: '서류형(전자정보·스포츠지도) 증빙서류 우측 하단에 목록표 순서대로 쪽번호 기재' },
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
      { univ: '상명대(서울)', detail: '편입학원서 표지 포함 1개 PDF 합본 — 파일명: 편입학유형_모집단위_성명.pdf' },
      { univ: '아주대', detail: '항목별 PDF 스캔 후 ZIP 압축 업로드 — 파일명: 수험번호9자리.zip (예: 710200001.zip)' }
    ]
  },
  {
    id: 'credit_bank_tips',
    level: 'info',
    title: '학점은행제 핵심 주의 TOP 4',
    schools: [
      { univ: '70학점 수료 불가 (학위만)', detail: '경희대·한국외대·인천대: 일반편입도 반드시 (전문)학사학위 취득(예정)자만 지원 가능' },
      { univ: '학점·학력인정증명서 불인정', detail: '경희·한국외·인천·세종·한성·국민(학사)·명지(학사)·서강(학사)·수원(학사)·삼육(학위)·상명(학사): 대체 불가' },
      { univ: '서약서·추가제출 기간 확인', detail: '아주[서식5]·인천(온라인 서약서)·세종(수강확인서) / 추가기한: 경희(12.28)·서울여(1.18)·ERICA(1.22)' },
      { univ: '일반 80학점 이상 주의', detail: '단국대·국민대·인하대·경기대: 일반 학사과정은 70학점이 아닌 80학점 이상 필요 (성균관·한양 등 70학점)' }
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
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 수료·졸업·학위(예정)증명서 (일반 학은제 65학점 이상은 학점인정증명서)',
        '② 전 학년 성적증명서 (2027. 1. 10. 이후 발급 · 모든 전적대)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전체 필기고사 선발 (공인영어 미반영)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '65학점 학점인정서 / 학사 학위만',
      general: '[학사과정 65학점 이상] 학점인정증명서(65학점 이상 기재) + 성적증명서 / [전문학사] 전문학사학위(예정)증명서 + 성적증명서 (2개교 이상 시 모든 전적대 제출)',
      bachelor: '학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정(예정)증명서 대체 불가)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수로 대체)',
      completionForm: '미발급 시 이수학점·졸업소요학점 규정/학칙 사본 제출',
      transcriptRule: '평점 및 만점기준 필수 · 2개교 이상 시 모든 전적대 제출 (반영은 최종 출신대)',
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
    applyNote: '일반·학사 1단계 합격자(1. 12. 발표)만 서류 제출',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-16T10:00:00+09:00', end: '2026-12-18T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T10:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '일반·학사 1단계 합격자만 (1. 12. 발표)',
    docPeriod: '2027. 1. 13.(수) ~ 1. 15.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '1개 PDF 파일 업로드 (10MB 이하 / 입학원서<서식1> 온라인 입력 후 출력 포함)',
    finalOriginalsDeadline: '2027. 2. 24.(수)까지 등기우편 제출 (입학처 안내 확인)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 <서식1> (온라인 입력 후 출력)',
        '② 학력증명서 (일반 학은제 70학점 이상은 성적증명서만 제출)',
        '③ 성적증명서 (전적대 포함 모두)',
        '④ (선택) 실적증빙자료 목록표<서식2> + 증빙 5매 이내'
      ]
    },
    englishTrack: {
      status: 'optional',
      badge: '어학 선택 실적만',
      scope: '필수 아님 (2025. 1. 이후 공인어학성적 보유 시 선택 실적증빙자료로 제출 가능)',
      deadline: '1단계 합격자 서류제출 시 선택 첨부 (목록표 연번 기재)'
    },
    creditBankDocs: {
      badge: '일반 70학점 성적서만 / 학사 학위서',
      general: '입학원서<서식1> + [학사과정 70학점 이상] 학력증명서 불필요 · 국평원 성적증명서(70학점 이상) / [전문학사] 전문학사학위(예정)증명서 + 성적(전적대 모두)',
      bachelor: '입학원서<서식1> + 학사학위(예정)증명서 + 성적증명서 (※ 학력인정서 제출 시 입학일 전 학위증명서 필수)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '필수 (<서식1> 온라인 입력 후 출력하여 서류에 포함)',
      completionForm: '본교 [서식] 수료예정확인서(p.29, 담당자 확인필) + 수강신청내역확인서',
      transcriptRule: '성적증명서 내 총 취득학점·백분위 기재 · 2개교 이상 시 모든 전적대(학은제·독학사 포함) 제출',
      studyPlan: '선택 실적증빙자료 목록표<서식2> + 증빙자료 5매 이내 (일반 자소서 없음)',
      englishTest: '선택 실적증빙(2025. 1. 이후 취득 어학성적 제출 가능, 필수 아님)'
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
    applyNote: '일반·학사는 1단계 합격자만 2단계 서류제출 · 자연계열은 공인영어 필수(인문계열 없음)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-13T10:00:00+09:00', end: '2027-01-15T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-25T18:00:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만 (1. 13. 발표)',
    docPeriod: '2027. 1. 13.(수) ~ 1. 15.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '1개 PDF(10MB 이하) 온라인 업로드 + 학업계획서 입력 (자연계열 공인영어 성적표 포함 / 최종원본 시 입학원서 동봉)',
    finalOriginalsDeadline: '2027. 2. 5.(금) ~ 2. 25.(목) 도착 등기우편 (★ 입학원서 출력·동봉 필수)',
    submissionChecklist: {
      appFormStatus: 'final_only',
      appFormBadge: '최종만 입학원서',
      items: [
        '① 학업계획서 (온라인 입력)',
        '② 학력증명서 (수료·졸업·학위/학점인정)',
        '③ 성적증명서 (2개교 이상 모두 제출)',
        '④ (자연계열) 공인영어성적표 (※ 2.5~2.25 최종등록 원본 우편 시 입학원서 출력·동봉)'
      ]
    },
    englishTrack: {
      status: 'required_partial',
      badge: '자연계열 공인영어 필수',
      scope: '일반·학사 자연계열 지원자 전원 필수 (TOEIC 600 / TEPS 250 / TOEFL iBT 60 이상, 인문계열 없음)',
      deadline: '원서접수 시 ID/PW/URL 입력 + 2단계 서류(1. 13.~1. 15. 17:00) 제출'
    },
    creditBankDocs: {
      badge: '70학점 학점인정서 / 학사 수업80학점 이상',
      general: '[학사과정 70학점 이상] 학점인정증명서 + 국평원 성적(전적대 인정학점 있으면 해당 대학 성적도 제출) / [전문학사] 전문학사학위(수여예정)증명서 + 성적',
      bachelor: '학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정예정서 제출 시 2. 25.까지 학위증명서 / 수업 80학점 미만은 필기 비교성적)',
      tags: []
    },
    commonDocs: {
      appForm: '2단계 업로드 시 불필요 · ★ 최종등록 원본 우편(2. 5.~2. 25.) 시 입학원서 출력·동봉 필수',
      completionForm: '본교 수료예정확인서 양식(p.22) 있음',
      transcriptRule: '평점·이수학점 기재 · 2개교 이상 시 최근 2개 대학까지만 반영 (모두 제출)',
      studyPlan: '온라인 입력 (일반·학사, 1단계 합격 후 1. 13.~1. 15.)',
      englishTest: '자연계열 전원 필수 (TOEIC 600·TEPS 250·TOEFL 60 이상, 인문 없음)'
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
      { type: 'doc', label: '1단계·일괄 서류', start: '2027-01-15T10:00:00+09:00', end: '2027-01-16T16:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-28T23:59:59+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '필기 1단계 합격자(1. 15. 발표) + 일괄·우선선발 전원',
    docPeriod: '2027. 1. 15.(금) ~ 1. 16.(토) 16:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (2파일 구분)',
    docDetail: '필수서류(업로드Ⅰ) / 선택서류(업로드Ⅱ) 구분하여 각 50MB 이하 PDF 업로드 + 학업계획서 입력',
    finalOriginalsDeadline: '2027. 2. 28.(일) 우편발송 접수일까지 (등기우편 필수)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학업계획서 (온라인 입력)',
        '② 전적대학 성적증명서 (일반 학은제는 성적서만 제출)',
        '③ 전적대학 학력 관련 증명서 (학사 학은제는 학사학위서)',
        '④ (해당학과) 공인어학성적표 · (선택) 학업능력 입증서류+요약서'
      ]
    },
    englishTrack: {
      status: 'required_partial',
      badge: '일부학과 공인어학 필수(30%)',
      scope: '생명공학·예술공학·첨단소재공·공연영상(사진)·디자인(실내환경·패션) 필수 30%(미제출 결격) / 그 외 선택 제출',
      deadline: '서류제출 기간(2027. 1. 15.~1. 16. 16:00) 내 업로드'
    },
    creditBankDocs: {
      badge: '일반 성적증명서만 / 학사 학위+성적',
      general: '[전문학사·학사과정 70학점 이상 모두] 최종학력이 학점은행제인 경우 학점은행제 성적증명서만 제출 (별도 학위·학점인정서 미제출 / 전적대 학점 인정·기재 필수)',
      bachelor: '학점은행제 학사학위(예정)증명서 + 성적증명서 (※ 이전 대학 학점이 학은제 성적표에 인정되어 있어야 함)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: '100점 만점 환산점수(일괄/실기 등) · 전적대 2개교 이상 시 모두 제출',
      studyPlan: '온라인 입력 (서류제출 기간 내) + (선택)학업능력 입증서류 요약서',
      englishTest: '생명공학·예술공학·첨단소재·사진·실내디자인·패션 필수(30%) / 그 외 선택'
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
    applyNote: '인문·자연·예술·체육 지원자 전원 공인영어·서류 제출 · 학은제 예정자는 12. 28. 학위서 추가',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류·공인영어', start: '2026-12-08T10:00:00+09:00', end: '2026-12-11T17:00:00+09:00' },
      { type: 'doc', label: '학은제 예정자 학위서', start: '2026-12-14T10:00:00+09:00', end: '2026-12-28T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-19T09:00:00+09:00', end: '2027-02-23T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원 (학은제 학위예정자 12. 28. 추가)',
    docPeriod: '지원자 전체: 12. 8.(화) ~ 12. 11.(금) 17:00 | 학은제 예정자 학위서: 12. 14.~12. 28. 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '유웨이 온라인 업로드 (서류형 전자정보·스포츠지도 지원자는 학업계획서·증빙서류 포함 / 최종원본 시 입학원서 동봉)',
    finalOriginalsDeadline: '2027. 2. 19.(금) ~ 2. 23.(화) 우편발송 (★ 입학원서 1부 동봉 필수)',
    submissionChecklist: {
      appFormStatus: 'final_only',
      appFormBadge: '최종만 입학원서',
      items: [
        '① 공인영어성적표 (지원자 전원, ~12. 11.)',
        '② 학력증명서 (학은제는 반드시 학위서, ~12. 28. 추가)',
        '③ 성적증명서 (2개교 이상 모두 제출)',
        '④ (서류형) 학업계획서·증빙 (※ 2.19~2.23 최종등록 원본 우편 시 입학원서 1부 동봉)'
      ]
    },
    englishTrack: {
      status: 'required_all',
      badge: '공인영어 전원 필수',
      scope: '인문·자연(필답형/서류형)·예술·체육 지원자 전원 필수 (TOEIC·TOEFL iBT·TEPS, 필답형 10%·서류형 30%·예술 60% 반영)',
      deadline: '원서접수~서류기간(12. 8.~12. 11. 17:00) 유웨이 입력 및 성적표 업로드'
    },
    creditBankDocs: {
      badge: '70학점 불가(학위만) · 12.28 추가제출',
      general: '★ 70학점 수료 지원 불가! 반드시 (전문)학사학위(수여예정)증명서 필수 (학력인정증명서 불인정). ※ 예정서 미발급 시: ~12.11 유웨이 성적서 + 12.14~12.28 입학처 홈피에 학위수여예정서 업로드',
      bachelor: '학사학위(수여예정)증명서 + 성적증명서 (※ 학력인정서 불인정 / 미발급 시 12. 11. 성적 → 12. 28. 입학처 학위예정서)',
      tags: ['degree_only_general', 'credit_cert_rejected', 'extra_deadline']
    },
    commonDocs: {
      appForm: '초기 업로드 시 불필요 · ★ 최종등록 원본 우편(2. 19.~2. 23.) 시 입학원서 1부 동봉 필수',
      completionForm: '본교 2학년 수료예정확인서 양식(p.33) 있음',
      transcriptRule: '백분위 점수 반영 · 2개교 이상 시 재학한 모든 대학 성적증명서 제출 (반영은 최종 소속대)',
      studyPlan: '서류형(전자정보대학·스포츠지도학과) 지원자만 온라인 입력',
      englishTest: '지원자 전원 필수 (TOEIC·TOEFL iBT·TEPS, ~12. 11. 17:00 업로드)'
    },
    markingRule: {
      level: 'partial',
      badge: '증빙서류 우측하단 쪽번호',
      text: '서류형(전자정보·스포츠지도) 증빙서류는 목록표 순서대로 우측 하단에 쪽번호 기재 필수 (문서확인번호 가림 주의)'
    },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '항목별/목록 순서대로 PDF 업로드 (별도 파일명 강제 없음)' },
    blindRule: {
      level: 'blind_required',
      badge: '서류·포트폴리오 블라인드',
      text: '서류형 학계서·증빙에 본인 성명·출신대·부모 친인척 기재 금지 · 예술계열 포트폴리오 블라인드 필수'
    }
  },
  {
    id: 'hufs',
    univ: '한국외국어대학교',
    group: '중경외시',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 14.(월) 10:00 ~ 12. 16.(수) 17:00',
    applyNote: '필기고사 성적순 선발 (지원자 전원 서류 제출 · ★ 파일명 수험번호.pdf)',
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 1부 (공통필수)',
        '② 대학 성적증명서 1부',
        '③ 학력증명서 1부 (학은제는 반드시 학위수여·예정증명서)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전체 필기고사 선발 (공인영어 미반영)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 불가(학위만) · 학점인정서 불가',
      general: '입학원서 1부 + ★ 70학점 수료 지원 불가! (전문)학사학위수여(예정)증명서 + 성적증명서 필수 (※ 학점인정증명서 인정 불가)',
      bachelor: '입학원서 1부 + 학사학위수여(예정)증명서 + 성적증명서 (※ 학점인정증명서 인정 불가)',
      tags: ['degree_only_general', 'credit_cert_rejected']
    },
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
    docTarget: '공인영어: 전원 / 학력·성적·학계서: 2단계 대상자(1. 12. 발표)',
    docPeriod: '공인영어: 12. 8.~12. 10. 17:00 | 학력·성적·학계서: 2027. 1. 12.(화) ~ 1. 15.(금) 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (≤5MB)',
    docDetail: '원서접수 사이트 업로드 (5MB 이하 PDF) + 학업계획서 온라인 입력 (마감까지 수정 가능)',
    finalOriginalsDeadline: '최종등록자 등기우편 제출 (합격자 안내문 공지)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 공인영어성적표 (음악 제외 전원, 12. 8.~12. 10.)',
        '② 학업계획서 (온라인 입력, 2단계 1. 12.~1. 15.)',
        '③ 학력증명서 (수료·졸업·학위; 일반 학은제는 확정 성적서)',
        '④ 모든 전적대학 성적증명서 (2026. 12. 11. 이후 발급)'
      ]
    },
    englishTrack: {
      status: 'required_all',
      badge: '공인영어 전원 필수',
      scope: '전 모집단위(음악학과 제외) 지원자 전원 필수 · 1단계 공인영어 100% 선발 (TOEIC·TOEFL iBT·TEPS)',
      deadline: '원서접수 기간(12. 8.~12. 10. 17:00) 내 성적표 PDF 업로드 필수'
    },
    creditBankDocs: {
      badge: '1.15까지 70학점 이상 확정 성적서 필수',
      general: '[학사과정 70학점 이상] 1. 15. 18:00까지 70학점 이상 취득 확정된 국평원 성적증명서(+ 이전 전적대 성적 모두) / [전문학사] 전문학사학위수여(예정)증명서 + 성적 모두',
      bachelor: '학사학위(수여예정)증명서 + 국평원·모든 전적대 성적증명서',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '온라인 입력 대체 (출력 제출 안내 없음)',
      completionForm: '입학처 2학년 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: 'GPA 100점 환산 반영 · 2개교 이상 시 모든 전적대 성적증명서 필수 제출',
      studyPlan: '온라인 입력 (2단계 합격자 발표 후 1. 12.~1. 15.)',
      englishTest: '전원 필수 (음악학과 제외, 원서접수 기간 12. 8.~12. 10. 내 업로드)'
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
    applyNote: '원서접수처는 입학처 홈페이지 공고 대행 사이트 이용 (국제학부만 공인영어 제출)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T13:00:00+09:00', end: '2026-12-03T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2026-12-21T13:00:00+09:00', end: '2026-12-23T13:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-22T18:00:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만',
    docPeriod: '2026. 12. 21.(월) 13:00 ~ 12. 23.(수) 13:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '원서접수 사이트 PDF 업로드 + 성적·학업계획서 입력 (우편·방문 불가)',
    finalOriginalsDeadline: '국내: 2027. 2. 19.(금) 소인 | 해외: 2027. 2. 22.(월) 도착 우편',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학업계획서 (온라인 입력)',
        '② 전적대학 전 학년 성적증명서 (모든 전적대)',
        '③ 학력증명서 (수료·졸업·학위·70학점 이상)',
        '④ (국제학부만) 공인어학성적표'
      ]
    },
    englishTrack: {
      status: 'required_partial',
      badge: '국제학부만 공인영어 필수',
      scope: '국제학부 지원자만 필수 (TOEFL iBT·TOEIC·TEPS·IELTS / 일반 인문·자연 학과는 없음)',
      deadline: '1단계 서류제출 기간(12. 21.~12. 23. 13:00) 성적표 업로드 + ID/PW·PIN 입력'
    },
    creditBankDocs: {
      badge: '국평원 등록 필수 + 전적대 모두',
      general: '[전문학사/학사과정 70학점 이상] 학력증명서(학위·70학점 이수 확인) + 국평원 등록 성적증명서 + 인정학점 포함 전적대 성적 모두 (12. 23. 13:00 성적표 등재분만 인정)',
      bachelor: '학사학위(예정)증명서 + 국평원·전적대 성적증명서 모두',
      tags: []
    },
    commonDocs: {
      appForm: '온라인 입력 대체 (서류 업로드 ②~⑤ 원본 추후 제출)',
      completionForm: '입학처 홈페이지 수료예정확인서 양식 있음',
      transcriptRule: '만점평점 동일 입력 · 2개교 이상 시 반드시 모든 전적대 성적증명서 입력 및 제출',
      studyPlan: '온라인 입력 (서류제출 기간 12. 21.~12. 23. 13:00)',
      englishTest: '국제학부만 필수 (진위확인 ID/PW·PIN 입력, ~12. 23. 13:00)'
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
    applyNote: '★ 요강 p.10 모든 서류 우측 상단 기재 필수! 접수 시 제출서류 없음',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T09:30:00+09:00', end: '2026-12-03T17:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-05T14:00:00+09:00', end: '2027-01-07T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-19T23:59:59+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '일반 1단계 합격자(1. 5. 발표) / 우선선발 2단계 대상자',
    docPeriod: '2027. 1. 5.(화) ~ 1. 7.(목) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 업로드 + 학업계획서 온라인 입력 (마감일 기준 3개월 이내 발급본)',
    finalOriginalsDeadline: '2027. 2. 19.(금)까지 등기우편 제출 (추후 안내)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 전적·최종대 전 학년 성적증명서 (백분위)',
        '② 학력증명서 (일반 학은제 성적서만)',
        '③ 학업계획서 (온라인 입력) ※ 모든 장 우측 상단 기재'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전체 필기고사·서류평가 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '단과대별 62·66·70학점 / 백분위 필수',
      general: '[학사과정] 단과대별 2학년 수료학점(인문·경영 62 / 이과·공대·융생·예디 66 / 사범 70학점 이상) 충족 국평원·전적대 성적증명서(전체 백분위 기재)만 제출 / [전문학사] 전문학사학위수여(예정)증명서 추가',
      bachelor: '학사학위수여(예정)증명서 + 국평원·전적대 성적증명서(백분위 필수, 학력인정서 제출 시 최종 학위증명서 필수)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '미발급 시 별도 안내 확인 (요강 내 수료예정확인서 별도 서식 없음)',
      transcriptRule: '전체 성적 백분위 기재 필수 · 2개교 이상 시 전적대학 + 최종 출신대 성적증명서 모두 제출',
      studyPlan: '온라인 입력 (서류제출 기간 내 원서접수 사이트)',
      englishTest: '없음'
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 (진학어플라이 출력)',
        '② 졸업·수료·(전문)학사학위/학점인정증명서',
        '③ 성적증명서 (정렬 1→2→3 1개 PDF)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '학사과정 70학점 인정서 / 전문학사 성적만',
      general: '입학원서 + [학사과정 70학점 이상] 학점인정증명서(마감일까지 70학점 이상 취득본) + 성적증명서 / [전문학사] 전문학사학위(수여예정)증명서 + 학은제 성적증명서만 제출(백분위 기재)',
      bachelor: '입학원서 + 학사학위(수여예정)증명서 + 학점은행제 성적증명서 (100점 만점 환산점수 기재)',
      tags: []
    },
    commonDocs: {
      appForm: '필수 (1번 순서로 진학어플라이 출력 후 함께 스캔)',
      completionForm: '본교 [수료(졸업)예정 확인서](p.30) 양식 있음 (미발급 시)',
      transcriptRule: '100점 만점 환산점수 기재 필수 · 2개교 이상 시 모든 전적대 제출 (학은제 학위자는 학은제 성적서만)',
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
    docTarget: '인문·자연 1단계(1. 7. 발표) / 미술 전원 / 세종 공인영어 전원',
    docPeriod: '세종 공인영어표: 12. 7.~12. 9. 18:00(PDF) | 본 서류: 2027. 1. 8.(금) ~ 1. 12.(화) 등기우편',
    docMethodCategory: 'mail',
    docMethod: '등기우편 (방문 불가)',
    docDetail: '발송용 봉투표지 부착 후 등기·택배 등 조회 가능 우편 제출 (세종캠 어학성적표만 접수 시 ≤10MB PDF)',
    finalOriginalsDeadline: '원서접수/서류제출 시 원본 우편 제출 (예정자 보완서류는 추후 합격자 안내문 참조)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 편입학원서 포함',
      items: [
        '① 편입학원서 1부 (원서접수 사이트 출력)',
        '② 전적대학 전 학년 성적증명서 원본 1부',
        '③ 학력증명서 (수료·졸업·학위/학점인정) 원본 1부',
        '④ (세종캠 인문·자연) 공인영어성적표 PDF (접수 시)'
      ]
    },
    englishTrack: {
      status: 'required_partial',
      badge: '세종캠퍼스 전원 공인영어',
      scope: '세종캠퍼스 인문·자연 지원자 전원 필수 (TOEIC·TEPS·TOEFL iBT / 서울캠퍼스는 공인영어 없음)',
      deadline: '원서접수 시(12. 7.~12. 9. 18:00) PDF 업로드 (TOEFL 제출 시 서식9 동의서 12. 10.까지 우편)'
    },
    creditBankDocs: {
      badge: '70학점 학점인정서 + 전 장 우측상단 기재',
      general: '편입학원서 + [학사과정 70학점 이상] 학점인정증명서(70학점 이상) + 국평원·전적대 성적증명서 / [전문학사] 전문학사학위(수여예정)증명서 + 성적 (※ 각 장 우측 상단 자필 기재 필수)',
      bachelor: '편입학원서 + 학사학위(수여예정)증명서 + 국평원·전적대 성적증명서',
      tags: []
    },
    commonDocs: {
      appForm: '필수 (편입학원서 1부 원서접수 사이트 출력 후 동봉)',
      completionForm: '수료예정증명서(또는 재학/휴학증명서 등 요강 기준)',
      transcriptRule: '전 학년 성적증명서 1부 (평점 기재)',
      studyPlan: '없음',
      englishTest: '세종캠퍼스 인문·자연 전원 필수 (접수 시 12. 9. 18:00까지 PDF 업로드)'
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
    applyNote: '건축설계·예체능은 원서접수 시 작품집(≤10MB PDF) 제출 대상 확인',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-01T10:00:00+09:00', end: '2026-12-03T18:00:00+09:00' },
      { type: 'doc', label: '서류제출(대상자)', start: '2027-01-08T14:00:00+09:00', end: '2027-01-13T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-23T17:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '인문·자연(건축설계 제외) 1단계(1. 8. 발표) / 예체능·건축설계 전원',
    docPeriod: '2027. 1. 8.(금) 14:00 ~ 1. 13.(수) 17:00 (단 예체능·건축 작품집은 원서접수 시 10MB 이하 PDF)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '원본 스캔 PDF 병합 업로드 (2027년 1월 이후 발급분 / 기졸업·기수료자는 이전 발급 가능)',
    finalOriginalsDeadline: '2027. 2. 23.(화) 17:00까지 우편 소인 (수료·학위예정자 등 최종등록자)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 전적대학 성적증명서 (일반 학은제 80학점 이상 성적서만)',
        '② 학력증명서 (수료·졸업·학위 ※ 입학원서 본교 출력)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사·면접 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '일반 학사과정 80학점 이상 / 학사 학위만',
      general: '[학사과정 80학점 이상] 70학점 불가 · 80학점 이상 성적증명서로 2학년 수료 확인 + 전적대 성적 모두 / [전문학사] 전문학사학위수여(예정)증명서(학위번호 기재) + 성적',
      bachelor: '학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정증명서 등으로 대체 불가, 2월 말까지 취득 필수)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '불필요 (본교에서 자체 출력하므로 제출 불필요)',
      completionForm: '본교 <수료예정확인서> 양식(p.28) 있음',
      transcriptRule: '100점 만점 환산점수 필수 (수기 시 직인) · 2개교 이상 시 모든 대학 제출 (인정학점 포함 최종대 반영)',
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
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (일반 학은제 70학점 이상 제출 불필요)',
        '② 전 학년 성적증명서 (백분위·총취득학점 기재)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사·서류 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 이상 시 학력증명서 불필요(성적서만)',
      general: '[학사과정 70학점 이상] 학력증명서 제출 불필요 · 전체 성적·백분위 기재된 국평원 성적증명서(70학점 이상)만 제출 / [전문학사] 전문학사학위수여(예정)증명서 + 성적',
      bachelor: '학사학위수여(예정)증명서 + 국평원 성적증명서 (2개교 이상 시 최종 전적대학만 제출)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '미발급 시 본교 [별표4] 수료예정확인서 양식 (학점은행제 70학점 이상은 학력증명서 불필요)',
      transcriptRule: '백분위 환산점수 기재 필수 · 2개교 이상 시 최종 전적대학만 제출 (0학기 이수 시 직전 대학)',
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
    applyNote: '창의소프트·예체능은 전원 등기우편, 인문·자연 필답은 6배수 온라인',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-14T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '서류제출(대상자)', start: '2027-01-07T10:00:00+09:00', end: '2027-01-08T20:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-19T09:00:00+09:00', end: '2027-02-23T23:59:59+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '일반·학사(창의소프트 제외) 6배수(1. 6. 발표) / 창의소프트·예체능 전원',
    docPeriod: '온라인(6배수): 2027. 1. 7.(목) 10:00 ~ 1. 8.(금) 20:00 | 등기우편(창의·예체능): 1. 7.~1. 8. 소인',
    docMethodCategory: 'mixed',
    docMethod: '혼합 (온라인 PDF / 등기우편)',
    docDetail: '온라인 대상자는 1개 PDF(페이지당 1장 스캔, 2027. 1. 1. 이후 발급) · 우편 대상자는 봉투표지 부착 등기',
    finalOriginalsDeadline: '2027. 2. 19.(금) ~ 2. 23.(화) 등기우편 (예정자 최종증명서·성적표)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 성적증명서 (일반 학은제 70학점 이상 성적서·수강확인서)',
        '② 학력증명서 (수료·졸업·전문학사 ※ 학점인정서 불인정)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '학점인정서 불인정 · 대기 시 수강확인서',
      general: '[학사과정 70학점 이상] 국평원 성적증명서(★ 학점인정(예정)증명서 불인정) / [전문학사] 전문학사학위(예정)증명서 + 성적. ※ 학점인정 대기 시 직전학기 성적서 + 당해학기 수강확인서 우선 제출 후 즉시 보완',
      bachelor: '학사학위(예정)증명서 + 국평원·모든 전적대 성적증명서 (※ 학점인정(예정)증명서 불인정)',
      tags: ['credit_cert_rejected', 'pledge_or_alt']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 [수료(졸업)예정 확인서](p.27) 양식 또는 재학증명서 담당자 수기 기재·직인',
      transcriptRule: '창의소프트·예체능 백분율 표기 필수 · 2개교 이상 시 재학한 모든 대학(학점은행 포함) 성적증명서 제출',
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
    applyNote: '죽전(일괄 12. 11. / 단계별 1. 12.) vs 천안 일반·학사(12. 31.~1. 4.) 서류 일정 상이 유의!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '죽전 일괄 서류', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T18:00:00+09:00' },
      { type: 'doc', label: '천안 공통서류', start: '2026-12-31T10:00:00+09:00', end: '2027-01-04T18:00:00+09:00' },
      { type: 'doc', label: '죽전 1단계 서류', start: '2027-01-11T10:00:00+09:00', end: '2027-01-12T18:00:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '죽전 일괄 전원 / 천안 일반·학사 전원 / 죽전 단계별 1단계(1. 8. 발표)',
    docPeriod: '죽전 일괄: 12. 7.~12. 11. 18:00 | 천안 일반·학사: 12. 31.~1. 4. 18:00 | 죽전 단계별(1단계): 2027. 1. 11.~1. 12. 18:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 파일 업로드 (우편·방문 불가 / 12. 1. 이후 발급본)',
    finalOriginalsDeadline: '최종등록자 추후 합격자 안내문 공지 (2027. 2. 28. 전적대 제적 기준)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (일반 학은제 80학점 이상 학점인정증명서)',
        '② 전 학년 성적증명서',
        '③ (실적/면접 등 해당전형) 자기소개서'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음(인문·자연)',
      scope: '일반·학사 인문·자연계열 공인영어 없음 (죽전 필답 / 천안 전적대성적)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '일반 학사과정 80학점 이상(70불가)',
      general: '[학사과정 80학점 이상] 70학점 불가 · 학점인정증명서(80학점 이상) 또는 학사학위(예정)증명서 + 성적 / [전문학사] 전문학사학위(예정)증명서 + 성적 (※ 국평원 발급본, 천안 전적대유형은 평가인정 24학점 이상 필수)',
      bachelor: '학사학위(예정)증명서 + 국평원 성적증명서 (대학의 장 수여는 해당 대학 발급본)',
      tags: []
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '입학안내 홈페이지 [수료(예정)확인서] 다운로드 (죽전/천안)',
      transcriptRule: '누적 백분위 성적 반영 · 2개교 이상 시 지원자격 충족 1개 대학 입력 (2학기 이상 이수 대학 반영)',
      studyPlan: '해당 전형(실적/면접 등) 자기소개서 (원서사이트)',
      englishTest: '없음 (일반·학사 인문·자연 기준)'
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 (접수 완료 후 사이트 출력)',
        '② 학력증명서 (학위·졸업·수료 또는 70학점 이상 학점인정증명서)',
        '③ 성적증명서 (모든 전적대 · 백분율 기재)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 인정서 + 모든 전적대 성적',
      general: '입학원서 + [학사과정 70학점 이상] 학점인정증명서(70학점 이상, 수료증명서 대체) + 국평원·모든 전적대 성적 / [전문학사] 전문학사학위수여(예정)증명서 + 성적 모두',
      bachelor: '입학원서 + 학사학위수여(예정)증명서 + 국평원·모든 전적대 성적증명서',
      tags: []
    },
    commonDocs: {
      appForm: '필수 (원서접수 사이트에서 입학원서 출력 후 동봉)',
      completionForm: '본교 수료예정확인서 양식(p.34) 있음',
      transcriptRule: '100점 만점 환산 백분율 기재 · 2개교 이상 시 이수한 모든 전적대학 성적증명서 제출',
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 1부',
        '② 전적대학 성적증명서 1부 (일반 학은제 70학점 이상은 성적서만)',
        '③ 학력증명서 (수료·학위; 70학점 이상 일반 학은제 생략)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전적대 성적/면접·필기 등 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 성적서만 / 학사 인정서 불가',
      general: '입학원서 + [학사과정 70학점 이상] 성적증명서로 70학점 이상 확인 (학위·학력인정증명서 미제출) + 백분위 기재 / [전문학사] 전문학사학위수여(예정)증명서 + 성적',
      bachelor: '입학원서 + 학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정증명서 대체 불가)',
      tags: ['no_cert_70', 'bachelor_degree_only']
    },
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
    id: 'sangmyung',
    univ: '상명대학교(서울)',
    group: '광명·경기·인천',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 22.(화) 10:00 ~ 12. 28.(월) 18:00',
    applyNote: '서울·천안 복수지원 불가 · ★ 단일 PDF 파일명 「편입학유형_모집단위_성명.pdf」 엄수!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-22T10:00:00+09:00', end: '2026-12-28T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류·공인영어(PDF)', start: '2026-12-22T10:00:00+09:00', end: '2026-12-30T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-10T10:00:00+09:00', end: '2027-02-26T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 22.(화) 10:00 ~ 12. 30.(수) 17:00 (무용·관현악 실기영상 USB ~2027. 1. 5. 17:00)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '① 편입학원서(표지) 포함 1개 PDF(≤50MB) 업로드 (스캐너 스캔만·폰촬영·우편/방문 불가 · 12. 1. 이후 발급본)',
    finalOriginalsDeadline: '2027. 2. 26.(금) 17:00 도착 등기우편 (특성화고졸재직자 ~3. 5.(금) 17:00)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 편입학원서(표지) 포함',
      items: [
        '① 편입학원서 1부 (표지 · 유웨이 출력 후 스캔)',
        '② 학력증명서 (수료·졸업·학위/학점인정)',
        '③ 성적증명서 (국평원 · 예체능 등 24학점 이상 확인)',
        '④ 공인어학성적표 (예체능 제외 일반·학사 전원) + (TOEFL 시) 정보제공동의서'
      ]
    },
    englishTrack: {
      status: 'required_all',
      badge: '인문·자연·학사 공인영어 100%',
      scope: '예체능 제외 일반·학사·재외국민 전원 공인영어 100% (TOEIC·TOEFL iBT·New TEPS 택1 · 2025.3.1.~12.13.[토익]/12.16.[토플]/12.5.[텝스])',
      deadline: '원서접수 입력 + 12. 22.~12. 30. 17:00 PDF 합본 업로드 (2026.1.21. 이후 TOEFL은 120점 비교총점·동의서 필수)'
    },
    creditBankDocs: {
      badge: '일반 70학점 / 학사 학위만 / 24학점 미만 주의',
      general: '편입학원서 + [학사과정 70학점 이상] 학점인정증명서 또는 학위수여(예정)증명서 + 국평원 성적 / [전문학사] 전문학사학위(예정)증명서 + 성적 (※ 전적대 성적 반영 전형[예체능·정원외]은 평가인정 학습과정 24학점 미만 시 지원 불가)',
      bachelor: '편입학원서 + 학사학위 취득(예정)증명서 + 성적증명서 (※ 학위취득(예정) 없이 학력인정(예정)증명서만으로 지원 불가)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '필수 (① 편입학원서(표지) 출력 스캔하여 1개 PDF 맨 앞에 합본)',
      completionForm: '미발급 시 본교 수료예정확인서 등 요강 안내 양식 확인',
      transcriptRule: '최종 백분율 성적 반영 · 2개교 이상 시 최종 출신대(예체능·정원외 성적반영 기준 / 학점은행 24학점 미만 불가)',
      studyPlan: '없음 (단 조형예술·생활예술·스포츠건강·뉴미디어작곡 서류평가 자료 별도)',
      englishTest: '예체능 제외 일반·학사 전원 필수 (12. 30. 17:00까지 PDF 합본 제출)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음 (원서작성 시 휴대전화·전화·추가전화 3개 번호 상이 입력)' },
    filenameRule: {
      level: 'strict',
      badge: '파일명: 편입학유형_모집단위_성명',
      text: '【엄격 지정】 1개 PDF(≤50MB) 업로드 시 파일명을 반드시 「편입학유형_모집단위_성명」(예: 일반편입_지적재산권전공_홍길동.pdf)으로 저장 (실기영상 USB는 수험번호_모집단위_성명)'
    },
    blindRule: {
      level: 'blind_required',
      badge: '실기영상 신분노출 금지',
      text: '무용예술·관현악 실기영상 USB(~1. 5. 17시)는 신분확인 3초 외 신분노출·타인촬영 금지(위반 시 불합격)'
    }
  },
  {
    id: 'catholic',
    univ: '가톨릭대학교',
    group: '광명·경기·인천',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 18:00',
    applyNote: '접수 시 제출서류 없음 · 1단계(필답) 합격자만 등기우편 제출 (방문제출 불가)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T18:00:00+09:00' },
      { type: 'doc', label: '1단계 합격자 서류(등기)', start: '2027-01-15T14:00:00+09:00', end: '2027-01-19T23:59:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '1단계 합격자만',
    docPeriod: '2027. 1. 15.(금) ~ 1. 19.(화) 국내 우편 소인까지 (국외 발송 1. 22.(금) 도착분)',
    docMethodCategory: 'mail',
    docMethod: '등기우편',
    docDetail: '성심교정 입학팀(경기 부천시 지봉로 43 김수환관 128호)으로 원본 등기우편 (12. 8. 이후 발급본 · 미제출 시 불합격)',
    finalOriginalsDeadline: '해당 없음 (1단계 합격 후 원본을 등기로 제출)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '입학원서 출력 동봉',
      items: [
        '① 입학원서 1부 (인터넷 접수 후 출력)',
        '② 수료(예정)·졸업(예정)증명서 원본 (학은제: (전문)학사학위수여(예정)증명서)',
        '③ 전적대 성적증명서 원본 (백분위 환산점수 기재 필수 · 학은제는 국평원 발행)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 미반영(필답)',
      scope: '필답고사(영어 40문항 / 자연공학 영어+수학) + 전적대 성적 · 공인영어 미반영',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '학위만 지원 (70학점 불가)',
      general: '[전문학사·학사 학위 취득(예정)자만] 국평원 (전문)학사학위수여(예정)증명서 + 국평원 성적증명서 (※ 학점 이수만으로는 지원 불가 · 학은제 이전 대학 재학 시 모든 전적대 성적 제출)',
      bachelor: '국평원 학사학위수여(예정)증명서 + 국평원 성적증명서 (2027. 2.까지 학위 취득 필수)',
      tags: ['degree_only_general']
    },
    commonDocs: {
      appForm: '필수 (인터넷 접수 후 출력하여 동봉)',
      completionForm: '수료증명서 미발급 시 본교 양식(2학년 수료예정 확인서)',
      transcriptRule: '백분위 환산점수 기재 필수 · 전적대 2개 이상이면 모두 제출',
      studyPlan: '약학·특수교육 1단계 합격자만 온라인 입력 (1. 15. 16:00 ~ 1. 20. 16:00)',
      englishTest: '없음 (필답고사)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '등기우편 제출', text: '종이 원본 등기우편 제출 (원본 불가 시 발급기관 원본대조 사본)' },
    blindRule: { level: 'none', badge: '-', text: '별도 블라인드 규정 없음' }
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
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (졸업·수료·학위·70학점 이상 학점인정)',
        '② 최종대학 전 학년 성적증명서 (백분위 기재)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사·서류 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 인정서 · 전체 백분위 필수',
      general: '[학사과정 70학점 이상] 학점인정증명서(70학점 이상) 또는 학사학위(예정)증명서 + 성적(백분위 기재) / [전문학사] 전문학사학위(예정)증명서 + 성적',
      bachelor: '학사학위(예정)증명서 + 국평원·전체 전적대 성적증명서(백분위 기재)',
      tags: []
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '입학홈피 자료실 <서식3> 수료예정확인서(기관장 직인/담당자 확인필)',
      transcriptRule: '전체 평점평균 및 100점 만점 백분위 성적 필수 (수기 시 직인) · 2개교 이상 시 전체 대학 제출',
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
    applyNote: '일반·학사 1단계(10배수) 1. 15. 발표 · 인문·자연 일반·학사는 학계서·공인영어 없음',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T18:00:00+09:00' },
      { type: 'doc', label: '1단계 서류제출', start: '2027-01-15T14:00:00+09:00', end: '2027-01-19T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-24T18:00:00+09:00' }
    ],
    docTimingCategory: 'stage1',
    docTarget: '일반·학사 1단계 합격자만 (10배수)',
    docPeriod: '2027. 1. 15.(금) 14:00 ~ 1. 19.(화) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '유웨이 온라인 업로드 (입학원서 출력 스캔 포함 / 2개월 이내 2026. 10. 7. 이후 발급분)',
    finalOriginalsDeadline: '2027. 2. 24.(수)까지 (최종 등록 시 업로드 서류 원본 제출)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 (인터넷 원서접수 후 출력) 1부',
        '② 전적대학 졸업(예정)·학위(수여예정)·일반 80학점 이상 학점인정증명서 1부',
        '③ 성적증명서 1부 (2026. 10. 7. 이후 발급)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음(일반·학사)',
      scope: '일반·학사 인문·자연계열은 필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '일반 학사과정 80학점 이상 / 학사 학위만',
      general: '입학원서 + [학사과정 80학점 이상] 70학점 불가 · 학점인정증명서(80학점 이상) 또는 학사학위(예정)증명서 + 성적 / [전문학사] 전문학사학위 수여(예정)증명서 + 성적',
      bachelor: '입학원서 + 학사학위(예정)증명서 + 성적증명서 (※ 학점인정(예정)증명서 대체 불가)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '필수 (온라인 접수 후 입학원서 출력하여 제출서류에 포함)',
      completionForm: '미발급 시 이수·수료 안내 기준 확인',
      transcriptRule: '백분위 점수 반영 · 2개교 이상 시 모든 전적대 성적증명서 제출 권장',
      studyPlan: '없음 (인문·자연 일반·학사 기준)',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '유웨이 원서접수 사이트 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '서류·활동서 신상 금지', text: '제출서류·블라인드 평가 자료에 성명·출신교·가족·부모·친인척 실명·직위 기재 금지' }
  },
  {
    id: 'ajou',
    univ: '아주대학교',
    group: '광명·경기·인천',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 9.(수) 09:00 ~ 12. 12.(토) 18:00',
    applyNote: '★ 항목별 PDF 스캔 후 「수험번호9자리.zip」 압축 업로드! (11. 9. 이후 발급분)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-09T09:00:00+09:00', end: '2026-12-12T18:00:00+09:00' },
      { type: 'doc', label: '전원 서류(ZIP)', start: '2026-12-09T09:00:00+09:00', end: '2026-12-15T18:00:00+09:00' },
      { type: 'doc', label: '1단계 학계서', start: '2027-01-20T09:00:00+09:00', end: '2027-01-22T18:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-26T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원 (단 학사 학업계획서는 1단계 합격자만)',
    docPeriod: '서류 업로드(전원): ~ 12. 15.(화) 18:00 | 학사 학계서(1단계 1. 20. 발표): 2027. 1. 20.~1. 22.',
    docMethodCategory: 'online_zip',
    docMethod: '온라인 ZIP',
    docDetail: '서류 1개 항목당 1개 PDF로 스캔 후 전체를 수험번호9자리.zip으로 압축 업로드',
    finalOriginalsDeadline: '2027. 2. 26.(금)까지 원본 우편 제출',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 (01.입학원서.pdf 출력 스캔)',
        '② 학력증명서 (졸업·수료·학위·70학점 이상 인정 또는 [서식5] 서약서)',
        '③ 성적증명서',
        '④ (학사 1단계 합격자) 학업계획서 (1. 20.~1. 22.)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음(인문·자연)',
      scope: '일반·학사 인문·자연계열은 수강능력시험·면접 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '★ 예정서 미발급 시 [서식5] 서약서',
      general: '입학원서 + [학사과정 70학점 이상] 학점인정증명서(70학점 이상) 또는 학사학위(예정)증명서 + 성적 (전적대 학점을 학은제에서 인정받았으면 학은제 서류만 제출 Q5) / [전문학사] 전문학사학위(예정)증명서 + 성적. ★ 예정서 미발급 시 [서식5] 학점은행제 학위/학점인정 확인 서약서 제출',
      bachelor: '입학원서 + 학사학위(예정)증명서 + 성적증명서 (※ 미발급 시 [서식5] 서약서 제출 후 ~2. 26. 최종 우편)',
      tags: ['pledge_or_alt']
    },
    commonDocs: {
      appForm: '필수 (항목 01. 입학원서.pdf 등 포함하여 압축)',
      completionForm: '미발급 시 [서식2] 졸업(수료)예정 확인서 + 재학·휴학증명서 / 학은제는 [서식5] 서약서',
      transcriptRule: '4.5/4.3/4.0/100점 기준 순 · 2개교 이상 시 인정받고자 하는 대학 서류 제출 (Q4/Q5)',
      studyPlan: '학사편입 1단계 합격자 등 온라인 입력 (2027. 1. 20.~1. 22.)',
      englishTest: '없음 (일반·학사 인문·자연 기준)'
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 1부',
        '② 성적증명서 1부 (일반 80학점 이상 성적확인)',
        '③ 학력증명서 (수료·학위수여(예정)증명서)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전적대 성적·필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '일반 학사과정 80학점 이상(성적서 확인)',
      general: '입학원서 + [학사과정 80학점 이상] 70학점 불가 · 성적증명서(80학점 이상)로 2학년 수료 확인 + 백분위 성적 / [전문학사] 전문학사학위수여(예정)증명서 + 성적',
      bachelor: '입학원서 + 학사학위수여(예정)증명서 + 성적증명서 (2월 말까지 취득 필수)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '필수 (원서접수 사이트 입학원서 출력 후 함께 제출)',
      completionForm: '미발급 시 대학 입학안내 홈피 <수료(예정)확인서> 대체 가능',
      transcriptRule: '전적대 성적 백분위 점수 반영 · 2개교 이상 시 지원자격 충족 1개 출신대학 입력 (모든 서류 원본 원칙)',
      studyPlan: '없음',
      englishTest: '없음'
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
    applyNote: '공인영어 필수(조형·스포츠·공연 제외) · 최종서류도 온라인 업로드 제출!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-09T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류·공인영어', start: '2026-12-07T10:00:00+09:00', end: '2026-12-11T17:00:00+09:00' },
      { type: 'final', label: '최종성적 온라인', start: '2027-02-12T09:00:00+09:00', end: '2027-02-19T17:00:00+09:00' },
      { type: 'final', label: '최종졸업·수료', start: '2027-02-12T09:00:00+09:00', end: '2027-02-22T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 11.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (탭별)',
    docDetail: '원서접수 대행사 사이트 내 서류 항목(탭)별 PDF 업로드 (기한 내 수정 가능)',
    finalOriginalsDeadline: '2027. 2. 12.(금)~2. 19.(금) 최종성적 / ~2. 22.(월) 수료·졸업증명서 온라인 업로드 (종이원본 대상자만 입학원서 동봉)',
    submissionChecklist: {
      appFormStatus: 'final_only',
      appFormBadge: '최종 해당자만 원서',
      items: [
        '① 학력증명서 ((전문)학사학위(예정) 또는 온라인 서약서)',
        '② 성적증명서',
        '③ 공인어학성적표 (조형·스포츠·공연 제외) ※ 최종 종이원본 대상자만 입학원서 동봉'
      ]
    },
    englishTrack: {
      status: 'required_all',
      badge: '공인영어 필수 (인문·자연)',
      scope: '조형예술·스포츠·공연예술 제외 전 모집단위 필수 (최소 TOEIC 500·New TEPS 195·TOEFL 57(3.0) 이상 / IBE 700+)',
      deadline: '원서접수 시 성적 입력 + 서류제출(12. 7.~12. 11. 17:00) PDF 업로드'
    },
    creditBankDocs: {
      badge: '★ 70학점·인정서 불가 / 온라인 서약서',
      general: '★ 70학점 수료·학점인정증명서 일절 불가! 반드시 (전문)학사학위(예정)증명서 + 국평원 성적증명서 필수. ※ 학위예정서 미발급 시 원서접수 시 온라인 「학점은행제 (전문)학사학위취득 예정 서약서」 작성·제출',
      bachelor: '학사학위(예정)증명서 + 국평원 성적증명서 (※ 학력인정서 불가 / 미발급 시 온라인 서약서, ~2. 22. 최종 업로드)',
      tags: ['degree_only_general', 'credit_cert_rejected', 'pledge_or_alt']
    },
    commonDocs: {
      appForm: '초기 업로드 시 불필요 (최종 종이원본 우편 대상자만 입학원서 동봉 / 개명 시 초본)',
      completionForm: '입학홈피 양식 <수료(졸업)예정확인서> + 재학/휴학증명서 함께 제출',
      transcriptRule: '평점 백분율 반영 · 전적대 성적증명서 제출',
      studyPlan: '없음',
      englishTest: '대부분 학과 필수 (TOEIC 500·TEPS 195·TOEFL 57 이상, 12. 7.~12. 11. 업로드)'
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
    docDetail: '원서접수 시스템 온라인 PDF 업로드 (편입학원서 출력 스캔 포함 / 우편·방문 불가 / 미제출 시 불합격)',
    finalOriginalsDeadline: '최종 합격 후 입학 전까지 원본 제출 (합격자 안내문 공지)',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 편입학원서 포함',
      items: [
        '① 편입학원서 1부 (인터넷접수 후 출력)',
        '② 학력 관련 증명서 1부 (일반 학은제 65학점 이상은 성적확인 가능)',
        '③ 성적증명서 1부 (최종 소속대학만)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사·전적대성적 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '65학점 이상 성적증명서만(최종대만)',
      general: '편입학원서 + [학사과정 65학점 이상] 성적증명서(65학점 이상)만 제출 (최종 소속대학 성적만 제출) / [전문학사] 전문학사학위(예정)증명서 + 성적',
      bachelor: '편입학원서 + 학사학위(예정)증명서 + 최종 성적증명서 (백분위 기재)',
      tags: ['no_cert_70']
    },
    commonDocs: {
      appForm: '필수 (편입학원서 1부 인터넷 접수 후 출력·업로드)',
      completionForm: '미발급 시 본교 수료예정확인서 양식 확인',
      transcriptRule: '총 취득학점·전체 평점평균 백분위 기재 필수 · 2개교 이상 시 최종 소속 대학 성적증명서만 제출',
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
    applyNote: '서울캠과 중복지원 가능 · 전 학과 공인영어 30% + 서류 40% + 성적 30% 일괄선발',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-15T10:00:00+09:00', end: '2026-12-17T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류·공인영어', start: '2026-12-15T10:00:00+09:00', end: '2026-12-18T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-22T23:59:59+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 18.(금) 17:00 (최종학기 성적 추가 ~2027. 1. 22. 17:00)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF',
    docDetail: '진학어플라이 PDF 업로드 + 자기소개·학업계획서 온라인 입력 (우편·방문 불가)',
    finalOriginalsDeadline: '2027. 2. 22.(월) 우편 소인 유효 (최종등록자 등기우편 재제출)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (수료·졸업·학위/학점인정)',
        '② 성적증명서 (최근 2개교까지 반영)',
        '③ 자기소개·학업계획서 (온라인 입력)',
        '④ 공인영어성적표 (전 학과 필수)'
      ]
    },
    englishTrack: {
      status: 'required_all',
      badge: '전 학과 공인영어 필수(30%)',
      scope: '일반·학사 전 학과(인문·상경·자연·예체능) 지원자 전원 필수 30% 반영 (학점은행제·독학사·수업 80학점 미만은 공인영어로 비교성적 산출)',
      deadline: '원서접수 시 점수 입력 + 12. 15.~12. 18. 17:00 성적표 PDF 업로드 (TOEFL은 ETS ID·PW 기재)'
    },
    creditBankDocs: {
      badge: '성적=공인영어 비교 · 1.22 성적추가',
      general: '[학사과정 70학점 이상] 학점인정증명서 + 국평원·전적대(최근 2개교) 성적 / [전문학사] 전문학사학위수여(예정)증명서 + 성적. ※ 1. 22. 17:00까지 최종 성적 추가 제출 가능 / 전적대 성적은 공인영어 비교내신 적용',
      bachelor: '학사학위수여(예정)증명서 + 성적증명서 (※ 학점인정증명서 대체 불가 / 수업 80학점 미만 시 공인영어 비교성적)',
      tags: ['bachelor_degree_only', 'extra_deadline']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체)',
      completionForm: '본교 [양식1] 수료예정확인서(p.26) 또는 재학·휴학증명서 담당자 수기 기재+직인',
      transcriptRule: '전체 학년 평점평균 기재 · 2개교 이상 시 최근 2개 대학까지만 반영 (학은제는 공인영어 비교성적)',
      studyPlan: '온라인 입력 ([양식2] 자기소개 및 학업계획서, 12. 15.~12. 18. 17:00)',
      englishTest: '전 학과 지원자 전원 필수 (TOEIC·TEPS·TOEFL iBT / TOEFL은 성적표에 ETS ID·PW 기재)'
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
    finalOriginalsDeadline: '2027. 2. 19.(금) 소인 (단, 해외대 최종서류 ~2. 22. 도착, 방문 불가 등기우편)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 지원동기·학업계획서 (온라인 입력)',
        '② 학력증명서 (수료·졸업·학위/학점인정)',
        '③ 성적증명서 (국평원 + 모든 전적대)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사·서류 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '국평원+전적대 성적 추가 · 12.27. 이후 발급',
      general: '[학사과정 70학점 이상] 학점인정증명서(70학점 이상) + 국평원 성적 + 전적대 성적 추가 제출 / [전문학사] 전문학사학위(예정)증명서 + 국평원·전적대 성적 (학력 12.13. 이후·성적 12.27. 이후 발급본)',
      bachelor: '학사학위(수여예정)증명서 + 국평원 성적 + 전적대 성적증명서 추가 제출',
      tags: []
    },
    commonDocs: {
      appForm: '온라인 입력 대체 (수험표 필답시험 지참)',
      completionForm: '본교 수료예정확인서 양식 있음 (미발급 시)',
      transcriptRule: '백분율 환산점수 기준 반영 · 2개교 이상 시 모든 전적대 성적증명서 제출 필수 (반영은 최종대)',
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
    applyNote: '지원자 전원 서류 업로드 · 2027부터 일반·학사 공인영어유형 폐지(영어필답 전환)',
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
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 성적증명서 (국평원 발급본)',
        '② 학력증명서 (수료·졸업·학위·학점인정)',
        '③ 학업계획서 (온라인 입력)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 폐지(영어필답)',
      scope: '2027학년도부터 일반·학사 공인영어 유형 폐지 → 영어필답고사로 변경',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '국평원 발급본만(평생교육원 불가)',
      general: '[학사과정 70학점 이상] 국평원 학점인정증명서(70학점 이상) + 국평원 성적증명서 / [전문학사] 국평원 전문학사학위(예정)증명서 + 성적 (※ 평생교육원·전문학교 발급 성적서 불인정)',
      bachelor: '국평원 학사학위수여(예정)증명서 + 국평원 성적증명서 (※ 국평원 학위신청 미완료 시 지원 불가)',
      tags: []
    },
    commonDocs: {
      appForm: '불필요 (유웨이어플라이 온라인 접수로 대체)',
      completionForm: '본교 [양식4] 수료예정확인서 제출 (미발급 시 재학/휴학증명서+양식4)',
      transcriptRule: '2개교 이상 시 최종학교 성적증명서 기준 반영',
      studyPlan: '온라인 입력 (학업계획서, 서류제출 기간 내)',
      englishTest: '없음 (2027부터 일반·학사 영어필답 전환)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '유웨이어플라이 온라인 PDF 업로드 (파일명 지정 없음)' },
    blindRule: { level: 'essay_pii_ban', badge: '학계서 친인척 금지', text: '학업계획서에 부모·친인척 성명 포함 사회·경제적 지위(직종·직장·직위 등) 기재 금지' }
  },
  {
    id: 'duksung',
    univ: '덕성여자대학교',
    group: '여대',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 21.(월) 10:00 ~ 12. 23.(수) 18:00',
    applyNote: '영어 필기고사 모집단위는 서류제출 대상자(1. 20. 발표)만 업로드 · ★ 모든 서류 각 장 우측 하단에 수험번호·성명 기재!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-21T10:00:00+09:00', end: '2026-12-23T18:00:00+09:00' },
      { type: 'doc', label: '서류제출 대상자 업로드', start: '2027-01-20T17:00:00+09:00', end: '2027-01-22T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본(우편)', start: '2027-02-11T17:00:00+09:00', end: '2027-02-19T23:59:00+09:00' }
    ],
    docTimingCategory: 'mixed',
    docTarget: '영어필기 단위: 서류제출 대상자만 / 예디·약학: 전원',
    docPeriod: '영어필기 모집단위 2027. 1. 20.(수) 17:00 ~ 1. 22.(금) 17:00 / 예디·약학 2026. 12. 21. ~ 2027. 1. 8.(금) 17:00',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '원서접수 사이트에 지정 순서대로 1개 파일 병합 업로드 (우편·방문 불가 · 12. 21. 이후 발급본 · PDF 비밀번호 금지)',
    finalOriginalsDeadline: '2027. 2. 19.(금) 우체국 소인까지 업로드 서류 원본 우편 제출 (최종등록자)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 수료(예정)·졸업(예정)증명서 (학은제: 전문학사학위수여(예정)증명서 또는 학점인정증명서)',
        '② 성적증명서 (전 학년 취득학점·백분위 기재 · 학은제는 국평원 발급)'
      ]
    },
    englishTrack: {
      status: 'required_partial',
      badge: '실내디자인만 공인영어',
      scope: '실내디자인전공(학사) 공인영어 70% + 전적대 30% / 그 외 영어 필기고사 100% (1. 9.)',
      deadline: '2025. 3. 1. 이후 응시 · 2026. 12. 23. 이전 발표 성적, 12. 21.~12. 23. 업로드'
    },
    creditBankDocs: {
      badge: '국평원 발급만 · 전문학사 80학점',
      general: '[학사과정 70학점 이상] 국평원 학점인정증명서 + 성적증명서(70학점 이상 기재) / [전문학사] 국평원 전문학사학위수여(예정)증명서 + 성적증명서 (※ 성적증명서상 80학점 이상 필요)',
      bachelor: '국평원 학사학위수여(예정)증명서 + 성적증명서 (2027. 2.까지 학위 취득 필수 · 최종등록 후 2. 19.까지 학위증명서 추가 제출)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '불필요 (진학어플라이 온라인 접수로 대체)',
      completionForm: '수료(예정)증명서 미발급 시 본교 양식(p.50) + 재학·휴학증명서',
      transcriptRule: '전 학년 취득학점·백분위 기재 필수 · 2개교 이상이면 최종대학 기준 백분위 입력, 전적대 성적 모두 제출',
      studyPlan: '없음 (특성화고 재직자전형만 학업계획서)',
      englishTest: '실내디자인전공만 공인영어 (그 외 영어 필기고사 · 국문/일문/중문 어학 가산점)'
    },
    markingRule: { level: 'critical', badge: '우측 하단 수험번호·성명', text: '모든 제출서류 각 장의 우측 하단에 수험번호와 성명 기재 (수기·PDF 텍스트 입력 모두 가능)' },
    filenameRule: { level: 'free', badge: '온라인 PDF 업로드', text: '원서접수 사이트에 지정 순서대로 1개 파일 병합 업로드 (파일명 지정 없음 · 비밀번호 설정 금지)' },
    blindRule: { level: 'essay_pii_ban', badge: '부모·친인척 기재 금지', text: '입학원서 및 제출서류에 부모·친인척 실명 포함 사회·경제적 지위(직종·직업·직장·직위명 등) 기재 금지' }
  },
  {
    id: 'swu',
    univ: '서울여자대학교',
    group: '여대',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 8.(화) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '★ 파일명 「수험번호_이름.pdf」 엄수! 학점인정 대기 시 ~1. 18. 추가서류',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-08T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류제출', start: '2026-12-28T10:00:00+09:00', end: '2027-01-04T17:00:00+09:00' },
      { type: 'final', label: '최종등록 원본', start: '2027-02-05T09:00:00+09:00', end: '2027-02-23T18:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 28.(월) ~ 2027. 1. 4.(월) 17:00 (학점인정 대기·동계계절 추가 ~1. 18.)',
    docMethodCategory: 'online_pdf',
    docMethod: '온라인 PDF (1개 합본)',
    docDetail: '진학어플라이 1개 PDF 온라인 업로드 (3개월 이내 발급분, 우편/방문 불가)',
    finalOriginalsDeadline: '2027. 2. 23.(화) 도착분 등기우편',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (70학점 이상 학점인정/학위)',
        '② 성적증명서 (국평원 · 파일명 수험번호_이름.pdf)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 필기고사 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '학점인정 대기 시 1.18 추가제출',
      general: '[학사과정 70학점 이상] 학점인정증명서(학사과정만) + 국평원 성적 / [전문학사] 전문학사학위수여(예정)증명서 + 성적. ※ 학점인정 대기 시 ~1. 4. 예정서류 먼저 제출 후 ~1. 18. 확정서류 추가 제출',
      bachelor: '학사학위수여(예정)증명서 + 국평원 성적증명서 (※ 동법 제9조 학위 취득자만 인정, 학점인정서 대체 불가)',
      tags: ['bachelor_degree_only', 'extra_deadline']
    },
    commonDocs: {
      appForm: '온라인 접수 시 작성 (별도 출력 제출 불필요)',
      completionForm: '본교 <수료예정확인서>(p.29 서식) 양식 있음',
      transcriptRule: '2개교 이상 시(편입 1회 이상) 최종대학의 서류만 제출 (원서 마감 3개월 이내 발급)',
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
    id: 'hansung',
    univ: '한성대학교',
    group: '기타 수도권',
    portal: '유웨이어플라이',
    applyPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 19.(토) 15:00',
    applyNote: '온라인 업로드 아닌 등기우편·방문 제출! ★ 모든 서류 하단 여백 기재 필수!',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-15T10:00:00+09:00', end: '2026-12-19T15:00:00+09:00' },
      { type: 'doc', label: '전원 서류(등기·방문)', start: '2026-12-15T10:00:00+09:00', end: '2026-12-21T17:00:00+09:00' },
      { type: 'final', label: '최종추가 서류', start: '2027-02-05T15:00:00+09:00', end: '2027-02-23T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '2026. 12. 15.(화) 10:00 ~ 12. 21.(월) 17:00 (12. 21. 등기우편 소인 유효 / 방문 17:00)',
    docMethodCategory: 'mail',
    docMethod: '등기우편·방문 제출',
    docDetail: '직인 필수 원본 서류를 우촌관 116-3호 입학관리팀 등기우편(12.21 소인) 또는 방문 제출 (12. 1. 이후 발급)',
    finalOriginalsDeadline: '2027. 2. 23.(화)까지 졸업·수료증명서 및 최종 성적증명서 추가 제출 (미제출 시 합격취소)',
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (일반 70학점 이상은 성적증명서만 / 전문·학사는 학위서 필수)',
        '② 성적증명서 (12. 19. 기준 · 미입력 시 수강신청 내역 첨부)',
        '※ 모든 서류 하단에 전형명/모집단위/수험번호/이름 기재'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '영어 필답(인문·학사) 또는 영어+수학(일반 공학) / 실기(ICT디자인) / 면접(동·서양화·한국무용)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '70학점 성적서만 / 학위 인정서 불가',
      general: '[학사과정 70학점 이상] 성적증명서(70학점 이상, 12.19. 기준)만 제출 (학점인정서·학위예정서 불필요 / 합격발표 대기 자격증 불인정 · 미입력 시 수강신청 내역 첨부) / [전문학사] 전문학사 학위수여(예정)증명서(※ 학점인정서 불가) + 성적',
      bachelor: '국평원 학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정(예정)증명서 불인정 · 12.19. 기준, 미입력 시 수강신청 내역 첨부)',
      tags: ['no_cert_70', 'credit_cert_rejected', 'bachelor_degree_only']
    },
    commonDocs: {
      appForm: '불필요 (온라인 접수 대체 · 단 제출 서류 하단 여백에 수험번호·이름 등 기재)',
      completionForm: '본교 [서식 1-1] 수료예정확인서 / [서식 1-2] 졸업예정확인서 (담당자 날인 필수)',
      transcriptRule: '일반 65학점 이상(학은제 70학점 이상) 취득 확인 · 현 학기 미입력 시 수강신청 내역 반드시 첨부 (12.1. 이후 발급 원본)',
      studyPlan: '없음 (단 동·서양화는 면접 시 포트폴리오 실물/스캔 지참·USB불가 / 한국무용은 작품동영상 USB)',
      englishTest: '없음'
    },
    markingRule: {
      level: 'critical',
      badge: '★ 모든 서류 하단 여백 기재',
      text: '【필수·요강 p.10】 출력·수기 제출하는 모든 서류 하단 여백에 「전형명 / 모집단위 / 수험번호 / 이름」 반드시 기재 (예술학부 포폴·USB 동일)'
    },
    filenameRule: { level: 'free', badge: '등기우편·방문 원본', text: '온라인 업로드 없음 (원본 서류 하단 여백 기재 후 등기우편 또는 방문 제출)' },
    blindRule: { level: 'none', badge: '원본 우편·방문', text: '서류 블라인드 규정 없음 (모든 서류 원본 직인 필수)' }
  },
  {
    id: 'tukorea',
    univ: '한국공학대학교',
    group: '기타 수도권',
    portal: '진학어플라이',
    applyPeriod: '2026. 12. 7.(월) 10:00 ~ 12. 10.(목) 17:00',
    applyNote: '지원자 전원 등기우편·방문 제출 (포트폴리오만 온라인)',
    scheduleEvents: [
      { type: 'apply', label: '원서접수', start: '2026-12-07T10:00:00+09:00', end: '2026-12-10T17:00:00+09:00' },
      { type: 'doc', label: '전원 서류(등기·방문)', start: '2026-12-07T10:00:00+09:00', end: '2026-12-28T17:00:00+09:00' }
    ],
    docTimingCategory: 'all',
    docTarget: '지원자 전원',
    docPeriod: '~ 2026. 12. 28.(월) (등기우편 소인 유효 / 방문·포트폴리오 온라인 17:00)',
    docMethodCategory: 'mail',
    docMethod: '등기우편·방문 제출',
    docDetail: '입학관리팀(경기 시흥시 산기대학로 237)으로 등기우편 또는 방문 · 면접(포트폴리오)전형은 포트폴리오만 원서접수 사이트 업로드 + 진위확인서 우편',
    finalOriginalsDeadline: '최종 학력·성적증명서 미발급 시 접수시점 서류 제출 후 고사일(1. 22.)에 감독관에게 최종본 제출',
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '편입학원서 출력 동봉',
      items: [
        '① 편입학원서 1부 (원서접수 사이트 출력)',
        '② 학력증명서 (4년제 수료(예정) / 전문대 졸업(예정) / 학은제: 학위(수여예정)증명서 또는 학점인정증명서)',
        '③ 전 학년 성적증명서 (총 이수학점·평점평균·만점 기재)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 미반영(필기)',
      scope: '일반: 영어고사 또는 수학고사(1. 22.) + 전적대 / 학사: 영어고사 100% · 공인영어 미반영',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '일반 65학점 / 학사 학위만',
      general: '[학사과정 65학점 이상] 학점인정증명서 + 성적증명서 / [전문학사] 학위(수여예정)증명서 + 성적증명서',
      bachelor: '학점은행제 학사학위(수여예정)증명서 + 성적증명서 (※ 학력인정(예정)증명서 제출 시 입학 전 학사학위증명서 제출 필수)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '필수 (원서접수 사이트에서 출력하여 동봉)',
      completionForm: '최종 학력증명서 미발급 시 재학증명서 제출 후 고사일에 최종본 제출',
      transcriptRule: '전 학년 성적 (총 이수학점·평점평균·만점 평점 기재)',
      studyPlan: '없음 (면접:포트폴리오 전형은 포트폴리오 업로드)',
      englishTest: '없음 (영어·수학 필기고사)'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '등기·방문 제출', text: '종이 서류 등기우편·방문 제출 (포트폴리오만 온라인 업로드)' },
    blindRule: {
      level: 'blind_required',
      badge: '면접 블라인드',
      text: '면접 시 전적대·수험번호·성명·부모 직업 및 사회·경제적 지위 언급 금지, 출신대 유추 의상 금지 (포트폴리오 면접 전형)'
    }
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
    submissionChecklist: {
      appFormStatus: 'none',
      appFormBadge: '입학원서 미제출',
      items: [
        '① 학력증명서 (70학점 이상 학점인정/전문·학사 학위)',
        '② 성적증명서 ※ 봉투 표지 출력·부착 등기우편'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음(인문·자연)',
      scope: '일반·학사 인문·자연계열은 전적대 성적/실기 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '학사과정 70학점 / 전문·학사 학위만',
      general: '[학사과정 70학점 이상] 국평원 학점인정증명서(70학점 이상, 학점인정 완료본) + 성적 / [전문학사] 전문학사학위취득(예정)증명서(※ 학점인정증명서 불인정) + 성적',
      bachelor: '학사학위취득(예정)증명서 + 성적증명서 (※ 학점인정증명서 불인정)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '온라인 입력 대체 (입학원서 출력 동봉 안내 없음, 봉투표지 필수 부착)',
      completionForm: '미발급 시 입학처 안내 확인 (요강 내 별도 양식 없음)',
      transcriptRule: '100점 만점 환산점수(최종학기 포함) 필수 반영',
      studyPlan: '없음',
      englishTest: '없음 (일반·학사 인문·자연 기준)'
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
    submissionChecklist: {
      appFormStatus: 'required',
      appFormBadge: '① 입학원서 포함',
      items: [
        '① 입학원서 (인터넷 출력본)',
        '② 최종대학 전 학년 성적증명서 1부 (일반 70학점 이상 성적확인)',
        '③ 학력증명서 (수료·졸업·학위수여(예정)증명서)'
      ]
    },
    englishTrack: {
      status: 'none',
      badge: '공인영어 없음',
      scope: '인문·자연 전적대 성적·실기 선발 (공인영어 없음)',
      deadline: '-'
    },
    creditBankDocs: {
      badge: '국평원 발급 + 학력인정서 불가',
      general: '입학원서 + [학사과정 70학점 이상] 국평원 학점인정(또는 학위수여)증명서(70학점 이상) + 성적 / [전문학사] 국평원 전문학사학위수여(예정)증명서 + 성적',
      bachelor: '입학원서 + 국평원 학사학위수여(예정)증명서 + 성적증명서 (※ 학력인정(예정)증명서 대체 불가)',
      tags: ['bachelor_degree_only']
    },
    commonDocs: {
      appForm: '필수 (원서접수 후 입학원서 출력물 포함하여 서류 제출)',
      completionForm: '미발급 시 학적서류/성적증명서 안내 참조',
      transcriptRule: '100점 만점 백분위 성적 기재 (미표기 시 본교 규정 환산)',
      studyPlan: '없음 (일부 실기 등 요강 확인)',
      englishTest: '없음'
    },
    markingRule: { level: 'none', badge: '여백 기재 없음', text: '서류 여백 별도 기재 규정 없음' },
    filenameRule: { level: 'free', badge: '우편·방문 원본 제출', text: '온라인 업로드 없음 (봉투표지 출력 부착 등기우편 또는 방문)' },
    blindRule: { level: 'none', badge: '별도 블라인드 없음', text: '서류 블라인드 규정 없음' }
  }
];

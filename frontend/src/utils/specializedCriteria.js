/**
 * 2027학년도 주요 대학 편입학 특성화고교졸업자 전형 동일계열 기준학과 및 지원자격 매칭 규칙
 *
 * 반환 status:
 *  - 'ELIGIBLE'    : 기준학과 일치 (해당 학생의 예상 기준학과 모두 인정) -> 진한 녹색
 *  - 'CONDITIONAL' : 조건부 가능 (전적대 특전 신입학 필수, 또는 고교 생기부 기준학과/전문교과 30단위 확인 필요) -> 노란 앰버
 *  - 'INELIGIBLE'  : 지원 불가 (기준학과 불일치 또는 여대 제한) -> 회색
 */

// 2015 개정 교육과정 주요 기준학과 상수
const STD = {
  INFO_COM: '정보컴퓨터과',
  BROADCAST: '방송·통신과',
  CULTURE: '문화콘텐츠과',
  DESIGN: '디자인과',
  ELEC_POWER: '전기과',
  ELEC_TRON: '전자과',
  MACHINE: '기계과',
  MECHATRONICS: '산업설비과',
  AUTO: '자동차과',
  CHEM: '화학공업과',
  ENV_HEALTH: '환경보건과',
  METAL: '금속재료과',
  CERAMIC: '세라믹과',
  ARCH: '건축시공과',
  CIVIL: '토목과',
  LANDSCAPE: '조경과',
  FOOD: '식품가공과',
  TEXTILE: '섬유과',
  CLOTHING: '의류과',
  PRINT: '인쇄·출판과',
  CRAFT: '공예과',
  MGMT_OFFICE: '경영·사무과',
  FINANCE_ACC: '재무·회계과',
  DIST: '유통과',
  FINANCE: '금융과',
  SALES: '판매과',
  TOURISM: '관광·레저과',
  WELFARE: '사회복지과',
  CHILDCARE: '보육과',
  NURSING: '보건간호과',
  BEAUTY: '미용과',
  AGRI: '농업과',
  MARINE: '해양레저과',
};

const ALL_TECH_2015 = [
  STD.MACHINE, STD.AUTO, STD.METAL, STD.CERAMIC, STD.MECHATRONICS,
  STD.CHEM, STD.ENV_HEALTH, STD.ELEC_POWER, STD.ELEC_TRON,
  STD.BROADCAST, STD.INFO_COM, STD.ARCH, STD.CIVIL, STD.LANDSCAPE,
  STD.TEXTILE, STD.CLOTHING, STD.FOOD, STD.PRINT, STD.CRAFT,
];

const ALL_COMMERCE_2015 = [
  STD.MGMT_OFFICE, STD.FINANCE_ACC, STD.DIST, STD.FINANCE, STD.SALES, STD.TOURISM,
];

/**
 * 학생 메모('특성화 : ...')로부터 예상 기준학과 후보군 추출
 * @param {string} specMemoLine
 * @returns {{ key: string, label: string, description: string, isFemale: boolean, clusters: string[][], allPossible: string[] } | null}
 */
export function resolveStudentSpecProfile(specMemoLine) {
  const raw = String(specMemoLine || '').trim();
  if (!raw) return null;

  const lower = raw.toLowerCase();
  const isFemale = /(여학생|여성|여자|여대가능)/.test(lower);
  const isMale = /(남학생|남성|남자)/.test(lower);

  if (lower.includes('멀티미디어') || lower.includes('미디어')) {
    // 멀티미디어과는 고교 교육과정에 따라 [문화콘텐츠/디자인] 또는 [정보컴퓨터/방송통신]으로 지정됨
    // 4개 후보 기준학과가 모두 허용되는 경우에만 확실한 ELIGIBLE(녹색), 일부만 허용되면 생기부확인(CONDITIONAL)
    const allMultimedia = [STD.CULTURE, STD.DESIGN, STD.INFO_COM, STD.BROADCAST];
    return {
      key: 'MULTIMEDIA',
      label: '문화콘텐츠과·디자인과 / 정보컴퓨터과·방송·통신과',
      description: '생기부상 기준학과가 문화콘텐츠·디자인과 또는 정보컴퓨터·방송·통신과 중 어디에 속하는지에 따라 일부 공학/상경 학과는 확인이 필요합니다.',
      isFemale,
      isMale,
      clusters: [[STD.CULTURE], [STD.DESIGN], [STD.INFO_COM], [STD.BROADCAST]],
      allPossible: allMultimedia,
    };
  }

  if (lower.includes('정보통신')) {
    return {
      key: 'INFO_COMM',
      label: '정보컴퓨터과 · 방송·통신과',
      description: '정보통신공학과는 2015개정 기준 정보컴퓨터과·방송·통신과(2009개정 정보통신과·전자통신과) 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.INFO_COM], [STD.BROADCAST]],
      allPossible: [STD.INFO_COM, STD.BROADCAST],
    };
  }

  if (
    lower.includes('컴퓨터') ||
    lower.includes('소프트웨어') ||
    // 스마트IT과 등: 2015개정 전문교과Ⅱ 기준학과표상 정보컴퓨터과
    /(^|[^a-z])(ai|sw|it)([^a-z]|$)/.test(lower)
  ) {
    return {
      key: 'COMPUTER',
      label: '정보컴퓨터과',
      description: '컴퓨터·소프트웨어·IT 계열 특성화(스마트IT과 등)는 2015개정 정보컴퓨터과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.INFO_COM]],
      allPossible: [STD.INFO_COM],
    };
  }

  if (lower.includes('전자') || lower.includes('전기')) {
    return {
      key: 'ELEC',
      label: '전기과 · 전자과',
      description: '전기·전자 계열 특성화는 2015개정 전기과·전자과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.ELEC_POWER, STD.ELEC_TRON]],
      allPossible: [STD.ELEC_POWER, STD.ELEC_TRON],
    };
  }

  if (lower.includes('기계') || lower.includes('자동차')) {
    return {
      key: 'MACHINE',
      label: '기계과 · 자동차과',
      description: '기계 계열 특성화는 2015개정 기계과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.MACHINE, STD.AUTO]],
      allPossible: [STD.MACHINE, STD.AUTO],
    };
  }

  if (lower.includes('건축') || lower.includes('토목')) {
    return {
      key: 'ARCH',
      label: '건축시공과 · 토목과',
      description: '건축·토목 계열 특성화는 2015개정 건축시공과·토목과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.ARCH, STD.CIVIL]],
      allPossible: [STD.ARCH, STD.CIVIL],
    };
  }

  if (lower.includes('화학') || lower.includes('바이오') || lower.includes('생명')) {
    return {
      key: 'CHEM',
      label: '화학공업과 · 환경보건과',
      description: '화학·바이오 계열 특성화는 2015개정 화학공업과·환경보건과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.CHEM, STD.ENV_HEALTH]],
      allPossible: [STD.CHEM, STD.ENV_HEALTH],
    };
  }

  if (lower.includes('경영') || lower.includes('회계') || lower.includes('금융') || lower.includes('상업') || lower.includes('무역') || lower.includes('세무')) {
    return {
      key: 'COMMERCE',
      label: '경영·사무과 · 재무·회계과 · 금융과 · 유통과',
      description: '상경 계열 특성화는 2015개정 경영·금융 관련 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.MGMT_OFFICE, STD.FINANCE_ACC, STD.FINANCE, STD.DIST]],
      allPossible: ALL_COMMERCE_2015,
    };
  }

  if (lower.includes('디자인') || lower.includes('콘텐츠') || lower.includes('애니')) {
    return {
      key: 'DESIGN',
      label: '디자인과 · 문화콘텐츠과',
      description: '디자인·콘텐츠 계열 특성화는 2015개정 디자인과·문화콘텐츠과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.DESIGN, STD.CULTURE]],
      allPossible: [STD.DESIGN, STD.CULTURE],
    };
  }

  if (lower.includes('간호') || lower.includes('보건') || lower.includes('의료')) {
    return {
      key: 'HEALTH',
      label: '보건간호과',
      description: '보건·간호 계열 특성화는 2015개정 보건간호과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.NURSING]],
      allPossible: [STD.NURSING],
    };
  }

  if (lower.includes('의류') || lower.includes('패션') || lower.includes('섬유')) {
    return {
      key: 'FASHION',
      label: '의류과 · 섬유과 · 디자인과',
      description: '패션·의류 계열 특성화는 2015개정 의류과·섬유과·디자인과 기준학과로 판정됩니다.',
      isFemale,
      isMale,
      clusters: [[STD.CLOTHING, STD.TEXTILE, STD.DESIGN]],
      allPossible: [STD.CLOTHING, STD.TEXTILE, STD.DESIGN],
    };
  }

  return {
    key: 'CUSTOM',
    label: raw.replace(/특성화\s*[:：-]?\s*/g, '').trim(),
    description: '특성화 메모 기준학과가 직접 등록되지 않아 키워드 참고용으로 표시됩니다.',
    isFemale,
    isMale,
    clusters: [],
    allPossible: [],
  };
}

/**
 * 대학 + 모집단위별 2027학년도 특성화고교졸업자 기준학과 및 특수 자격 규칙 조회
 * @returns {{
 *   allowedStandards: string[],
 *   womenOnly?: boolean,
 *   prevUnivSpecOnly?: boolean,
 *   standard30Note?: string,
 *   ruleSummary: string
 * } | null}
 */
function getMajorCriteriaRule(univ, majorLabel) {
  const u = String(univ || '');
  const m = String(majorLabel || '');

  // 1. 가천대학교
  if (u.includes('가천')) {
    if (/(간호|치위생)/.test(m)) {
      return {
        allowedStandards: [STD.NURSING],
        ruleSummary: '보건·간호 계열 기준학과만 인정 (특성화고 전형 비선발 또는 보건계열 한정)',
      };
    }
    if (/(경영|행정)/.test(m)) {
      return {
        allowedStandards: [...ALL_COMMERCE_2015, STD.INFO_COM, STD.DESIGN, STD.WELFARE],
        ruleSummary: '경영·사무/금융/정보컴퓨터/디자인과 기준학과 인정 (또는 상경·정보 전문교과 30단위)',
      };
    }
    // 반도체공학과, 화공생명공학전공 등 공학
    return {
      allowedStandards: ALL_TECH_2015,
      ruleSummary: '공업/전기·전자/정보·통신(정보컴퓨터·방송·통신과 포함) 기준학과 인정',
    };
  }

  // 2. 가톨릭대학교
  if (u.includes('가톨릭')) {
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.DESIGN, STD.CULTURE, STD.BEAUTY, STD.TEXTILE, STD.CLOTHING,
        STD.BROADCAST, STD.INFO_COM, STD.PRINT, STD.CRAFT,
      ],
      ruleSummary: '의류학과: 경영·금융, 디자인·문화콘텐츠, 정보·통신(정보컴퓨터·방송·통신과), 섬유·의류 모두 인정',
    };
  }

  // 3. 경기대학교
  if (u.includes('경기')) {
    if (/(경영|경제)/.test(m)) {
      return {
        allowedStandards: [...ALL_COMMERCE_2015, STD.BEAUTY, STD.DESIGN, STD.CULTURE],
        ruleSummary: '경영·경제: 2015개정 경영·금융/디자인·문화콘텐츠/관광 기준 (정보컴퓨터·방송통신과 미포함, 단 2009개정 정보처리과는 인정)',
      };
    }
    if (/(사회복지)/.test(m)) {
      return {
        allowedStandards: [STD.WELFARE, STD.CHILDCARE, STD.NURSING],
        ruleSummary: '사회복지·보건복지 계열 기준학과 대상 (2027 기준학과표 미수록)',
      };
    }
    if (/(기계시스템|건축공학)/.test(m)) {
      return {
        allowedStandards: [STD.MACHINE, STD.AUTO, STD.ARCH, STD.CIVIL, STD.ELEC_POWER, STD.ELEC_TRON, STD.INFO_COM, STD.BROADCAST],
        standard30Note: '2027 경기대 요강 기준학과표 제외 항목(전년도 기준) — 원서접수 전 요강 확인 필요',
        ruleSummary: '2027 요강 특성화고 기준학과표 미수록(전자·신소재화학 위주), 공학계열 확인 필요',
      };
    }
    // 나노·반도체전공, 신소재공학전공 (전자공학부 / 신소재화학공학부)
    return {
      allowedStandards: [
        STD.MACHINE, STD.AUTO, STD.METAL, STD.CERAMIC, STD.MECHATRONICS,
        STD.CHEM, STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM,
        STD.ENV_HEALTH, STD.AGRI, STD.MARINE,
      ],
      ruleSummary: '전자·신소재화학공학부: 공업/전기·전자/정보컴퓨터·방송·통신과 인정 (디자인·문화콘텐츠과 미포함)',
    };
  }

  // 4. 광운대학교
  if (u.includes('광운')) {
    if (/(화학공)/.test(m)) {
      return {
        allowedStandards: [
          STD.MACHINE, STD.AUTO, STD.METAL, STD.ELEC_POWER, STD.ELEC_TRON,
          STD.BROADCAST, STD.INFO_COM, STD.CIVIL, STD.ARCH, STD.CHEM,
          STD.ENV_HEALTH, STD.TEXTILE, STD.PRINT, STD.CULTURE, STD.AGRI,
        ],
        ruleSummary: '화학공학과: 공업·정보컴퓨터·방송·통신·문화콘텐츠과 인정 (디자인과 미포함)',
      };
    }
    // 컴퓨터정보공학부 등 IT
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.MACHINE, STD.AUTO, STD.METAL, STD.ELEC_POWER, STD.ELEC_TRON,
        STD.BROADCAST, STD.INFO_COM, STD.CIVIL, STD.ARCH, STD.DESIGN,
        STD.CHEM, STD.ENV_HEALTH, STD.TEXTILE, STD.PRINT, STD.CULTURE, STD.AGRI,
      ],
      ruleSummary: '컴퓨터정보공학부: 정보·통신/전기·전자/디자인·문화콘텐츠/경영·금융 기준학과 폭넓게 인정',
    };
  }

  // 5. 동국대학교
  if (u.includes('동국')) {
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.DESIGN, STD.CULTURE, STD.BROADCAST, STD.INFO_COM,
        STD.NURSING, STD.CHILDCARE, STD.WELFARE,
      ],
      ruleSummary: '사회과학대학(국제통상학과): 정보컴퓨터·방송·통신·문화콘텐츠·디자인·상경 기준학과 모두 인정',
    };
  }

  // 6. 동덕여자대학교
  if (u.includes('동덕')) {
    return {
      womenOnly: true,
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.BROADCAST, STD.INFO_COM, STD.DESIGN, STD.CULTURE, STD.BEAUTY,
        STD.ELEC_POWER, STD.ELEC_TRON,
      ],
      ruleSummary: '여대 전용 (동일계열 기준학과에 정보컴퓨터·방송·통신·디자인·문화콘텐츠 포함)',
    };
  }

  // 7. 명지대학교
  if (u.includes('명지')) {
    if (/(경영|행정)/.test(m)) {
      return {
        allowedStandards: [
          ...ALL_COMMERCE_2015,
          STD.WELFARE, STD.CHILDCARE, STD.NURSING,
          STD.DESIGN, STD.CULTURE, STD.BROADCAST, STD.INFO_COM, STD.PRINT, STD.MARINE,
        ],
        ruleSummary: '경영·사회과학대학: 경영·금융, 디자인·문화콘텐츠, 정보컴퓨터·방송·통신과 모두 인정',
      };
    }
    // 공과계열 (기계, 건설환경, 환경시스템, 신소재, 정보통신)
    return {
      allowedStandards: [
        STD.CIVIL, STD.ARCH, STD.LANDSCAPE, STD.MACHINE, STD.AUTO,
        STD.METAL, STD.CERAMIC, STD.MECHATRONICS, STD.CHEM, STD.TEXTILE,
        STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM,
        STD.FOOD, STD.ENV_HEALTH,
      ],
      ruleSummary: '공과대학 통합 기준학과: 정보컴퓨터·방송·통신과 포함 (디자인·문화콘텐츠과는 30단위 확인 필요)',
    };
  }

  // 8. 삼육대학교
  if (u.includes('삼육')) {
    if (/(컴퓨터)/.test(m)) {
      return {
        allowedStandards: [
          ...ALL_COMMERCE_2015,
          ...ALL_TECH_2015,
          STD.DESIGN, STD.CULTURE,
        ],
        ruleSummary: '컴퓨터공학부: 정보컴퓨터·방송·통신·디자인·문화콘텐츠(멀티미디어)·상업정보 폭넓게 인정',
      };
    }
    // 건축학과(5년제)
    return {
      allowedStandards: [
        STD.ARCH, STD.CIVIL, STD.LANDSCAPE, STD.CRAFT, STD.METAL, STD.CERAMIC,
        STD.MACHINE, STD.AUTO, STD.DESIGN, STD.BROADCAST, STD.INFO_COM,
        STD.TEXTILE, STD.PRINT, STD.ELEC_POWER, STD.ELEC_TRON, STD.CHEM, STD.ENV_HEALTH,
      ],
      ruleSummary: '건축학과(5년제): 정보컴퓨터·방송·통신·디자인과 인정 (문화콘텐츠과는 공업 30단위 확인 필요)',
    };
  }

  // 9. 서울여자대학교
  if (u.includes('서울여')) {
    return {
      womenOnly: true,
      allowedStandards: [
        STD.DIST, STD.FINANCE_ACC, STD.SALES, STD.CULTURE, STD.BEAUTY,
        STD.BROADCAST, STD.INFO_COM, STD.TEXTILE, STD.CLOTHING, STD.PRINT, STD.DESIGN,
      ],
      ruleSummary: '여대 전용 · 패션산업학과 (문화콘텐츠·방송통신·정보컴퓨터·디자인·의류과 등 인정)',
    };
  }

  // 10. 세종대학교
  if (u.includes('세종')) {
    if (/(공과계열)/.test(m)) {
      return {
        allowedStandards: [
          STD.CIVIL, STD.ARCH, STD.LANDSCAPE, STD.MACHINE, STD.AUTO,
          STD.METAL, STD.CERAMIC, STD.MECHATRONICS, STD.CHEM, STD.TEXTILE,
          STD.CLOTHING, STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM,
          STD.FOOD, STD.PRINT, STD.CRAFT, STD.ENV_HEALTH,
        ],
        ruleSummary: '공과계열(통합): 정보컴퓨터·방송·통신과 인정 (2015 디자인·문화콘텐츠과는 30단위/요강 p.14 확인)',
      };
    }
    // 자연생명계열(통합), 컴퓨터공학과
    return {
      allowedStandards: [
        ...ALL_TECH_2015,
        STD.DESIGN, STD.CULTURE, STD.AGRI, STD.MARINE,
      ],
      ruleSummary: '컴퓨터공학과·자연생명계열: 정보컴퓨터·방송·통신·디자인·문화콘텐츠과 모두 인정',
    };
  }

  // 11. 숙명여자대학교
  if (u.includes('숙명')) {
    return {
      womenOnly: true,
      prevUnivSpecOnly: true,
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.CHILDCARE, STD.WELFARE, STD.NURSING, STD.DESIGN, STD.CULTURE,
        STD.CLOTHING, STD.BROADCAST, STD.INFO_COM,
      ],
      ruleSummary: '여대 전용 · 전적대학 특성화고교출신자 전형 신입학자만 가능',
    };
  }

  // 12. 숭실대학교
  if (u.includes('숭실')) {
    return {
      allowedStandards: [
        STD.INFO_COM, STD.BROADCAST, STD.ELEC_POWER, STD.ELEC_TRON,
      ],
      ruleSummary: '컴퓨터학부: 정보통신·정보컴퓨터·방송·통신·전기과 등 인정 (디자인·문화콘텐츠과는 30단위 확인서 필요)',
    };
  }

  // 13. 아주대학교
  if (u.includes('아주')) {
    if (/(경영)/.test(m)) {
      return {
        allowedStandards: [
          ...ALL_COMMERCE_2015,
          STD.BROADCAST, STD.INFO_COM,
        ],
        ruleSummary: '경영학과: 경영·금융 + 방송·통신과·정보컴퓨터과 인정 (디자인·문화콘텐츠과는 30단위 확인 필요)',
      };
    }
    // 공과대학·첨단ICT·SW 통합 기준
    return {
      allowedStandards: [
        ...ALL_TECH_2015,
        STD.DESIGN, STD.CULTURE, STD.AGRI, STD.MARINE,
      ],
      ruleSummary: '공학/ICT/SW계열: 정보컴퓨터·방송·통신·디자인·문화콘텐츠과 모두 인정',
    };
  }

  // 14. 인천대학교
  if (u.includes('인천')) {
    if (/(에너지화학)/.test(m)) {
      return {
        allowedStandards: [STD.METAL, STD.CHEM, STD.TEXTILE, STD.ENV_HEALTH],
        ruleSummary: '에너지화학공학과: 금속재료·화학공업·섬유·환경보건과만 인정 (정보·디자인·콘텐츠 불일치)',
      };
    }
    // 컴퓨터공학부, 전자공학전공
    return {
      allowedStandards: [
        STD.MACHINE, STD.AUTO, STD.CIVIL, STD.ARCH, STD.LANDSCAPE,
        STD.METAL, STD.CERAMIC, STD.MECHATRONICS, STD.CHEM,
        STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM, STD.ENV_HEALTH,
      ],
      ruleSummary: '컴퓨터·전자공학: 정보컴퓨터·방송·통신·전기·전자과 인정 (2015 디자인·문화콘텐츠과는 확인 필요)',
    };
  }

  // 15. 인하대학교
  if (u.includes('인하')) {
    if (/(전기전자)/.test(m)) {
      return {
        prevUnivSpecOnly: true,
        allowedStandards: [
          ...ALL_TECH_2015,
          STD.DESIGN, STD.CULTURE,
        ],
        ruleSummary: '전기전자공학부: 정보컴퓨터·방송통신·디자인·문화콘텐츠 포함 (단, 전적대 특성화 전형 신입학 요건 확인 필수)',
      };
    }
    // 경영학과, 국제통상학과, 행정학과
    return {
      prevUnivSpecOnly: true,
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        STD.CULTURE, STD.INFO_COM, STD.WELFARE, STD.MARINE, STD.CHILDCARE,
      ],
      ruleSummary: '경영·국제통상·행정: 정보컴퓨터·문화콘텐츠·상경 인정 (방송통신·디자인과 미포함 / 전적대 특전 신입학 요건 확인 필수)',
    };
  }

  // 16. 한국공학대학교
  if (u.includes('한국공학')) {
    if (/(기계)/.test(m)) {
      return {
        allowedStandards: [STD.MACHINE, STD.AUTO, STD.METAL],
        ruleSummary: '기계·기계설계: 기계·자동차·금속재료과 등 기계계열 기준학과만 인정',
      };
    }
    if (/(산업디자인)/.test(m)) {
      return {
        allowedStandards: [
          STD.ARCH, STD.DESIGN, STD.CULTURE, STD.INFO_COM, STD.MACHINE, STD.AUTO, STD.ELEC_TRON,
        ],
        ruleSummary: '산업디자인공학전공: 디자인·문화콘텐츠·정보컴퓨터과 모두 인정',
      };
    }
    if (/(컴퓨터|게임)/.test(m)) {
      return {
        allowedStandards: [STD.CULTURE, STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM],
        ruleSummary: '컴퓨터·게임공학: 정보컴퓨터·방송·통신·문화콘텐츠·전자과 인정 (2015 디자인과는 요강 확인 필요)',
      };
    }
    if (/(전자|임베디드|전기)/.test(m)) {
      return {
        allowedStandards: [
          STD.METAL, STD.MACHINE, STD.AUTO, STD.ELEC_POWER, STD.ELEC_TRON,
          STD.BROADCAST, STD.INFO_COM, STD.CHEM, STD.ENV_HEALTH, STD.TEXTILE, STD.PRINT,
        ],
        ruleSummary: '전자·임베디드·전기공학: 정보컴퓨터·방송·통신·전기·전자과 인정 (디자인·문화콘텐츠과 미포함)',
      };
    }
    // 경영학부 (경영학전공, IT경영전공)
    return {
      allowedStandards: [...ALL_COMMERCE_2015, STD.INFO_COM],
      ruleSummary: '경영·IT경영: 경영·금융 + 정보컴퓨터과 인정 (방송·통신·디자인·문화콘텐츠과는 2009개정 또는 30단위 확인)',
    };
  }

  // 17. 한국항공대학교
  if (u.includes('항공')) {
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        ...ALL_TECH_2015,
        STD.DESIGN, STD.CULTURE,
      ],
      ruleSummary: 'AI융합대학: 정보컴퓨터·방송·통신·디자인·문화콘텐츠·경영 등 폭넓게 인정',
    };
  }

  // 18. 한양대학교(ERICA)
  if (u.includes('ERICA') || u.includes('에리카')) {
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015,
        ...ALL_TECH_2015,
        STD.DESIGN, STD.CULTURE, STD.BEAUTY, STD.AGRI, STD.MARINE,
      ],
      ruleSummary: '공학대학·글로벌문화통상대학: 정보컴퓨터·방송통신·디자인·문화콘텐츠과 모두 인정',
    };
  }

  // 19. 홍익대학교(서울)
  if (u.includes('홍익')) {
    return {
      prevUnivSpecOnly: true,
      allowedStandards: [...ALL_TECH_2015, ...ALL_COMMERCE_2015, STD.DESIGN, STD.CULTURE],
      ruleSummary: '전적대학에 특성화고교졸업자 특별전형(정원 외)으로 신입학한 자만 지원 가능',
    };
  }

  // 20. 상명대학교(서울) — 2027 요강 p.19 (컴퓨터과학전공 단일 모집)
  if (u.includes('상명')) {
    return {
      allowedStandards: [
        ...ALL_COMMERCE_2015.filter(s => s !== STD.TOURISM),
        STD.DESIGN, STD.CULTURE, STD.MACHINE, STD.AUTO,
        STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM,
      ],
      ruleSummary: '컴퓨터과학전공: 경영·금융/디자인·문화콘텐츠/기계/전기·전자/정보·통신(정보컴퓨터·방송·통신과) 인정',
    };
  }

  // 21. 한성대학교 — 2027 요강 p.20 (2015개정 기준학과표)
  if (u.includes('한성')) {
    if (/(디자인)/.test(m)) {
      return {
        allowedStandards: [
          ...ALL_COMMERCE_2015.filter(s => s !== STD.TOURISM),
          STD.DESIGN, STD.CULTURE, STD.BEAUTY, STD.METAL, STD.TEXTILE, STD.PRINT, STD.CRAFT,
        ],
        ruleSummary: 'ICT디자인학부: 디자인·문화콘텐츠/미용/재료/섬유/인쇄·출판·공예/경영·금융 인정 (정보컴퓨터·방송·통신과 미포함)',
      };
    }
    // IT공과대학
    return {
      allowedStandards: [
        STD.DESIGN, STD.CULTURE, STD.CIVIL, STD.ARCH, STD.LANDSCAPE,
        STD.MACHINE, STD.AUTO, STD.METAL, STD.MECHATRONICS, STD.CHEM, STD.TEXTILE,
        STD.ELEC_POWER, STD.ELEC_TRON, STD.BROADCAST, STD.INFO_COM,
        STD.PRINT, STD.CRAFT, STD.ENV_HEALTH, STD.AGRI, STD.MARINE,
      ],
      ruleSummary: 'IT공과대학: 건설/기계/재료/화학/전기·전자/정보·통신(정보컴퓨터·방송·통신과)/디자인·문화콘텐츠 등 인정',
    };
  }

  // 22. 덕성여자대학교 — 2027 요강 p.14
  if (u.includes('덕성')) {
    if (/(회계)/.test(m)) {
      return {
        womenOnly: true,
        allowedStandards: [STD.MGMT_OFFICE, STD.FINANCE_ACC, STD.FINANCE],
        ruleSummary: '여대 전용 · 회계학전공: 경영·사무/재무·회계/금융과만 인정',
      };
    }
    if (/(경영)/.test(m)) {
      return {
        womenOnly: true,
        allowedStandards: [
          STD.MGMT_OFFICE, STD.FINANCE_ACC, STD.DIST, STD.FINANCE, STD.SALES,
          STD.CULTURE, STD.TOURISM, STD.BROADCAST, STD.INFO_COM, STD.PRINT,
        ],
        ruleSummary: '여대 전용 · 경영학전공: 경영·금융/문화콘텐츠/관광·레저/방송·통신/정보컴퓨터/인쇄·출판과 인정',
      };
    }
    // 디지털소프트웨어공학부
    return {
      womenOnly: true,
      allowedStandards: [STD.BROADCAST, STD.ELEC_POWER, STD.ELEC_TRON, STD.INFO_COM],
      ruleSummary: '여대 전용 · 디지털소프트웨어공학부: 방송·통신/전기/전자/정보컴퓨터과 인정',
    };
  }

  return null;
}

// 불가 사유 한 줄 표시용: '모집단위: 설명 (부연)' → '설명'
function shortenRuleSummary(summary) {
  let t = String(summary || '');
  const colon = t.indexOf(':');
  if (colon >= 0) t = t.slice(colon + 1);
  t = t.replace(/^\s*여대 전용\s*·\s*/, '');
  t = t.replace(/\s*\([^)]*\)/g, '');
  return t.trim();
}

const RULE_CACHE = new Map();

function getCachedMajorCriteriaRule(univ, majorLabel) {
  const key = `${univ || ''}||${majorLabel || ''}`;
  if (RULE_CACHE.has(key)) return RULE_CACHE.get(key);
  const rule = getMajorCriteriaRule(univ, majorLabel);
  if (rule) {
    rule.allowedSet = new Set(rule.allowedStandards || []);
  }
  RULE_CACHE.set(key, rule);
  return rule;
}

/**
 * 학생 특성화 프로필과 특정 대학·학과를 대조하여 지원 가능 상태 반환
 * @param {ReturnType<typeof resolveStudentSpecProfile>} profile
 * @param {string} univ
 * @param {string} majorLabel
 * @returns {{ status: 'ELIGIBLE' | 'CONDITIONAL' | 'INELIGIBLE', badgeText: string, reason: string }}
 */
export function evaluateSpecializedEligibility(profile, univ, majorLabel) {
  if (!profile) {
    return { status: 'INELIGIBLE', badgeText: '', reason: '특성화 출신학과 정보 없음', shortReason: '특성화 출신학과 정보 없음' };
  }

  const rule = getCachedMajorCriteriaRule(univ, majorLabel);
  if (!rule) {
    return { status: 'INELIGIBLE', badgeText: '', reason: '기준학과 정보 없음', shortReason: '기준학과 규칙 미등록 (요강 확인)' };
  }

  // 여대: 메모에 남학생으로 명시된 경우만 불가. 그 외에는 기준학과로 판정하고
  // 여학생 표시가 없으면 '여대' 배지(확인 필요)로 남겨 여학생도 선택할 수 있게 함
  if (rule.womenOnly && profile.isMale) {
    return {
      status: 'INELIGIBLE',
      badgeText: '여대',
      reason: `여대 전용 (${rule.ruleSummary})`,
      shortReason: '여대 (남학생 지원 불가)',
    };
  }
  const needsFemaleCheck = rule.womenOnly && !profile.isFemale;

  // 커스텀 fallback (키워드가 표준 목록에 없는 경우)
  if (profile.key === 'CUSTOM' || profile.clusters.length === 0) {
    return {
      status: 'CONDITIONAL',
      badgeText: '확인필요',
      reason: `${profile.label} — ${rule.ruleSummary}`,
    };
  }

  const allowedSet = rule.allowedSet;

  // 각 후보 클러스터별로 최소 1개 이상 기준학과가 포함되는지 평가
  const clusterMatches = profile.clusters.map(cluster =>
    cluster.some(std => allowedSet.has(std))
  );
  const matchedCount = clusterMatches.filter(Boolean).length;
  const totalClusters = clusterMatches.length;

  if (matchedCount === 0) {
    return {
      status: 'INELIGIBLE',
      badgeText: '',
      reason: `기준학과 불일치 — ${rule.ruleSummary}`,
      shortReason: `기준학과 불일치 · ${shortenRuleSummary(rule.ruleSummary)}`,
    };
  }

  // 전적대 특전 신입학 필수 대학 (인하대, 홍익대 등)
  if (rule.prevUnivSpecOnly) {
    if (matchedCount === totalClusters) {
      return {
        status: 'CONDITIONAL',
        badgeText: needsFemaleCheck ? '여대·전적대특전' : '전적대특전',
        reason: `전적대 특성화고 전형 신입학자 한정 — ${rule.ruleSummary}`,
      };
    }
    return {
      status: 'CONDITIONAL',
      badgeText: '전적대·생기부',
      reason: `전적대 특전 신입학 + 생기부 기준학과 일치 확인 필요 — ${rule.ruleSummary}`,
    };
  }

  // 모든 추정 기준학과 클러스터가 전부 허용되는 경우 -> 확실한 지원 가능(녹색)
  if (matchedCount === totalClusters && !rule.standard30Note && needsFemaleCheck) {
    return {
      status: 'CONDITIONAL',
      badgeText: '여대',
      reason: `여학생만 지원 가능 · 동일계열 기준학과 일치 — ${rule.ruleSummary}`,
    };
  }

  if (matchedCount === totalClusters && !rule.standard30Note) {
    return {
      status: 'ELIGIBLE',
      badgeText: '',
      reason: `동일계열 기준학과 일치 — ${rule.ruleSummary}`,
    };
  }

  // 일부 기준학과만 일치(예: 멀티미디어 중 정보컴퓨터과만 인정 / 정보통신 중 정보컴퓨터과만 인정)
  const matchedStandards = profile.allPossible.filter(s => allowedSet.has(s));
  const unmatchedStandards = profile.allPossible.filter(s => !allowedSet.has(s));
  const shortDetail = matchedStandards.length > 0
    ? `생기부가 [${matchedStandards.join('·')}]이면 일치` +
      (unmatchedStandards.length > 0 ? ` ([${unmatchedStandards.join('·')}]은 30단위 확인 필요)` : '')
    : rule.ruleSummary;

  return {
    status: 'CONDITIONAL',
    badgeText: needsFemaleCheck ? '여대·생기부' : (rule.standard30Note ? '요강확인' : '생기부확인'),
    reason: `${shortDetail} — ${rule.ruleSummary}`,
  };
}

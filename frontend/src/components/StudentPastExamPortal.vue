<template>
  <div class="secret-portal-root">
    <div class="portal-container">
      <!-- 1. 상단 헤더 & 보안 안내 -->
      <header class="portal-header">
        <div class="header-top-row">
          <div class="brand-badge-row">
            <span class="portal-lock-badge">
              <Lock :size="12" :stroke-width="2.2" />
              <span>학생 전용 기출 성적 입력</span>
            </span>
            <span class="portal-year-badge">2026학년도 대비</span>
          </div>
          <h1 class="portal-title">대학별 기출문제 성적 입력</h1>
          <p class="portal-subtitle">
            본인 이름을 정확히 선택(또는 입력)한 뒤, 응시한 대학의 기출 점수를 입력하고 하단의 <strong>저장하기</strong> 버튼을 눌러주세요.
          </p>
        </div>

        <!-- 보안 안내 배너 -->
        <div class="privacy-notice-bar">
          <ShieldCheck :size="16" :stroke-width="2" class="privacy-icon" />
          <span>
            <strong>개인정보 보호 안내:</strong> 다른 학생 이름을 눌러도 기존에 저장된 점수는 절대 표시되지 않으며, 지금 본인이 새로 입력한 점수만 데이터베이스에 저장됩니다.
          </span>
        </div>

        <!-- 2. 학생 본인 이름 선택 / 직접 입력 & 오타 검증 영역 -->
        <div :class="['student-identity-card', { 'has-error': Boolean(nameError), 'is-verified': Boolean(selectedStudent) }]">
          <div class="identity-controls">
            <div class="identity-field">
              <label for="studentNameInput" class="field-label">
                <span>1) 본인 이름 직접 입력</span>
              </label>
              <div class="name-input-box">
                <input
                  id="studentNameInput"
                  ref="nameInputEl"
                  type="text"
                  v-model="nameInput"
                  @input="onNameInputChange"
                  @blur="onNameInputBlur"
                  @keydown.enter.prevent="onNameEnter"
                  :disabled="isSubmitting || isLoadingStudents || Boolean(studentLoadError)"
                  placeholder="이름 입력 (예: 홍길동)"
                  autocomplete="off"
                  class="name-text-input"
                />
                <button
                  v-if="nameInput"
                  type="button"
                  @click="clearNameSelection"
                  :disabled="isSubmitting"
                  class="btn-clear-name"
                  title="입력 지우기"
                  aria-label="입력 지우기"
                >
                  <X :size="14" />
                </button>
              </div>
            </div>

            <div class="identity-divider">또는</div>

            <div class="identity-field">
              <label for="studentNameSelect" class="field-label">
                <span>2) 명단에서 선택</span>
              </label>
              <select
                id="studentNameSelect"
                v-model="dropdownStudent"
                @change="onDropdownChange"
                :disabled="isSubmitting || isLoadingStudents || Boolean(studentLoadError)"
                class="name-select-dropdown"
              >
                <option value="">{{ isLoadingStudents ? '명단 불러오는 중...' : '-- 본인 이름을 선택하세요 --' }}</option>
                <option v-for="stu in studentList" :key="stu" :value="stu">{{ stu }}</option>
              </select>
            </div>
          </div>

          <!-- 명단 로드 중 / 로드 실패 안내 -->
          <div v-if="isLoadingStudents" class="identity-status pending">
            <Loader2 :size="15" class="spin" />
            <span>학생 명단을 불러오는 중입니다. 잠시만 기다려 주세요...</span>
          </div>

          <div v-else-if="studentLoadError" class="identity-status error" role="alert">
            <AlertTriangle :size="17" :stroke-width="2.2" class="error-icon" />
            <div class="error-content">
              <p class="error-text">{{ studentLoadError }}</p>
              <div class="suggestion-row">
                <button type="button" @click="fetchStudentNamesOnly" class="btn-suggestion-chip">
                  명단 다시 불러오기
                </button>
              </div>
            </div>
          </div>

          <!-- 이름 확인 성공 배지 -->
          <div v-else-if="selectedStudent && !nameError" class="identity-status verified">
            <CheckCircle2 :size="16" :stroke-width="2.2" />
            <span>
              <strong>{{ selectedStudent }}</strong> 학생 확인됨 — 아래에서 대학을 선택해 기출 점수를 입력해 주세요.
            </span>
          </div>

          <!-- 이름 중복(접두사 일치) 선택 안내 배너 (예: 김진 vs 김진욱) -->
          <div v-else-if="nameHint" class="identity-status pending-choice">
            <User :size="16" :stroke-width="2.1" />
            <div class="error-content">
              <p class="hint-text">{{ nameHint }}</p>
              <div v-if="nameSuggestions.length > 0" class="suggestion-row">
                <button
                  v-for="cand in nameSuggestions"
                  :key="cand"
                  type="button"
                  @mousedown.prevent="applySuggestedStudent(cand)"
                  :disabled="isSubmitting"
                  class="btn-suggestion-chip"
                >
                  {{ cand }} 선택
                </button>
              </div>
            </div>
          </div>

          <!-- 이름 오타 / 미등록 경고 배너 -->
          <div v-else-if="nameError" class="identity-status error" role="alert">
            <AlertTriangle :size="17" :stroke-width="2.2" class="error-icon" />
            <div class="error-content">
              <p class="error-text">{{ nameError }}</p>
              <div v-if="nameSuggestions.length > 0" class="suggestion-row">
                <span class="suggestion-label">혹시 이 학생인가요?</span>
                <button
                  v-for="cand in nameSuggestions"
                  :key="cand"
                  type="button"
                  @mousedown.prevent="applySuggestedStudent(cand)"
                  :disabled="isSubmitting"
                  class="btn-suggestion-chip"
                >
                  {{ cand }} 선택
                </button>
              </div>
            </div>
          </div>

          <!-- 안내 문구 (아무것도 입력/선택 안했을 때) -->
          <div v-else class="identity-status pending">
            <User :size="15" :stroke-width="2" />
            <span>이름을 직접 입력하거나 명단에서 본인 이름을 먼저 선택해 주세요.</span>
          </div>
        </div>
      </header>

      <!-- 저장 완료 / 오류 알림 토스트 -->
      <div v-if="submitBanner.message" :class="['submit-feedback-banner', submitBanner.type]">
        <CheckCircle2 v-if="submitBanner.type === 'success'" :size="18" :stroke-width="2.2" />
        <AlertTriangle v-else :size="18" :stroke-width="2.2" />
        <span class="banner-msg-text">{{ submitBanner.message }}</span>
        <div class="banner-right-actions">
          <button
            v-if="submitBanner.type === 'success' && selectedStudent"
            type="button"
            @click="finishAndClearScreen"
            class="btn-finish-clear"
            title="공용 PC 사용 시 입력 화면을 비웁니다"
          >
            입력 끝내기 (화면 비우기)
          </button>
          <button type="button" @click="submitBanner.message = ''" class="btn-close-banner" aria-label="닫기">
            <X :size="14" />
          </button>
        </div>
      </div>

      <!-- 3. 점수 입력 메인 영역 (본인 이름이 검증된 경우에만 활성화) -->
      <template v-if="selectedStudent">
        <!-- 대학 라인(그룹) 탭 바 -->
        <nav class="tier-nav-bar" aria-label="대학 라인 선택">
          <button
            v-for="grp in UNIVERSITY_GROUPS"
            :key="grp.tier"
            type="button"
            @click="selectTier(grp)"
            :disabled="isSubmitting"
            :class="['tier-tab-btn', { active: activeTier === grp.tier }]"
          >
            <span class="tier-label">{{ grp.tier }}</span>
            <span class="tier-sub">{{ grp.name }}</span>
            <span v-if="tierDraftCountMap.get(grp.tier)" class="tier-draft-chip">
              작성 {{ tierDraftCountMap.get(grp.tier) }}
            </span>
          </button>
        </nav>

        <!-- 선택된 라인의 대학 칩 목록 -->
        <div class="univ-selector-row">
          <button
            v-for="u in currentTierUniversities"
            :key="u.name"
            type="button"
            @click="selectUniversity(u)"
            :disabled="isSubmitting"
            :class="['univ-chip-btn', { active: currentUniv.name === u.name }]"
          >
            <span class="univ-chip-name">{{ u.name }}</span>
            <span v-if="u.name === '명지대학교'" class="split-indicator-pill">25년~ 오전/오후</span>
            <span v-else-if="u.sessions.length > 1" class="split-indicator-pill">{{ u.sessions.length }}개 세션</span>
            <span v-if="univDraftCountMap.get(u.name)" class="univ-draft-count">
              {{ univDraftCountMap.get(u.name) }}건 작성
            </span>
          </button>
        </div>

        <!-- 점수 입력 테이블 카드 -->
        <main class="score-table-card">
          <div class="card-toolbar">
            <div class="univ-info-block">
              <h2 class="current-univ-title">
                {{ currentUniv.name }}
                <span class="title-sub">기출 점수 입력 (2020 ~ 2026년도)</span>
              </h2>

              <div v-if="currentUniv.sessions.length > 1" class="session-filter-group">
                <span class="filter-caption">{{ currentUniv.name === '명지대학교' ? '25~26년 세션:' : '시험 세션:' }}</span>
                <button
                  type="button"
                  @click="activeSessionFilter = 'ALL'"
                  :disabled="isSubmitting"
                  :class="['session-btn', { active: activeSessionFilter === 'ALL' }]"
                >
                  전체
                </button>
                <button
                  v-for="sess in currentUniv.sessions"
                  :key="sess"
                  type="button"
                  @click="activeSessionFilter = sess"
                  :disabled="isSubmitting"
                  :class="['session-btn', { active: activeSessionFilter === sess }]"
                >
                  {{ sess }}
                </button>
              </div>
            </div>

            <div class="toolbar-actions">
              <div class="nav-btn-group">
                <button type="button" @click="navigateUniv(-1)" :disabled="isSubmitting" class="btn-step-univ">◀ 이전 대학</button>
                <button type="button" @click="navigateUniv(1)" :disabled="isSubmitting" class="btn-step-univ">다음 대학 ▶</button>
              </div>
              <button
                type="button"
                @click="openConfirmModal"
                :disabled="totalPendingCount === 0 || isSubmitting"
                :class="['btn-save-primary', { ready: totalPendingCount > 0 }]"
              >
                <Save :size="14" :stroke-width="2.2" />
                <span>저장하기 ({{ totalPendingCount }}건)</span>
              </button>
            </div>
          </div>

          <div class="input-guide-strip">
            <span>※ 본인이 응시한 연도와 과목(<strong>영어</strong> / <strong>수학</strong> / <strong>영+수 합산</strong>)만 입력하면 됩니다. 응시하지 않은 칸은 비워두세요.</span>
          </div>

          <div class="table-responsive">
            <table class="score-input-table">
              <thead>
                <tr>
                  <th class="th-year">기출 년도</th>
                  <th v-if="currentUniv.sessions.length > 1" class="th-session">세션</th>
                  <th class="th-score">영어</th>
                  <th class="th-score">수학</th>
                  <th class="th-score">영+수 (총점)</th>
                  <th class="th-memo">메모 (선택)</th>
                  <th class="th-status">입력 상태</th>
                </tr>
              </thead>
              <tbody>
                <template v-for="(group, gIdx) in yearGroups" :key="group.year">
                  <tr
                    v-if="gIdx > 0 && group.rows.length > 1"
                    class="year-group-gap-row"
                    aria-hidden="true"
                  >
                    <td :colspan="currentUniv.sessions.length > 1 ? 7 : 6" class="td-year-gap"></td>
                  </tr>

                  <tr
                    v-for="(row, rIdx) in group.rows"
                    :key="row.key"
                    :class="[
                      'score-row',
                      {
                        'has-draft': hasAnyScore(row) && !row.justSubmitted,
                        'just-submitted': row.justSubmitted,
                        'first-in-group': rIdx === 0,
                        'last-in-group': rIdx === group.rows.length - 1,
                        'is-grouped': group.rows.length > 1
                      }
                    ]"
                  >
                    <td
                      v-if="rIdx === 0"
                      :rowspan="group.rows.length"
                      class="td-year"
                      :class="{ 'td-year-merged': group.rows.length > 1 }"
                    >
                      <div class="year-block-content">
                        <span class="year-badge">{{ String(row.year).slice(-2) }}' 기출</span>
                        <span class="full-year">{{ row.year }}년도</span>
                      </div>
                    </td>

                    <td v-if="currentUniv.sessions.length > 1" class="td-session">
                      <span :class="['session-badge', getSessionColorClass(row.session)]">
                        {{ row.session }}
                      </span>
                    </td>

                    <!-- 영어 점수 -->
                    <td class="td-score">
                      <div class="input-with-unit">
                        <input
                          type="number"
                          step="0.1"
                          min="0"
                          max="200"
                          v-model.number="row.eng_score"
                          @input="onScoreChange(row)"
                          @wheel="$event.target.blur()"
                          :disabled="isSubmitting"
                          placeholder="미응시"
                          class="score-input"
                        />
                        <span class="unit-text">점</span>
                      </div>
                    </td>

                    <!-- 수학 점수 -->
                    <td class="td-score">
                      <div class="input-with-unit">
                        <input
                          type="number"
                          step="0.1"
                          min="0"
                          max="200"
                          v-model.number="row.math_score"
                          @input="onScoreChange(row)"
                          @wheel="$event.target.blur()"
                          :disabled="isSubmitting"
                          placeholder="미응시"
                          class="score-input"
                        />
                        <span class="unit-text">점</span>
                      </div>
                    </td>

                    <!-- 영+수 합산 -->
                    <td class="td-score">
                      <div class="both-input-wrapper">
                        <div class="input-with-unit">
                          <input
                            type="number"
                            step="0.1"
                            min="0"
                            max="300"
                            v-model.number="row.both_score"
                            @input="onScoreChange(row)"
                            @wheel="$event.target.blur()"
                            :disabled="isSubmitting"
                            placeholder="미응시"
                            class="score-input"
                          />
                          <span class="unit-text">점</span>
                        </div>
                        <button
                          v-if="canAutoSum(row)"
                          type="button"
                          @click="applyAutoSum(row)"
                          :disabled="isSubmitting"
                          class="btn-autosum"
                          title="영어 + 수학 자동 합산"
                        >
                          +합산 {{ getSumValue(row) }}
                        </button>
                      </div>
                    </td>

                    <!-- 메모 -->
                    <td class="td-memo">
                      <input
                        type="text"
                        v-model="row.memo"
                        @input="onScoreChange(row)"
                        :disabled="isSubmitting"
                        placeholder="예: 시간 부족 등 (선택)"
                        maxlength="80"
                        class="memo-input"
                      />
                    </td>

                    <!-- 입력 상태 -->
                    <td class="td-status">
                      <span v-if="row.justSubmitted && !hasUnsavedChangesInRow(row)" class="status-pill submitted">
                        <Check :size="12" :stroke-width="2.5" />
                        <span>저장됨</span>
                      </span>
                      <span v-else-if="hasAnyScore(row)" class="status-pill drafted">입력중</span>
                      <span v-else class="status-pill empty">미입력</span>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </main>
      </template>

      <!-- 학생 미선택 시 대기 안내 박스 -->
      <section v-else class="empty-identity-guide" @click="focusNameInput">
        <User :size="32" :stroke-width="1.6" class="empty-icon" />
        <h3>이름을 먼저 확인해 주세요</h3>
        <p>
          상단 입력창에 <strong>본인 이름을 직접 입력</strong>하거나 <strong>명단에서 선택</strong>하시면<br />
          대학별 기출 점수 입력표가 나타납니다.
        </p>
      </section>

      <!-- 하단 고정 저장 액션 바 (작성된 점수가 있을 때) -->
      <div v-if="selectedStudent" class="floating-submit-bar">
        <div class="floating-left">
          <span class="floating-student-chip">{{ selectedStudent }} 학생</span>
          <span class="floating-summary-text" v-if="totalPendingCount > 0">
            총 <strong>{{ totalPendingCount }}건</strong>의 기출 점수가 입력되었습니다.
          </span>
          <span class="floating-summary-text muted" v-else>
            점수를 입력한 뒤 저장하기 버튼을 눌러주세요. (여러 대학 입력 후 한 번에 저장 가능)
          </span>
        </div>
        <div class="floating-actions">
          <button
            v-if="totalPendingCount > 0"
            type="button"
            @click="resetAllDrafts"
            :disabled="isSubmitting"
            class="btn-reset-draft"
          >
            입력 비우기
          </button>
          <button
            type="button"
            @click="openConfirmModal"
            :disabled="totalPendingCount === 0 || isSubmitting"
            :class="['btn-save-primary large', { ready: totalPendingCount > 0 }]"
          >
            <Loader2 v-if="isSubmitting" class="spin" :size="15" />
            <Save v-else :size="15" :stroke-width="2.2" />
            <span>{{ isSubmitting ? 'DB 저장 중...' : `작성한 점수 DB에 저장하기 (${totalPendingCount}건)` }}</span>
          </button>
        </div>
      </div>

      <!-- 4. 최종 확인 모달 (이름 실수 방지 + 제출 내역 점검) -->
      <div v-if="showConfirmModal" class="modal-backdrop" @click.self="!isSubmitting && (showConfirmModal = false)">
        <div class="modal-card">
          <div class="modal-header">
            <h3>기출 점수 저장 최종 확인</h3>
            <button
              type="button"
              @click="showConfirmModal = false"
              :disabled="isSubmitting"
              class="modal-close-btn"
              aria-label="닫기"
            >
              <X :size="16" />
            </button>
          </div>
          <div class="modal-body">
            <div class="confirm-student-box">
              <span class="confirm-label">저장 대상 학생</span>
              <strong class="confirm-name">{{ selectedStudent }}</strong>
              <span class="confirm-warn-hint">본인 이름이 맞는지 꼭 확인해 주세요!</span>
            </div>

            <div class="confirm-list-wrap">
              <div class="confirm-list-header">이번에 저장할 성적 ({{ pendingItemsSummary.length }}건)</div>
              <ul class="confirm-items-list">
                <li v-for="(item, idx) in pendingItemsSummary" :key="idx" class="confirm-item-row">
                  <span class="item-univ">{{ item.univ }} ({{ item.exam_year }}년)</span>
                  <span class="item-score">
                    <span class="subj-chip">{{ item.subject_type }}</span>
                    <strong>{{ item.my_score }}점</strong>
                  </span>
                </li>
              </ul>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" @click="showConfirmModal = false" :disabled="isSubmitting" class="btn-modal-cancel">다시 수정하기</button>
            <button type="button" @click="submitAllPendingScores" :disabled="isSubmitting" class="btn-modal-confirm">
              <Loader2 v-if="isSubmitting" class="spin" :size="14" />
              <span>{{ isSubmitting ? '저장 중...' : '네, 맞습니다. DB에 저장하기' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Lock, ShieldCheck, User, AlertTriangle, CheckCircle2, Save, Check, X, Loader2 } from 'lucide-vue-next'

const API_BASE = (typeof window !== 'undefined' && (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'))
  ? 'http://127.0.0.1:8000'
  : 'https://peer-score-finder.onrender.com'

const UNIVERSITY_GROUPS = [
  {
    tier: '서성한',
    name: '서강 · 성균관 · 한양',
    universities: [
      { name: '서강대학교', sessions: ['공통'] },
      { name: '성균관대학교', sessions: ['공통'] },
      { name: '한양대학교', sessions: ['공통'] }
    ]
  },
  {
    tier: '중경외시',
    name: '중앙 · 경희 · 한국외대 · 시립대',
    universities: [
      { name: '중앙대학교', sessions: ['공통'] },
      { name: '경희대학교', sessions: ['공통'] },
      { name: '한국외국어대학교', sessions: ['T1 A형', 'T2 B형'] },
      { name: '서울시립대학교', sessions: ['공통'] }
    ]
  },
  {
    tier: '건동홍',
    name: '건국 · 동국 · 홍익',
    universities: [
      { name: '건국대학교', sessions: ['공통'] },
      { name: '동국대학교', sessions: ['공통'] },
      { name: '홍익대학교', sessions: ['공통'] }
    ]
  },
  {
    tier: '국숭세단',
    name: '국민 · 숭실 · 세종 · 단국',
    universities: [
      { name: '국민대학교', sessions: ['공통'] },
      { name: '숭실대학교', sessions: ['공통'] },
      { name: '세종대학교', sessions: ['공통'] },
      { name: '단국대학교', sessions: ['오전', '오후'] }
    ]
  },
  {
    tier: '광명가',
    name: '광운 · 명지 · 가톨릭',
    universities: [
      { name: '광운대학교', sessions: ['공통'] },
      { name: '명지대학교', sessions: ['오전', '오후'] },
      { name: '가톨릭대학교', sessions: ['공통'] }
    ]
  },
  {
    tier: '인가경',
    name: '인하 · 가천 · 경기 · 아주',
    universities: [
      { name: '인하대학교', sessions: ['공통'] },
      { name: '가천대학교', sessions: ['A형', 'B형'] },
      { name: '경기대학교', sessions: ['공통'] },
      { name: '아주대학교', sessions: ['공통'] }
    ]
  },
  {
    tier: '여대라인',
    name: '이화 · 숙명 · 동덕 · 덕성 · 서울여대',
    universities: [
      { name: '이화여자대학교', sessions: ['공통'] },
      { name: '숙명여자대학교', sessions: ['A형', 'B형'] },
      { name: '동덕여자대학교', sessions: ['공통'] },
      { name: '덕성여자대학교', sessions: ['1교시', '2교시', '3교시'] },
      { name: '서울여자대학교', sessions: ['오전', '오후'] }
    ]
  },
  {
    tier: '한성 · 항공',
    name: '한성 · 항공',
    universities: [
      { name: '한성대학교', sessions: ['공통'] },
      { name: '한국항공대학교', sessions: ['공통'] }
    ]
  }
]

const EXAM_YEARS = [2026, 2025, 2024, 2023, 2022, 2021, 2020]

// 학생 명단 (오직 이름 목록만 로드 — 기존 성적은 절대 조회하지 않음)
const studentList = ref([])
const isLoadingStudents = ref(true)
const studentLoadError = ref('')
const nameInputEl = ref(null)
const nameInput = ref('')
const dropdownStudent = ref('')
const selectedStudent = ref('')

const nameError = ref('')
const nameHint = ref('')
const nameSuggestions = ref([])

const activeTier = ref('서성한')
const currentUniv = ref(UNIVERSITY_GROUPS[0].universities[0])
const activeSessionFilter = ref('ALL')

// 세션 내 사용자가 직접 입력 중인 임시 저장소 (key: `${univKey}_${year}`)
// 다른 학생 전환 시 100% 초기화되어 타인의 점수를 볼 수 없음
const draftStore = ref(new Map())
const rows = ref([])

const isSubmitting = ref(false)
const showConfirmModal = ref(false)
const submitBanner = ref({ message: '', type: 'success' })

onMounted(async () => {
  await fetchStudentNamesOnly()
})

async function fetchStudentNamesOnly() {
  isLoadingStudents.value = true
  studentLoadError.value = ''
  try {
    const res = await fetch(`${API_BASE}/all-students-2026`)
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`)
    }
    const data = await res.json()
    if (Array.isArray(data) && data.length > 0) {
      studentList.value = data
    } else {
      throw new Error('Empty roster')
    }
  } catch (err) {
    console.error('학생 명단 로드 오류:', err)
    studentLoadError.value = '서버에서 학생 명단을 불러오지 못했습니다. (서버가 깨어나는 중일 수 있으니 잠시 후 다시 시도해 주세요.)'
  } finally {
    isLoadingStudents.value = false
  }
}

function focusNameInput() {
  nameInputEl.value?.focus()
}

// =========================================================================
// 학생 이름 입력 / 선택 및 오타 경고 · 데이터 유실 방지 검증
// =========================================================================
function findMatchingSuggestions(raw) {
  const q = raw.trim().toLowerCase()
  if (!q) return []
  return studentList.value.filter(s => {
    const base = s.split('_')[0].toLowerCase()
    return s.toLowerCase().includes(q) || q.includes(base)
  }).slice(0, 6)
}

function confirmDiscardPendingIfNeeded(actionLabel = '다른 학생으로 변경') {
  if (selectedStudent.value && totalPendingCount.value > 0) {
    return confirm(
      `현재 '${selectedStudent.value}' 학생으로 작성 중인 점수 ${totalPendingCount.value}건이 아직 DB에 저장되지 않았습니다.\n${actionLabel}하면 입력한 내용이 초기화됩니다. 계속하시겠습니까?`
    )
  }
  return true
}

function wipeStudentSessionState() {
  draftStore.value = new Map()
  selectedStudent.value = ''
  dropdownStudent.value = ''
  rows.value = []
  showConfirmModal.value = false
}

function switchActiveStudent(newName) {
  if (isSubmitting.value) return false
  if (selectedStudent.value === newName) {
    nameError.value = ''
    nameHint.value = ''
    nameSuggestions.value = []
    return true
  }

  // 작성 중인 미저장 데이터가 있는 경우 안내
  if (!confirmDiscardPendingIfNeeded('다른 학생으로 변경')) {
    dropdownStudent.value = selectedStudent.value
    nameInput.value = selectedStudent.value
    return false
  }

  // 보안 및 데이터 격리를 위해 이전 학생의 모든 로컬 입력/상태 즉시 파기
  showConfirmModal.value = false
  draftStore.value = new Map()
  selectedStudent.value = newName
  dropdownStudent.value = newName
  nameInput.value = newName
  nameError.value = ''
  nameHint.value = ''
  nameSuggestions.value = []
  submitBanner.value = { message: '', type: 'success' }
  rebuildRows()
  return true
}

function onNameInputChange() {
  if (isSubmitting.value || isLoadingStudents.value || studentLoadError.value) return

  const trimmed = nameInput.value.trim()
  submitBanner.value = { message: '', type: 'success' }

  // 이미 확정된 학생이 있는데 입력창을 수정/삭제한 경우: 미저장 점수가 실수로 날아가지 않도록 보호
  if (selectedStudent.value && trimmed !== selectedStudent.value) {
    if (!confirmDiscardPendingIfNeeded('이름 입력을 변경')) {
      nameInput.value = selectedStudent.value
      dropdownStudent.value = selectedStudent.value
      return
    }
    wipeStudentSessionState()
  }

  if (!trimmed) {
    nameError.value = ''
    nameHint.value = ''
    nameSuggestions.value = []
    if (selectedStudent.value) {
      wipeStudentSessionState()
    }
    return
  }

  // 정확히 일치하는 학생 찾기 (단, '김진' vs '김진욱'처럼 더 긴 이름이 있으면 바로 잠그지 않음)
  const exactMatch = studentList.value.find(s => s === trimmed)
  if (exactMatch) {
    const hasLongerSibling = studentList.value.some(s => s !== exactMatch && s.startsWith(exactMatch))
    if (hasLongerSibling) {
      nameError.value = ''
      nameSuggestions.value = findMatchingSuggestions(trimmed)
      nameHint.value = `'${trimmed}' 외에 비슷한 이름이 있습니다. 아래 버튼을 누르거나 나머지 글자를 마저 입력해 주세요.`
      return
    }
    switchActiveStudent(exactMatch)
    return
  }

  nameHint.value = ''

  // 명단에 해당 문자열로 시작하는 학생이 전혀 없으면 즉시 오타 경고 표시
  const hasPrefixMatch = studentList.value.some(s => s.startsWith(trimmed))
  const suggestions = findMatchingSuggestions(trimmed)
  nameSuggestions.value = suggestions

  if (!hasPrefixMatch) {
    nameError.value = `'${trimmed}'은(는) 등록된 학생 명단에 없습니다. 본인 이름을 잘못 적지 않았는지 확인해 주세요.`
  } else {
    nameError.value = ''
  }
}

function onNameInputBlur() {
  if (isSubmitting.value || isLoadingStudents.value || studentLoadError.value) return

  const trimmed = nameInput.value.trim()
  if (!trimmed) {
    nameError.value = ''
    nameHint.value = ''
    return
  }

  const exactMatch = studentList.value.find(s => s === trimmed)
  if (!exactMatch) {
    nameHint.value = ''
    nameSuggestions.value = findMatchingSuggestions(trimmed)
    nameError.value = `'${trimmed}'은(는) 등록된 학생 명단과 일치하지 않습니다. 정확한 이름을 입력하거나 명단에서 선택해 주세요.`
  } else if (selectedStudent.value !== exactMatch) {
    // 접두사 겹침('김진' vs '김진욱') 상태에서 포커스가 빠져도 선택 버튼을 명확히 유지
    const hasLongerSibling = studentList.value.some(s => s !== exactMatch && s.startsWith(exactMatch))
    if (hasLongerSibling) {
      nameSuggestions.value = findMatchingSuggestions(trimmed)
      nameHint.value = `'${trimmed}' 학생이 맞다면 아래에서 본인을 선택해 주세요.`
    } else {
      switchActiveStudent(exactMatch)
    }
  }
}

function onNameEnter() {
  if (isSubmitting.value || isLoadingStudents.value || studentLoadError.value) return

  const trimmed = nameInput.value.trim()
  if (!trimmed) {
    nameError.value = '본인 이름을 입력하거나 명단에서 선택해 주세요.'
    return
  }
  const exactMatch = studentList.value.find(s => s === trimmed)
  if (exactMatch) {
    const hasLongerSibling = studentList.value.some(s => s !== exactMatch && s.startsWith(exactMatch))
    if (hasLongerSibling && selectedStudent.value !== exactMatch) {
      nameError.value = ''
      nameSuggestions.value = findMatchingSuggestions(trimmed)
      nameHint.value = `'${trimmed}' 외에 비슷한 이름이 있습니다. 아래 버튼을 눌러 본인을 선택해 주세요.`
      return
    }
    switchActiveStudent(exactMatch)
  } else {
    nameHint.value = ''
    nameSuggestions.value = findMatchingSuggestions(trimmed)
    nameError.value = `'${trimmed}'은(는) 등록된 학생 명단에 없습니다. 이름을 잘못 적지 않았는지 확인해 주세요.`
  }
}

function onDropdownChange() {
  if (isSubmitting.value) {
    dropdownStudent.value = selectedStudent.value
    return
  }
  const chosen = dropdownStudent.value
  if (!chosen) {
    clearNameSelection()
    return
  }
  switchActiveStudent(chosen)
}

function applySuggestedStudent(name) {
  if (isSubmitting.value) return
  switchActiveStudent(name)
}

function clearNameSelection() {
  if (isSubmitting.value) return
  if (!confirmDiscardPendingIfNeeded('이름 선택을 해제')) {
    dropdownStudent.value = selectedStudent.value
    nameInput.value = selectedStudent.value
    return
  }
  nameInput.value = ''
  nameError.value = ''
  nameHint.value = ''
  nameSuggestions.value = []
  submitBanner.value = { message: '', type: 'success' }
  wipeStudentSessionState()
}

function finishAndClearScreen() {
  if (isSubmitting.value) return
  if (totalPendingCount.value > 0 && !confirmDiscardPendingIfNeeded('화면을 비우')) {
    return
  }
  nameInput.value = ''
  nameError.value = ''
  nameHint.value = ''
  nameSuggestions.value = []
  submitBanner.value = { message: '', type: 'success' }
  wipeStudentSessionState()
}

// =========================================================================
// 대학 및 세션 관리 (로컬 작성 내역만 유지, DB 조회 절대 안함)
// =========================================================================
const currentTierUniversities = computed(() => {
  const grp = UNIVERSITY_GROUPS.find(g => g.tier === activeTier.value)
  return grp ? grp.universities : []
})

const allUniversitiesFlat = computed(() => {
  const list = []
  for (const grp of UNIVERSITY_GROUPS) {
    for (const u of grp.universities) {
      list.push({ ...u, tier: grp.tier })
    }
  }
  return list
})

function selectTier(grp) {
  if (isSubmitting.value) return
  activeTier.value = grp.tier
  if (grp.universities.length > 0) {
    selectUniversity(grp.universities[0])
  }
}

function selectUniversity(univ) {
  if (isSubmitting.value) return
  currentUniv.value = univ
  activeSessionFilter.value = 'ALL'
  rebuildRows()
}

function navigateUniv(delta) {
  if (isSubmitting.value) return
  const all = allUniversitiesFlat.value
  const idx = all.findIndex(u => u.name === currentUniv.value.name)
  if (idx === -1) return
  let nextIdx = idx + delta
  if (nextIdx < 0) nextIdx = all.length - 1
  if (nextIdx >= all.length) nextIdx = 0
  const target = all[nextIdx]
  activeTier.value = target.tier
  selectUniversity(target)
}

function getSessionsForUnivAndYear(univ, year) {
  if (univ.name === '명지대학교') {
    return year >= 2025 ? ['오전', '오후'] : ['공통']
  }
  return univ.sessions || ['공통']
}

function getUnivKeyForSession(univName, session) {
  if (!session || session === '공통') return univName
  return `${univName}(${session})`
}

function rebuildRows() {
  if (!selectedStudent.value || !currentUniv.value) {
    rows.value = []
    return
  }

  const newRows = []
  const univName = currentUniv.value.name

  for (const year of EXAM_YEARS) {
    const sessionsForYear = getSessionsForUnivAndYear(currentUniv.value, year)
    for (const session of sessionsForYear) {
      const univKey = getUnivKeyForSession(univName, session)
      const key = `${univKey}_${year}`
      const savedDraft = draftStore.value.get(key)

      newRows.push({
        key,
        univName,
        session,
        univKey,
        year,
        eng_score: savedDraft ? savedDraft.eng_score : null,
        math_score: savedDraft ? savedDraft.math_score : null,
        both_score: savedDraft ? savedDraft.both_score : null,
        memo: savedDraft ? savedDraft.memo : '',
        justSubmitted: savedDraft ? savedDraft.justSubmitted : false,
        submittedSnapshot: savedDraft ? savedDraft.submittedSnapshot : null
      })
    }
  }

  rows.value = newRows
}

function isValidNum(val) {
  return val !== null && val !== '' && val !== undefined && !isNaN(Number(val))
}

function normScoreStr(val) {
  return isValidNum(val) ? String(Number(val)) : ''
}

function hasAnyScore(row) {
  return isValidNum(row.eng_score) || isValidNum(row.math_score) || isValidNum(row.both_score)
}

function isMatchingSubmittedSnapshot(row) {
  const snap = row.submittedSnapshot
  if (!snap) return false
  return (
    normScoreStr(row.eng_score) === normScoreStr(snap.eng_score) &&
    normScoreStr(row.math_score) === normScoreStr(snap.math_score) &&
    normScoreStr(row.both_score) === normScoreStr(snap.both_score) &&
    (row.memo || '').trim() === (snap.memo || '').trim()
  )
}

function hasUnsavedChangesInRow(row) {
  if (!row.submittedSnapshot) return hasAnyScore(row)
  return !isMatchingSubmittedSnapshot(row)
}

function onScoreChange(row) {
  if (row.submittedSnapshot) {
    row.justSubmitted = isMatchingSubmittedSnapshot(row)
  }

  const map = draftStore.value
  if (hasAnyScore(row) || (row.memo && row.memo.trim()) || row.justSubmitted) {
    map.set(row.key, {
      key: row.key,
      univName: row.univName,
      univKey: row.univKey,
      year: row.year,
      eng_score: isValidNum(row.eng_score) ? Number(row.eng_score) : null,
      math_score: isValidNum(row.math_score) ? Number(row.math_score) : null,
      both_score: isValidNum(row.both_score) ? Number(row.both_score) : null,
      memo: row.memo || '',
      justSubmitted: row.justSubmitted,
      submittedSnapshot: row.submittedSnapshot
    })
  } else {
    map.delete(row.key)
  }
}

function canAutoSum(row) {
  return isValidNum(row.eng_score) && isValidNum(row.math_score) && !isValidNum(row.both_score)
}

function getSumValue(row) {
  const e = Number(row.eng_score) || 0
  const m = Number(row.math_score) || 0
  return Math.round((e + m) * 10) / 10
}

function applyAutoSum(row) {
  row.both_score = getSumValue(row)
  onScoreChange(row)
}

const visibleRows = computed(() => {
  if (activeSessionFilter.value === 'ALL') return rows.value
  return rows.value.filter(r => {
    if (r.session === activeSessionFilter.value) return true
    if (currentUniv.value?.name === '명지대학교' && r.session === '공통' && activeSessionFilter.value === '오전') {
      return true
    }
    return false
  })
})

const yearGroups = computed(() => {
  const groups = []
  const map = new Map()
  for (const row of visibleRows.value) {
    if (!map.has(row.year)) {
      const g = { year: row.year, rows: [] }
      map.set(row.year, g)
      groups.push(g)
    }
    map.get(row.year).rows.push(row)
  }
  return groups
})

// 저장 대기 중인 전체 항목 (아직 저장되지 않았거나 수정된 항목들)
const pendingItemsList = computed(() => {
  const items = []
  for (const draft of draftStore.value.values()) {
    // 이미 방금 저장 완료되었고 수정이 없는 행은 제외
    if (draft.submittedSnapshot) {
      const snap = draft.submittedSnapshot
      const unchanged =
        normScoreStr(draft.eng_score) === normScoreStr(snap.eng_score) &&
        normScoreStr(draft.math_score) === normScoreStr(snap.math_score) &&
        normScoreStr(draft.both_score) === normScoreStr(snap.both_score) &&
        (draft.memo || '').trim() === (snap.memo || '').trim()
      if (unchanged) continue
    }

    if (isValidNum(draft.eng_score)) {
      items.push({
        draftKey: draft.key,
        univ: draft.univKey,
        univName: draft.univName,
        exam_year: draft.year,
        subject_type: '영어',
        my_score: Number(draft.eng_score),
        memo: (draft.memo || '').trim()
      })
    }
    if (isValidNum(draft.math_score)) {
      items.push({
        draftKey: draft.key,
        univ: draft.univKey,
        univName: draft.univName,
        exam_year: draft.year,
        subject_type: '수학',
        my_score: Number(draft.math_score),
        memo: (draft.memo || '').trim()
      })
    }
    if (isValidNum(draft.both_score)) {
      items.push({
        draftKey: draft.key,
        univ: draft.univKey,
        univName: draft.univName,
        exam_year: draft.year,
        subject_type: '영+수',
        my_score: Number(draft.both_score),
        eng_score: isValidNum(draft.eng_score) ? Number(draft.eng_score) : null,
        math_score: isValidNum(draft.math_score) ? Number(draft.math_score) : null,
        memo: (draft.memo || '').trim()
      })
    }
  }
  return items
})

const totalPendingCount = computed(() => pendingItemsList.value.length)

const pendingItemsSummary = computed(() => {
  return [...pendingItemsList.value].sort((a, b) => {
    if (a.univ !== b.univ) return a.univ.localeCompare(b.univ, 'ko')
    return b.exam_year - a.exam_year
  })
})

const univDraftCountMap = computed(() => {
  const map = new Map()
  for (const item of pendingItemsList.value) {
    map.set(item.univName, (map.get(item.univName) || 0) + 1)
  }
  return map
})

const tierDraftCountMap = computed(() => {
  const map = new Map()
  for (const grp of UNIVERSITY_GROUPS) {
    let cnt = 0
    for (const u of grp.universities) {
      cnt += univDraftCountMap.value.get(u.name) || 0
    }
    map.set(grp.tier, cnt)
  }
  return map
})

function resetAllDrafts() {
  if (!confirm('작성 중인 모든 점수를 지우고 초기화하시겠습니까?')) return
  draftStore.value = new Map()
  rebuildRows()
}

function openConfirmModal() {
  if (isSubmitting.value) return
  if (!selectedStudent.value) {
    nameError.value = '먼저 본인 이름을 정확히 입력하거나 명단에서 선택해 주세요.'
    focusNameInput()
    return
  }
  if (totalPendingCount.value === 0) {
    submitBanner.value = { message: '저장할 점수를 먼저 입력해 주세요.', type: 'error' }
    return
  }

  // 점수 범위 검증
  for (const item of pendingItemsList.value) {
    const maxScore = item.subject_type === '영+수' ? 300 : 200
    if (!Number.isFinite(item.my_score) || item.my_score < 0 || item.my_score > maxScore) {
      submitBanner.value = {
        message: `${item.univ} ${item.exam_year}년도 ${item.subject_type} 점수(${item.my_score})가 올바르지 않습니다. (0~${maxScore} 사이 입력)`,
        type: 'error'
      }
      return
    }
  }

  showConfirmModal.value = true
}

async function submitAllPendingScores() {
  if (isSubmitting.value) return
  const submittingStudent = selectedStudent.value
  if (!submittingStudent || pendingItemsList.value.length === 0) return

  isSubmitting.value = true
  try {
    const payload = {
      student_name: submittingStudent,
      items: pendingItemsList.value.map(item => ({
        univ: item.univ,
        exam_year: item.exam_year,
        subject_type: item.subject_type,
        my_score: item.my_score,
        eng_score: item.eng_score ?? null,
        math_score: item.math_score ?? null,
        memo: item.memo || ''
      }))
    }

    const res = await fetch(`${API_BASE}/api/student-portal/past-exams/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })

    const data = await res.json().catch(() => ({}))
    if (!res.ok) {
      showConfirmModal.value = false
      submitBanner.value = {
        message: data.detail || '저장 중 오류가 발생했습니다. 이름을 다시 확인해 주세요.',
        type: 'error'
      }
      return
    }

    // 현재 세션에서 저장 완료된 행 마킹 (동일 학생 유지 시)
    if (selectedStudent.value === submittingStudent) {
      const map = draftStore.value
      for (const [k, d] of map.entries()) {
        if (isValidNum(d.eng_score) || isValidNum(d.math_score) || isValidNum(d.both_score)) {
          map.set(k, {
            ...d,
            justSubmitted: true,
            submittedSnapshot: {
              eng_score: d.eng_score,
              math_score: d.math_score,
              both_score: d.both_score,
              memo: d.memo
            }
          })
        }
      }
      rebuildRows()
    }

    showConfirmModal.value = false
    submitBanner.value = {
      message: `${submittingStudent} 학생의 기출 성적 ${data.saved_count}건이 데이터베이스에 정상 저장되었습니다!`,
      type: 'success'
    }
  } catch (err) {
    console.error('학생 기출 점수 저장 오류:', err)
    showConfirmModal.value = false
    submitBanner.value = {
      message: '서버 통신 중 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.',
      type: 'error'
    }
  } finally {
    isSubmitting.value = false
  }
}

function getSessionColorClass(session) {
  if (session === '오전' || session === '1교시' || session === 'A형' || session === 'T1 A형') {
    return 'sess-primary'
  }
  if (session === '오후' || session === '2교시' || session === 'B형' || session === 'T2 B형') {
    return 'sess-secondary'
  }
  if (session === '3교시') return 'sess-tertiary'
  return 'sess-default'
}
</script>

<style scoped src="../styles/StudentPastExamPortal.css"></style>
